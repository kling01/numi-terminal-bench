#!/usr/bin/env python3
"""Two explicitly authorized, non-scientific Responses API connectivity probes."""
from __future__ import annotations

import argparse
import hashlib
import json
import os
from pathlib import Path
import signal
import stat
import time
from datetime import datetime, timezone
import urllib.error
import urllib.request

MODELS = ("gpt-5.4-mini", "gpt-6.2-sol")
BASE_URL = "https://codex.sidereus-ai.com"
ENDPOINT = BASE_URL + "/v1/responses"
CONFIG = Path.home() / ".config/guwanbench/sidereus.json"
OUT = Path(__file__).resolve().parents[1] / "reports/api_smoke"
TASK_ID = "TSK-20261204-320"
PROMPT = ('Return only this JSON object, without markdown or extra fields: '
          '{"status":"ok","task":"connection_smoke"}')


def utc_now():
    return datetime.now(timezone.utc).isoformat()


def prepare_request(model):
    if model not in MODELS:
        raise ValueError("Model is outside the two-request authorization")
    return {"model": model,
            "instructions": "This is a short API connectivity and JSON format test.",
            "input": [{"role": "user", "content": [{"type": "input_text", "text": PROMPT}]}],
            "max_output_tokens": 256, "stream": False, "store": False}


def payload_hash(payload):
    return hashlib.sha256(json.dumps(payload, sort_keys=True, ensure_ascii=False,
                                     separators=(",", ":")).encode()).hexdigest()


def save_record(path, value, secret=""):
    """Atomic JSON persistence; credential echo is removed before writing.

    The temp-file/fsync/replace pattern is adapted from the existing Harness
    api_route_probe atomic_json helper for standalone repository use.
    """
    def clean(obj):
        if isinstance(obj, str):
            return obj.replace(secret, "[REDACTED]") if secret else obj
        if isinstance(obj, list):
            return [clean(x) for x in obj]
        if isinstance(obj, dict):
            return {k: "[REDACTED]" if k.lower() in ("authorization", "api_key") else clean(v)
                    for k, v in obj.items()}
        return obj
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    temp = path.with_name(f".{path.name}.tmp.{os.getpid()}")
    with temp.open("w", encoding="utf-8") as handle:
        json.dump(clean(value), handle, ensure_ascii=False, indent=2, sort_keys=True)
        handle.write("\n")
        handle.flush()
        os.fsync(handle.fileno())
    os.replace(temp, path)


def inspect_response(body, requested_model):
    texts = []
    for item in body.get("output", []):
        for part in item.get("content", []):
            if part.get("type") == "output_text":
                texts.append(part.get("text", ""))
    text = "".join(texts)
    try:
        parsed = json.loads(text)
    except (ValueError, TypeError):
        parsed = None
    return {"model_requested": requested_model, "model_returned": body.get("model"),
            "model_match": body.get("model") == requested_model,
            "provider_status": body.get("status"), "output_text": text,
            "parsed_output": parsed,
            "structured_output_ok": parsed == {"status": "ok", "task": "connection_smoke"},
            "usage": body.get("usage"), "claim_eligible": False}


def load_config():
    if stat.S_IMODE(CONFIG.stat().st_mode) != 0o600:
        raise ValueError("Credential file must have mode 0600")
    config = json.loads(CONFIG.read_text())
    if config.get("base_url", "").rstrip("/") != BASE_URL:
        raise ValueError("Configured base_url differs from authorized provider")
    if not isinstance(config.get("api_key"), str) or not config["api_key"].strip():
        raise ValueError("Credential is missing")
    return config


def check_and_freeze():
    config = load_config()
    catalog = json.loads((CONFIG.parent / "models.json").read_text())
    data = catalog.get("data", {})
    rows = data.get("data", []) if isinstance(data, dict) else data
    ids = [row["id"] for row in rows]
    if not all(model in ids for model in MODELS):
        raise ValueError("Requested models are absent from the recorded model inventory")
    requests = [{"request_id": "responses__" + m, "endpoint": ENDPOINT,
                 "model_requested": m, "payload": prepare_request(m),
                 "payload_sha256": payload_hash(prepare_request(m))} for m in MODELS]
    manifest_path = OUT / "REQUEST_MANIFEST.json"
    if manifest_path.exists():
        if json.loads(manifest_path.read_text())["requests"] != requests:
            raise ValueError("Frozen request manifest does not match current payloads")
    else:
        save_record(manifest_path, {"task_id": TASK_ID, "created_at": utc_now(),
                    "request_count": 2, "max_generation_attempts": 2,
                    "max_output_tokens_per_request": 256, "timeout_seconds": 40,
                    "retry_count": 0, "launch_target_concurrency": 1,
                    "fallback": False, "claim_eligible": False, "requests": requests})
    receipt = {"status": "TASK_SCOPED_MACHINE_CHECK_PASSED", "checked_at": utc_now(),
               "task_id": TASK_ID, "credential_mode": "0600", "catalog_model_count": len(ids),
               "endpoint": ENDPOINT, "models": list(MODELS), "request_count": len(requests),
               "output_limit": 256, "timeout_seconds": 40, "retry_count": 0,
               "fixture_tests_required": True, "harness_ready_receipt": False,
               "model_download": False, "fallback": False, "evaluation_accessed": False,
               "claim_eligible": False}
    save_record(OUT / "MACHINE_CHECK.json", receipt, config["api_key"])
    return receipt


class NoRedirect(urllib.request.HTTPRedirectHandler):
    def redirect_request(self, req, fp, code, msg, headers, newurl):
        return None


def run_one(model):
    config = load_config()
    secret = config["api_key"]
    manifest = json.loads((OUT / "REQUEST_MANIFEST.json").read_text())
    request = next(r for r in manifest["requests"] if r["model_requested"] == model)
    payload = prepare_request(model)
    if request["payload"] != payload or request["payload_sha256"] != payload_hash(payload):
        raise ValueError("Request drift detected before dispatch")
    if request["endpoint"] != ENDPOINT or not (OUT / "MACHINE_CHECK.json").is_file():
        raise ValueError("Missing task-scoped machine check or endpoint mismatch")
    folder = OUT / "attempts" / model
    folder.mkdir(parents=True, exist_ok=True)
    # A durable exclusive marker prevents accidental duplicate billing after interruption.
    with (folder / "DISPATCH_RESERVED.json").open("x") as handle:
        json.dump({"request_id": request["request_id"], "reserved_at": utc_now()}, handle)
        handle.flush()
        os.fsync(handle.fileno())
    save_record(folder / "request.json", request)
    record = {"task_id": TASK_ID, "request_id": request["request_id"],
              "endpoint": ENDPOINT, "provider": "sidereus_user_authorized",
              "model_requested": model, "model_returned": None, "usage": None,
              "started_at": utc_now(), "attempt_count": 1, "http_status": None,
              "actual_peak_inflight": 1, "claim_eligible": False,
              "cost": {"amount": None, "currency": None, "status": "unknown"},
              "fallback": False, "model_download": False, "billing_ambiguous": False}
    req = urllib.request.Request(ENDPOINT, method="POST",
            data=json.dumps(payload, ensure_ascii=False).encode(),
            headers={"Authorization": "Bearer " + secret, "Content-Type": "application/json",
                     "Accept": "application/json", "User-Agent": "NumisBench-connection-smoke/0.1"})
    def deadline(signum, frame):
        raise TimeoutError("40-second wall-clock request deadline reached")
    previous = signal.signal(signal.SIGALRM, deadline)
    started = time.monotonic()
    raw = b""
    try:
        signal.alarm(40)
        try:
            response = urllib.request.build_opener(NoRedirect()).open(req, timeout=40)
        except urllib.error.HTTPError as exc:
            response = exc
        with response:
            record["http_status"] = response.code
            record["response_headers"] = {k: v for k, v in response.headers.items()
                                           if k.lower() in ("content-type", "x-request-id", "request-id")}
            raw = response.read()
        record["raw_response"] = raw.decode("utf-8", "replace")
        try:
            body = json.loads(record["raw_response"])
            record["response_json"] = body
            if isinstance(body, dict):
                record.update(inspect_response(body, model))
        except ValueError as exc:
            record["response_parse_error"] = str(exc)
        record["http_ok"] = 200 <= record["http_status"] < 300
    except Exception as exc:
        record["transport_error"] = type(exc).__name__ + ": " + str(exc)
        record["http_ok"] = False
        record["billing_ambiguous"] = True
    finally:
        signal.alarm(0)
        signal.signal(signal.SIGALRM, previous)
        record["elapsed_seconds"] = round(time.monotonic() - started, 3)
        record["finished_at"] = utc_now()
        record["credential_echo_redacted"] = secret in record.get("raw_response", "")
        save_record(folder / "response.json", record, secret)
    return {k: record.get(k) for k in ("model_requested", "model_returned", "http_status",
            "http_ok", "structured_output_ok", "model_match", "usage", "elapsed_seconds",
            "transport_error", "claim_eligible")}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    group = parser.add_mutually_exclusive_group(required=True)
    group.add_argument("--check", action="store_true", help="No network: freeze the two requests")
    group.add_argument("--model", choices=MODELS, help="Send this model's one authorized attempt")
    args = parser.parse_args()
    print(json.dumps(check_and_freeze() if args.check else run_one(args.model), ensure_ascii=False))


if __name__ == "__main__":
    main()
