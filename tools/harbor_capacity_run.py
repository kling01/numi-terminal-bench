#!/usr/bin/env python3
"""Run a frozen Harbor job with host-side environment admission control.

The job retains its configured trial concurrency. A shared semaphore admits
agent environment setup and the separate verifier at lifecycle hooks BEFORE
Harbor starts their timeout clocks. Agent execution is never in this pool.
No task, model, prompt, API budget, verifier, or Harbor source is modified.

Use the Python interpreter containing Harbor 0.27.0. --dry-run validates only;
it creates no Docker container and makes no model request.
"""
from __future__ import annotations

import argparse
import asyncio
from copy import deepcopy
from datetime import datetime, timezone
import hashlib
from importlib.metadata import version
import json
import os
from pathlib import Path
import re
import sys
import time

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))


def recovery_config(original: dict, *, job_name: str, jobs_dir: Path) -> dict:
    """Copy a job, changing only output identity; refuse existing output."""
    if not re.fullmatch(r'[A-Za-z0-9][A-Za-z0-9_.-]*', job_name):
        raise ValueError('invalid job name')
    if original.get('n_concurrent_trials') != 50:
        raise ValueError('the frozen launch target must remain 50')
    jobs_dir = jobs_dir.resolve()
    if (jobs_dir / job_name).exists():
        raise ValueError('job output already exists; use an unused recovery job name')
    result = deepcopy(original)
    result['job_name'] = job_name
    result['jobs_dir'] = str(jobs_dir)
    return result


class EnvironmentAdmission:
    """One shared capacity pool for setup and separate-verifier execution.

    Harbor has no verifier-environment-ready event. Consequently its permit
    is conservatively held through verifier completion and cleanup. Releases
    are idempotent and END/CANCEL cover failures before AGENT_START.
    """
    def __init__(self, capacity: int, receipt_path: Path):
        if capacity < 1:
            raise ValueError('environment capacity must be positive')
        self.capacity = capacity
        self.receipt_path = Path(receipt_path)
        self.receipt_path.parent.mkdir(parents=True, exist_ok=True)
        self.receipt_path.touch(exist_ok=False)
        self._semaphore = asyncio.Semaphore(capacity)
        self._held: dict[str, str] = {}
        self._waiting: dict[str, str] = {}
        self._peak = 0
        self._acquisitions = 0
        self._total_wait = 0.0
        self._record('configured')

    def _record(self, action: str, event=None, **fields):
        record = {
            'timestamp': datetime.now(timezone.utc).isoformat(),
            'action': action, 'capacity': self.capacity,
            'active': len(self._held), 'waiting': len(self._waiting),
            **fields,
        }
        if event is not None:
            record.update(trial_name=event.trial_name, task_name=event.task_name,
                          model=event.config.agent.model_name,
                          hook=event.event.value)
        # No await or concurrent writer between serialization and append.
        with self.receipt_path.open('a', encoding='utf-8') as handle:
            handle.write(json.dumps(record, ensure_ascii=False) + '\n')
            handle.flush()
            os.fsync(handle.fileno())

    async def _acquire(self, event, phase: str):
        name = event.trial_name
        if name in self._held or name in self._waiting:
            raise RuntimeError('duplicate environment admission for one trial')
        self._waiting[name] = phase
        started = time.monotonic()
        self._record('wait', event, phase=phase)
        try:
            await self._semaphore.acquire()
        except BaseException:
            self._waiting.pop(name, None)
            self._record('wait_cancelled', event, phase=phase,
                         wait_seconds=time.monotonic() - started)
            raise
        self._waiting.pop(name, None)
        self._held[name] = phase
        waited = time.monotonic() - started
        self._peak = max(self._peak, len(self._held))
        self._acquisitions += 1
        self._total_wait += waited
        try:
            self._record('acquire', event, phase=phase, wait_seconds=waited)
        except BaseException:
            self._held.pop(name)
            self._semaphore.release()
            raise

    async def on_environment_start(self, event):
        await self._acquire(event, 'agent_environment_setup')

    async def on_verification_start(self, event):
        await self._acquire(event, 'verifier_environment_and_execution')

    async def release(self, event):
        phase = self._held.pop(event.trial_name, None)
        if phase is not None:
            self._semaphore.release()
            self._record('release', event, phase=phase)
        else:
            self._record('release_noop', event)

    def register(self, job):
        # All are public Job hooks. In Harbor 0.27 ENVIRONMENT_START and
        # VERIFICATION_START are emitted before their timeout scopes.
        job.on_environment_started(self.on_environment_start)
        job.on_agent_started(self.release)
        job.on_agent_ended(self.release)
        job.on_verification_started(self.on_verification_start)
        job.on_trial_ended(self.release)
        job.on_trial_cancelled(self.release)

    def summary(self) -> dict:
        return {'environment_capacity': self.capacity, 'peak_active': self._peak,
                'active': len(self._held), 'waiting': len(self._waiting),
                'acquisitions': self._acquisitions,
                'total_admission_wait_seconds': self._total_wait}


async def run(config, capacity: int, config_path: Path) -> None:
    from harbor.job import Job
    job_dir = config.jobs_dir / config.job_name
    if job_dir.exists():
        raise ValueError('job output already exists; refuse overwrite or implicit rerun')
    job = await Job.create(config)
    gate = EnvironmentAdmission(capacity, job_dir / 'environment_admission.jsonl')
    gate.register(job)
    manifest = {
        'schema_version': 1, 'harbor_version': version('harbor'),
        'launch_target_concurrency': config.n_concurrent_trials,
        'environment_capacity': capacity,
        'model_execution_capacity': 'unchanged; bounded by original Harbor trial pool',
        'verifier_permit': 'held through execution and cleanup until END/CANCEL',
        'admission_wait_counts_against_environment_timeout': False,
        'admission_wait_counts_against_agent_timeout': False,
        'input_config_sha256': hashlib.sha256(config_path.read_bytes()).hexdigest(),
        'agent_adapter_sha256': hashlib.sha256((ROOT / 'tools/numi_terminal_agent.py').read_bytes()).hexdigest(),
        'launcher_sha256': hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),
        'planned_trials': len(job),
        'receipt': 'environment_admission.jsonl',
    }
    with (job_dir / 'capacity_manifest.json').open('x', encoding='utf-8') as handle:
        json.dump(manifest, handle, ensure_ascii=False, indent=2)
        handle.write('\n')
    try:
        await job.run()
    finally:
        with (job_dir / 'capacity_summary.json').open('x', encoding='utf-8') as handle:
            json.dump(gate.summary(), handle, ensure_ascii=False, indent=2)
            handle.write('\n')


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--config', required=True, type=Path)
    parser.add_argument('--environment-capacity', type=int, default=2)
    parser.add_argument('--dry-run', action='store_true')
    args = parser.parse_args()
    if args.environment_capacity < 1:
        parser.error('--environment-capacity must be positive')
    if version('harbor') != '0.27.0':
        parser.error('this launcher is validated for Harbor 0.27.0 only')
    from harbor.models.job.config import JobConfig
    config_path = args.config.resolve()
    config = JobConfig.model_validate_json(config_path.read_text())
    if config.n_concurrent_trials != 50:
        parser.error('frozen trial launch target must remain 50')
    if not config.jobs_dir.is_absolute():
        parser.error('jobs_dir must be absolute in the resolved frozen config')
    if (config.jobs_dir / config.job_name).exists():
        parser.error('job output already exists; use a new job name')
    if config.n_attempts != 1 or config.retry.max_retries != 0:
        parser.error('this recovery entry requires one attempt and no trial retries')
    if args.dry_run:
        print(json.dumps({'validated': True, 'job_name': config.job_name,
                          'launch_target_concurrency': config.n_concurrent_trials,
                          'environment_capacity': args.environment_capacity,
                          'configured_task_count': len(config.tasks),
                          'models': [agent.model_name for agent in config.agents],
                          'docker_started': False, 'api_calls': 0}))
        return 0
    for agent in config.agents:
        for key in ('endpoint_env', 'api_key_env'):
            variable = agent.kwargs.get(key)
            if variable and not os.environ.get(variable):
                parser.error(f'required host environment variable is missing: {variable}')
    asyncio.run(run(config, args.environment_capacity, config_path))
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
