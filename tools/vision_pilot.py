#!/usr/bin/env python3
"""Frozen two-call direct-vision diagnostic; not a terminal-agent evaluation."""
from __future__ import annotations

import argparse
import base64
import hashlib
import json
import os
from pathlib import Path
import signal
import time
import urllib.error
import urllib.request

from api_smoke import ENDPOINT, NoRedirect, load_config, payload_hash, save_record, utc_now
from verifier import grade_answer, strict_json_loads

ROOT = Path(__file__).resolve().parents[1]
TASK_ID = "TSK-20261204-321"
TASKS = ("coin-reading-001", "coin-reading-002")
MODEL = "gpt-6.2-sol"
OUT = ROOT / "reports/vision_pilot" / TASK_ID
TIMEOUT = 60
ARM = ("This is a direct-image baseline adaptation of a terminal task. Attached images "
       "correspond to the stated input filenames. Do not create files or use external tools. "
       "Return the requested answer.json contents as your sole response, without Markdown.")


def sha256(data):
    return hashlib.sha256(data).hexdigest()


def prepare_request(task):
    if task not in TASKS:
        raise ValueError("Task is outside the two-call ancient-coin authorization")
    task_root = ROOT / "tasks" / task
    instruction = (task_root / "instruction.md").read_text()
    path = task_root / "environment/assets/specimen_a.jpg"
    raw = path.read_bytes()
    public_name = "/app/assets/specimen_a.jpg"
    payload = {"model": MODEL, "instructions": ARM,
        "input": [{"role": "user", "content": [
            {"type": "input_text", "text": instruction},
            {"type": "input_text", "text": "Image for " + public_name},
            {"type": "input_image", "image_url": "data:image/jpeg;base64," + base64.b64encode(raw).decode()}]}],
        "max_output_tokens": 1024, "stream": False, "store": False}
    manifest = {"request_id": TASK_ID + "__" + task, "benchmark_task": task,
        "endpoint": ENDPOINT, "model_requested": MODEL,
        "instruction": instruction, "arm_instruction": ARM,
        "instruction_sha256": sha256(instruction.encode()),
        "payload_sha256": payload_hash(payload),
        "images": [{"public_name": public_name, "sha256": sha256(raw), "bytes": len(raw)}],
        "grader_sha256": sha256((ROOT / "tools/verifier.py").read_bytes()),
        "expected_sha256": sha256((task_root / "tests/expected.json").read_bytes())}
    return payload, manifest


def grade_text(task, text):
    expected = strict_json_loads((ROOT / "tasks" / task / "tests/expected.json").read_text())
    try:
        return grade_answer(expected, strict_json_loads(text))
    except (ValueError, TypeError, RecursionError) as exc:
        return {"reward": 0.0, "schema_valid": False, "error": "invalid_answer", "reason": str(exc), "fields": {}}


def inspect_response(body, task):
    parts = [part for item in body.get("output", []) for part in item.get("content", [])]
    text = "".join(part.get("text", "") for part in parts if part.get("type") == "output_text")
    refused = any(part.get("type") == "refusal" for part in parts)
    matched = body.get("model") == MODEL
    complete = body.get("status") == "completed"
    grade = grade_text(task, text)
    return {"output_text": text, "model_returned": body.get("model"), "model_match": matched,
        "provider_status": body.get("status"), "usage": body.get("usage"), "refusal": refused,
        "grade": grade, "diagnostic_score_eligible": matched and complete and not refused,
        "claim_eligible": False}


def reserve_dispatch(folder, request_id, digest):
    folder.mkdir(parents=True, exist_ok=True)
    with (folder / "DISPATCH_RESERVED.json").open("x") as handle:
        json.dump({"request_id": request_id, "payload_sha256": digest, "reserved_at": utc_now()}, handle)
        handle.flush()
        os.fsync(handle.fileno())


def freeze():
    config = load_config()
    inventory = json.loads((Path.home() / ".config/guwanbench/models.json").read_text())
    data = inventory.get("data", {})
    rows = data.get("data", []) if isinstance(data, dict) else data
    if MODEL not in [row["id"] for row in rows]:
        raise ValueError("Model absent from saved provider inventory")
    requests = [prepare_request(task)[1] for task in TASKS]
    frozen = {"task_id": TASK_ID, "arm": "direct_vision_no_tools", "requests": requests,
        "request_count": 2, "max_generation_attempts": 2, "max_output_tokens_per_request": 1024,
        "timeout_seconds": TIMEOUT, "retry_count": 0, "launch_target_concurrency": 1,
        "model_download": False, "fallback": False, "claim_eligible": False}
    path = OUT / "REQUEST_MANIFEST.json"
    if path.exists() and json.loads(path.read_text()) != frozen:
        raise ValueError("Frozen manifest drift; create a successor instead")
    save_record(path, frozen, config["api_key"])
    check = {"status": "TASK_SCOPED_MACHINE_CHECK_PASSED", "task_id": TASK_ID,
        "checked_at": utc_now(), "request_count": 2, "unique_request_ids": True,
        "endpoint": ENDPOINT, "model": MODEL, "credential_mode": "0600",
        "harness_ready_receipt": False, "model_download": False, "fallback": False,
        "sealed_test_accessed": False, "claim_eligible": False,
        "scope": "Public development images only; no oracle or catalog text in model input"}
    save_record(OUT / "MACHINE_CHECK.json", check)
    return check


def run_one(task):
    config = load_config()
    secret = config["api_key"]
    payload, request = prepare_request(task)
    manifest = json.loads((OUT / "REQUEST_MANIFEST.json").read_text())
    if next(r for r in manifest["requests"] if r["benchmark_task"] == task) != request:
        raise ValueError("Input, grader or payload drift before dispatch")
    if not (OUT / "MACHINE_CHECK.json").is_file():
        raise ValueError("Missing deterministic check")
    if task == TASKS[1]:
        prior = json.loads((OUT / "attempts" / TASKS[0] / "response.json").read_text())
        if not prior.get("http_ok") or not prior.get("diagnostic_score_eligible"):
            raise ValueError("First vision call did not establish route compatibility; no second call")
    folder = OUT / "attempts" / task
    reserve_dispatch(folder, request["request_id"], request["payload_sha256"])
    save_record(folder / "request.json", request)
    record = {"task_id": TASK_ID, "benchmark_task": task, "request_id": request["request_id"],
        "provider": "sidereus_user_authorized", "endpoint": ENDPOINT,
        "arm": "direct_vision_no_tools", "model_requested": MODEL, "model_returned": None,
        "started_at": utc_now(), "attempt_count": 1, "http_status": None, "http_ok": False,
        "actual_peak_inflight": 1, "retry_count": 0, "fallback": False, "model_download": False,
        "cost": {"amount": None, "currency": None, "status": "unknown"},
        "diagnostic_score_eligible": False, "claim_eligible": False, "billing_ambiguous": False}
    req = urllib.request.Request(ENDPOINT, method="POST", data=json.dumps(payload, ensure_ascii=False).encode(),
        headers={"Authorization": "Bearer " + secret, "Content-Type": "application/json",
                 "Accept": "application/json", "User-Agent": "Numi-TB-vision-pilot/0.1"})
    def deadline(signum, frame):
        raise TimeoutError("60-second wall-clock request deadline reached")
    previous = signal.signal(signal.SIGALRM, deadline)
    started = time.monotonic()
    try:
        signal.alarm(TIMEOUT)
        try:
            response = urllib.request.build_opener(NoRedirect()).open(req, timeout=TIMEOUT)
        except urllib.error.HTTPError as exc:
            response = exc
        with response:
            record["http_status"] = response.code
            record["response_headers"] = {k: v for k, v in response.headers.items()
                if k.lower() in ("content-type", "x-request-id", "request-id")}
            record["raw_response"] = response.read().decode("utf-8", "replace")
        record["http_ok"] = 200 <= record["http_status"] < 300
        try:
            body = json.loads(record["raw_response"])
            record["response_json"] = body
            if isinstance(body, dict):
                record.update(inspect_response(body, task))
            record["diagnostic_score_eligible"] = record["http_ok"] and record["diagnostic_score_eligible"]
        except (ValueError, TypeError, AttributeError) as exc:
            record["response_parse_error"] = str(exc)
    except Exception as exc:
        record["transport_error"] = type(exc).__name__ + ": " + str(exc)
        record["billing_ambiguous"] = True
    finally:
        signal.alarm(0)
        signal.signal(signal.SIGALRM, previous)
        record["elapsed_seconds"] = round(time.monotonic() - started, 3)
        record["finished_at"] = utc_now()
        save_record(folder / "response.json", record, secret)
    return {key: record.get(key) for key in ("benchmark_task", "http_status", "model_requested",
        "model_returned", "provider_status", "output_text", "grade", "usage", "elapsed_seconds",
        "transport_error", "diagnostic_score_eligible", "claim_eligible")}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    group = parser.add_mutually_exclusive_group(required=True)
    group.add_argument("--check", action="store_true")
    group.add_argument("--task", choices=TASKS)
    args = parser.parse_args()
    print(json.dumps(freeze() if args.check else run_one(args.task), ensure_ascii=False))


if __name__ == "__main__":
    main()
