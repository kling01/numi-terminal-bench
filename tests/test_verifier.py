"""Behavior checks for the submission boundary; all fixtures are hand-authored."""
import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
VERIFIER = ROOT / "tools" / "verifier.py"
EXPECTED = {
    "name": {"accepted": ["café"], "weight": 0.6},
    "citation": {"accepted": [["museum-a", "museum-b"]], "weight": 0.4},
}


class VerifierTests(unittest.TestCase):
    def grade(self, answer, expected=None, raw=False):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            ep = root / "expected.json"
            ap = root / "answer.json"
            ep.write_text(json.dumps(EXPECTED if expected is None else expected), encoding="utf-8")
            if answer is not None:
                ap.write_text(answer if raw else json.dumps(answer), encoding="utf-8")
            run = subprocess.run(
                [sys.executable, str(VERIFIER), "--expected", str(ep),
                 "--answer", str(ap), "--out", str(root / "logs")],
                capture_output=True, text=True,
            )
            reward = root / "logs" / "reward.txt"
            self.assertTrue(reward.is_file(), "verifier must produce a reward artifact: " + run.stderr)
            details = json.loads((root / "logs" / "details.json").read_text())
            return run.returncode, float(reward.read_text()), details

    # Catches lost normalization and incorrect scoring of a fully correct answer.
    def test_accepts_nfc_and_surrounding_whitespace(self):
        code, score, details = self.grade({"name": " cafe\u0301 ", "citation": ["museum-a", "museum-b"]})
        self.assertEqual((code, score, details["schema_valid"]), (0, 1.0, True))

    # Catches substring/fuzzy grading, which rewards irrelevant or hedged answers.
    def test_near_match_gets_only_independently_correct_field_weight(self):
        code, score, _ = self.grade({"name": "possibly café", "citation": ["museum-a", "museum-b"]})
        self.assertEqual((code, score), (0, 0.4))

    # Catches accidental renormalization over submitted fields.
    def test_missing_field_cannot_get_full_credit(self):
        _, score, details = self.grade({"name": "café"})
        self.assertEqual(score, 0.6)
        self.assertEqual(details["fields"]["citation"]["status"], "missing")

    # Catches permissive extra-key handling and incorrect schema gate ordering.
    def test_unknown_field_invalidates_whole_answer(self):
        _, score, details = self.grade({"name": "café", "citation": ["museum-a", "museum-b"], "extra": 1})
        self.assertEqual((score, details["schema_valid"]), (0.0, False))

    # Catches coercion of values instead of exact JSON type checking.
    def test_wrong_type_invalidates_whole_answer(self):
        _, score, details = self.grade({"name": "café", "citation": "museum-a"})
        self.assertEqual((score, details["schema_valid"]), (0.0, False))

    # Catches Python's True == 1 and nested loose equality.
    def test_boolean_never_matches_number(self):
        for expected, answer in [
            ({"n": {"accepted": [1], "weight": 1}}, {"n": True}),
            ({"n": {"accepted": [[1]], "weight": 1}}, {"n": [True]}),
        ]:
            with self.subTest(answer=answer):
                _, score, _ = self.grade(answer, expected=expected)
                self.assertEqual(score, 0.0)

    # Catches last-key-wins parsing, including nested ambiguous objects.
    def test_duplicate_json_keys_are_rejected(self):
        for raw in ['{"name":"wrong","name":"café"}', '{"name":"café","citation":{"a":1,"a":2}}']:
            with self.subTest(raw=raw):
                _, score, details = self.grade(raw, raw=True)
                self.assertEqual((score, details["schema_valid"]), (0.0, False))

    # Catches nonstandard constants and finite-looking syntax that overflows.
    def test_nonfinite_numbers_are_rejected(self):
        for token in ["NaN", "Infinity", "-Infinity", "1e9999"]:
            with self.subTest(token=token):
                _, score, details = self.grade('{"name":"café","citation":' + token + '}', raw=True)
                self.assertEqual((score, details["schema_valid"]), (0.0, False))

    # Catches accidental defaults/reuse of an old reward after an absent/bad answer.
    def test_missing_malformed_or_nonobject_answer_fails_closed(self):
        for raw in [None, "not json", "[]", "null", "{}"]:
            with self.subTest(raw=raw):
                _, score, _ = self.grade(raw, raw=True)
                self.assertEqual(score, 0.0)

    # Catches silent incorrect grader configuration instead of a distinct setup error.
    def test_invalid_weight_sum_is_a_configuration_error(self):
        code, score, details = self.grade({"n": 1}, expected={"n": {"accepted": [1], "weight": 0.5}})
        self.assertEqual((code, score, details["error"]), (2, 0.0, "invalid_expected"))

    # Catches any evaluation of submitted strings as executable Python or shell.
    def test_submission_is_data_never_executed(self):
        with tempfile.TemporaryDirectory() as tmp:
            marker = Path(tmp) / "executed"
            payload = "__import__('pathlib').Path(" + repr(str(marker)) + ").touch()"
            _, score, _ = self.grade({"name": payload, "citation": ["museum-a", "museum-b"]})
            self.assertFalse(marker.exists())
            self.assertEqual(score, 0.4)

    # Catches a null gold value incorrectly shrinking an explicit union schema:
    # a factually wrong but legally typed field must not erase correct fields.
    def test_explicit_union_type_keeps_other_fields_credit(self):
        for types, wrong in [(["integer", "null"], 999), (["string", "null"], "unsupported")]:
            with self.subTest(types=types):
                expected = {
                    "uncertain": {"accepted": [None], "weight": 0.5, "allowed_types": types},
                    "evidence": {"accepted": ["observed"], "weight": 0.5, "allowed_types": ["string"]},
                }
                code, score, details = self.grade({"uncertain": wrong, "evidence": "observed"}, expected=expected)
                self.assertEqual((code, score, details["schema_valid"]), (0, 0.5, True))
                self.assertEqual(details["fields"]["uncertain"]["status"], "incorrect")

    # Catches bool-as-int coercion introduced by adding union schema support.
    def test_explicit_integer_union_still_rejects_boolean(self):
        expected = {
            "uncertain": {"accepted": [None], "weight": 0.5, "allowed_types": ["integer", "null"]},
            "evidence": {"accepted": ["observed"], "weight": 0.5, "allowed_types": ["string"]},
        }
        code, score, details = self.grade({"uncertain": True, "evidence": "observed"}, expected=expected)
        self.assertEqual((code, score, details["schema_valid"]), (0, 0.0, False))

    # Catches an inconsistent declared schema that excludes its own gold value.
    def test_explicit_types_must_admit_each_accepted_value(self):
        expected = {"value": {"accepted": [None], "weight": 1, "allowed_types": ["string"]}}
        code, score, details = self.grade({"value": None}, expected=expected)
        self.assertEqual((code, score, details["error"]), (2, 0.0, "invalid_expected"))
        self.assertIn("accepted value", details["reason"])


if __name__ == "__main__":
    unittest.main()
