"""Guard the two-call ancient-coin pilot against leakage and misleading scores."""
import base64
import importlib.util
import json
from pathlib import Path
import sys
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tools"))


class VisionPilotTests(unittest.TestCase):
    def setUp(self):
        path = ROOT / "tools/vision_pilot.py"
        self.assertTrue(path.exists(), "Ancient-coin vision adapter is not implemented")
        spec = importlib.util.spec_from_file_location("vision_pilot", path)
        self.pilot = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(self.pilot)

    def test_only_public_instruction_and_original_image_are_sent(self):
        for task in ("coin-reading-001", "coin-reading-002"):
            payload, manifest = self.pilot.prepare_request(task)
            content = payload["input"][0]["content"]
            texts = "\n".join(p.get("text", "") for p in content)
            for forbidden in ("大历元宝", "大歷元寶", "建中通宝", "建中通寶", "expected.json", "https://"):
                self.assertNotIn(forbidden, texts)
            image = next(p["image_url"] for p in content if p["type"] == "input_image")
            raw = (ROOT / "tasks" / task / "environment/assets/specimen_a.jpg").read_bytes()
            self.assertEqual(base64.b64decode(image.split(",", 1)[1]), raw)
            self.assertEqual(manifest["images"][0]["public_name"], "/app/assets/specimen_a.jpg")
            self.assertEqual(payload["model"], "gpt-6.2-sol")
            self.assertEqual(payload["max_output_tokens"], 1024)
            self.assertNotIn("data:image", json.dumps(manifest))

    def test_strict_grading_does_not_repair_model_output(self):
        correct = '{"inscription":"大历元宝","reading_order":"clockwise"}'
        self.assertEqual(self.pilot.grade_text("coin-reading-001", correct)["reward"], 1.0)
        for malformed in ("```json\n" + correct + "\n```", '{"inscription":"大历元宝","inscription":"错","reading_order":"clockwise"}'):
            result = self.pilot.grade_text("coin-reading-001", malformed)
            self.assertEqual(result["reward"], 0.0)
            self.assertFalse(result["schema_valid"])

    def test_duplicate_dispatch_cannot_be_reserved(self):
        with tempfile.TemporaryDirectory() as temp:
            self.pilot.reserve_dispatch(Path(temp), "one", "hash")
            with self.assertRaises(FileExistsError):
                self.pilot.reserve_dispatch(Path(temp), "one", "hash")

    def test_incomplete_or_mismatched_model_is_not_eligible(self):
        body = {"model":"gpt-6.2-sol", "status":"incomplete", "output":[{"content":[{"type":"output_text", "text":'{"inscription":"大历元宝","reading_order":"clockwise"}'}]}]}
        self.assertFalse(self.pilot.inspect_response(body, "coin-reading-001")["diagnostic_score_eligible"])
        body["status"] = "completed"
        body["model"] = "unexpected-model"
        self.assertFalse(self.pilot.inspect_response(body, "coin-reading-001")["diagnostic_score_eligible"])


if __name__ == "__main__":
    unittest.main()
