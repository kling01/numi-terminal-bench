# Running Numi Terminal Bench with Claude Code

This repository is a public-development-style prototype, not a sealed evaluation. The task specifications, tests, and reference solutions contain answers. A model under evaluation must see only its task instruction and the files delivered into its Harbor agent container.

## First run

Use Python 3.9+, Docker, and Harbor 0.27.0. Start in the repository root.

```sh
python3 -m unittest discover -s tests -v
python3 tools/fetch_assets.py
python3 tools/build_tasks.py --spec data/task_specs.json --out tasks
```

Read `docs/DATA_RIGHTS.md` before materializing third-party photographs. The fetcher pins seven exact source files and does not grant permission for redistribution or commercial use. Task images are excluded from Git. Do not use `--allow-missing-assets` for a scored run.

For a local engineering check without any model:

```sh
python3 tools/build_tasks.py --spec data/task_specs.json --out reports/harbor/offline-tasks --network-profile offline
harbor run --path reports/harbor/offline-tasks --agent oracle --env docker --n-concurrent 2 --max-retries 0 --jobs-dir reports/harbor
```

For the first Claude trial, use an already authorized Claude provider and its explicit model ID. Check the installed adapter with `harbor agent schema claude-code`. Supply credentials through the provider's supported environment or a private env file outside this repository; never put them in a task or command committed to Git.

```sh
harbor run --path tasks --agent claude-code --model "$GUWAN_CLAUDE_MODEL" --env docker --n-concurrent 1 --n-attempts 1 --max-retries 0 --include-task-name coin-reading-001 --include-task-name auth-visual-007 --jobs-dir reports/claude-pilot
```

Set `GUWAN_CLAUDE_MODEL` explicitly before using the command. The command is a prepared invocation, **not a claim that Claude has run**. Start with these two tasks, preserve failed attempts, and inspect actual image access in the trace. A text-only client cannot substantiate a vision score. Confirm that the selected adapter can install its client in the pinned slim Python environment; the oracle check does not validate Claude installation.

The provided Sidereus endpoint advertises no Claude model. Do not substitute a different model silently. Its successful short `gpt-6.2-sol` request was only a connectivity test; see `docs/API_MODELS.md`.

## Evaluation boundary

- Inside each task, write only the required `/app/output/answer.json` with the declared keys and types. Do not look up the gold, task source, or reference solution.
- The default `public-agent` profile lets the client reach model APIs **and other internet hosts**. Instructions request local evidence use, but this host does not enforce a closed-book network boundary. Report that limitation with results. See `docs/harbor_engine.md` for the offline and provider-allowlist profiles.
- Do not alter tests, weights, answers, or the task version after observing a model's response. Propose revisions separately and rerun under a new version.
- Record provider/model IDs, client and Harbor versions, task hashes, prompts, wall time, token usage when available, errors, and all attempts. Do not infer zero cost when the provider omits a bill.
- Report identification and authenticity separately. `auth-visual-007` is one modern genuine/counterfeit pair, not an ancient-coin accuracy estimate. `auth-measurement-008` measures interpretation of supplied measurements, not visual detection.

Keep traces and model outputs under ignored `reports/` or `runs/` until reviewed. Code-development agents may inspect gold to repair the harness; those sessions must not be scored as blind model trials.

`coin-reference-003` and `auction-evidence-006` are diagnostic-only because independent audits found shortcuts that avoid the intended evidence. Exclude them from model performance aggregates. The two-task pilot above is an integration smoke trial, not a leaderboard; see `data/EVALUATION_STATUS.json`.
