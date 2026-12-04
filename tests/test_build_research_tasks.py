"""Successor task construction checks; no image downloads or Docker calls."""
import hashlib
import json
from pathlib import Path
import tempfile
import tomllib
import unittest

try:
    from tools.build_research_tasks import build_research_tasks
except ModuleNotFoundError as exc:
    if exc.name != 'tools.build_research_tasks':
        raise
    build_research_tasks = None


class ResearchTaskBuilderTests(unittest.TestCase):
    def setUp(self):
        self.assertIsNotNone(build_research_tasks, 'Successor task builder is not implemented')
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.root = Path(self.tmp.name)
        self.source = self.root / 'source'
        self.out = self.root / 'research'
        self.task = self.source / 'coin-id-004'
        for folder in ('environment/assets', 'tests', 'solution'):
            (self.task / folder).mkdir(parents=True)
        (self.task / 'instruction.md').write_text('识别币种。图中若含正反面或拓片，它们属于同一件样本。无法识别时填写 unknown。\n')
        (self.task / 'task.toml').write_text('version = "1.0"\n[agent]\ntimeout_sec = 180.0\nnetwork_mode = "public"\n[verifier]\ntimeout_sec = 60.0\n[environment]\nbuild_timeout_sec = 300.0\n')
        (self.task / 'environment/Dockerfile').write_text('FROM python:3.11.9-slim-bookworm\nWORKDIR /app\nCOPY assets/ /app/assets/\nRUN mkdir -p /app/output\n')
        (self.task / 'environment/assets/specimen.jpg').write_bytes(b'original-synthetic-image')
        (self.task / 'tests/expected.json').write_text('{"label": "synthetic-gold"}\n')
        (self.task / 'tests/verifier.py').write_text('# original verifier bytes\n')
        (self.task / 'tests/Dockerfile').write_text('FROM python:3.11.9-slim-bookworm\n')
        (self.task / 'tests/docker-compose.yaml').write_text('services:\n  main:\n    network_mode: none\n')
        (self.task / 'solution/solve.sh').write_text('#!/bin/sh\nexit 0\n')
        (self.task / 'solution/solve.sh').chmod(0o755)
        (self.source / 'build_manifest.json').write_text('{"source": "unchanged"}\n')

    def snapshot(self, root):
        return {p.relative_to(root).as_posix(): hashlib.sha256(p.read_bytes()).hexdigest()
                for p in root.rglob('*') if p.is_file()}

    def test_copies_original_assets_and_verifier_and_changes_only_authorized_files(self):
        before = self.snapshot(self.source)
        result = build_research_tasks(self.source, self.out)
        self.assertEqual(self.snapshot(self.source), before)
        after = self.snapshot(self.out)
        changed = sorted(p for p, digest in before.items() if after[p] != digest)
        self.assertEqual(changed, ['coin-id-004/environment/Dockerfile',
                                  'coin-id-004/instruction.md', 'coin-id-004/task.toml'])
        self.assertEqual(sorted(set(after) - set(before)), ['research_profile.json'])
        instruction = (self.out / 'coin-id-004/instruction.md').read_text()
        self.assertEqual(instruction, '识别币种。图中若含正反面或拓片，它们对应同一目录币种。无法识别时填写 unknown。\n')
        parsed = tomllib.loads((self.out / 'coin-id-004/task.toml').read_text())
        self.assertEqual(parsed['agent']['timeout_sec'], 480.0)
        self.assertEqual(parsed['verifier']['timeout_sec'], 60.0)
        self.assertEqual(parsed['environment']['build_timeout_sec'], 300.0)
        self.assertEqual((self.out / 'coin-id-004/solution/solve.sh').stat().st_mode & 0o777, 0o755)
        self.assertEqual(result['catalog_task_count'], 1)
        self.assertEqual(result['recommended_harbor_agent_timeout_sec'], 485)
        self.assertEqual(result['python_packages'], ['pillow==12.0.0', 'requests==2.32.5', 'beautifulsoup4==4.14.2'])
        self.assertEqual(result['system_packages'], ['curl', 'ca-certificates', 'imagemagick'])

    def test_existing_or_nested_destination_is_rejected_without_mutation(self):
        before = self.snapshot(self.source)
        for target in (self.source, self.source / 'nested'):
            with self.subTest(target=target):
                with self.assertRaises(ValueError):
                    build_research_tasks(self.source, target)
        self.out.mkdir()
        (self.out / 'keep.txt').write_text('keep')
        with self.assertRaises(ValueError):
            build_research_tasks(self.source, self.out)
        self.assertEqual((self.out / 'keep.txt').read_text(), 'keep')
        self.assertEqual(self.snapshot(self.source), before)

    def test_unknown_guarantee_or_symlink_cannot_create_a_partial_successor(self):
        instruction = self.task / 'instruction.md'
        instruction.write_text('Unknown contract without the frozen sentence.\n')
        with self.assertRaisesRegex(ValueError, 'instruction'):
            build_research_tasks(self.source, self.out)
        self.assertFalse(self.out.exists())
        instruction.write_text('Images show the same physical specimen.\n')
        (self.task / 'tests/link').symlink_to(self.root / 'outside')
        with self.assertRaisesRegex(ValueError, 'symlink'):
            build_research_tasks(self.source, self.out)
        self.assertFalse(self.out.exists())


if __name__ == '__main__':
    unittest.main()
