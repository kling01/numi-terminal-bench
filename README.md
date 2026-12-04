# Numi Terminal Bench

> **Evaluation notice (4 December 2026):** the historical results below are affected by a continuation-state defect and restrictive execution limits. They must not be interpreted as coin-recognition accuracy or a clean model-capability comparison. See [evaluation status](docs/KNOWN_ISSUES.md). Corrected, separately versioned measurements are in progress.

**Ancient-coin identification for multimodal terminal agents.**

23 specimen groups · 25 original images · 73 accepted names · Harbor 0.27.0 · Open internet

Numi Terminal Bench turns source-linked ancient coins into small, reproducible terminal tasks. An agent inspects local images, uses shell tools and public references, then writes an answer file that an isolated verifier grades. The collection emphasizes regional issues, short-lived dynasties and Central Asian coins, alongside common-type controls.

[Results](docs/LEADERBOARD.md) · [Every task, source and answer / 人工审核表](docs/TASK_CATALOG.md) · [Protocol](docs/TERMINAL_EVALUATION.md) · [Paper](paper/main.pdf) · [Data rights](docs/DATA_RIGHTS.md)

## Pilot results

![Open-internet terminal-agent task success and all 23 outcomes](assets/figures/terminal_leaderboard.png)

<!-- LEADERBOARD:START -->
| Provider-reported model | Correct / 23 | Task success | Valid answer files |
|---|---:|---:|---:|
| `gpt-6.2-sol` | 7/23 | **30.4%** | 8/23 |
| `gpt-6-sol` | 4/23 | **17.4%** | 13/23 |
<!-- LEADERBOARD:END -->

These are **open-internet terminal-agent task success rates on 23 selected public development specimens**, using one shared custom agent. They are not estimates of unaided visual recognition, authentication accuracy, or general model quality. Model names are provider-reported. Every submitted name and outcome is available in the [full table](docs/LEADERBOARD.md) and [JSON results](data/terminal_results.json).

## What is evaluated

| Component | This release |
|---|---|
| Identification | 23 executable tasks, one scored `coin_type` field each |
| Agent actions | `shell`, `view_image`, `finish`; public research allowed |
| Output | `/app/output/answer.json`; the model must write the file |
| Scoring | Exact accepted alias after whitespace trimming and Unicode NFC; 0 or 1 |
| Diagnostic evidence / authenticity | Source collection and draft rubric only; no measured score |

Examples include **大历元宝、建中通宝、天策府宝、汉佉二体钱**, Chu, Min/Yin, Former and Later Shu, Southern Han, Türgesh, a Qarakhanid dirham and a Termez Shah drachm. The 20 Chinese specimens predate Qing; three specimens represent Central Asian types. No Republican or modern collectible coin is in the active set. A regional mint does not necessarily mean an independent polity, and surviving rarity does not establish original mintage.

A museum or auction catalogue supports an attribution; it does not by itself certify a specimen as genuine. The active labels remain **source-grounded development labels pending independent expert review**. See [scope and limitations](docs/TERMINAL_EVALUATION.md).

## Reproduce a run

Python 3.12+, Docker and Harbor 0.27.0 are required for the agent. No model weights are needed. Review source terms before retrieving third-party images.

```sh
uv venv --python 3.12
source .venv/bin/activate
uv pip install 'harbor==0.27.0'
python -m unittest discover -s tests -v
python3 tools/fetch_assets.py --manifest data/active_image_manifest.json
python3 tools/build_tasks.py --spec data/terminal_task_specs.json --out tasks_terminal --agent-timeout-sec 180
python3 tools/run_terminal.py \
  --model gpt-6.2-sol --protocol responses --provider sidereus \
  --job-name numi-reproduction --dry-run
```

Set `NUMI_API_BASE` and `NUMI_API_KEY` securely in your shell, then remove `--dry-run`. Credentials remain on the host and are never written into the job configuration or task container. The [complete protocol](docs/TERMINAL_EVALUATION.md) describes budgets, API compatibility, environment capacity, and historical runs. The current shared agent is custom; this is not an official Terminal-Bench leaderboard submission or a native Codex/Terminus2 score.

Each trial has at most 6 HTTP dispatches including retries, 2,048 requested output tokens per dispatch, a 20,000 reported-token stopping threshold and a 180-second agent loop. No answer-based reruns were used. An initial Docker startup failure issued no model requests and is retained separately in the [infrastructure record](data/terminal_infrastructure.json).

## Audit and reuse

- [Task catalogue](docs/TASK_CATALOG.md): all 23 questions, source pages, original-image links, hashes, ground truth and every accepted alias.
- [Task specification](data/terminal_task_specs.json): version 0.3.0 public development gold and instructions.
- [Per-trial results](data/terminal_results.json) and [tool events](data/terminal_tool_events.json): all outcomes, token usage and tool requests; image bytes and model reasoning are omitted.
- [Provider availability](data/terminal_provider_status.json): unavailable routes are recorded, not assigned zero recognition scores.
- [Independent recomputation](tools/recompute_terminal_results.py), [agent](tools/numi_terminal_agent.py), [scorer](tools/verifier.py) and [figure generator](tools/render_leaderboard.py): reusable evaluation components.
- [Evidence rubric](docs/EVIDENCE_SCORING.md) and [related work](docs/RELATED_WORK.md): planned diagnostic track and research context.

The original eight tasks in `tasks/` and version 0.2.1 in `tasks_identity/` are historical fixtures and conditions. They are excluded from this table. Public gold, source concentration, possible prior image exposure, finite alias lists and single-run budgets limit interpretation. Terminal packaging alone does not establish long-horizon agent ability or a new general reasoning capability.

This repository publishes research code, metadata and a pilot report. It does **not redistribute third-party coin photographs or source books**. Images can be retrieved separately using the pinned source manifest. No general code/data license or commercial image-use permission is granted by this release; consult [data rights](docs/DATA_RIGHTS.md). The preprint's submission status is recorded in [paper/README.md](paper/README.md).
