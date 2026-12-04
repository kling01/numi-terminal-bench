"""Admission tests: no Docker jobs, network access, or model requests."""
import asyncio
from datetime import datetime, timezone
import json
from pathlib import Path
import tempfile
from types import SimpleNamespace
import unittest

from harbor.trial.trial import Trial

try:
    from tools.harbor_capacity_run import EnvironmentAdmission, recovery_config
except ImportError:
    EnvironmentAdmission = recovery_config = None


def event(name, kind='environment-start'):
    return SimpleNamespace(trial_name=name, event=SimpleNamespace(value=kind),
                           task_name='synthetic', config=SimpleNamespace(
                               agent=SimpleNamespace(model_name='fixture')))


class CapacityTests(unittest.IsolatedAsyncioTestCase):
    async def asyncSetUp(self):
        self.assertIsNotNone(EnvironmentAdmission, 'Environment admission is not implemented')
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.receipt = Path(self.tmp.name) / 'events.jsonl'

    async def test_environment_and_verifier_share_capacity_without_leaks(self):
        gate = EnvironmentAdmission(2, self.receipt)
        async def trial(i):
            e = event(str(i))
            await gate.on_environment_start(e)
            await asyncio.sleep(0.003)
            await gate.release(e)
            await asyncio.sleep(0.001)
            await gate.on_verification_start(e)
            await asyncio.sleep(0.003)
            await gate.release(e)
        await asyncio.wait_for(asyncio.gather(*(trial(i) for i in range(9))), 3)
        records = [json.loads(line) for line in self.receipt.read_text().splitlines()]
        self.assertEqual(len([r for r in records if r['action'] == 'acquire']), 18)
        self.assertEqual(len([r for r in records if r['action'] == 'release']), 18)
        self.assertEqual(max(r['active'] for r in records), 2)
        self.assertEqual(records[-1]['active'], 0)
        self.assertEqual(gate.summary()['active'], 0)

    async def test_cancelled_waiter_and_repeated_end_never_leak_or_double_release(self):
        gate = EnvironmentAdmission(1, self.receipt)
        a, b, c = event('a'), event('b'), event('c')
        await gate.on_environment_start(a)
        waiting = asyncio.create_task(gate.on_environment_start(b))
        await asyncio.sleep(0)
        waiting.cancel()
        with self.assertRaises(asyncio.CancelledError):
            await waiting
        await gate.release(b)
        await gate.release(a)
        await gate.release(a)
        await asyncio.wait_for(gate.on_environment_start(c), 0.5)
        await gate.release(c)
        records = [json.loads(line) for line in self.receipt.read_text().splitlines()]
        self.assertEqual(sum(r['action'] == 'wait_cancelled' for r in records), 1)
        self.assertEqual(sum(r['action'] == 'release' for r in records), 2)
        self.assertEqual(gate.summary()['peak_active'], 1)
        self.assertEqual(gate.summary()['active'], 0)

    async def test_harbor_timeout_begins_after_admission_wait(self):
        # Characterize the actual Harbor lifecycle used by this wrapper. A semaphore
        # placed inside environment.start would fail this test after 20 ms.
        gate = EnvironmentAdmission(1, self.receipt)
        blocker, queued = event('blocker'), event('queued')
        await gate.on_environment_start(blocker)
        class FixtureTrial:
            _setup_agent_environment = Trial._setup_agent_environment
            _start_agent_environment = Trial._start_agent_environment
            _environment_build_timeout_sec = 0.02
            config = SimpleNamespace(environment=SimpleNamespace(force_build=False))
            result = SimpleNamespace()
            @staticmethod
            def _now():
                return datetime.now(timezone.utc)
            async def _emit(self, kind):
                await gate.on_environment_start(queued)
        class FixtureEnvironment:
            async def start(self, force_build):
                await asyncio.sleep(0.001)
        fixture = FixtureTrial()
        fixture.agent_environment = FixtureEnvironment()
        work = asyncio.create_task(fixture._setup_agent_environment())
        await asyncio.sleep(0.06)
        self.assertFalse(work.done())
        await gate.release(blocker)
        await asyncio.wait_for(work, 0.5)
        await gate.release(queued)
        records = [json.loads(line) for line in self.receipt.read_text().splitlines()]
        acquired = next(r for r in records if r.get('trial_name') == 'queued' and r['action'] == 'acquire')
        self.assertGreater(acquired['wait_seconds'], 0.04)
        self.assertLess((fixture.result.environment_setup.finished_at - fixture.result.environment_setup.started_at).total_seconds(), 0.02)


class RecoveryConfigTests(unittest.TestCase):
    def test_recovery_changes_only_output_identity_and_rejects_existing_job(self):
        self.assertIsNotNone(recovery_config, 'Recovery config is not implemented')
        with tempfile.TemporaryDirectory() as tmp:
            original = {'job_name': 'failed', 'jobs_dir': tmp, 'n_concurrent_trials': 50,
                        'n_attempts': 1, 'retry': {'max_retries': 0},
                        'agents': [{'model_name': 'frozen', 'kwargs': {'wall_timeout_seconds': 180}}],
                        'tasks': [{'path': '/fixture/task'}]}
            copy = json.loads(json.dumps(original))
            result = recovery_config(original, job_name='recovered', jobs_dir=Path(tmp) / 'new')
            self.assertEqual(original, copy)
            self.assertEqual({k: v for k, v in result.items() if k not in ('job_name', 'jobs_dir')},
                             {k: v for k, v in original.items() if k not in ('job_name', 'jobs_dir')})
            (Path(tmp) / 'new/recovered').mkdir(parents=True)
            with self.assertRaisesRegex(ValueError, 'already exists'):
                recovery_config(original, job_name='recovered', jobs_dir=Path(tmp) / 'new')


if __name__ == '__main__':
    unittest.main()
