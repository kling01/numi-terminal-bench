"""Real filesystem/CLI checks for the gated, private-data-free 333 export."""
import hashlib
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

try:
    from tools.export_research_results import export_results
except ModuleNotFoundError as exc:
    if exc.name != 'tools.export_research_results':
        raise
    export_results = None


MODELS = [('sidereus', 'gpt-6.2-sol'), ('sidereus', 'gpt-6.2-astra'),
          ('sidereus', 'gpt-6-sol'), ('sidereus', 'gpt-5.6-luna'),
          ('deepseek_official', 'deepseek-flash'), ('stepfun', 'step-5'),
          ('stepfun', 'step-3.7-flash')]
TASKS = [f'coin-id-{n:03d}' for n in range(1, 24) if n != 4]


def save(path, value):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(value, ensure_ascii=False, indent=2) + '\n')


def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


class ExportResearchTests(unittest.TestCase):
    def setUp(self):
        self.assertIsNotNone(export_results, 'Research result exporter is not implemented')
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.root = Path(self.temp.name).resolve()
        self.release = self.root / 'reports/release/TSK-20261204-333'
        self.qa = self.release / 'qa'
        self.output = self.root / 'data'
        self.output.mkdir()
        self.legacy = self.output / 'terminal_results.json'
        self.legacy.write_bytes(b'legacy output must remain byte-identical\n')
        self.rows, self.diagnostics, self.boards = [], [], []
        for index, (provider, model) in enumerate(MODELS):
            for task in TASKS:
                trial = self.release / 'jobs/formal-fixture' / f'{task}__fixture{index}'
                trace = [
                    {'step': 1, 'logical_request': 1, 'api_attempt': 1, 'tool': 'view_image',
                     'arguments': '{"path":"/app/assets/specimen_a.jpg"}', 'status': 'ok',
                     'output': 'private image output',
                     'image': {'media_type': 'image/jpeg', 'bytes': 3, 'sha256': 'a' * 64,
                               'base64_omitted': True, 'content': 'PRIVATE_IMAGE_BYTES'}},
                    {'step': 2, 'logical_request': 1, 'api_attempt': 1, 'tool': 'shell',
                     'arguments': '{"command":"curl https://fixture.invalid -H \'Authorization: Bearer PRIVATE_TOKEN\'"}',
                     'status': 'ok', 'output': json.dumps({'return_code': 127, 'stdout': 'PRIVATE_WEB_BODY',
                                                         'stderr': '/bin/sh: curl: not found'})},
                    {'step': 3, 'logical_request': 1, 'api_attempt': 1, 'tool': 'shell',
                     'arguments': '{"command":"echo curl"}', 'status': 'ok',
                     'output': '{"return_code":0,"stdout":"curl","stderr":""}'},
                    {'step': 4, 'logical_request': 1, 'api_attempt': 1, 'tool': 'finish',
                     'arguments': '{}', 'status': 'ok', 'output': 'Finished'}]
                trace_path = trial / 'agent/tool_trace.json'
                save(trace_path, trace)
                self.rows.append({'task_id': task, 'model': model, 'provider': provider,
                    'trial': str(trial), 'score': 1.0, 'official_score': 1.0,
                    'schema_valid': True, 'answer': {'coin_type': '大历元宝'},
                    'answer_outcome': 'correct', 'agent_status': 'completed',
                    'exception': None, 'separate_verifier': True, 'image_views': 1,
                    'shell_calls': 2, 'attempts': 1, 'dispatch_reservations': 1,
                    'http_dispatches': 1, 'input_tokens': 10, 'output_tokens': 2,
                    'total_tokens': 12, 'model_mismatch': False,
                    'responses': [{'attempt': 1, 'http_status': 200, 'http_dispatch_started': True,
                        'returned_model': model, 'model_match': True,
                        'usage': {'input_tokens': 10, 'output_tokens': 2, 'total_tokens': 12,
                                  'output_tokens_details': {'reasoning_tokens': 1,
                                                           'content': 'PRIVATE_REASONING'},
                                  'attribution': {'content': 'PRIVATE_ATTRIBUTION'}},
                        'started_at': '2026-12-04T00:00:00Z', 'dispatched_at': '2026-12-04T00:00:00Z',
                        'finished_at': '2026-12-04T00:00:01Z', 'transport_error': None,
                        'encrypted_content': 'PRIVATE_ENCRYPTED'}],
                    'payload': {'api_key': 'PRIVATE_REQUEST'}, 'reasoning': 'PRIVATE_TRACE_REASONING'})
                self.diagnostics.append({'trial_id': trial.name, 'provider': provider, 'model': model,
                    'task_id': task, 'logical_requests': 1, 'transport_attempts': 1,
                    'answer_outcome': 'correct', 'agent_status': 'completed',
                    'has_harbor_exception': False, 'tool_trace_sha256': digest(trace_path)})
            self.boards.append({'provider': provider, 'model': model, 'planned_tasks': 22,
                'recorded_trials': 22, 'covered_tasks': 22, 'missing_tasks': [],
                'correct': 22.0, 'rate_over_planned': 1.0, 'valid_answer_files': 22,
                'status_counts': {'completed': 22}, 'exception_trials': 0,
                'model_mismatch_trials': 0, 'total_tokens': 264,
                'api_attempts': 22, 'http_dispatches': 22, 'dispatch_reservations': 22})
        self.audit = {'status': 'PASS_RECOMPUTATION', 'issues': [], 'models': self.boards,
                      'trials': self.rows, 'observed_peak_http_intervals': 7}
        self.verdict = {'status': 'PASS_INDEPENDENT_NUMERIC_QA', 'task_id': 'TSK-20261204-333',
            'formal_trials': 154, 'expected_trials': 154, 'models': self.boards,
            'diagnostics': self.diagnostics, 'errors': [], 'probe_results_included': False}
        self.bind()

    def bind(self):
        save(self.qa / 'FINAL_RECOMPUTE.json', self.audit)
        self.verdict['recomputation_sha256'] = digest(self.qa / 'FINAL_RECOMPUTE.json')
        save(self.qa / 'FINAL_QA_VERDICT.json', self.verdict)

    def assert_refused_without_output(self):
        with self.assertRaises(ValueError):
            export_results(self.qa, self.output)
        self.assertFalse((self.output / 'research_results.json').exists())
        self.assertFalse((self.output / 'research_tool_events.json').exists())
        self.assertEqual(self.legacy.read_bytes(), b'legacy output must remain byte-identical\n')

    def test_complete_bound_run_exports_scores_and_real_trace_without_private_values(self):
        # Catches copying whole response/trace/usage structures instead of an allowlist.
        export_results(self.qa, self.output)
        data = json.loads((self.output / 'research_results.json').read_text())
        events = json.loads((self.output / 'research_tool_events.json').read_text())
        self.assertEqual(len(data['trials']), 154)
        self.assertEqual(len(data['models']), 7)
        self.assertEqual(data['observed_peak_http_intervals'], 7)
        self.assertTrue(all(m['correct'] == 22 and m['rate_over_planned'] == 1 for m in data['models']))
        self.assertEqual(data['source_sha256']['FINAL_RECOMPUTE.json'], digest(self.qa / 'FINAL_RECOMPUTE.json'))
        row = next(r for r in data['trials'] if r['model'] == 'gpt-6.2-sol' and r['task_id'] == 'coin-id-001')
        self.assertEqual(row['answer'], {'coin_type': '大历元宝'})
        self.assertEqual((row['input_tokens'], row['output_tokens'], row['total_tokens']), (10, 2, 12))
        self.assertEqual(row['logical_requests'], 1)
        self.assertEqual(row['official_verifier_status'], 'reward_recorded')
        self.assertEqual(row['responses'][0]['usage'],
                         {'input_tokens': 10, 'output_tokens': 2, 'total_tokens': 12, 'reasoning_tokens': 1})
        trace = next(t for t in events['trials'] if t['trial_id'] == row['trial_id'])
        self.assertEqual(trace['tool_trace_sha256'], self.diagnostics[0]['tool_trace_sha256'])
        network = trace['events'][1]
        self.assertEqual(network['shell_return_code'], 127)
        self.assertEqual(network['network_evidence'], 'attempted')
        self.assertEqual(network['output_diagnostic_markers'], ['missing_command:curl'])
        self.assertFalse(trace['events'][2]['network_command_detected'])
        self.assertNotIn('network_success', network)
        self.assertEqual(network['arguments_sha256'], hashlib.sha256(
            '{"command":"curl https://fixture.invalid -H \'Authorization: Bearer PRIVATE_TOKEN\'"}'.encode()).hexdigest())
        public = (self.output / 'research_results.json').read_text() + (self.output / 'research_tool_events.json').read_text()
        for private in ['PRIVATE_', '/app/', str(self.root), 'https://fixture.invalid',
                        'encrypted_content', '"payload"', '"content"', '"arguments"', '"output"']:
            self.assertNotIn(private, public)
        self.assertEqual(self.legacy.read_bytes(), b'legacy output must remain byte-identical\n')

    def test_unfinished_failed_or_hash_mismatched_qa_never_writes(self):
        # Catches trusting a PASS string without checking the bound final evidence.
        for mutation in ('missing', 'pending', 'issues', 'hash', 'diagnostics'):
            with self.subTest(mutation=mutation):
                self.bind()
                path = self.qa / 'FINAL_QA_VERDICT.json'
                if mutation == 'missing':
                    path.unlink()
                else:
                    verdict = json.loads(path.read_text())
                    if mutation == 'pending': verdict['status'] = 'PREPARED_NOT_RUN'
                    if mutation == 'issues': verdict['errors'] = ['unresolved']
                    if mutation == 'hash': verdict['recomputation_sha256'] = '0' * 64
                    if mutation == 'diagnostics': verdict['diagnostics'] = verdict['diagnostics'][:-1]
                    save(path, verdict)
                self.assert_refused_without_output()

    def test_duplicate_missing_or_out_of_scope_model_task_is_rejected(self):
        # Catches row-count-only validation that accepts one missing plus one duplicate.
        original = list(self.rows)
        for mutation in ('duplicate', 'missing', 'excluded_task', 'unknown_model'):
            with self.subTest(mutation=mutation):
                rows = [dict(x) for x in original]
                if mutation == 'duplicate': rows[-1] = dict(rows[-2])
                if mutation == 'missing': rows.pop()
                if mutation == 'excluded_task': rows[-1]['task_id'] = 'coin-id-004'
                if mutation == 'unknown_model': rows[-1]['model'] = 'unplanned-model'
                self.audit['trials'] = rows
                self.bind()
                self.assert_refused_without_output()

    def test_changed_missing_or_unbound_tool_trace_is_rejected(self):
        # Catches publishing a live/stale trace after numeric QA has already frozen it.
        path = Path(self.rows[0]['trial']) / 'agent/tool_trace.json'
        original = path.read_bytes()
        for mutation in ('changed', 'missing', 'unbound'):
            with self.subTest(mutation=mutation):
                path.write_bytes(original)
                self.diagnostics[0]['tool_trace_sha256'] = hashlib.sha256(original).hexdigest()
                if mutation == 'changed': path.write_bytes(original + b' ')
                if mutation == 'missing': path.unlink()
                if mutation == 'unbound': self.diagnostics[0].pop('tool_trace_sha256')
                self.bind()
                self.assert_refused_without_output()

    def test_trace_counts_and_path_scope_are_checked(self):
        # Catches arbitrary host reads and quietly incomplete event lists.
        original = self.rows[0]['trial']
        self.rows[0]['trial'] = str(self.root / 'private-host-directory')
        self.bind()
        self.assert_refused_without_output()
        self.rows[0]['trial'] = original
        self.rows[0]['shell_calls'] = 1
        self.bind()
        self.assert_refused_without_output()

    def test_missing_official_reward_and_unfamiliar_stop_status_are_not_zeroed(self):
        # Catches silently treating a missing verifier reward or new status as failure.
        self.rows[0].update(official_score=None, agent_status='future_budget_stop',
                            exception={'exception_type': 'VerifierTimeout', 'exception_message': 'PRIVATE_ERROR'})
        self.diagnostics[0].update(agent_status='future_budget_stop', has_harbor_exception=True)
        self.boards[0].update(status_counts={'completed': 21, 'future_budget_stop': 1}, exception_trials=1)
        self.bind()
        export_results(self.qa, self.output)
        row = next(r for r in json.loads((self.output / 'research_results.json').read_text())['trials']
                   if r['trial_id'] == self.diagnostics[0]['trial_id'])
        self.assertEqual(row['score'], 1.0)
        self.assertIsNone(row['official_score'])
        self.assertEqual(row['official_verifier_status'], 'reward_missing')
        self.assertEqual(row['agent_status'], 'future_budget_stop')
        self.assertEqual(row['exception_type'], 'VerifierTimeout')

    def test_answer_extra_fields_and_unsafe_coin_type_cannot_leak(self):
        # Catches a malformed answer carrying secrets under an allowed top-level field.
        self.rows[0]['answer'] = {'coin_type': '/Users/private/secret sk-' + 'x' * 40,
                                  'reasoning': 'PRIVATE_ANSWER_REASONING'}
        self.rows[0].update(score=0.0, official_score=0.0, schema_valid=False, answer_outcome='schema_invalid')
        self.diagnostics[0]['answer_outcome'] = 'schema_invalid'
        self.boards[0].update(correct=21.0, rate_over_planned=21 / 22, valid_answer_files=21)
        self.bind()
        export_results(self.qa, self.output)
        raw = (self.output / 'research_results.json').read_text()
        row = next(r for r in json.loads(raw)['trials'] if r['trial_id'] == self.diagnostics[0]['trial_id'])
        self.assertTrue(row['answer_redacted'])
        self.assertIsNone(row['answer'])
        self.assertEqual(row['score'], 0)
        self.assertNotIn('/Users/', raw)
        self.assertNotIn('PRIVATE_ANSWER', raw)
        self.assertNotIn('sk-' + 'x' * 40, raw)

    def test_missing_trace_is_explicit_when_qa_binds_its_absence(self):
        # Catches inventing an observed empty trace for a trial with unavailable evidence.
        (Path(self.rows[0]['trial']) / 'agent/tool_trace.json').unlink()
        self.diagnostics[0]['tool_trace_sha256'] = None
        self.rows[0].update(image_views=0, shell_calls=0)
        self.bind()
        export_results(self.qa, self.output)
        row = next(r for r in json.loads((self.output / 'research_tool_events.json').read_text())['trials']
                   if r['trial_id'] == self.diagnostics[0]['trial_id'])
        self.assertEqual(row['trace_status'], 'missing')
        self.assertIsNone(row['tool_trace_sha256'])
        self.assertIsNone(row['tool_calls'])
        self.assertEqual(row['events'], [])

    def test_cli_writes_only_two_named_outputs_and_refuses_overwrite(self):
        # Catches accidentally invoking the historical renderer or replacing an export.
        script = Path(__file__).resolve().parents[1] / 'tools/export_research_results.py'
        command = [sys.executable, str(script), '--qa-dir', str(self.qa), '--output-dir', str(self.output)]
        first = subprocess.run(command, text=True, capture_output=True)
        self.assertEqual(first.returncode, 0, first.stderr)
        self.assertEqual(set(p.name for p in self.output.iterdir()),
                         {'terminal_results.json', 'research_results.json', 'research_tool_events.json'})
        before = {p.name: p.read_bytes() for p in self.output.iterdir()}
        second = subprocess.run(command, text=True, capture_output=True)
        self.assertNotEqual(second.returncode, 0)
        self.assertEqual(before, {p.name: p.read_bytes() for p in self.output.iterdir()})


if __name__ == '__main__':
    unittest.main()
