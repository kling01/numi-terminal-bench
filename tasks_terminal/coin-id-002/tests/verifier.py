#!/usr/bin/env python3
"""Offline exact-value JSON grader. Submitted content is never executed."""
import argparse
import json
import math
import os
import tempfile
import unicodedata
from pathlib import Path


MAX_ANSWER_BYTES = 1_048_576
ALLOWED_TYPE_NAMES = {"string", "integer", "number", "boolean", "array", "object", "null"}


def _unique_object(pairs):
    result = {}
    for key, value in pairs:
        if key in result:
            raise ValueError("duplicate JSON key")
        result[key] = value
    return result


def _reject_constant(value):
    raise ValueError("non-finite JSON number")


def _check_finite(value):
    if isinstance(value, float) and not math.isfinite(value):
        raise ValueError("non-finite JSON number")
    if isinstance(value, dict):
        for child in value.values():
            _check_finite(child)
    elif isinstance(value, list):
        for child in value:
            _check_finite(child)


def strict_json_loads(text):
    value = json.loads(text, object_pairs_hook=_unique_object, parse_constant=_reject_constant)
    _check_finite(value)
    return value


def json_type(value):
    if value is None:
        return "null"
    if isinstance(value, bool):
        return "boolean"
    if isinstance(value, (int, float)):
        return "number"
    if isinstance(value, str):
        return "string"
    if isinstance(value, list):
        return "array"
    if isinstance(value, dict):
        return "object"
    raise ValueError("unsupported JSON value")


def exact_equal(actual, accepted):
    if json_type(actual) != json_type(accepted):
        return False
    if isinstance(actual, str):
        return unicodedata.normalize("NFC", actual.strip()) == unicodedata.normalize("NFC", accepted.strip())
    if isinstance(actual, list):
        return len(actual) == len(accepted) and all(exact_equal(a, b) for a, b in zip(actual, accepted))
    if isinstance(actual, dict):
        return actual.keys() == accepted.keys() and all(exact_equal(actual[k], accepted[k]) for k in actual)
    return actual == accepted


def type_compatible(actual, accepted):
    """Check observed types; absent values remain incorrect, not coerced."""
    if json_type(actual) != json_type(accepted):
        return False
    if isinstance(actual, dict):
        return not (actual.keys() - accepted.keys()) and all(type_compatible(v, accepted[k]) for k, v in actual.items())
    if isinstance(actual, list):
        return all(type_compatible(a, b) for a, b in zip(actual, accepted))
    return True


def matches_declared_type(value, type_name):
    if type_name == "integer":
        return type(value) is int
    return json_type(value) == type_name


def validate_expected(expected):
    if not isinstance(expected, dict) or not expected:
        raise ValueError("expected must be a nonempty object of field rules")
    weights = []
    for key, rule in expected.items():
        if not isinstance(key, str) or not key or not isinstance(rule, dict):
            raise ValueError("invalid expected field")
        if not {"accepted", "weight"}.issubset(rule) or set(rule) - {"accepted", "weight", "allowed_types"}:
            raise ValueError("field rules require accepted and weight, with optional allowed_types")
        if not isinstance(rule["accepted"], list) or not rule["accepted"]:
            raise ValueError("accepted must be a nonempty list")
        declared_types = rule.get("allowed_types")
        if "allowed_types" in rule:
            if (not isinstance(declared_types, list) or not declared_types
                    or any(not isinstance(name, str) or name not in ALLOWED_TYPE_NAMES for name in declared_types)):
                raise ValueError("allowed_types must be a nonempty list of supported JSON types")
        weight = rule["weight"]
        if isinstance(weight, bool) or not isinstance(weight, (int, float)) or not math.isfinite(weight) or weight <= 0:
            raise ValueError("weights must be positive finite numbers")
        for accepted in rule["accepted"]:
            _check_finite(accepted)
            json_type(accepted)
            if declared_types is not None and not any(matches_declared_type(accepted, name) for name in declared_types):
                raise ValueError("accepted value is excluded by allowed_types")
        weights.append(weight)
    if not math.isclose(math.fsum(weights), 1.0, rel_tol=0, abs_tol=1e-12):
        raise ValueError("field weights must sum to one")
    return expected


def grade_answer(expected, answer):
    validate_expected(expected)
    if not isinstance(answer, dict):
        return {"reward": 0.0, "schema_valid": False, "error": "answer_must_be_object", "fields": {}}
    unknown = sorted(answer.keys() - expected.keys())
    if unknown:
        return {"reward": 0.0, "schema_valid": False, "error": "unknown_fields", "unknown_fields": unknown, "fields": {}}
    wrong_types = []
    for key, value in answer.items():
        rule = expected[key]
        if "allowed_types" in rule:
            valid_type = any(matches_declared_type(value, name) for name in rule["allowed_types"])
        else:
            valid_type = any(type_compatible(value, candidate) for candidate in rule["accepted"])
        if not valid_type:
            wrong_types.append(key)
    if wrong_types:
        return {"reward": 0.0, "schema_valid": False, "error": "wrong_type", "invalid_fields": wrong_types, "fields": {}}
    fields = {}
    earned = []
    for key, rule in expected.items():
        matched = key in answer and any(exact_equal(answer[key], candidate) for candidate in rule["accepted"])
        score = float(rule["weight"]) if matched else 0.0
        fields[key] = {"status": "correct" if matched else ("missing" if key not in answer else "incorrect"), "score": score}
        earned.append(score)
    all_correct = all(field["status"] == "correct" for field in fields.values())
    reward = 1.0 if all_correct else min(math.fsum(earned), math.nextafter(1.0, 0.0))
    return {"reward": reward, "schema_valid": True, "fields": fields}


def _atomic_text(path, text):
    path.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.NamedTemporaryFile(mode="w", encoding="utf-8", dir=str(path.parent), delete=False) as stream:
        temporary = stream.name
        stream.write(text)
    os.replace(temporary, path)


def write_result(directory, result):
    directory = Path(directory)
    _atomic_text(directory / "details.json", json.dumps(result, ensure_ascii=False, indent=2, allow_nan=False) + "\n")
    _atomic_text(directory / "reward.txt", repr(result["reward"]) + "\n")


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--expected", type=Path, required=True)
    parser.add_argument("--answer", type=Path, required=True)
    parser.add_argument("--out", type=Path, default=Path("/logs/verifier"))
    args = parser.parse_args(argv)
    try:
        expected = validate_expected(strict_json_loads(args.expected.read_text(encoding="utf-8")))
    except (OSError, ValueError, TypeError, RecursionError) as error:
        write_result(args.out, {"reward": 0.0, "schema_valid": False, "error": "invalid_expected", "reason": str(error), "fields": {}})
        return 2
    try:
        if args.answer.is_symlink() or not args.answer.is_file():
            raise ValueError("answer is missing or not a regular file")
        with args.answer.open("rb") as stream:
            raw = stream.read(MAX_ANSWER_BYTES + 1)
        if len(raw) > MAX_ANSWER_BYTES:
            raise ValueError("answer exceeds size limit")
        answer = strict_json_loads(raw.decode("utf-8"))
        result = grade_answer(expected, answer)
    except (OSError, ValueError, TypeError, RecursionError) as error:
        result = {"reward": 0.0, "schema_valid": False, "error": "invalid_answer", "reason": str(error), "fields": {}}
    write_result(args.out, result)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
