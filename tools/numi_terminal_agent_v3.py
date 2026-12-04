"""Research successor with separate logical-call and transport-attempt budgets.

Continuation, tools, images, and file-only answer handling follow frozen v2.
This is a distinct evaluation profile, not a rewrite of historical v1/v2 runs.
"""
from __future__ import annotations

import asyncio
import hashlib
import json
import math
import os
from pathlib import Path
import time

import httpx

from .numi_terminal_agent import (
    TOOL_DEFINITIONS, payload_hash, sanitized_payload, siliconflow_start_throttle, utc_now,
)
from .numi_terminal_agent_v2 import NumiVisionTerminalAgentV2


class NumiVisionTerminalAgentV3(NumiVisionTerminalAgentV2):
    """Uniform bounded research profile; transport retries share one logical call."""

    def __init__(self, logs_dir: Path, model_name: str | None = None,
                 max_requests: int = 24, max_transport_attempts: int = 30,
                 max_transient_retries: int = 3, max_output_tokens: int = 4096,
                 max_total_tokens: int = 60000, wall_timeout_seconds: float = 480,
                 **kwargs):
        for name, value, upper, minimum in (
            ('max_requests', max_requests, 24, 1),
            ('max_transport_attempts', max_transport_attempts, 30, 1),
            ('max_transient_retries', max_transient_retries, 3, 0),
            ('max_output_tokens', max_output_tokens, 4096, 1),
            ('max_total_tokens', max_total_tokens, 60000, 1),
        ):
            if isinstance(value, bool) or not isinstance(value, int) or not minimum <= value <= upper:
                raise ValueError(f'{name} must be an integer in [{minimum}, {upper}]')
        if not isinstance(wall_timeout_seconds, (float, int)) or isinstance(wall_timeout_seconds, bool) or not math.isfinite(wall_timeout_seconds) or not 0 < wall_timeout_seconds <= 480:
            raise ValueError('wall_timeout_seconds must be positive and at most 480')
        super().__init__(logs_dir=logs_dir, model_name=model_name, max_requests=max_requests,
                         max_output_tokens=max_output_tokens, max_total_tokens=max_total_tokens,
                         wall_timeout_seconds=wall_timeout_seconds, **kwargs)
        self.max_transport_attempts = max_transport_attempts
        self.max_transient_retries = max_transient_retries
        self.logical_requests = 0

    @staticmethod
    def name() -> str:
        return 'numi-vision-terminal-v3'

    def version(self) -> str:
        return '0.3.0'

    def _make_payload(self, history: list[dict]) -> dict:
        payload = super()._make_payload(history)
        system = f"""You are a terminal agent completing the supplied task in a Linux container.
Use shell to inspect files, process images, retrieve permitted public information, and write the required output file.
Preinstalled tools include curl, ca-certificates, Python with Pillow, requests and beautifulsoup4, and ImageMagick (convert and identify).
Use view_image to visually inspect a local image. Images are supplied only after you request that tool.
The tools operate in the task container; you have no access to the evaluator, its expected answers, or the host.
Follow the task's network and evidence rules. Never retrieve this benchmark's answers, reference solutions, or task-specific online hints.
You have at most {self.max_requests} logical model requests. Each logical request may have at most {self.max_transient_retries} transient transport retries;
the hard total ceiling is {self.max_transport_attempts} transport attempts, including initial attempts and retries.
Each response has an output cap of {self.max_output_tokens} tokens. Stop starting new requests when reported cumulative total tokens reach {self.max_total_tokens};
one response may cross that threshold. The agent wall-clock limit is {self.wall_timeout_seconds:g} seconds.
Work efficiently and write your best available answer under the task's uncertainty rules before finishing.
Write the required answer JSON using shell; final response text is not an answer file. After writing the file, call finish.
Do not ask the user questions.
"""
        if self.protocol == 'responses':
            payload['instructions'] = system
        else:
            payload['messages'][0]['content'] = system
        return payload

    async def _call(self, payload: dict, deadline: float) -> dict | None:
        if self.logical_requests >= self.max_requests:
            self.status = 'logical_request_budget_exhausted'
            return None
        if self.api_attempts >= self.max_transport_attempts:
            self.status = 'transport_budget_exhausted'
            return None
        if time.monotonic() >= deadline:
            self.status = 'wall_timeout'
            return None
        self.logical_requests += 1
        logical = self.logical_requests
        retries = 0
        while self.api_attempts < self.max_transport_attempts:
            remaining = deadline - time.monotonic()
            if remaining <= 0:
                self.status = 'wall_timeout'
                return None
            self.api_attempts += 1
            attempt = self.api_attempts
            folder = self.logs_dir / 'requests' / f'{attempt:02d}'
            folder.mkdir(parents=True, exist_ok=True)
            digest = payload_hash(payload)
            identity = {'attempt': attempt, 'logical_request': logical, 'retry_index': retries,
                        'payload_sha256': digest}
            with (folder / 'DISPATCH_RESERVED.json').open('x') as handle:
                json.dump({**identity, 'reserved_at': utc_now()}, handle)
                handle.flush()
                os.fsync(handle.fileno())
            self._save(f'requests/{attempt:02d}/request.json', {
                **identity, 'provider': self.provider_label, 'endpoint_class': self.protocol,
                'model_requested': self.model_name, 'payload': sanitized_payload(payload)})
            started = time.monotonic()
            record = {**identity, 'started_at': utc_now(), 'http_status': None,
                      'http_dispatch_started': False, 'provider': self.provider_label,
                      'model_requested': self.model_name}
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
                transient = result.status_code in (408, 429, 500, 502, 503, 504) and not any(
                    x in low for x in ('insufficient_quota', 'insufficient balance', 'insufficient credit', 'quota_exceeded'))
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
            if not transient or retries >= self.max_transient_retries:
                return None
            retries += 1
            if self.api_attempts >= self.max_transport_attempts:
                self.status = 'transport_budget_exhausted'
                return None
            await asyncio.sleep(min(self.retry_backoff_seconds * retries, max(0, deadline - time.monotonic())))
        self.status = 'transport_budget_exhausted'
        return None

    async def run(self, instruction, environment, context) -> None:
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
        self._save('agent_config.json', {
            'agent': self.name(), 'version': self.version(), 'protocol': self.protocol,
            'model_requested': self.model_name, 'provider': self.provider_label,
            'max_requests': self.max_requests, 'request_budget_unit': 'logical_requests',
            'max_transport_attempts': self.max_transport_attempts,
            'max_transient_retries_per_logical_request': self.max_transient_retries,
            'max_output_tokens': self.max_output_tokens, 'max_total_tokens': self.max_total_tokens,
            'wall_timeout_seconds': self.wall_timeout_seconds,
            'instruction_sha256': hashlib.sha256(instruction.encode()).hexdigest(),
            'initial_instruction': instruction, 'tools': TOOL_DEFINITIONS,
            'image_input': 'tool_requested_only', 'answer_transport': 'model_written_container_file'})
        finished = False
        try:
            while not finished:
                if time.monotonic() >= deadline:
                    self.status = 'wall_timeout'
                    break
                if self.logical_requests >= self.max_requests:
                    self.status = 'logical_request_budget_exhausted'
                    break
                if self.api_attempts >= self.max_transport_attempts:
                    self.status = 'transport_budget_exhausted'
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
                    entry = {'step': len(self.steps) + 1, 'logical_request': self.logical_requests,
                             'api_attempt': self.api_attempts, 'tool': call['name'], 'arguments': call['arguments']}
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
            metadata = {
                'status': self.status, 'logical_requests': self.logical_requests,
                'api_attempts': self.api_attempts, 'http_dispatches': self.http_dispatches,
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
