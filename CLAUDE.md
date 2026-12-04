# Numi Terminal Bench: runner handoff

Use **v0.3.0 `tasks_terminal/`** and `data/terminal_task_specs.json` for the current open-internet terminal protocol. `tasks_identity/` preserves the older no-lookup instruction condition; `tasks/` preserves eight historical engineering fixtures. Do not pool those scores with the current pilot.

## Reproduce the current pack

```sh
uv venv --python 3.12
source .venv/bin/activate
uv pip install 'harbor==0.27.0'
python -m unittest discover -s tests -v
python tools/fetch_assets.py --manifest data/active_image_manifest.json
python tools/build_tasks.py --spec data/terminal_task_specs.json --out tasks_terminal --agent-timeout-sec 180
python tools/run_terminal.py --model gpt-6.2-sol --protocol responses --provider sidereus --job-name numi-reproduction --dry-run
```

Read `docs/DATA_RIGHTS.md` first. There are23 declared specimen groups and25 original image files. Third-party images remain outside Git. Never score a task with missing images. The photograph/rubbing pairing in coin-id-004 remains unverified.

Set `NUMI_API_BASE` and `NUMI_API_KEY` securely in the host shell for a live run. The portable launcher defaults to environment admission capacity2 and preserves the configured Harbor trial pool and model budgets. The key is not written into the job configuration or passed to the task container. See `docs/TERMINAL_EVALUATION.md` for the complete protocol.

## Model and scoring conditions

The current pilot evaluates the provider-reported `gpt-6.2-sol` and `gpt-6-sol` through the same custom Harbor BaseAgent, `NumiVisionTerminalAgent`. This is distinct from historical native-Codex and direct-image diagnostics. Models can invoke `shell`, `view_image` and `finish`; public research is allowed, benchmark-specific answers and solutions are forbidden. The model must itself write `/app/output/answer.json`.

The frozen profile permits one attempt per task,6 HTTP dispatches including retries,2,048 requested output tokens per dispatch, a20,000 received-token stop threshold, and a180-second agent loop with a185-second Harbor timeout. The final response can cross the token stopping threshold. A pre-model infrastructure failure can be recovered with preserved evidence; never rerun or replace an already-produced answer based on correctness.

Gold, accepted aliases and reference solutions are public development artifacts but are excluded from agent images. A development session that reads them is not a blind evaluation session. Do not modify aliases or repair answer files after observing model outputs. Unknown usage or billed cost is not zero.

## Report the actual scope

- Identification receives0 or1 through exact-alias grading. An unlisted plausible synonym is not automatically a knowledge failure.
- Report saved-answer coverage and operational failures alongside task success; a budget stop can still leave a valid answer.
- Internet is allowed, so scores describe the complete model/tool/environment configuration, not unaided visual ability.
- Model IDs are provider-reported, without independent attestation of underlying weights.
- Labels come from source catalogues and lack independent expert adjudication. No executable authenticity track or authentication accuracy is established.
- Use only the observed fixed-case pilot results. They do not support population-level model superiority or commercial authentication reliability.

Keep raw requests, reasoning and source images in ignored local storage. Public exports contain source links, hashes, submitted answers, tool requests and sanitized usage/status records. No third-party image redistribution license is implied.

The project owner authorized GitHub and arXiv publication on4 December2026. Publication status must reflect actual platform receipts: a prepared source archive or PDF is not an arXiv submission. The manuscript currently uses the four owner-supplied Chinese author names; no affiliations or email addresses have been invented from the anonymous source PDF.
