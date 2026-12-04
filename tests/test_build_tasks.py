"""Run the real generator in isolated directories; never consume museum gold."""
import hashlib
import json
import shutil
import subprocess
import sys
import tempfile
import tomllib
import unittest
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
BUILDER = ROOT / "tools" / "build_tasks.py"


def specimen_task():
    return {
        "id": "fixture-coin", "title": "Fixture", "category": "reading", "modality": "text",
        "instruction": "Read evidence.txt and report its label.",
        "materials": [{"path": "evidence.txt", "content": "A hand-authored test fixture."}],
        "image_assets": [], "answer_schema": {"label": "string"},
        "expected": {"label": {"accepted": ["PRIVATE_ORACLE_SENTINEL"], "weight": 1}},
        "oracle_answer": {"label": "PRIVATE_ORACLE_SENTINEL"},
    }


class BuildTasksTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.root = Path(self.tmp.name)
        (self.root / "data").mkdir()
        self.spec = self.root / "data" / "task_specs.json"
        self.out = self.root / "tasks"

    def build(self, specs, *args):
        self.spec.write_text(json.dumps(specs), encoding="utf-8")
        return subprocess.run([sys.executable, str(BUILDER), "--spec", str(self.spec),
                               "--out", str(self.out), *args], capture_output=True, text=True)

    # Catches answer/gold leakage into the agent's Docker build context.
    def test_agent_context_contains_only_public_material_and_no_oracle(self):
        run = self.build([specimen_task()])
        self.assertEqual(run.returncode, 0, run.stderr)
        task = self.out / "fixture-coin"
        files = {p.relative_to(task).as_posix() for p in task.rglob("*") if p.is_file()}
        for required in ["instruction.md", "task.toml", "environment/Dockerfile", "tests/Dockerfile",
                         "tests/test.sh", "tests/verifier.py", "tests/expected.json",
                         "solution/solve.sh", "solution/answer.json"]:
            self.assertIn(required, files)
        for p in (task / "environment").rglob("*"):
            if p.is_file():
                self.assertNotIn(b"PRIVATE_ORACLE_SENTINEL", p.read_bytes())
        self.assertEqual((task / "environment/materials/evidence.txt").read_text(), "A hand-authored test fixture.")

    # Catches output that exists but cannot reproduce the reference scoring behavior.
    def test_instruction_discloses_field_weights_without_gold(self):
        task = specimen_task()
        task['answer_schema'] = {'label': 'string', 'confidence': 'number'}
        task['expected'] = {
            'label': {'accepted': ['PRIVATE_ORACLE_SENTINEL'], 'weight': 0.8},
            'confidence': {'accepted': [0.5], 'weight': 0.2},
        }
        task['oracle_answer'] = {'label': 'PRIVATE_ORACLE_SENTINEL', 'confidence': 0.5}
        run = self.build([task])
        self.assertEqual(run.returncode, 0, run.stderr)
        instruction = (self.out/'fixture-coin/instruction.md').read_text()
        self.assertIn('| `label` | 0.8 |', instruction)
        self.assertIn('| `confidence` | 0.2 |', instruction)
        self.assertNotIn('PRIVATE_ORACLE_SENTINEL', instruction)

    def test_generated_verifier_scores_oracle_and_rejects_wrong_answer(self):
        run = self.build({"tasks": [specimen_task()]})
        self.assertEqual(run.returncode, 0, run.stderr)
        task = self.out / "fixture-coin"
        for label, want in [("PRIVATE_ORACLE_SENTINEL", 1.0), ("wrong", 0.0)]:
            answer = self.root / "answer.json"
            answer.write_text(json.dumps({"label": label}))
            score_run = subprocess.run([sys.executable, str(task / "tests/verifier.py"),
                "--expected", str(task / "tests/expected.json"), "--answer", str(answer),
                "--out", str(self.root / "logs")], capture_output=True, text=True)
            self.assertEqual(score_run.returncode, 0, score_run.stderr)
            self.assertEqual(float((self.root / "logs/reward.txt").read_text()), want)

    # Catches accidental downloads, fabricated placeholders, or publication of source names.
    def test_local_image_is_copied_to_neutral_name_with_matching_bytes(self):
        private = self.root / ".private/assets"
        private.mkdir(parents=True)
        raw = b"offline-image-fixture"
        (private / "source-coin.jpg").write_bytes(raw)
        task = specimen_task()
        task["modality"] = "image"
        task["image_assets"] = [{"filename": "specimen_a.jpg", "path": ".private/assets/source-coin.jpg",
                                 "source_id": "source-a", "url": "https://invalid.test/not-requested.jpg",
                                 "sha256": hashlib.sha256(raw).hexdigest()}]
        run = self.build([task])
        self.assertEqual(run.returncode, 0, run.stderr)
        asset = self.out / "fixture-coin/environment/assets/specimen_a.jpg"
        self.assertEqual(asset.read_bytes(), raw)
        self.assertFalse((asset.parent / "source-coin.jpg").exists())

    # Catches using a different image than the frozen source manifest.
    def test_image_hash_mismatch_stops_build(self):
        (self.root / "asset.jpg").write_bytes(b"wrong image")
        task = specimen_task()
        task["modality"] = "image"
        task["image_assets"] = [{"filename": "specimen.jpg", "path": "asset.jpg", "sha256": "0" * 64}]
        run = self.build([task])
        self.assertNotEqual(run.returncode, 0)
        self.assertIn("sha256", run.stderr.lower())
        self.assertFalse((self.out / "fixture-coin").exists())

    # Catches material traversal overwriting a task or host file outside materials/.
    def test_unsafe_task_and_material_paths_are_rejected_before_writes(self):
        for scope in ["id", "material"]:
            with self.subTest(scope=scope):
                task = specimen_task()
                if scope == "id":
                    task["id"] = "../escape"
                else:
                    task["materials"][0]["path"] = "../../escape"
                run = self.build([task])
                self.assertNotEqual(run.returncode, 0)
                self.assertIn("unsafe", run.stderr.lower())
                self.assertFalse((self.root / "escape").exists())

    # Catches incomplete image tasks being silently reported as runnable.
    def test_missing_image_fails_by_default_and_is_explicit_when_allowed(self):
        task = specimen_task()
        task["modality"] = "image"
        task["image_assets"] = [{"filename": "specimen.jpg", "path": ".private/assets/absent.jpg"}]
        run = self.build([task])
        self.assertNotEqual(run.returncode, 0)
        self.assertIn("missing", run.stderr.lower())
        run = self.build([task], "--allow-missing-assets")
        self.assertEqual(run.returncode, 0, run.stderr)
        manifest = json.loads((self.out / "build_manifest.json").read_text())
        self.assertEqual(manifest["tasks"][0]["status"], "incomplete")
        self.assertFalse((self.out / "fixture-coin/environment/assets/specimen.jpg").exists())

    # Catches bad expected/oracle contracts slipping into generated runnable tasks.
    def test_bad_oracle_and_duplicate_ids_stop_build(self):
        task = specimen_task()
        task["oracle_answer"]["label"] = "wrong"
        run = self.build([task])
        self.assertNotEqual(run.returncode, 0)
        self.assertIn("oracle", run.stderr.lower())
        run = self.build([specimen_task(), specimen_task()])
        self.assertNotEqual(run.returncode, 0)
        self.assertIn("duplicate", run.stderr.lower())

    # Catches stale assets from an earlier build contaminating a regenerated task.
    def test_rebuild_removes_only_its_owned_stale_context(self):
        run = self.build([specimen_task()])
        self.assertEqual(run.returncode, 0, run.stderr)
        stale = self.out / "fixture-coin/environment/stale-secret.txt"
        stale.write_text("old material")
        unrelated = self.out / "do-not-touch.txt"
        unrelated.write_text("user-owned")
        run = self.build([specimen_task()])
        self.assertEqual(run.returncode, 0, run.stderr)
        self.assertFalse(stale.exists())
        self.assertEqual(unrelated.read_text(), "user-owned")

    # Catches a valid-looking TOML that Harbor interprets as shared verification
    # or that blocks provider APIs / opens evaluated tasks to arbitrary websites.
    def test_harbor_parses_provider_allowlist_and_separate_verifier_context(self):
        executable = shutil.which("harbor")
        if not executable:
            self.skipTest("Harbor is not installed; run this integration contract check where it is installed")
        first_line = Path(executable).read_text(encoding="utf-8").splitlines()[0]
        if not first_line.startswith("#!/") or " " in first_line[2:]:
            self.skipTest("Harbor launcher has no direct Python interpreter shebang")
        harbor_python = first_line[2:]
        run = self.build([specimen_task()], "--network-profile", "provider-allowlist")
        self.assertEqual(run.returncode, 0, run.stderr)
        code = '''
import json, sys
from harbor.models.task.task import Task
from harbor.models.task.verifier_mode import resolve_verifier_environment_definition
task = Task(sys.argv[1])
definition = resolve_verifier_environment_definition(task.config, task.paths)
print(json.dumps({
    "agent": task.config.agent.explicit_phase_policy().model_dump(mode="json"),
    "verifier": task.config.verifier.explicit_phase_policy().model_dump(mode="json"),
    "baseline": task.config.environment.resolve_baseline().model_dump(mode="json"),
    "context": definition.directory.name,
    "bundled": definition.bundled_tests,
    "mode": task.config.verifier.environment_mode.value,
    "artifacts": task.config.artifacts,
}))
'''
        parsed = subprocess.run([harbor_python, "-c", code, str(self.out / "fixture-coin")], capture_output=True, text=True)
        self.assertEqual(parsed.returncode, 0, parsed.stderr)
        actual = json.loads(parsed.stdout)
        self.assertEqual(actual["agent"], {"network_mode": "allowlist", "allowed_hosts": [
            "api.anthropic.com", "codex.sidereus-ai.com", "api.openai.com"]})
        self.assertEqual(actual["verifier"], {"network_mode": "no-network", "allowed_hosts": []})
        self.assertEqual(actual["baseline"], {"network_mode": "public", "allowed_hosts": []})
        self.assertEqual((actual["mode"], actual["context"], actual["bundled"]), ("separate", "tests", True))
        self.assertEqual(actual["artifacts"], ["/app/output/answer.json"])

    # Catches an offline profile that merely labels itself offline without an
    # effective Docker network namespace setting on both execution contexts.
    def test_offline_profile_sets_none_on_both_compose_services(self):
        run = self.build([specimen_task()], "--network-profile", "offline")
        self.assertEqual(run.returncode, 0, run.stderr)
        manifest = json.loads((self.out / "build_manifest.json").read_text())
        self.assertEqual(manifest["network_profile"], "offline")
        self.assert_compose_network_none("environment")
        self.assert_compose_network_none("tests")

    # Catches a compatibility profile that exposes the reference verifier to
    # network access or silently blocks a container-based model API client.
    def test_default_public_agent_profile_keeps_only_verifier_offline(self):
        run = self.build([specimen_task()])
        self.assertEqual(run.returncode, 0, run.stderr)
        manifest = json.loads((self.out / "build_manifest.json").read_text())
        self.assertEqual(manifest.get("network_profile"), "public-agent")
        self.assertFalse((self.out / "fixture-coin/environment/docker-compose.yaml").exists())
        self.assert_compose_network_none("tests")

    def test_agent_timeout_default_and_custom_values_are_emitted_for_all_profiles(self):
        # Catches the timeout argument being ignored or applied only to one branch.
        for profile in ("public-agent", "offline", "provider-allowlist"):
            for extra, want in (((), 300.0), (("--agent-timeout-sec", "180"), 180.0),
                                (("--agent-timeout-sec", "12.5"), 12.5)):
                with self.subTest(profile=profile, timeout=want):
                    run = self.build([specimen_task()], "--network-profile", profile, *extra)
                    self.assertEqual(run.returncode, 0, run.stderr)
                    config = tomllib.loads((self.out / "fixture-coin/task.toml").read_text())
                    self.assertEqual(config["agent"]["timeout_sec"], want)
                    self.assertEqual(config["verifier"]["timeout_sec"], 60.0)
                    self.assertEqual(config["environment"]["build_timeout_sec"], 300.0)

    def test_invalid_agent_timeout_is_rejected_before_output_is_created(self):
        # Nonfinite float spellings pass float() but are not valid run budgets.
        for value in ("0", "-1", "nan", "inf", "-inf", "not-a-number"):
            with self.subTest(value=value):
                run = self.build([specimen_task()], "--agent-timeout-sec=" + value)
                self.assertEqual(run.returncode, 2)
                self.assertIn("agent-timeout-sec", run.stderr)
                if value != "not-a-number":
                    self.assertIn("positive finite", run.stderr)
                self.assertFalse(self.out.exists())

    def assert_compose_network_none(self, context):
        docker = shutil.which("docker")
        if not docker:
            self.skipTest("Docker Compose is required for this configuration consumer check")
        base = self.root / "compose-base.yaml"
        base.write_text("services:\n  main:\n    image: python:3.11.9-slim-bookworm\n")
        overlay = self.out / "fixture-coin" / context / "docker-compose.yaml"
        self.assertTrue(overlay.is_file(), "static isolation overlay is missing")
        parsed = subprocess.run([docker, "compose", "-f", str(base), "-f", str(overlay),
                                 "config", "--format", "json"], capture_output=True, text=True)
        self.assertEqual(parsed.returncode, 0, parsed.stderr)
        self.assertEqual(json.loads(parsed.stdout)["services"]["main"]["network_mode"], "none")


if __name__ == "__main__":
    unittest.main()
