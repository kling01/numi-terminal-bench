"""Portable launcher checks; these tests never start Docker or call a model."""
import json
import contextlib
import io
import os
from pathlib import Path
import sys
import tempfile
import unittest
from unittest.mock import patch

try:
    from tools.run_terminal import build_job, write_config
except ImportError:
    build_job = write_config = None

try:
    from tools.run_terminal import resolve_harbor_python
except ImportError:
    resolve_harbor_python = None


class RunTerminalTests(unittest.TestCase):
    def setUp(self):
        self.assertIsNotNone(build_job, 'Portable launcher is not implemented')
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.root = Path(self.tmp.name)
        for name in ('coin-id-001', 'coin-id-002'):
            task = self.root / 'tasks_terminal' / name
            task.mkdir(parents=True)
            (task / 'task.toml').write_text('version = "1.0"\n')
            (task / 'instruction.md').write_text('Synthetic fixture only.')
        self.template = {'schema_version': 1, 'jobs_dir': 'reports/terminal/jobs', 'datasets': [{'path': 'tasks_terminal'}], 'environment': {'type': 'docker'}, 'agents': []}

    def make(self, **kwargs):
        return build_job(self.root, self.template, models=['fixture-model'], protocol='responses', provider='fixture', job_name='fixture-run', **kwargs)

    def test_config_resolves_paths_and_applies_fixed_budget_without_secrets(self):
        with patch.dict(os.environ, {'NUMI_API_BASE': 'https://fixture.invalid/v1', 'NUMI_API_KEY': 'private-fixture-sentinel'}):
            config = self.make()
        self.assertEqual([Path(t['path']).name for t in config['tasks']], ['coin-id-001', 'coin-id-002'])
        self.assertTrue(all(Path(t['path']).is_absolute() for t in config['tasks']))
        self.assertTrue(Path(config['jobs_dir']).is_absolute())
        agent = config['agents'][0]
        self.assertEqual(agent['override_timeout_sec'], 185)
        self.assertEqual(agent['kwargs'], {'protocol': 'responses', 'provider_label': 'fixture', 'endpoint_env': 'NUMI_API_BASE', 'api_key_env': 'NUMI_API_KEY', 'max_requests': 6, 'max_output_tokens': 2048, 'max_total_tokens': 20000, 'wall_timeout_seconds': 180})
        text = json.dumps(config)
        self.assertNotIn('private-fixture-sentinel', text)
        self.assertNotIn('fixture.invalid', text)
        self.assertEqual(self.template['datasets'], [{'path': 'tasks_terminal'}])

    def test_filter_has_exact_coverage_and_unmatched_patterns_fail(self):
        config = self.make(task_patterns=['coin-id-002'])
        self.assertEqual([Path(t['path']).name for t in config['tasks']], ['coin-id-002'])
        with self.assertRaisesRegex(ValueError, 'matched no task'):
            self.make(task_patterns=['coin-id-999'])

    def test_existing_output_job_cannot_be_accidentally_reused(self):
        (self.root / 'reports/terminal/jobs/fixture-run').mkdir(parents=True)
        with self.assertRaisesRegex(ValueError, 'already exists'):
            self.make()

    def test_same_config_can_be_reused_after_dry_run_but_drift_is_rejected(self):
        path = self.root / 'configs/job.json'
        write_config(path, {'job_name': 'one'})
        write_config(path, {'job_name': 'one'})
        with self.assertRaisesRegex(ValueError, 'different config'):
            write_config(path, {'job_name': 'two'})
        self.assertEqual(json.loads(path.read_text()), {'job_name': 'one'})

    def test_python_discovery_preserves_venv_symlink_and_allows_explicit_override(self):
        self.assertIsNotNone(resolve_harbor_python, 'Harbor Python discovery is not implemented')
        venv = self.root / 'venv/bin'
        venv.mkdir(parents=True)
        python = venv / 'python'
        python.symlink_to(sys.executable)
        cli = venv / 'harbor'
        cli.write_text('#!' + str(python) + '\n')
        cli.chmod(0o755)
        self.assertEqual(resolve_harbor_python(str(cli)), str(python))
        cli.write_text('#!/bin/sh\n')
        with self.assertRaisesRegex(ValueError, '--harbor-python'):
            resolve_harbor_python(str(cli))
        self.assertEqual(resolve_harbor_python(str(cli), sys.executable), sys.executable)

    def test_env_shebang_resolves_python_on_path(self):
        self.assertIsNotNone(resolve_harbor_python, 'Harbor Python discovery is not implemented')
        python = self.root / 'python3'
        python.symlink_to(sys.executable)
        cli = self.root / 'harbor'
        cli.write_text('#!/usr/bin/env -S python3\n')
        cli.chmod(0o755)
        with patch.dict(os.environ, {'PATH': str(self.root)}):
            self.assertEqual(resolve_harbor_python(str(cli)), str(python))

    def test_main_routes_live_through_capacity_entry_and_dry_run_stays_offline(self):
        from tools.run_terminal import main
        (self.root / 'examples').mkdir()
        (self.root / 'examples/terminal_job.json').write_text(json.dumps(self.template))
        (self.root / 'tools').mkdir()
        # Real child processes exercise the public launcher's invocation boundary.
        # These fixtures have no Docker/model code and reject the old live CLI route.
        cli = self.root / 'harbor'
        cli.write_text('#!' + sys.executable + '\n' + '''import json,sys
from pathlib import Path
if '--print-config' not in sys.argv: raise SystemExit(9)
print(Path(sys.argv[sys.argv.index('--config')+1]).read_text())
''')
        cli.chmod(0o755)
        capacity = self.root / 'tools/harbor_capacity_run.py'
        capacity.write_text('''import json,sys
from pathlib import Path
with Path('capacity-invocations.jsonl').open('a') as f:
 f.write(json.dumps(sys.argv[1:])+'\\n')
''')
        common = ['--model', 'fixture-model', '--protocol', 'responses', '--provider', 'fixture',
                  '--harbor', str(cli), '--job-name', 'fixture-run']
        with patch('tools.run_terminal.ROOT', self.root), patch.dict(os.environ, {
                'NUMI_API_BASE': 'https://fixture.invalid/v1', 'NUMI_API_KEY': 'fixture-private-key'}):
            with contextlib.redirect_stdout(io.StringIO()) as stdout:
                self.assertEqual(main(common + ['--dry-run']), 0)
            dry_summary = json.loads(stdout.getvalue())
            self.assertEqual(dry_summary.get('environment_capacity'), 2)
            self.assertFalse(dry_summary['live_dispatch'])
            with contextlib.redirect_stdout(io.StringIO()):
                self.assertEqual(main(common), 0)
        invocations = [json.loads(line) for line in (self.root / 'capacity-invocations.jsonl').read_text().splitlines()]
        self.assertTrue(all('--dry-run' in invocation for invocation in invocations[:-1]))
        self.assertNotIn('--dry-run', invocations[-1])
        self.assertEqual(invocations[-1][-2:], ['--environment-capacity', '2'])
        config = json.loads((self.root / 'reports/terminal/configs/fixture-run.json').read_text())
        self.assertEqual(config['n_concurrent_trials'], 50)
        self.assertEqual(config['agents'][0]['kwargs']['max_requests'], 6)
        self.assertNotIn('fixture-private-key', json.dumps(config))


if __name__ == '__main__':
    unittest.main()
