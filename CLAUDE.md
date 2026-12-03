# Numi Terminal Bench: runner handoff

Use **v0.2 `tasks_identity/`**, not historical `tasks/`. Current scope is ancient/premodern coins, with Chinese issues before Qing. Identification is primary; evidence-grounded diagnostic observations are a separately developing secondary track. Do not use the old modern-coin authenticity fixtures for current scores.

## Reproduce the development pack

```sh
python3 -m unittest discover -s tests -v
python3 tools/fetch_assets.py --manifest data/active_image_manifest.json
python3 tools/build_tasks.py --spec data/active_task_specs.json --out tasks_identity
```

Read `docs/DATA_RIGHTS.md` first. There are 23 specimens and 25 image files; third-party bytes stay out of Git. Never use `--allow-missing-assets` for a scored run.

The specs, solutions and tests contain gold. Development agents may inspect them, but those sessions cannot be scored as blind trials. Evaluated agents receive only instructions and local assets through Harbor. Write the declared UTF-8 JSON to `/app/output/answer.json`. Do not change frozen aliases or scores after seeing a model answer.

## Model execution

The user's requested reference model is **provider-reported `gpt-6.2-sol` via native Harbor/Codex**. The local bounded pilot contract is `reports/harbor_gpt62/TSK-20261204-323/TASK_CONTRACT.json`; local credentials are external and must never enter tasks, logs, Git or commands. This pilot permits two predefined tasks (`coin-id-001`, `coin-id-003`), four forwarded model requests per task and eight total, one attempt each, no retries/fallback. Do not restart a spent ledger or rerun a wrong answer.

See `docs/MODEL_PILOT.md` for actual completed results and routing failures. Two earlier direct-image diagnostics are not Harbor scores. The Mini route failed despite being advertised. No Claude model was listed by the supplied provider, and no Claude baseline has run.

A future Claude baseline needs an explicitly authorized provider/model and a new frozen budget. Check the installed adapter schema and preserve every attempt. Do not silently substitute models. The current repo does not authorize additional paid batches merely because a command can be constructed.

## Scientific boundaries

- Primary score is exact accepted `coin_type`, 0 or 1. Unlisted valid wording is a known limitation; amend aliases only in a separate version after independent review.
- Diagnostic evidence credit does not require a binary verdict. Grade observed location/detail, supported inference and useful follow-up evidence. Penalize fabricated details and blanket suspicion. No executable ancient authenticity set or model score exists yet.
- Public agent networking is a documented limitation. Gold is separately verified, but a closed-book network boundary is not enforced.
- Record exact model/provider and returned ID, tool/image access, client versions, task hashes, errors, output and measured tokens. Unknown usage or cost is never zero.
- Current samples are development material, heavily concentrated in one museum, without independent expert adjudication. Report no leaderboard or commercial reliability from the pilot.

Keep raw traces under ignored `reports/` or `runs/`. Review sanitized summaries before private repository publication. Author information is pending; do not submit the manuscript to arXiv.
