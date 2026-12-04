"""Bounded multimodal terminal agent for Harbor's public BaseAgent interface.

The model receives the task instruction, runs shell commands in the task container,
requests images from that container, and writes its own answer artifact. Harbor's
separate verifier remains responsible for scoring. Credentials stay on the host.
"""
from __future__ import annotations

import asyncio
import base64
import hashlib
import json
import os
from pathlib import Path, PurePosixPath
import tempfile
import threading
import time
from typing import Any

import httpx
from harbor.agents.base import BaseAgent
from harbor.environments.base import BaseEnvironment
from harbor.models.agent.context import AgentContext

try:
    from .api_smoke import payload_hash, save_record, utc_now
    from .verifier import strict_json_loads
except ImportError:
    from api_smoke import payload_hash, save_record, utc_now
    from verifier import strict_json_loads


_SILICONFLOW_START_LOCK = threading.Lock()
_SILICONFLOW_LAST_START = 0.0


async def siliconflow_start_throttle() -> None:
    """Share a one-second HTTP start interval across trials and retries."""
    global _SILICONFLOW_LAST_START
    while True:
        with _SILICONFLOW_START_LOCK:
            now = time.monotonic()
            delay = 1.0 - (now - _SILICONFLOW_LAST_START)
            if delay <= 0:
                _SILICONFLOW_LAST_START = now
                return
        await asyncio.sleep(delay)


SYSTEM_PROMPT = """You are a terminal agent completing the supplied task in a Linux container.
Use shell to inspect files, run programs, retrieve permitted public information, and write the required output file.
Use view_image to visually inspect a local image. Images are provided only when you request this tool.
The tools operate in the task container; you have no access to the evaluator, its expected answers, or the host.
Follow the task's network and evidence rules. Never retrieve this benchmark's answers, reference solutions, or task-specific online hints.
Write the required answer JSON using shell; text in your final response is not an answer file.
Work efficiently: you have at most 6 model requests including retries, at most 2048 output tokens per request,
a cumulative reported total-token stop of 20000, and 180 seconds. After writing the file, call finish.
Do not ask the user questions. When uncertain, follow the task's uncertainty instructions.
"""

TOOL_DEFINITIONS = [
    {"name": "shell", "description": "Execute a shell command in the task container. Use this to inspect files, access permitted public web resources, and write the required answer file.",
     "parameters": {"type": "object", "properties": {"command": {"type": "string"}}, "required": ["command"], "additionalProperties": False}},
    {"name": "view_image", "description": "View a JPEG, PNG, WebP or GIF file in the task container, using its absolute /app/ path. The original image bytes are sent to the model.",
     "parameters": {"type": "object", "properties": {"path": {"type": "string"}}, "required": ["path"], "additionalProperties": False}},
    {"name": "finish", "description": "Finish after writing the task's required output file. This tool does not create or repair the answer file.",
     "parameters": {"type": "object", "properties": {}, "additionalProperties": False}},
]


def image_mime(raw: bytes) -> str:
    if raw.startswith(b'\x89PNG\r\n\x1a\n'):
        return 'image/png'
    if raw.startswith(b'\xff\xd8\xff'):
        return 'image/jpeg'
    if raw.startswith((b'GIF87a', b'GIF89a')):
        return 'image/gif'
    if raw.startswith(b'RIFF') and raw[8:12] == b'WEBP':
        return 'image/webp'
    raise ValueError('Unsupported image bytes; use JPEG, PNG, WebP or GIF')


def sanitized_payload(value: Any) -> Any:
    """Preserve payload structure while replacing media bytes with replay metadata."""
    if isinstance(value, str) and value.startswith('data:image/') and ';base64,' in value:
        head, encoded = value.split(';base64,', 1)
        raw = base64.b64decode(encoded)
        return {'media_type': head[5:], 'bytes': len(raw), 'sha256': hashlib.sha256(raw).hexdigest(), 'base64_omitted': True}
    if isinstance(value, list):
        return [sanitized_payload(x) for x in value]
    if isinstance(value, dict):
        return {k: sanitized_payload(v) for k, v in value.items()}
    return value


class NumiVisionTerminalAgent(BaseAgent):
    """A shared terminal/image tool policy, usable with Responses or Chat APIs."""
    DEFAULT_SETUP_TIMEOUT_SEC = 30.0

    def __init__(self, logs_dir: Path, model_name: str | None = None,
                 protocol: str = 'responses', endpoint_env: str = 'NUMI_API_BASE_URL',
                 api_key_env: str = 'NUMI_API_KEY', provider_label: str = 'user-authorized',
                 max_requests: int = 6, max_output_tokens: int = 2048,
                 max_total_tokens: int = 20000, wall_timeout_seconds: float = 180,
                 retry_backoff_seconds: float = 1.0, **kwargs):
        kwargs.setdefault('skip_model_parsing', True)
        super().__init__(logs_dir=Path(logs_dir), model_name=model_name, **kwargs)
        if protocol not in ('responses', 'chat'):
            raise ValueError('protocol must be responses or chat')
        if not model_name:
            raise ValueError('An exact model_name is required')
        self.protocol = protocol
        self.endpoint_env = endpoint_env
        self.api_key_env = api_key_env
        self.provider_label = provider_label
        self.max_requests = int(max_requests)
        self.max_output_tokens = int(max_output_tokens)
        self.max_total_tokens = int(max_total_tokens)
        self.wall_timeout_seconds = float(wall_timeout_seconds)
        self.retry_backoff_seconds = float(retry_backoff_seconds)
        if min(self.max_requests, self.max_output_tokens, self.max_total_tokens, self.wall_timeout_seconds) <= 0:
            raise ValueError('All budgets must be positive')
        self.api_attempts = 0
        self.http_dispatches = 0
        self.total_tokens = 0
        self.input_tokens = 0
        self.output_tokens = 0
        self.cache_tokens = 0
        self.steps = []
        self.status = 'not_started'
        self._secret = ''
        self._endpoint = ''

    @staticmethod
    def name() -> str:
        return 'numi-vision-terminal'

    def version(self) -> str:
        return '0.1.0'

    async def setup(self, environment: BaseEnvironment) -> None:
        # Task containers already contain the environment and neutral input files.
        return None

    def _save(self, name: str, value: Any) -> None:
        def scrub(obj):
            if isinstance(obj, str):
                if self._secret:
                    obj = obj.replace(self._secret, '[REDACTED]')
                if self._endpoint:
                    obj = obj.replace(self._endpoint, '[ENDPOINT]')
                return obj
            if isinstance(obj, list):
                return [scrub(x) for x in obj]
            if isinstance(obj, dict):
                return {k: scrub(v) for k, v in obj.items()}
            return obj
        save_record(self.logs_dir / name, scrub(value), self._secret)

    def _make_payload(self, history: list[dict]) -> dict:
        system = SYSTEM_PROMPT.replace('at most 6 model', f'at most {self.max_requests} model').replace('2048 output', f'{self.max_output_tokens} output').replace('of 20000', f'of {self.max_total_tokens}').replace('180 seconds', f'{self.wall_timeout_seconds:g} seconds')
        if self.protocol == 'responses':
            return {'model': self.model_name, 'instructions': system, 'input': history,
                    'tools': [{'type': 'function', **x} for x in TOOL_DEFINITIONS],
                    'max_output_tokens': self.max_output_tokens, 'store': False, 'stream': False}
        return {'model': self.model_name, 'messages': [{'role': 'system', 'content': system}] + history,
                'tools': [{'type': 'function', 'function': x} for x in TOOL_DEFINITIONS],
                'max_tokens': self.max_output_tokens, 'stream': False}

    def _consume_usage(self, body: dict) -> bool:
        usage = body.get('usage')
        if not isinstance(usage, dict):
            return False
        inp = usage.get('input_tokens', usage.get('prompt_tokens', 0))
        out = usage.get('output_tokens', usage.get('completion_tokens', 0))
        total = usage.get('total_tokens', inp + out)
        if not all(isinstance(n, int) and n >= 0 for n in (inp, out, total)):
            return False
        self.input_tokens += inp
        self.output_tokens += out
        self.total_tokens += total
        detail = usage.get('input_tokens_details', usage.get('prompt_tokens_details', {})) or {}
        cached = detail.get('cached_tokens', 0)
        self.cache_tokens += cached if isinstance(cached, int) and cached >= 0 else 0
        return True

    async def _call(self, payload: dict, deadline: float) -> dict | None:
        retries = 0
        while self.api_attempts < self.max_requests:
            remaining = deadline - time.monotonic()
            if remaining <= 0:
                self.status = 'wall_timeout'
                return None
            self.api_attempts += 1
            attempt = self.api_attempts
            folder = self.logs_dir / 'requests' / f'{attempt:02d}'
            folder.mkdir(parents=True, exist_ok=True)
            digest = payload_hash(payload)
            with (folder / 'DISPATCH_RESERVED.json').open('x') as f:
                json.dump({'attempt': attempt, 'payload_sha256': digest, 'reserved_at': utc_now()}, f)
                f.flush()
                os.fsync(f.fileno())
            self._save(f'requests/{attempt:02d}/request.json', {'attempt': attempt,
                       'provider': self.provider_label, 'endpoint_class': self.protocol,
                       'model_requested': self.model_name, 'payload_sha256': digest,
                       'payload': sanitized_payload(payload)})
            started = time.monotonic()
            record = {'attempt': attempt, 'payload_sha256': digest, 'started_at': utc_now(),
                      'http_status': None, 'http_dispatch_started': False, 'provider': self.provider_label, 'model_requested': self.model_name}
            transient = False
            try:
                async with httpx.AsyncClient(follow_redirects=False, trust_env=False) as client:
                    if self.provider_label == 'siliconflow':
                        await asyncio.wait_for(siliconflow_start_throttle(), timeout=max(0.1, deadline - time.monotonic()))
                    remaining = deadline - time.monotonic()
                    if remaining <= 0:
                        raise asyncio.TimeoutError()
                    self.http_dispatches += 1
                    record['http_dispatch_started'] = True
                    record['dispatched_at'] = utc_now()
                    result = await asyncio.wait_for(client.post(self._endpoint,
                        headers={'Authorization': 'Bearer ' + self._secret, 'Content-Type': 'application/json'},
                        json=payload, timeout=min(60, remaining)), timeout=remaining)
                record['http_status'] = result.status_code
                record['raw_response'] = result.text
                try:
                    body = result.json()
                except ValueError:
                    body = None
                record['response_json'] = body
                if 200 <= result.status_code < 300:
                    if not isinstance(body, dict):
                        self.status = 'invalid_response_json'
                        return None
                    if body.get('model') != self.model_name:
                        self.status = 'model_mismatch'
                        return None
                    if not self._consume_usage(body):
                        self.status = 'usage_missing_or_invalid'
                        return None
                    return body
                low = result.text.lower()
                transient = result.status_code in (408, 429, 500, 502, 503, 504) and not any(x in low for x in ('insufficient_quota', 'insufficient balance', 'insufficient credit', 'quota_exceeded'))
                self.status = 'transport_failed' if transient else 'provider_http_error'
            except (httpx.TransportError, asyncio.TimeoutError) as exc:
                transient = True
                record['transport_error'] = type(exc).__name__
                record['billing_ambiguous'] = True
                self.status = 'transport_failed'
            finally:
                record['elapsed_seconds'] = round(time.monotonic() - started, 3)
                record['finished_at'] = utc_now()
                self._save(f'requests/{attempt:02d}/response.json', record)
            if not transient or retries >= 3:
                return None
            retries += 1
            if self.api_attempts >= self.max_requests:
                self.status = 'request_budget_exhausted'
                return None
            await asyncio.sleep(min(self.retry_backoff_seconds * retries, max(0, deadline - time.monotonic())))
        self.status = 'request_budget_exhausted'
        return None

    def _append_assistant(self, history: list[dict], body: dict) -> list[dict] | None:
        if self.protocol == 'responses':
            if body.get('status') != 'completed':
                self.status = 'provider_incomplete'
                return None
            calls = []
            for item in body.get('output', []):
                if item.get('type') == 'function_call':
                    calls.append({'id': item['call_id'], 'name': item['name'], 'arguments': item['arguments']})
                    history.append({'type': 'function_call', 'call_id': item['call_id'], 'name': item['name'], 'arguments': item['arguments']})
                elif item.get('type') == 'message':
                    text = ''.join(p.get('text', '') for p in item.get('content', []) if p.get('type') == 'output_text')
                    if text:
                        history.append({'role': 'assistant', 'content': [{'type': 'output_text', 'text': text}]})
            return calls
        choice = body.get('choices', [{}])[0]
        if choice.get('finish_reason') not in ('stop', 'tool_calls', 'function_call'):
            self.status = 'provider_incomplete'
            return None
        message = choice.get('message', {})
        assistant = {'role': 'assistant', 'content': message.get('content')}
        if message.get('tool_calls'):
            assistant['tool_calls'] = message['tool_calls']
        history.append(assistant)
        return [{'id': c['id'], 'name': c['function']['name'], 'arguments': c['function']['arguments']} for c in message.get('tool_calls', [])]

    def _append_tool(self, history: list[dict], call: dict, output: str) -> None:
        if self.protocol == 'responses':
            history.append({'type': 'function_call_output', 'call_id': call['id'], 'output': output})
        else:
            history.append({'role': 'tool', 'tool_call_id': call['id'], 'content': output})

    def _append_images(self, history: list[dict], images: list[tuple[str, str]]) -> None:
        if not images:
            return
        content = []
        for output, image_url in images:
            if self.protocol == 'responses':
                content.extend([{'type': 'input_text', 'text': output}, {'type': 'input_image', 'image_url': image_url}])
            else:
                content.extend([{'type': 'text', 'text': output}, {'type': 'image_url', 'image_url': {'url': image_url}}])
        history.append({'role': 'user', 'content': content})

    async def _execute_tool(self, call: dict, environment: BaseEnvironment, deadline: float) -> tuple[str, str | None, bool]:
        args = strict_json_loads(call['arguments'])
        if not isinstance(args, dict):
            raise ValueError('Tool arguments must be a JSON object')
        remaining = max(0.1, deadline - time.monotonic())
        if call['name'] == 'finish':
            return 'Finished; only the file written in the task container is evaluated.', None, True
        if call['name'] == 'shell':
            if not isinstance(args.get('command'), str):
                raise ValueError('shell requires command string')
            result = await asyncio.wait_for(environment.exec(args['command'], cwd='/app', timeout_sec=max(1, min(30, int(remaining)))), timeout=remaining)
            output = json.dumps({'return_code': result.return_code, 'stdout': (result.stdout or '')[:12000], 'stderr': (result.stderr or '')[:4000]}, ensure_ascii=False)
            return output, None, False
        if call['name'] == 'view_image':
            remote = args.get('path')
            if not isinstance(remote, str) or not remote.startswith('/app/') or '..' in PurePosixPath(remote).parts:
                raise ValueError('view_image requires an absolute path under /app/')
            with tempfile.TemporaryDirectory(prefix='numi-view-') as temp:
                local = Path(temp) / 'image'
                await asyncio.wait_for(environment.download_file(remote, local), timeout=remaining)
                raw = local.read_bytes()
            if len(raw) > 20 * 1024 * 1024:
                raise ValueError('Image exceeds the 20 MiB tool limit')
            mime = image_mime(raw)
            desc = f'Image requested from {remote}; original bytes, {len(raw)} bytes.'
            return desc, 'data:' + mime + ';base64,' + base64.b64encode(raw).decode(), False
        raise ValueError('Unknown tool: ' + str(call['name']))

    async def run(self, instruction: str, environment: BaseEnvironment, context: AgentContext) -> None:
        self.logs_dir.mkdir(parents=True, exist_ok=True)
        if (self.logs_dir / 'run_summary.json').exists():
            raise RuntimeError('This trial already has a terminal result; use a new trial directory')
        self._secret = os.environ.get(self.api_key_env, '')
        base = os.environ.get(self.endpoint_env, '').rstrip('/')
        if not self._secret or not base:
            raise ValueError('Missing host-side provider environment variables')
        suffix = '/responses' if self.protocol == 'responses' else '/chat/completions'
        self._endpoint = base if base.endswith(('/responses', '/chat/completions')) else base + (suffix if base.endswith('/v1') else '/v1' + suffix)
        history = [{'role': 'user', 'content': instruction}]
        started = time.monotonic()
        deadline = started + self.wall_timeout_seconds
        self.status = 'running'
        self._save('agent_config.json', {'agent': self.name(), 'version': self.version(), 'protocol': self.protocol,
                  'model_requested': self.model_name, 'provider': self.provider_label,
                  'max_requests': self.max_requests, 'max_output_tokens': self.max_output_tokens,
                  'max_total_tokens': self.max_total_tokens, 'wall_timeout_seconds': self.wall_timeout_seconds,
                  'instruction_sha256': hashlib.sha256(instruction.encode()).hexdigest(),
                  'initial_instruction': instruction, 'tools': TOOL_DEFINITIONS,
                  'image_input': 'tool_requested_only', 'answer_transport': 'model_written_container_file'})
        finished = False
        try:
            while not finished:
                if time.monotonic() >= deadline:
                    self.status = 'wall_timeout'
                    break
                if self.api_attempts >= self.max_requests:
                    self.status = 'request_budget_exhausted'
                    break
                if self.total_tokens >= self.max_total_tokens:
                    self.status = 'token_budget_exhausted'
                    break
                body = await self._call(self._make_payload(history), deadline)
                if body is None:
                    break
                calls = self._append_assistant(history, body)
                if calls is None:
                    break
                if not calls:
                    self.status = 'completed'
                    break
                pending_images = []
                for call in calls:
                    entry = {'step': len(self.steps) + 1, 'api_attempt': self.api_attempts, 'tool': call['name'], 'arguments': call['arguments']}
                    try:
                        output, image_url, finished = await self._execute_tool(call, environment, deadline)
                        entry['status'] = 'ok'
                        entry['output'] = output
                        if image_url:
                            entry['image'] = sanitized_payload(image_url)
                        self._append_tool(history, call, output)
                        if image_url:
                            pending_images.append((output, image_url))
                    except Exception as exc:
                        output = 'Tool error: ' + str(exc)
                        entry.update(status='error', output=output)
                        self._append_tool(history, call, output)
                    self.steps.append(entry)
                    self._save('tool_trace.json', self.steps)
                    if finished:
                        self.status = 'completed'
                        break
                self._append_images(history, pending_images)
        except Exception as exc:
            self.status = 'adapter_error'
            self._save('adapter_error.json', {'type': type(exc).__name__, 'message': str(exc)})
        finally:
            present = False
            try:
                check = await environment.exec('test -f /app/output/answer.json && test ! -L /app/output/answer.json', cwd='/app', timeout_sec=5)
                present = check.return_code == 0
            except Exception:
                pass
            if self.status == 'completed' and not present:
                self.status = 'answer_not_written'
            metadata = {'status': self.status, 'api_attempts': self.api_attempts, 'http_dispatches': self.http_dispatches,
                        'tool_calls': len(self.steps), 'total_tokens': self.total_tokens,
                        'answer_file_present': present, 'elapsed_seconds': round(time.monotonic() - started, 3),
                        'model_requested': self.model_name, 'provider': self.provider_label,
                        'endpoint_class': self.protocol, 'fallback': False, 'model_download': False,
                        'cost_status': 'unknown'}
            context.n_input_tokens = self.input_tokens
            context.n_output_tokens = self.output_tokens
            context.n_cache_tokens = self.cache_tokens
            context.cost_usd = None
            context.metadata = metadata
            self._save('run_summary.json', metadata)
