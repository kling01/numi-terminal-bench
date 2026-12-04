"""Offline configuration checks for the public v3 research launcher."""
import contextlib
import io
import json
import os
from pathlib import Path
import sys
import tempfile
import unittest
from unittest.mock import patch

try:
    from tools.run_research import build_research_job, main
except ModuleNotFoundError as exc:
    if exc.name != 'tools.run_research':
        raise
    build_research_job = main = None


class RunResearchTests(unittest.TestCase):
    def setUp(self):
        self.assertIsNotNone(build_research_job, 'Research launcher is not implemented')
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.root = Path(self.tmp.name)
        for i in range(1, 24):
            task = self.root / 'tasks_research' / f'coin-id-{i:03d}'
            task.mkdir(parents=True)
            (task / 'task.toml').write_text('version = "1.0"\n')
            (task / 'instruction.md').write_text('Synthetic public fixture.')
        self.template = {'schema_version': 1, 'jobs_dir': 'reports/terminal/jobs',
                         'datasets': [], 'tasks': [{'path': 'tasks_research/coin-id-001'}]}

    def make(self, **kwargs):
        return build_research_job(self.root, self.template, models=['fixture-a', 'fixture-b'],
                                 protocol='responses', provider='fixture', job_name='fixture', **kwargs)

    def test_default_selection_is_twenty_two_and_v3_profile_is_fixed(self):
        config = self.make()
        names = [Path(task['path']).name for task in config['tasks']]
        self.assertEqual(len(names), 22)
        self.assertNotIn('coin-id-004', names)
        self.assertTrue(all(Path(task['path']).is_absolute() for task in config['tasks']))
        self.assertTrue(Path(config['jobs_dir']).is_absolute())
        self.assertEqual(config['n_concurrent_trials'], 50)
        for agent in config['agents']:
            self.assertEqual(agent['import_path'], 'tools.numi_terminal_agent_v3:NumiVisionTerminalAgentV3')
            self.assertEqual(agent['override_timeout_sec'], 485)
            self.assertEqual(agent['kwargs'], {'protocol': 'responses', 'provider_label': 'fixture',
                'endpoint_env': 'NUMI_API_BASE', 'api_key_env': 'NUMI_API_KEY', 'max_requests': 24,
                'max_transport_attempts': 30, 'max_transient_retries': 3, 'max_output_tokens': 4096,
                'max_total_tokens': 60000, 'wall_timeout_seconds': 480})
        self.assertEqual(self.template['tasks'], [{'path': 'tasks_research/coin-id-001'}])

    def test_unscored_explicit_selection_and_existing_output_are_rejected(self):
        with self.assertRaisesRegex(ValueError, 'unscored'):
            self.make(task_patterns=['coin-id-004', 'coin-id-005'])
        with self.assertRaisesRegex(ValueError, 'unscored'):
            self.make(task_patterns=['coin-id-00[4]'])
        config = self.make(task_patterns=['coin-id-00*'])
        self.assertEqual(len(config['tasks']), 8)
        (self.root / 'reports/terminal/jobs/fixture').mkdir(parents=True)
        with self.assertRaisesRegex(ValueError, 'already exists'):
            self.make()

    def test_dry_run_needs_no_credentials_and_only_validates_capacity_entry(self):
        (self.root / 'examples').mkdir()
        (self.root / 'examples/research_job.json').write_text(json.dumps(self.template))
        (self.root / 'tools').mkdir()
        cli = self.root / 'harbor'
        cli.write_text('#!' + sys.executable + '\n' + '''import sys
from pathlib import Path
if '--print-config' not in sys.argv: raise SystemExit(9)
print(Path(sys.argv[sys.argv.index('--config')+1]).read_text())
''')
        cli.chmod(0o755)
        (self.root / 'tools/harbor_capacity_run.py').write_text('''import sys,json
from pathlib import Path
if '--dry-run' not in sys.argv: raise SystemExit(9)
Path('capacity-validation.json').write_text(json.dumps(sys.argv[1:]))
''')
        with patch('tools.run_research.ROOT', self.root), patch.dict(os.environ, {
                'NUMI_API_BASE': '', 'NUMI_API_KEY': ''}), contextlib.redirect_stdout(io.StringIO()) as stdout:
            result = main(['--model', 'fixture-a', '--protocol', 'responses', '--provider', 'fixture',
                           '--job-name', 'fixture', '--harbor', str(cli), '--dry-run'])
        self.assertEqual(result, 0)
        summary = json.loads(stdout.getvalue())
        self.assertEqual(summary['tasks'], 22)
        self.assertEqual(summary['environment_capacity'], 2)
        self.assertFalse(summary['live_dispatch'])
        saved = json.loads((self.root / 'reports/terminal/configs/fixture.json').read_text())
        self.assertTrue(Path(saved['jobs_dir']).is_absolute())
        self.assertIn('--dry-run', json.loads((self.root / 'capacity-validation.json').read_text()))
        self.assertFalse((self.root / 'reports/terminal/jobs/fixture').exists())


if __name__ == '__main__':
    unittest.main()
