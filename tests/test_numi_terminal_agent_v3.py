"""Synthetic loopback tests for logical-turn and transport-attempt budgets."""
import asyncio
from copy import deepcopy
import json
import os
from pathlib import Path
import tempfile
from types import SimpleNamespace
import unittest
from unittest.mock import patch

from tests.test_numi_terminal_agent import LocalEnvironment, PNG, ScriptServer, response_call
from tools.numi_terminal_agent_v2 import NumiVisionTerminalAgentV2

try:
    from tools.numi_terminal_agent_v3 import NumiVisionTerminalAgentV3
except ModuleNotFoundError as exc:
    if exc.name != 'tools.numi_terminal_agent_v3':
        raise
    NumiVisionTerminalAgentV3 = NumiVisionTerminalAgentV2


class TerminalAgentV3Tests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.root = Path(self.tmp.name)
        self.app = self.root / 'app'
        (self.app / 'assets').mkdir(parents=True)
        (self.app / 'output').mkdir()
        (self.app / 'assets/specimen_a.png').write_bytes(PNG)
        self.env = LocalEnvironment(self.app)
        self.logs = self.root / 'logs'

    def run_agent(self, server, **kwargs):
        with patch.dict(os.environ, {'TEST_NUMI_ENDPOINT': server.url, 'TEST_NUMI_KEY': 'synthetic-private-key'}):
            agent = NumiVisionTerminalAgentV3(logs_dir=self.logs, model_name='test-vision',
                endpoint_env='TEST_NUMI_ENDPOINT', api_key_env='TEST_NUMI_KEY',
                provider_label='offline-test', retry_backoff_seconds=0, **kwargs)
            context = SimpleNamespace()
            asyncio.run(agent.run('Write /app/output/answer.json using the terminal.', self.env, context))
        return context

    def test_transient_retry_does_not_consume_an_additional_logical_turn(self):
        with ScriptServer([(503, {'error': 'temporarily unavailable'}),
                response_call('shell', {'command': 'true'}),
                response_call('shell', {'command': "printf '{\"coin_type\":\"synthetic\"}' > /app/output/answer.json"}),
                response_call('finish', {})]) as server:
            result = self.run_agent(server, max_requests=3)
        self.assertEqual(len(server.requests), 4)
        self.assertEqual(result.metadata['status'], 'completed')
        self.assertEqual(result.metadata['logical_requests'], 3)
        self.assertEqual(result.metadata['api_attempts'], 4)
        receipts = [json.loads(p.read_text()) for p in sorted(self.logs.glob('requests/*/DISPATCH_RESERVED.json'))]
        self.assertEqual([r['logical_request'] for r in receipts], [1, 1, 2, 3])
        self.assertEqual([r['retry_index'] for r in receipts], [0, 1, 0, 0])
        self.assertEqual(server.requests[0], server.requests[1])

    def test_each_logical_request_has_at_most_three_retries(self):
        with ScriptServer([(503, {'error': 'temporarily unavailable'})] * 5) as server:
            result = self.run_agent(server)
        self.assertEqual(len(server.requests), 4)
        self.assertEqual(result.metadata['logical_requests'], 1)
        self.assertEqual(result.metadata['api_attempts'], 4)
        self.assertEqual(result.metadata['status'], 'transport_failed')
        self.assertFalse((self.app / 'output/answer.json').exists())

    def test_default_transport_ceiling_stops_the_thirty_first_attempt(self):
        script = []
        for i in range(16):
            success = response_call('shell', {'command': 'true'})
            success['output'][0]['call_id'] = f'call_synthetic_{i}'
            script.extend([(503, {'error': 'temporarily unavailable'}), success])
        with ScriptServer(script) as server:
            result = self.run_agent(server)
        self.assertEqual(len(server.requests), 30)
        self.assertEqual(result.metadata['api_attempts'], 30)
        self.assertEqual(result.metadata['logical_requests'], 15)
        self.assertEqual(result.metadata['status'], 'transport_budget_exhausted')
        self.assertEqual(len(list(self.logs.glob('requests/*/DISPATCH_RESERVED.json'))), 30)

    def test_logical_turn_ceiling_stops_without_fabricating_an_answer(self):
        with ScriptServer([response_call('shell', {'command': 'true'})] * 3) as server:
            result = self.run_agent(server, max_requests=2)
        self.assertEqual(len(server.requests), 2)
        self.assertEqual(result.metadata['logical_requests'], 2)
        self.assertEqual(result.metadata['status'], 'logical_request_budget_exhausted')
        self.assertFalse(result.metadata['answer_file_present'])

    def test_retry_keeps_opaque_state_image_and_tool_history_exact(self):
        first = response_call('view_image', {'path': '/app/assets/specimen_a.png'})
        first['output'].insert(0, {'type': 'reasoning', 'id': 'rs_synthetic',
            'summary': [], 'content': [], 'encrypted_content': 'SYNTHETIC-OPAQUE-ONLY'})
        second = response_call('shell', {'command': "printf '{\"coin_type\":\"synthetic\"}' > /app/output/answer.json"})
        with ScriptServer([first, (502, {'error': 'temporarily unavailable'}), second,
                           response_call('finish', {})]) as server:
            result = self.run_agent(server)
        self.assertEqual(server.requests[1], server.requests[2])
        self.assertEqual(server.requests[1]['input'][1:3], first['output'])
        self.assertIn('data:image/png;base64,', json.dumps(server.requests[2]))
        self.assertEqual(server.requests[3]['input'][:len(server.requests[2]['input'])], server.requests[2]['input'])
        self.assertEqual(result.metadata['logical_requests'], 3)
        self.assertEqual(result.metadata['api_attempts'], 4)

    def test_final_text_finish_and_wrong_model_never_create_an_answer(self):
        samples = [
            (response_call('finish', {}), 'answer_not_written'),
            ({'model': 'test-vision', 'status': 'completed', 'output': [{'type': 'message',
              'role': 'assistant', 'content': [{'type': 'output_text', 'text': '{"coin_type":"synthetic"}'}]}],
              'usage': {'input_tokens': 1, 'output_tokens': 1, 'total_tokens': 2}}, 'answer_not_written'),
            (response_call('shell', {'command': 'touch /app/output/answer.json'}, model='wrong-model'), 'model_mismatch'),
        ]
        for i, (body, status) in enumerate(samples):
            with self.subTest(status=status):
                self.logs = self.root / f'logs-{i}'
                with ScriptServer([body]) as server:
                    result = self.run_agent(server)
                self.assertEqual(result.metadata['status'], status)
                self.assertEqual(len(server.requests), 1)
                self.assertFalse((self.app / 'output/answer.json').exists())

    def test_prompt_and_payload_expose_the_uniform_default_profile(self):
        agent = NumiVisionTerminalAgentV3(logs_dir=self.logs, model_name='fixture')
        payload = agent._make_payload([{'role': 'user', 'content': 'fixture'}])
        prompt = payload['instructions']
        for required in ('24', '30', '3', '4096', '60000', '480', 'curl', 'Pillow', 'ImageMagick'):
            self.assertIn(required, prompt)
        self.assertEqual(payload['max_output_tokens'], 4096)
        self.assertEqual(agent.wall_timeout_seconds, 480)
        self.assertNotIn('reasoning', payload)

    def test_reported_token_stop_prevents_another_request(self):
        with ScriptServer([response_call('shell', {'command': 'true'}, tokens=60001),
                           response_call('finish', {})]) as server:
            result = self.run_agent(server)
        self.assertEqual(len(server.requests), 1)
        self.assertEqual(result.metadata['status'], 'token_budget_exhausted')

    def test_upper_budget_bounds_cannot_be_silently_exceeded(self):
        for kwargs in ({'max_requests': 25}, {'max_transport_attempts': 31},
                       {'max_transient_retries': 4}, {'max_output_tokens': 4097},
                       {'max_total_tokens': 60001}, {'wall_timeout_seconds': 481}):
            with self.subTest(kwargs=kwargs):
                with self.assertRaises(ValueError):
                    NumiVisionTerminalAgentV3(logs_dir=self.logs, model_name='fixture', **kwargs)


if __name__ == '__main__':
    unittest.main()
