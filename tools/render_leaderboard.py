#!/usr/bin/env python3
"""Publish a whitelist export and figures from independently recomputed trial data.

No API calls, model judgments, image downloads, or changes to grading occur here.
Usage: python3 tools/render_leaderboard.py --audit path/to/FINAL_RECOMPUTE.json
"""
import argparse
import hashlib
import json
from pathlib import Path
import re


def write_json(path, value):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(value, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--audit", required=True, type=Path)
    args = parser.parse_args()
    root = Path(__file__).resolve().parents[1]
    audit = json.loads(args.audit.read_text())
    if audit.get("status") != "PASS_RECOMPUTATION" or audit.get("issues"):
        raise ValueError("Independent recomputation has not passed")
    tasks = json.loads((root / "data/terminal_task_specs.json").read_text())["tasks"]
    task_map = {x["id"]: x for x in tasks}
    expected_ids = set(task_map)
    models = sorted(audit["models"], key=lambda x: (-x["correct"], x["model"]))
    for model in models:
        rows = [x for x in audit["trials"] if (x["provider"], x["model"]) == (model["provider"], model["model"])]
        if len(rows) != len(tasks) or {x["task_id"] for x in rows} != expected_ids:
            raise ValueError("Only complete, unique per-model task coverage can be published")
        if any(x["model_mismatch"] for x in rows):
            raise ValueError("Unresolved returned-model mismatch")
    fields = ["task_id", "model", "provider", "score", "official_score", "schema_valid", "answer", "answer_outcome", "agent_status", "separate_verifier", "image_views", "shell_calls", "attempts", "input_tokens", "output_tokens", "total_tokens", "model_mismatch"]
    trials = []
    for row in audit["trials"]:
        out = {key: row.get(key) for key in fields}
        out["trial_id"] = Path(row["trial"]).name
        out["exception_type"] = (row.get("exception") or {}).get("exception_type")
        out["responses"] = [{**{k: v for k, v in x.items() if k in {"attempt", "http_status", "returned_model", "model_match", "usage"}}, "transport_error_present": bool(x.get("transport_error"))} for x in row["responses"]]
        trials.append(out)
    data = {
        "version": "0.3.0", "date": "2026-12-04",
        "metric": "Open-internet terminal-agent exact-alias task success",
        "sample_status": "23 selected public development specimens; labels not independently expert-adjudicated",
        "agent": "NumiVisionTerminalAgent on Harbor 0.27.0; custom scaffold, not native Codex or Terminus2",
        "adapter_sha256": hashlib.sha256((root / "tools/numi_terminal_agent.py").read_bytes()).hexdigest(),
        "spec_sha256": hashlib.sha256((root / "data/terminal_task_specs.json").read_bytes()).hexdigest(),
        "independent_audit_sha256": hashlib.sha256(args.audit.read_bytes()).hexdigest(),
        "budget": {"attempts_per_specimen": 1, "max_http_dispatches_including_retries": 6, "max_output_tokens_per_request": 2048, "reported_total_token_stop_threshold": 20000, "agent_loop_seconds": 180, "harbor_agent_timeout_seconds": 185},
        "models": models, "trials": trials,
        "observed_peak_http_intervals": audit.get("observed_peak_http_intervals"),
        "http_status_counts": {str(status): sum(response.get("http_status") == status for row in audit["trials"] for response in row["responses"]) for status in sorted({response.get("http_status") for row in audit["trials"] for response in row["responses"]}, key=str)},
        "transport_error_dispatches": sum(bool(response.get("transport_error")) for row in audit["trials"] for response in row["responses"]),
        "limits": ["Provider-reported model IDs, underlying model identity not independently verified", "Exact-alias misses can include acceptable unlisted synonyms", "No repeat-run uncertainty or population ranking claim", "Public images and gold are not a sealed test", "No authenticity evaluation was run"],
    }
    target = root / "data/terminal_results.json"
    write_json(target, data)
    tool_events = []
    for row in audit["trials"]:
        trace_path = Path(row["trial"]) / "agent/tool_trace.json"
        trace = json.loads(trace_path.read_text()) if trace_path.exists() else []
        events = []
        for event in trace:
            # Publish tool requests and original-image hashes, never image bytes,
            # model reasoning, retrieved webpage bodies, or shell output.
            exported = {k: v for k, v in event.items() if k in {"step", "api_attempt", "tool", "arguments", "status", "image"}}
            if event.get("tool") == "shell":
                try:
                    result = json.loads(event.get("output", ""))
                    if isinstance(result, dict) and isinstance(result.get("return_code"), int):
                        exported["shell_return_code"] = result["return_code"]
                        combined = str(result.get("stdout", "")) + "\n" + str(result.get("stderr", ""))
                        patterns = {
                            "missing_command:curl": r"curl: (?:command )?not found",
                            "missing_command:file": r"file: (?:command )?not found",
                            "missing_command:convert": r"convert: (?:command )?not found",
                            "missing_module:PIL": r"No module named ['\"]PIL['\"]",
                            "missing_module:cv2": r"No module named ['\"]cv2['\"]",
                        }
                        exported["output_diagnostic_markers"] = [name for name, pattern in patterns.items() if re.search(pattern, combined)]
                except (ValueError, TypeError):
                    pass
            events.append(exported)
        tool_events.append({"task_id": row["task_id"], "model": row["model"], "trial_id": Path(row["trial"]).name, "events": events})
    write_json(root / "data/terminal_tool_events.json", {"export_policy": "Tool requests/status and image metadata only; reasoning, image bytes and tool output omitted", "trials": tool_events})

    annotations = {x["task_id"]: x for x in json.loads((root / "data/IDENTITY_ANNOTATIONS.json").read_text())["annotations"]}
    lines = ["# Terminal-agent pilot · 4 December 2026", "", "The primary metric is exact-alias task success under the stated open-internet terminal protocol. Each model ran once on all 23 specimens. Counts below describe this selected development set; they are not estimates of general model quality.", "", "![Pilot scores and all task outcomes](../assets/figures/terminal_leaderboard.png)", "", "| Provider-reported model | Correct / 23 | Task success | Valid answer files | HTTP dispatches | Reported tokens |", "|---|---:|---:|---:|---:|---:|"]
    for m in models:
        lines.append(f"| `{m['model']}` | {int(m['correct'])}/23 | {m['rate_over_planned']:.1%} | {m['valid_answer_files']}/23 | {m['http_dispatches']} | {m['total_tokens']:,} |")
    lines += ["", "Both routes were served by Sidereus. The same custom Harbor agent used `shell`, `view_image`, and `finish`. Images entered the model context only after a `view_image` call; the agent had to write the answer file itself. The separate verifier scored the saved file. A budget stop can still have a correct saved answer.", "", "See [protocol and reproduction](TERMINAL_EVALUATION.md), [machine-readable results](../data/terminal_results.json), and [all questions, source links and accepted answers](TASK_CATALOG.md). Historical native-Codex and direct-image probes used different conditions and are excluded.", "", "## All 23 task outcomes", "", "`1` means a frozen accepted name; `0` means no credit under the exact contract. The submitted strings below are retained, including `unknown` and potentially acceptable unlisted names.", "", "| Task | Source label | " + " | ".join("`" + m["model"] + "`" for m in models) + " |", "|---|---|" + "---|" * len(models)]
    index = {(x["task_id"], x["model"]): x for x in trials}
    for task in tasks:
        tid = task["id"]
        cells = []
        for model in models:
            row = index[(tid, model["model"])]
            answer = row["answer"]
            name = answer.get("coin_type", "missing field") if isinstance(answer, dict) else "no valid answer file"
            name = str(name).replace("|", "\\|").replace("\n", " ")
            cells.append(f"**{int(row['score'])}** · {name}")
        label = task["oracle_answer"]["coin_type"]
        source = annotations[tid]["source_url"]
        lines.append(f"| {tid} | [{label}]({source}) | " + " | ".join(cells) + " |")
    lines += ["", "## Stops and availability", ""]
    for m in models:
        stops = ", ".join(f"`{k}`: {v}" for k, v in m["status_counts"].items())
        lines.append(f"- `{m['model']}`: {stops}; Harbor exceptions: {m['exception_trials']}.")
    dispatches = sum(m["http_dispatches"] for m in models)
    http_200 = data["http_status_counts"].get("200", 0)
    transport_errors = data["transport_error_dispatches"]
    zeros = sum(x["score"] == 0 for x in trials)
    missing = sum(x["answer_outcome"] == "missing_or_nonregular" for x in trials)
    alias_misses = sum(x["answer_outcome"] == "exact_alias_miss" for x in trials)
    lines += ["", f"Of {dispatches} actual HTTP dispatches, {http_200} returned HTTP 200 and {transport_errors} ended with transport errors. Failed dispatches consumed the same six-request budget. Reported usage covers returned responses; token usage or charges for an interrupted request are unknown.", "", f"Of {zeros} zero-credit outcomes, {missing} had no regular answer file and {alias_misses} submitted a name outside the frozen aliases. This separates file-delivery failure from name mismatch; it does not identify the cause of either. The slim container does not preinstall Pillow, OpenCV, ImageMagick, curl or the file command. Missing-tool markers were observed in the traces; co-occurrence with failure does not prove causation."]
    lines += ["", "Before the remaining 22 specimens could run, an initial batch of44 environment setups timed out with **zero model dispatches**. All 44 infrastructure records were retained. The recovery used the same frozen task/model inputs with a host-side capacity of2 for environment setup and verification; queue time was outside the model timeout. Final scores combine the first transport task with the recovery batch. No model answer was rerun or replaced.", "", "Other candidates were unavailable before the main run: `gpt-5.4-mini` returned HTTP 400 (`model_not_found`); SiliconFlow's `Qwen/Qwen3-VL-8B-Instruct` and `Qwen/Qwen3-VL-32B-Instruct` returned HTTP 402 (insufficient balance). The discovered OpenRouter key had no remaining key allowance, so no inference was attempted there. These are availability outcomes, not zero recognition scores.", "", "A separate `deepseek-flash` text probe was truncated. A second, explicitly versioned standalone text request completed a short methodological critique. Both attempts are retained in [provider status](../data/terminal_provider_status.json); the [auxiliary suggestions](DEEPSEEK_AUXILIARY.md) provide no vision or benchmark score.", "", "Reported tokens are provider-returned usage, including cumulative context across calls; they are not unique task tokens or a currency invoice. Missing provider billing information is not imputed. The 20,000-token condition is a post-response stop threshold, so the final response may exceed it.", ""]
    (root / "docs/LEADERBOARD.md").write_text("\n".join(lines), encoding="utf-8")
    readme_path = root / "README.md"
    readme = readme_path.read_text()
    start, end = "<!-- LEADERBOARD:START -->", "<!-- LEADERBOARD:END -->"
    if readme.count(start) != 1 or readme.count(end) != 1:
        raise ValueError("README leaderboard insertion markers missing or duplicated")
    table = ["| Provider-reported model | Correct / 23 | Task success | Valid answer files |", "|---|---:|---:|---:|"]
    for m in models:
        table.append(f"| `{m['model']}` | {int(m['correct'])}/23 | **{m['rate_over_planned']:.1%}** | {m['valid_answer_files']}/23 |")
    readme_path.write_text(readme.split(start)[0] + start + "\n" + "\n".join(table) + "\n" + end + readme.split(end)[1], encoding="utf-8")

    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    import numpy as np
    from matplotlib.colors import ListedColormap
    from matplotlib.patches import Patch
    fig_dir = root / "assets/figures"
    fig_dir.mkdir(parents=True, exist_ok=True)
    style = {"font.family": "DejaVu Sans", "font.size": 11, "text.color": "#182d3b", "axes.labelcolor": "#182d3b", "xtick.color": "#48545c", "ytick.color": "#182d3b", "svg.fonttype": "path", "pdf.fonttype": 42}
    with plt.rc_context(style):
        fig = plt.figure(figsize=(12, 6), layout="constrained", facecolor="#fbfaf6")
        grid = fig.add_gridspec(2, 1, height_ratios=[1.6, 1])
        ax = fig.add_subplot(grid[0]); ax.set_facecolor("#fbfaf6")
        names = [m["model"] for m in models]
        values = [100 * m["rate_over_planned"] for m in models]
        bars = ax.barh(names, values, height=0.48, color="#246777")
        ax.invert_yaxis(); ax.set_xlim(0, 108); ax.set_xticks([0, 25, 50, 75, 100])
        ax.set_xlabel("Exact-alias task success (%) · 23 fixed development specimen groups")
        ax.grid(axis="x", color="#dce0dd", linewidth=0.7); ax.set_axisbelow(True)
        for bar, m in zip(bars, models):
            ax.text(bar.get_width()+1, bar.get_y()+bar.get_height()/2, f"{int(m['correct'])}/23  ({m['rate_over_planned']:.1%})\n{m['valid_answer_files']}/23 valid answer files", va="center", fontsize=11, fontweight="bold")
        ax.spines[["top", "right", "left"]].set_visible(False); ax.spines["bottom"].set_color("#c9d0cf"); ax.tick_params(axis="y", length=0)
        ax2 = fig.add_subplot(grid[1]); ax2.set_facecolor("#fbfaf6")
        def outcome_cell(row):
            answer = row["answer"]
            valid_file = row["schema_valid"] and isinstance(answer, dict) and isinstance(answer.get("coin_type"), str)
            return int(row["score"]) if valid_file else -1
        matrix = np.array([[outcome_cell(index[(t["id"], m["model"])]) for t in tasks] for m in models])
        ax2.imshow(matrix, cmap=ListedColormap(["#dce3e5", "#e6c69d", "#246777"]), vmin=-1, vmax=1, aspect="auto")
        for y in range(len(models)):
            for x in range(len(tasks)):
                ax2.text(x, y, "–" if matrix[y, x] < 0 else str(matrix[y, x]), ha="center", va="center", color="white" if matrix[y, x] == 1 else "#27211a", fontsize=9, fontweight="bold")
        ax2.set_yticks(range(len(models)), names); ax2.set_xticks(range(len(tasks)), [t["id"][-2:] for t in tasks]); ax2.set_xlabel("Task ID suffix · every outcome retained")
        ax2.tick_params(axis="both", length=0); ax2.spines[:].set_visible(False)
        ax2.legend(handles=[Patch(facecolor="#246777", label="1: accepted name"), Patch(facecolor="#e6c69d", label="0: unaccepted name"), Patch(facecolor="#dce3e5", label="–: no valid file (score 0)")], loc="upper center", bbox_to_anchor=(0.5,-0.47), ncol=3, frameon=False, fontsize=10)
        fig.suptitle("NUMI TERMINAL BENCH\nOpen-internet Harbor agent pilot · 4 December 2026", fontsize=18, fontweight="bold", ha="left", x=0.02)
        for extension in ["png", "svg", "pdf"]:
            fig.savefig(fig_dir / ("terminal_leaderboard." + extension), dpi=200, facecolor=fig.get_facecolor())
        plt.close(fig)
    write_json(fig_dir / "provenance.json", {"source": "data/terminal_results.json", "source_sha256": hashlib.sha256(target.read_bytes()).hexdigest(), "script": "tools/render_leaderboard.py", "matplotlib_version": matplotlib.__version__, "size_inches": [12,6], "png_dpi": 200, "transformations": ["Sum binary scores per model; divide by23", "Sort by observed score descending then model ID", "Show all 23 per-task scores without filtering"], "uncertainty": "None: descriptive finite selected set, one run per model; no population inference", "media": "GitHub and manuscript supplement; no venue-specific compliance claim", "alt_text": "Two horizontal bars show exact-alias success out of23; the grid exposes each scored task. See the adjacent HTML/Markdown table for all values and submitted names."})
    print(json.dumps({"models": len(models), "trials": len(trials), "published_data": str(target)}, ensure_ascii=False))


if __name__ == "__main__":
    main()
