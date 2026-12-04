#!/usr/bin/env python3
"""Independent, read-only recomputation of Numi terminal trial artifacts."""
import argparse
import collections
import json
import math
from pathlib import Path
import unicodedata
from datetime import datetime


def unique(pairs):
    d = {}
    for k, v in pairs:
        if k in d:
            raise ValueError("duplicate key")
        d[k] = v
    return d


def bad_constant(x):
    raise ValueError("nonfinite number")


def finite(x):
    if isinstance(x, float) and not math.isfinite(x):
        raise ValueError("nonfinite number")
    if isinstance(x, dict):
        for v in x.values():
            finite(v)
    if isinstance(x, list):
        for v in x:
            finite(v)


def answer_score(path, accepted):
    if not path.is_file() or path.is_symlink():
        return 0.0, False, None, "missing_or_nonregular"
    try:
        raw = path.read_bytes()
        if len(raw) > 1048576:
            raise ValueError("oversize")
        answer = json.loads(raw.decode("utf-8"), object_pairs_hook=unique, parse_constant=bad_constant)
        finite(answer)
        if not isinstance(answer, dict) or set(answer) - {"coin_type"}:
            return 0.0, False, answer, "schema_invalid"
        if "coin_type" not in answer:
            return 0.0, True, answer, "missing_field"
        if not isinstance(answer["coin_type"], str):
            return 0.0, False, answer, "wrong_type"
        normalize = lambda s: unicodedata.normalize("NFC", s.strip())
        correct = normalize(answer["coin_type"]) in {normalize(x) for x in accepted}
        outcome = "correct" if correct else ("abstention" if normalize(answer["coin_type"]) == "unknown" else "exact_alias_miss")
        return float(correct), True, answer, outcome
    except (OSError, ValueError, UnicodeError, RecursionError) as e:
        return 0.0, False, None, type(e).__name__


def main():
    p = argparse.ArgumentParser()
    p.add_argument("--job", action="append", required=True, type=Path)
    p.add_argument("--spec", required=True, type=Path)
    p.add_argument("--out", required=True, type=Path)
    args = p.parse_args()
    spec = json.loads(args.spec.read_text())
    tasks = {x["id"]: x for x in spec["tasks"]}
    records = []
    issues = []
    for job in args.job:
        for result_path in sorted(job.glob("*/result.json")):
            trial = result_path.parent
            result = json.loads(result_path.read_text())
            task = result.get("task_name")
            if task not in tasks:
                issues.append({"issue": "unexpected_task", "trial": str(trial), "task": task})
                continue
            runpath = trial / "agent/run_summary.json"
            run = json.loads(runpath.read_text()) if runpath.exists() else {}
            cfgpath = trial / "agent/agent_config.json"
            cfg = json.loads(cfgpath.read_text()) if cfgpath.exists() else {}
            agent = result.get("agent_info") or {}
            model = run.get("model_requested") or cfg.get("model_requested") or (agent.get("model_info") or {}).get("name")
            provider = run.get("provider") or cfg.get("provider") or "unknown"
            score, valid, answer, outcome = answer_score(trial / "artifacts/app/output/answer.json", tasks[task]["expected"]["coin_type"]["accepted"])
            vr = result.get("verifier_result") or {}
            official = (vr.get("rewards") or {}).get("reward")
            if official is not None and official != score:
                issues.append({"issue": "reward_mismatch", "trial": str(trial), "independent": score, "official": official})
            request_rows = []
            total = inputs = outputs = 0
            for rp in sorted((trial / "agent/requests").glob("*/response.json")):
                response = json.loads(rp.read_text())
                body = response.get("response_json")
                body = body if isinstance(body, dict) else {}
                usage = body.get("usage") or {}
                returned = body.get("model")
                http_ok = isinstance(response.get("http_status"), int) and 200 <= response["http_status"] < 300
                request_rows.append({"attempt": response.get("attempt"), "http_status": response.get("http_status"), "http_dispatch_started": response.get("http_dispatch_started"), "returned_model": returned, "model_match": returned == model if http_ok else None, "usage": usage, "started_at": response.get("started_at"), "dispatched_at": response.get("dispatched_at"), "finished_at": response.get("finished_at"), "transport_error": response.get("transport_error")})
                if http_ok and returned == model and isinstance(usage, dict):
                    inp = usage.get("input_tokens", usage.get("prompt_tokens", 0))
                    out = usage.get("output_tokens", usage.get("completion_tokens", 0))
                    tok = usage.get("total_tokens", inp + out)
                    if all(isinstance(x, int) and x >= 0 for x in [inp, out, tok]):
                        inputs += inp; outputs += out; total += tok
            if run and run.get("total_tokens") != total:
                issues.append({"issue": "usage_mismatch", "trial": str(trial), "independent": total, "official": run.get("total_tokens")})
            if run and run.get("api_attempts") != len(request_rows):
                issues.append({"issue": "attempt_count_mismatch", "trial": str(trial), "independent": len(request_rows), "official": run.get("api_attempts")})
            reservations = len(list((trial / "agent/requests").glob("*/DISPATCH_RESERVED.json")))
            dispatches = sum(x["http_dispatch_started"] is True for x in request_rows)
            if reservations != len(request_rows):
                issues.append({"issue": "reservation_response_count_mismatch", "trial": str(trial), "reservations": reservations, "responses": len(request_rows)})
            if run and run.get("http_dispatches") != dispatches:
                issues.append({"issue": "dispatch_count_mismatch", "trial": str(trial), "independent": dispatches, "official": run.get("http_dispatches")})
            tracepath = trial / "agent/tool_trace.json"
            trace = json.loads(tracepath.read_text()) if tracepath.exists() else []
            model_mismatch = any(x["model_match"] is False for x in request_rows)
            records.append({"task_id": task, "model": model, "provider": provider, "trial": str(trial), "score": score, "official_score": official, "schema_valid": valid, "answer": answer, "answer_outcome": outcome, "agent_status": run.get("status"), "exception": result.get("exception_info"), "separate_verifier": result.get("verifier_environment_mode") == "separate", "image_views": sum(x.get("tool") == "view_image" and x.get("status") == "ok" for x in trace), "shell_calls": sum(x.get("tool") == "shell" for x in trace), "attempts": len(request_rows), "dispatch_reservations": reservations, "http_dispatches": dispatches, "input_tokens": inputs, "output_tokens": outputs, "total_tokens": total, "model_mismatch": model_mismatch, "responses": request_rows})
    if not records:
        issues.append({"issue": "no_trial_records"})
    grouped = collections.defaultdict(list)
    for x in records:
        grouped[(x["provider"], x["model"])].append(x)
    board = []
    for (provider, model), rows in sorted(grouped.items()):
        counts = collections.Counter(x["task_id"] for x in rows)
        duplicate = [k for k, v in counts.items() if v > 1]
        if duplicate:
            issues.append({"issue": "duplicate_model_task", "provider": provider, "model": model, "tasks": duplicate})
        board.append({"provider": provider, "model": model, "planned_tasks": len(tasks), "recorded_trials": len(rows), "covered_tasks": len(counts), "missing_tasks": sorted(set(tasks) - set(counts)), "correct": sum(x["score"] for x in rows), "rate_over_planned": sum(x["score"] for x in rows) / len(tasks), "valid_answer_files": sum(x["schema_valid"] and x["answer"] is not None and "coin_type" in x["answer"] for x in rows), "status_counts": dict(collections.Counter(str(x["agent_status"]) for x in rows)), "exception_trials": sum(bool(x["exception"]) for x in rows), "model_mismatch_trials": sum(x["model_mismatch"] for x in rows), "total_tokens": sum(x["total_tokens"] for x in rows), "api_attempts": sum(x["attempts"] for x in rows), "http_dispatches": sum(x["http_dispatches"] for x in rows), "dispatch_reservations": sum(x["dispatch_reservations"] for x in rows)})
    events = []
    for row in records:
        for response in row["responses"]:
            if response.get("http_dispatch_started") and response.get("dispatched_at") and response.get("finished_at"):
                events.append((datetime.fromisoformat(response["dispatched_at"]), 1))
                events.append((datetime.fromisoformat(response["finished_at"]), -1))
    active = peak = 0
    for _, delta in sorted(events):
        active += delta
        peak = max(peak, active)
    data = {"observed_peak_http_intervals": peak, "status": "PASS_RECOMPUTATION" if not issues else "FAIL_RECOMPUTATION", "scope": "artifact and strict-score arithmetic only; scientific label quality and model identity behind provider not certified", "issues": issues, "models": board, "trials": records}
    args.out.parent.mkdir(parents=True, exist_ok=True)
    args.out.write_text(json.dumps(data, ensure_ascii=False, indent=2) + "\n")
    print(json.dumps({"status": data["status"], "issues": issues, "models": board}, ensure_ascii=False))


if __name__ == "__main__":
    main()
