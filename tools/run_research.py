#!/usr/bin/env python3
"""Resolve and run the published v3 research profile through Harbor.

Default selection is tasks_research excluding unscored coin-id-004. Models in
one invocation share a provider, API protocol and host-side NUMI_API_BASE/KEY.
--dry-run needs no credentials and starts neither Docker nor model requests.
"""
from __future__ import annotations

import argparse
from datetime import datetime, timezone
import json
import os
from pathlib import Path
import shutil
import subprocess

if __package__:
    from .run_terminal import (absolute_path, build_job, harbor_environment,
                               resolve_harbor_python, validate_with_harbor, write_config)
else:
    from run_terminal import (absolute_path, build_job, harbor_environment,
                              resolve_harbor_python, validate_with_harbor, write_config)

ROOT = Path(__file__).resolve().parents[1]
AGENT = 'tools.numi_terminal_agent_v3:NumiVisionTerminalAgentV3'
UNSCORED_TASK = 'coin-id-004'


def build_research_job(repo_root: Path, template: dict, *, models: list[str], protocol: str,
                       provider: str, job_name: str, task_patterns: list[str] | None = None,
                       tasks_dir: str | None = None) -> dict:
    if task_patterns and UNSCORED_TASK in task_patterns:
        raise ValueError('coin-id-004 is unscored because its image pairing is unverified')
    config = build_job(repo_root, template, models=models, protocol=protocol, provider=provider,
                       job_name=job_name, task_patterns=task_patterns,
                       tasks_dir=tasks_dir or 'tasks_research')
    config['tasks'] = [task for task in config['tasks'] if Path(task['path']).name != UNSCORED_TASK]
    if not config['tasks']:
        raise ValueError('selection contains only unscored coin-id-004')
    config.update(timeout_multiplier=1.0, agent_timeout_multiplier=None, source_jobs=[])
    for agent in config['agents']:
        agent['import_path'] = AGENT
        agent['override_timeout_sec'] = 485
        agent['kwargs'].update(max_requests=24, max_transport_attempts=30, max_transient_retries=3,
                               max_output_tokens=4096, max_total_tokens=60000, wall_timeout_seconds=480)
    return config


def main(argv=None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--model', action='append', required=True, help='Exact model ID; repeat for a shared provider/protocol')
    parser.add_argument('--protocol', choices=('responses', 'chat'), required=True)
    parser.add_argument('--provider', required=True)
    parser.add_argument('--task', '--tasks', action='append', dest='tasks', help='Task name or glob; repeat for a union; coin-id-004 is unscored')
    parser.add_argument('--tasks-dir', help='Repository-relative or absolute task directory; default tasks_research')
    parser.add_argument('--template', default='examples/research_job.json')
    parser.add_argument('--job-name', help='Unique output job name; defaults to a timestamp')
    parser.add_argument('--output', help='Resolved config output; relative paths are repository-relative')
    parser.add_argument('--harbor', default='harbor')
    parser.add_argument('--harbor-python', help='Python containing Harbor 0.27.0; otherwise inferred from Harbor shebang')
    parser.add_argument('--environment-capacity', type=int, default=2)
    parser.add_argument('--dry-run', action='store_true')
    args = parser.parse_args(argv)
    try:
        if args.environment_capacity < 1:
            raise ValueError('--environment-capacity must be positive')
        executable = shutil.which(args.harbor)
        if executable is None:
            raise ValueError('Harbor CLI not found; install Harbor 0.27.0 in an isolated environment')
        python = resolve_harbor_python(executable, args.harbor_python)
        if not args.dry_run and any(not os.environ.get(name) for name in ('NUMI_API_BASE', 'NUMI_API_KEY')):
            raise ValueError('live runs require host environment variables NUMI_API_BASE and NUMI_API_KEY')
        template = json.loads(absolute_path(ROOT, args.template).read_text())
        name = args.job_name or 'numi-research-' + datetime.now(timezone.utc).strftime('%Y%m%dT%H%M%S%fZ')
        config = build_research_job(ROOT, template, models=args.model, protocol=args.protocol,
                                    provider=args.provider, job_name=name, task_patterns=args.tasks,
                                    tasks_dir=args.tasks_dir)
        config = validate_with_harbor(config, ROOT, executable)
        output = absolute_path(ROOT, args.output or f'reports/terminal/configs/{name}.json')
        write_config(output, config)
        command = [python, str(ROOT / 'tools/harbor_capacity_run.py'), '--config', str(output),
                   '--environment-capacity', str(args.environment_capacity)]
        validation = subprocess.run(command + ['--dry-run'], cwd=ROOT, env=harbor_environment(ROOT),
                                    capture_output=True, text=True, timeout=30)
        if validation.returncode:
            error = validation.stderr.strip() or validation.stdout.strip()
            for variable in ('NUMI_API_BASE', 'NUMI_API_KEY'):
                value = os.environ.get(variable)
                if value:
                    error = error.replace(value, '[REDACTED]')
            raise ValueError('capacity validation failed; verify --harbor-python contains Harbor 0.27.0. '
                             + error[-1500:])
        print(json.dumps({'mode': 'dry-run' if args.dry_run else 'live', 'config': str(output),
            'job_name': name, 'tasks': len(config['tasks']), 'models': args.model,
            'planned_trials': len(config['tasks']) * len(args.model), 'agent_import_path': AGENT,
            'unscored_exclusion': UNSCORED_TASK, 'launch_target_concurrency': 50,
            'environment_capacity': args.environment_capacity, 'schema_validation': 'PASS',
            'capacity_validation': 'PASS', 'launch_command': command,
            'live_dispatch': not args.dry_run}, ensure_ascii=False), flush=True)
        if args.dry_run:
            return 0
        return subprocess.run(command, cwd=ROOT, env=harbor_environment(ROOT)).returncode
    except (OSError, ValueError, subprocess.TimeoutExpired) as exc:
        parser.exit(2, f'run_research: {exc}\n')


if __name__ == '__main__':
    raise SystemExit(main())
