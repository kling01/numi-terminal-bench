#!/usr/bin/env python3
"""Resolve the portable Numi terminal profile, validate it, and run Harbor.

Requires the Harbor 0.27.0 CLI on PATH. --dry-run validates and writes the
resolved JobConfig without Docker, model calls, or credential requirements.
Live runs use the capacity launcher, admitting two environment setups or
verifiers at a time by default while retaining the trial launch target of 50.
For a live run, export NUMI_API_BASE and NUMI_API_KEY in the invoking shell.
The configuration records their variable names only, never their values.
"""
from __future__ import annotations

import argparse
from copy import deepcopy
from datetime import datetime, timezone
import fnmatch
import json
import os
from pathlib import Path
import re
import shlex
import shutil
import subprocess
import tempfile

ROOT = Path(__file__).resolve().parents[1]


def absolute_path(root: Path, value: str) -> Path:
    path = Path(value).expanduser()
    return (path if path.is_absolute() else root / path).resolve()


def build_job(repo_root: Path, template: dict, *, models: list[str], protocol: str,
              provider: str, job_name: str, task_patterns: list[str] | None = None,
              tasks_dir: str | None = None) -> dict:
    """Resolve a local dataset to explicit tasks and apply the published profile."""
    repo_root = repo_root.resolve()
    if not re.fullmatch(r'[A-Za-z0-9][A-Za-z0-9_.-]*', job_name):
        raise ValueError('job name must contain only letters, numbers, dot, underscore or hyphen')
    if not models or any(not isinstance(m, str) or not m.strip() for m in models):
        raise ValueError('at least one nonempty exact model ID is required')
    if len(set(models)) != len(models):
        raise ValueError('duplicate model IDs would repeat the same task; remove duplicates')
    if protocol not in ('responses', 'chat'):
        raise ValueError('protocol must be responses or chat')
    config = deepcopy(template)
    source = tasks_dir
    if source is None:
        datasets = template.get('datasets', [])
        if len(datasets) != 1 or not datasets[0].get('path'):
            raise ValueError('template must specify one local dataset path, or use --tasks-dir')
        source = datasets[0]['path']
    task_root = absolute_path(repo_root, source)
    if (task_root / 'task.toml').is_file():
        candidates = [task_root]
    elif task_root.is_dir():
        candidates = sorted(p for p in task_root.iterdir() if p.is_dir() and (p / 'task.toml').is_file())
    else:
        raise ValueError('task path is missing; fetch assets and build tasks_terminal first')
    if not candidates:
        raise ValueError('no Harbor task.toml files found under the task path')
    selected = candidates
    if task_patterns:
        chosen = set()
        for pattern in task_patterns:
            matches = [p for p in candidates if fnmatch.fnmatchcase(p.name, pattern)]
            if not matches:
                raise ValueError(f'task filter {pattern!r} matched no task')
            chosen.update(matches)
        selected = [p for p in candidates if p in chosen]
    for task in selected:
        if not (task / 'instruction.md').is_file():
            raise ValueError(f'task {task.name} is missing instruction.md')
    jobs_dir = absolute_path(repo_root, config.get('jobs_dir', 'reports/terminal/jobs'))
    if (jobs_dir / job_name).exists():
        raise ValueError('job output already exists; use a new --job-name to avoid overwriting a trial')
    config.update(schema_version=1, job_name=job_name, jobs_dir=str(jobs_dir),
                  n_attempts=1, n_concurrent_trials=50, skip_credential_checks=True,
                  quiet=True, retry={'max_retries': 0},
                  environment={'type': 'docker', 'force_build': False, 'delete': True},
                  verifier={'disable': False}, datasets=[],
                  tasks=[{'path': str(p)} for p in selected])
    config['agents'] = [{
        'import_path': 'tools.numi_terminal_agent:NumiVisionTerminalAgent',
        'model_name': model, 'skip_model_parsing': True, 'override_timeout_sec': 185,
        'kwargs': {'protocol': protocol, 'provider_label': provider,
                   'endpoint_env': 'NUMI_API_BASE', 'api_key_env': 'NUMI_API_KEY',
                   'max_requests': 6, 'max_output_tokens': 2048,
                   'max_total_tokens': 20000, 'wall_timeout_seconds': 180}
    } for model in models]
    return config


def write_config(path: Path, config: dict) -> None:
    """Permit an identical dry-run configuration, but never overwrite drift."""
    if path.exists():
        if json.loads(path.read_text()) != config:
            raise ValueError('a different config already exists at --output; select a new output path')
        return
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open('x', encoding='utf-8') as handle:
        json.dump(config, handle, ensure_ascii=False, indent=2)
        handle.write('\n')


def harbor_environment(root: Path) -> dict[str, str]:
    env = os.environ.copy()
    existing = env.get('PYTHONPATH')
    env['PYTHONPATH'] = str(root) + (os.pathsep + existing if existing else '')
    return env


def resolve_harbor_python(executable: str, override: str | None = None) -> str:
    """Find Harbor's Python without resolving a virtualenv's Python symlink."""
    hint = 'use --harbor-python /path/to/the/python-containing-harbor'
    if override:
        candidate = os.path.expanduser(override)
    else:
        with Path(executable).open('rb') as handle:
            first_line = handle.readline(4096).decode('utf-8', errors='replace').strip()
        if not first_line.startswith('#!'):
            raise ValueError('cannot identify Python from Harbor executable; ' + hint)
        words = shlex.split(first_line[2:])
        if words and Path(words[0]).name == 'env':
            words = words[1:]
            if words and words[0] == '-S':
                words = words[1:]
        if len(words) != 1 or not re.fullmatch(r'(?:python|pypy)(?:\d+(?:\.\d+)*)?[dm]?', Path(words[0]).name):
            raise ValueError('Harbor uses an unsupported interpreter wrapper or shebang; ' + hint)
        candidate = words[0]
    found = shutil.which(candidate)
    if found is None:
        raise ValueError('Harbor Python executable is unavailable; ' + hint)
    # resolve() would follow a venv symlink to base Python and lose Harbor's site-packages.
    return os.path.abspath(found)


def validate_with_harbor(config: dict, root: Path, executable: str) -> dict:
    """Use Harbor's own configuration parser without launching a job."""
    with tempfile.TemporaryDirectory(prefix='numi-config-') as folder:
        path = Path(folder) / 'job.json'
        path.write_text(json.dumps(config), encoding='utf-8')
        result = subprocess.run([executable, 'run', '--config', str(path), '--print-config'],
                                cwd=root, env=harbor_environment(root), text=True,
                                capture_output=True, timeout=30)
    if result.returncode:
        error = result.stderr.strip() or result.stdout.strip()
        for name in ('NUMI_API_KEY', 'NUMI_API_BASE'):
            value = os.environ.get(name)
            if value:
                error = error.replace(value, '[REDACTED]')
        raise ValueError('Harbor configuration validation failed: ' + error[-1500:])
    try:
        return json.loads(result.stdout)
    except json.JSONDecodeError as exc:
        raise ValueError('Harbor --print-config did not return one JSON object') from exc


def main(argv=None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--model', action='append', required=True, help='Exact provider model ID; repeat for models sharing one provider/protocol')
    parser.add_argument('--protocol', choices=('responses', 'chat'), required=True)
    parser.add_argument('--provider', required=True, help='Provider label; siliconflow enables its shared one-second request start interval')
    parser.add_argument('--task', action='append', dest='tasks', help='Task name or shell-style pattern; repeat to select a union')
    parser.add_argument('--tasks-dir', help='Local task directory, relative to the repository or absolute')
    parser.add_argument('--template', default='examples/terminal_job.json')
    parser.add_argument('--job-name', help='Unique job directory name; defaults to a timestamp')
    parser.add_argument('--output', help='Resolved JobConfig output path; relative paths are repository-relative')
    parser.add_argument('--harbor', default='harbor', help='Installed Harbor CLI executable')
    parser.add_argument('--harbor-python', help='Python containing Harbor 0.27.0; defaults to the installed Harbor executable shebang')
    parser.add_argument('--environment-capacity', type=int, default=2, help='Maximum simultaneous environment setup/verifier phases (default: 2); trial target stays 50')
    parser.add_argument('--dry-run', action='store_true', help='Validate and write config only; no Docker or API calls')
    args = parser.parse_args(argv)
    try:
        if args.environment_capacity < 1:
            raise ValueError('--environment-capacity must be positive')
        executable = shutil.which(args.harbor)
        if executable is None:
            raise ValueError('Harbor CLI not found; install Harbor 0.27.0 in an isolated environment first')
        python = resolve_harbor_python(executable, args.harbor_python)
        if not args.dry_run and any(not os.environ.get(name) for name in ('NUMI_API_BASE', 'NUMI_API_KEY')):
            raise ValueError('live runs require host environment variables NUMI_API_BASE and NUMI_API_KEY')
        template = json.loads(absolute_path(ROOT, args.template).read_text())
        name = args.job_name or 'numi-' + datetime.now(timezone.utc).strftime('%Y%m%dT%H%M%S%fZ')
        config = build_job(ROOT, template, models=args.model, protocol=args.protocol,
                           provider=args.provider, job_name=name, task_patterns=args.tasks,
                           tasks_dir=args.tasks_dir)
        config = validate_with_harbor(config, ROOT, executable)
        output = absolute_path(ROOT, args.output or f'reports/terminal/configs/{name}.json')
        write_config(output, config)
        command = [python, str(ROOT / 'tools/harbor_capacity_run.py'),
                   '--config', str(output), '--environment-capacity', str(args.environment_capacity)]
        validation = subprocess.run(command + ['--dry-run'], cwd=ROOT,
                                    env=harbor_environment(ROOT), capture_output=True,
                                    text=True, timeout=30)
        if validation.returncode:
            error = validation.stderr.strip() or validation.stdout.strip()
            for variable in ('NUMI_API_KEY', 'NUMI_API_BASE'):
                value = os.environ.get(variable)
                if value:
                    error = error.replace(value, '[REDACTED]')
            raise ValueError('capacity entry validation failed; ensure Harbor 0.27.0 is installed in '
                             '--harbor-python, then retry. ' + error[-1500:])
        summary = {'mode': 'dry-run' if args.dry_run else 'live',
                   'config': str(output), 'job_name': name,
                   'tasks': len(config['tasks']), 'models': args.model,
                   'planned_trials': len(config['tasks']) * len(args.model),
                   'launch_target_concurrency': 50, 'schema_validation': 'PASS',
                   'environment_capacity': args.environment_capacity,
                   'capacity_validation': 'PASS', 'launch_command': command,
                   'live_dispatch': not args.dry_run}
        print(json.dumps(summary, ensure_ascii=False), flush=True)
        if args.dry_run:
            return 0
        return subprocess.run(command,
                              cwd=ROOT, env=harbor_environment(ROOT)).returncode
    except (OSError, ValueError, subprocess.TimeoutExpired) as exc:
        parser.exit(2, f'run_terminal: {exc}\n')


if __name__ == '__main__':
    raise SystemExit(main())
