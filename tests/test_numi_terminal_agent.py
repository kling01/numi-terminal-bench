"""Offline wire-level tests for the bounded Harbor image/terminal adapter."""
import asyncio
import base64
import contextvars
import json
import os
from pathlib import Path
import shutil
import subprocess
import tempfile
import threading
import time
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from types import SimpleNamespace
import unittest
from unittest.mock import patch

try:
    from tools.numi_terminal_agent import NumiVisionTerminalAgent
except ImportError:
    NumiVisionTerminalAgent = None

PNG = base64.b64decode('iVBORw0KGgoAAAANSUhEUgAAAAEAAAABCAQAAAC1HAwCAAAAC0lEQVR42mP8/x8AAusB9Wl6zsAAAAAASUVORK5CYII=')


def response_call(name, args, model='test-vision', tokens=10):
    return {'model': model, 'status': 'completed', 'output': [{'type': 'function_call', 'call_id': 'call_' + name, 'name': name, 'arguments': json.dumps(args)}], 'usage': {'input_tokens': tokens - 1, 'output_tokens': 1, 'total_tokens': tokens}}


def chat_call(name, args, model='test-vision', tokens=10):
    return {'model': model, 'choices': [{'finish_reason': 'tool_calls', 'message': {'role': 'assistant', 'content': None, 'tool_calls': [{'id': 'call_' + name, 'type': 'function', 'function': {'name': name, 'arguments': json.dumps(args)}}]}}], 'usage': {'prompt_tokens': tokens - 1, 'completion_tokens': 1, 'total_tokens': tokens}}


class LocalEnvironment:
    def __init__(self, root):
        self.root = Path(root)
        self.commands = []

    async def exec(self, command, cwd=None, env=None, timeout_sec=None, **kwargs):
        self.commands.append(command)
        command = command.replace('/app', str(self.root))
        p = await asyncio.create_subprocess_shell(command, cwd=str(self.root), stdout=asyncio.subprocess.PIPE, stderr=asyncio.subprocess.PIPE)
        out, err = await asyncio.wait_for(p.communicate(), timeout=timeout_sec or 10)
        return SimpleNamespace(stdout=out.decode(), stderr=err.decode(), return_code=p.returncode)

    async def download_file(self, source_path, target_path):
        shutil.copyfile(self.root / source_path.removeprefix('/app/'), target_path)


class ScriptServer:
    def __init__(self, script):
        self.script = list(script)
        self.requests = []
        self.request_times = []
        outer = self
        class Handler(BaseHTTPRequestHandler):
            def do_POST(self):
                body = json.loads(self.rfile.read(int(self.headers['Content-Length'])))
                outer.requests.append(body)
                outer.request_times.append(time.monotonic())
                item = outer.script.pop(0) if outer.script else (500, {'error': 'unexpected request'})
                status, answer = item if isinstance(item, tuple) else (200, item)
                self.send_response(status)
                self.send_header('Content-Type', 'application/json')
                self.end_headers()
                self.wfile.write(json.dumps(answer).encode())
            def log_message(self, *args):
                pass
        self.httpd = ThreadingHTTPServer(('127.0.0.1', 0), Handler)
        self.thread = threading.Thread(target=self.httpd.serve_forever, daemon=True)

    def __enter__(self):
        self.thread.start()
        return self

    def __exit__(self, *args):
        self.httpd.shutdown()
        self.thread.join()
        self.httpd.server_close()

    @property
    def url(self):
        return 'http://127.0.0.1:%d/v1/responses' % self.httpd.server_port


class TerminalAgentTests(unittest.TestCase):
    def setUp(self):
        self.assertIsNotNone(NumiVisionTerminalAgent, 'Harbor image terminal adapter is not implemented')
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.root = Path(self.tmp.name)
        self.app = self.root / 'app'
        (self.app / 'assets').mkdir(parents=True)
        (self.app / 'output').mkdir()
        (self.app / 'assets/specimen_a.png').write_bytes(PNG)
        self.env = LocalEnvironment(self.app)
        self.logs = self.root / 'logs'

    def run_agent(self, server, protocol='responses', **kwargs):
        with patch.dict(os.environ, {'TEST_NUMI_ENDPOINT': server.url, 'TEST_NUMI_KEY': 'test-secret-not-in-artifacts'}):
            agent = NumiVisionTerminalAgent(logs_dir=self.logs, model_name='test-vision', protocol=protocol, endpoint_env='TEST_NUMI_ENDPOINT', api_key_env='TEST_NUMI_KEY', provider_label='offline-test', **kwargs)
            context = SimpleNamespace(n_input_tokens=None, n_output_tokens=None, n_cache_tokens=None, cost_usd=None, metadata=None)
            asyncio.run(agent.run('Inspect /app/assets/specimen_a.png. Write /app/output/answer.json.', self.env, context))
            return context

    def test_responses_real_tool_flow_then_model_written_answer(self):
        with ScriptServer([response_call('view_image', {'path': '/app/assets/specimen_a.png'}), response_call('shell', {'command': "printf '{\"coin_type\":\"fixture-label\"}' > /app/output/answer.json"}), response_call('finish', {})]) as server:
            context = self.run_agent(server)
        self.assertEqual(json.loads((self.app / 'output/answer.json').read_text()), {'coin_type': 'fixture-label'})
        self.assertNotIn('data:image', json.dumps(server.requests[0]))
        self.assertIn('data:image/png;base64,', json.dumps(server.requests[1]))
        self.assertEqual(context.n_output_tokens, 3)
        self.assertEqual(context.metadata['status'], 'completed')
        artifacts = '\n'.join(p.read_text() for p in self.logs.rglob('*.json'))
        self.assertNotIn('test-secret-not-in-artifacts', artifacts)
        self.assertNotIn(server.url, artifacts)
        self.assertNotIn(base64.b64encode(PNG).decode(), artifacts)

    def test_chat_flow_supplies_image_after_requested_tool_only(self):
        with ScriptServer([chat_call('view_image', {'path': '/app/assets/specimen_a.png'}), chat_call('shell', {'command': "printf '{\"coin_type\":\"chat-label\"}' > /app/output/answer.json"}), chat_call('finish', {})]) as server:
            context = self.run_agent(server, protocol='chat')
        self.assertEqual(json.loads((self.app / 'output/answer.json').read_text()), {'coin_type': 'chat-label'})
        self.assertNotIn('image_url', json.dumps(server.requests[0]['messages']))
        self.assertEqual(server.requests[1]['messages'][-1]['content'][1]['image_url']['url'][:22], 'data:image/png;base64,')
        self.assertEqual(context.metadata['api_attempts'], 3)

    def test_multiple_image_calls_complete_all_tool_results_before_images(self):
        first = chat_call('view_image', {'path': '/app/assets/specimen_a.png'})
        first['choices'][0]['message']['tool_calls'].append({'id': 'call_image_two', 'type': 'function', 'function': {'name': 'view_image', 'arguments': json.dumps({'path': '/app/assets/specimen_a.png'})}})
        with ScriptServer([first, chat_call('finish', {})]) as server:
            self.run_agent(server, protocol='chat')
        messages = server.requests[1]['messages']
        assistant_pos = next(i for i, m in enumerate(messages) if m.get('tool_calls'))
        self.assertEqual([m['role'] for m in messages[assistant_pos + 1:assistant_pos + 3]], ['tool', 'tool'])
        self.assertEqual({m['tool_call_id'] for m in messages[assistant_pos + 1:assistant_pos + 3]}, {'call_view_image', 'call_image_two'})
        self.assertIn('data:image/png;base64,', json.dumps(messages[assistant_pos + 3:]))

    def test_siliconflow_dispatch_throttle_is_shared_between_agents(self):
        from tools import numi_terminal_agent as adapter

        caller = contextvars.ContextVar('throttle_test_agent')
        reservations, dispatches = [], []
        original_throttle = adapter.siliconflow_start_throttle
        original_post = adapter.httpx.AsyncClient.post

        async def observe_reservation():
            await original_throttle()
            # This value is the real monotonic admission slot, written under
            # the shared lock. Reading it here adds no yield or fake clock.
            reservations.append((caller.get(), adapter._SILICONFLOW_LAST_START))

        async def observe_dispatch(client, *args, **kwargs):
            dispatches.append((caller.get(), time.monotonic()))
            # Delivery can lag differently for each request. Exercise that
            # boundary deliberately while still making both real HTTP calls.
            if len(dispatches) == 1:
                await asyncio.sleep(0.2)
            return await original_post(client, *args, **kwargs)

        async def run_one(index, agent):
            caller.set(index)
            await agent.run('Write answer file.', self.env, SimpleNamespace())

        async def run_pair():
            agents = [NumiVisionTerminalAgent(logs_dir=self.logs / str(i), model_name='test-vision', protocol='responses', endpoint_env='TEST_NUMI_ENDPOINT', api_key_env='TEST_NUMI_KEY', provider_label='siliconflow', max_requests=1) for i in range(2)]
            await asyncio.gather(*(run_one(i, agent) for i, agent in enumerate(agents)))
        with ScriptServer([response_call('finish', {}), response_call('finish', {})]) as server:
            with patch.dict(os.environ, {'TEST_NUMI_ENDPOINT': server.url, 'TEST_NUMI_KEY': 'offline-test'}), \
                    patch.object(adapter, 'siliconflow_start_throttle', observe_reservation), \
                    patch.object(adapter.httpx.AsyncClient, 'post', observe_dispatch):
                asyncio.run(run_pair())
        self.assertEqual(len(server.requests), 2)
        self.assertEqual(len(reservations), 2)
        self.assertEqual(len(dispatches), 2)
        self.assertEqual({index for index, _ in reservations}, {0, 1})
        self.assertEqual({index for index, _ in dispatches}, {0, 1})
        slots = sorted(timestamp for _, timestamp in reservations)
        self.assertGreaterEqual(slots[1] - slots[0], 1.0)
        for index, dispatched_at in dispatches:
            self.assertGreaterEqual(dispatched_at, dict(reservations)[index])
            record = json.loads((self.logs / str(index) / 'requests/01/response.json').read_text())
            self.assertTrue(record['http_dispatch_started'])
            self.assertEqual(record['http_status'], 200)

    def test_model_mismatch_never_executes_returned_command(self):
        with ScriptServer([response_call('shell', {'command': 'touch /app/should-not-exist'}, model='wrong-model')]) as server:
            context = self.run_agent(server)
        self.assertFalse((self.app / 'should-not-exist').exists())
        self.assertEqual(context.metadata['status'], 'model_mismatch')
        self.assertEqual(len(server.requests), 1)

    def test_dispatch_budget_includes_transient_retries(self):
        with ScriptServer([(503, {'error': 'unavailable'}), response_call('shell', {'command': 'true'}), response_call('shell', {'command': 'touch /app/over-budget'})]) as server:
            context = self.run_agent(server, max_requests=2, retry_backoff_seconds=0)
        self.assertEqual(len(server.requests), 2)
        self.assertFalse((self.app / 'over-budget').exists())
        self.assertEqual(context.metadata['status'], 'request_budget_exhausted')

    def test_received_token_budget_stops_before_another_model_call(self):
        with ScriptServer([response_call('shell', {'command': 'true'}, tokens=20001), response_call('finish', {})]) as server:
            context = self.run_agent(server)
        self.assertEqual(len(server.requests), 1)
        self.assertEqual(context.metadata['status'], 'token_budget_exhausted')

    def test_prose_answer_is_not_automatically_written(self):
        response = {'model': 'test-vision', 'status': 'completed', 'output': [{'type': 'message', 'content': [{'type': 'output_text', 'text': '{"coin_type":"do-not-write"}'}]}], 'usage': {'input_tokens': 1, 'output_tokens': 1, 'total_tokens': 2}}
        with ScriptServer([response]) as server:
            context = self.run_agent(server)
        self.assertFalse((self.app / 'output/answer.json').exists())
        self.assertEqual(context.metadata['status'], 'answer_not_written')

    def test_view_image_does_not_read_host_or_private_verifier(self):
        with ScriptServer([response_call('view_image', {'path': '/tests/expected.json'}), response_call('finish', {})]) as server:
            context = self.run_agent(server)
        self.assertNotIn('data:image', json.dumps(server.requests))
        self.assertIn('absolute path under /app/', json.dumps(server.requests[1]))


if __name__ == '__main__':
    unittest.main()
