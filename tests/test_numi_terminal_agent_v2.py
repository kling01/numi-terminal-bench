"""Offline v2 regression tests; all reasoning state below is synthetic.

The pre-fix fallback intentionally exercises v1 so the first replay assertions
fail on the observed state-loss defect instead of merely failing an import.
Only the in-process loopback HTTP fixture is used; no provider or Docker runs.
"""
import asyncio
from copy import deepcopy
import json
import os
from types import SimpleNamespace
import unittest
from unittest.mock import patch

from tests import test_numi_terminal_agent as fixtures
from tools.numi_terminal_agent import NumiVisionTerminalAgent as FrozenAgent

try:
    from tools.numi_terminal_agent_v2 import NumiVisionTerminalAgentV2
except ModuleNotFoundError as exc:
    if exc.name != 'tools.numi_terminal_agent_v2':
        raise
    NumiVisionTerminalAgentV2 = FrozenAgent


def reasoning_item(index):
    return {'type': 'reasoning', 'id': f'rs_synthetic_{index}',
            'encrypted_content': f'SYNTHETIC-OPAQUE-STATE-{index}-NOT-PROVIDER-DATA',
            'summary': [], 'content': []}


class TerminalAgentV2RegressionTests(fixtures.TerminalAgentTests):
    """Run all existing tool/budget/privacy tests against the successor class."""
    def setUp(self):
        agent_patch = patch.object(fixtures, 'NumiVisionTerminalAgent', NumiVisionTerminalAgentV2)
        agent_patch.start()
        self.addCleanup(agent_patch.stop)
        super().setUp()

    def test_responses_replays_full_items_and_tool_results_in_original_order(self):
        first = fixtures.response_call('view_image', {'path': '/app/assets/specimen_a.png'})
        original_call = first['output'][0]
        original_call.update(id='fc_synthetic_image', status='completed')
        second_call = deepcopy(original_call)
        second_call.update(id='fc_synthetic_second_image', call_id='call_second_image')
        message = {'type': 'message', 'id': 'msg_synthetic_progress', 'role': 'assistant',
                   'status': 'completed', 'phase': 'commentary', 'content': [
                       {'type': 'output_text', 'text': 'Synthetic progress. ', 'annotations': []},
                       {'type': 'output_text', 'text': 'Second part.', 'annotations': []}]}
        first['output'] = [reasoning_item(1), message, original_call, second_call]
        second = fixtures.response_call('shell', {'command': "printf '{\"coin_type\":\"v2-fixture\"}' > /app/output/answer.json"})
        second['output'].insert(0, reasoning_item(2))
        with fixtures.ScriptServer([first, second, fixtures.response_call('finish', {})]) as server:
            context = self.run_agent(server)
        followup = server.requests[1]['input']
        self.assertEqual(followup[1:5], first['output'])
        self.assertEqual([item['type'] for item in followup[5:7]],
                         ['function_call_output', 'function_call_output'])
        self.assertEqual([item['call_id'] for item in followup[5:7]],
                         ['call_view_image', 'call_second_image'])
        self.assertEqual(followup[7]['role'], 'user')
        self.assertEqual(sum(item['type'] == 'input_image' for item in followup[7]['content']), 2)
        third = server.requests[2]['input']
        self.assertEqual(third[:len(followup)], followup)
        self.assertEqual(third[len(followup):len(followup) + 2], second['output'])
        self.assertEqual(json.loads((self.app / 'output/answer.json').read_text()),
                         {'coin_type': 'v2-fixture'})
        self.assertEqual(context.metadata['status'], 'completed')
        self.assertEqual(context.metadata['api_attempts'], 3)

    def test_chat_replays_returned_reasoning_content_on_later_requests(self):
        first = fixtures.chat_call('view_image', {'path': '/app/assets/specimen_a.png'})
        first['choices'][0]['message']['reasoning_content'] = 'SYNTHETIC-STATE-ONLY\n原样传回，不是模型思维。'
        second = fixtures.chat_call('shell', {'command': "printf '{\"coin_type\":\"chat-v2-fixture\"}' > /app/output/answer.json"})
        second['choices'][0]['message']['reasoning_content'] = None
        with fixtures.ScriptServer([first, second, fixtures.chat_call('finish', {})]) as server:
            context = self.run_agent(server, protocol='chat')
        first_history = server.requests[1]['messages']
        assistant = next(m for m in first_history if m['role'] == 'assistant')
        self.assertEqual(assistant, first['choices'][0]['message'])
        next_assistants = [m for m in server.requests[2]['messages'] if m['role'] == 'assistant']
        self.assertEqual(next_assistants, [first['choices'][0]['message'], second['choices'][0]['message']])
        self.assertEqual(context.metadata['status'], 'completed')

    def test_completed_response_is_copied_without_losing_nontext_parts(self):
        agent = NumiVisionTerminalAgentV2(logs_dir=self.logs, model_name='fixture')
        output = [reasoning_item(3), {'type': 'message', 'id': 'msg_synthetic_final',
                  'role': 'assistant', 'phase': 'final_answer', 'status': 'completed',
                  'content': [{'type': 'refusal', 'refusal': 'Synthetic refusal fixture.'}]}]
        body = {'status': 'completed', 'output': deepcopy(output)}
        history = [{'role': 'user', 'content': 'fixture'}]
        self.assertEqual(agent._append_assistant(history, body), [])
        self.assertEqual(history[1:], output)
        body['output'][0]['encrypted_content'] = 'MUTATED-ONLY-IN-TEST'
        body['output'][1]['content'][0]['refusal'] = 'MUTATED-ONLY-IN-TEST'
        self.assertEqual(history[1:], output)

    def test_incomplete_response_still_cannot_mutate_history_or_execute_tools(self):
        agent = NumiVisionTerminalAgentV2(logs_dir=self.logs, model_name='fixture')
        body = fixtures.response_call('shell', {'command': 'touch /app/not-run'})
        body.update(status='incomplete')
        body['output'].insert(0, reasoning_item(4))
        history = [{'role': 'user', 'content': 'fixture'}]
        before = deepcopy(history)
        self.assertIsNone(agent._append_assistant(history, body))
        self.assertEqual(history, before)
        self.assertEqual(agent.status, 'provider_incomplete')

    def test_payload_tools_and_budgets_match_frozen_adapter(self):
        history = [{'role': 'user', 'content': 'Same task.'}]
        for protocol in ('responses', 'chat'):
            for settings in ({}, {'max_requests': 12, 'max_output_tokens': 3072,
                                  'max_total_tokens': 35000, 'wall_timeout_seconds': 240}):
                with self.subTest(protocol=protocol, settings=settings):
                    old = FrozenAgent(logs_dir=self.logs / 'old', model_name='exact-model',
                                      protocol=protocol, **settings)
                    new = NumiVisionTerminalAgentV2(logs_dir=self.logs / 'new', model_name='exact-model',
                                                   protocol=protocol, **settings)
                    self.assertEqual(new._make_payload(deepcopy(history)), old._make_payload(deepcopy(history)))

    def test_successor_reports_distinct_identity(self):
        agent = NumiVisionTerminalAgentV2(logs_dir=self.logs, model_name='fixture')
        self.assertEqual(agent.name(), 'numi-vision-terminal-v2')
        self.assertEqual(agent.version(), '0.2.0')


if __name__ == '__main__':
    unittest.main()
