# Open-internet terminal-agent evaluation

Version 0.3.0, 4 December 2026. This protocol evaluates an agent completing a file-based ancient-coin identification task. It does not isolate unaided visual recognition, physical authentication, or long-horizon planning.

## What the model can do

The agent starts with a task instruction and neutral image paths inside a Docker container. It can run shell commands, inspect image files through `view_image`, process images with available tools, and retrieve public numismatic references over the internet. Images are delivered to the model only when it invokes `view_image`.

Public research is allowed. Looking up this benchmark's answers, solutions, or scorer is prohibited. This follows the current [Terminal-Bench task review rules](https://github.com/harbor-framework/terminal-bench/blob/33e0049fad1e577cb46444ed66dff220f071de73/docs/TASK_REVIEW_AUTOMATION.md), which distinguish internet access from task-specific solution lookup. Network availability does not guarantee that every website or search engine is reachable. No premium search API or preloaded reference library is provided.

The model must write one UTF-8 JSON object to `/app/output/answer.json`:

```json
{"coin_type": "大历元宝"}
```

`finish` ends the agent loop; it never writes or repairs the answer. The host does not extract a name from final prose. Harbor transfers the actual output artifact to a separate verifier container, whose static Docker network mode is `none`. Gold answers and solutions are excluded from the agent build context.

## Shared agent and budgets

| Component | Frozen setting |
|---|---|
| Harness | Harbor 0.27.0, Docker |
| Agent | Custom `NumiVisionTerminalAgent`, a Harbor `BaseAgent` |
| Tools | `shell`, `view_image`, `finish` |
| Model routes in the pilot | Sidereus Responses API; provider-reported `gpt-6.2-sol`, `gpt-6-sol` |
| Attempts | One model attempt per specimen |
| HTTP dispatches | At most 6 per trial, including retries |
| Output limit | 2,048 tokens requested per dispatch |
| Token stop | Stop after observing at least 20,000 total reported tokens; the final response can cross this threshold |
| Wall clock | 180-second agent loop; 185-second Harbor agent timeout |
| Retry | Up to 3 transient retries within the 6-dispatch budget; no answer-based reruns |
| Identity check | Requested and returned model strings must match exactly |

This is a custom multimodal agent evaluated through Harbor. It is not an official Terminal-Bench leaderboard entry, a native Codex run, or a Terminus2 run. The provider's returned model ID is recorded; the underlying model identity is not independently attested.

`coin-id-003` ran first for both models to check real image/tool/file/verifier transport. Both outcomes are retained in the 23-task denominator. The remaining 22 specimens then run under the same model and task budgets. Infrastructure failures occurring before any model dispatch are recorded separately; recovery must retain the old artifacts and cannot depend on correctness.

## Infrastructure recovery

The initial remaining 44-trial batch exhausted the 300-second environment startup timeout before any model dispatch. A single unchanged task then passed an oracle environment/verifier control. The recovery preserved all task bytes, models, prompts, scoring and agent budgets, while limiting environment setup and verifier admission to2 through public Harbor lifecycle hooks. Queueing occurs before the environment and model timeout clocks. The configured trial launch target remains50; it is not a claim of 50 simultaneous model calls. All 44 original infrastructure failures are retained in [a separate record](../data/terminal_infrastructure.json) and are excluded from model recognition scores. No already-produced model answer was rerun.

## Scoring and interpretation

Each specimen earns 1 if the saved `coin_type` matches a frozen accepted alias after Unicode NFC normalization and surrounding-whitespace removal; otherwise it earns 0. There are 73 aliases across 23 tasks. No fuzzy or case-insensitive matching is used. Invalid JSON, duplicate keys, nonfinite values, unexpected fields, and wrong types invalidate the submission. A missing answer file earns no task credit.

The main table reports correct tasks divided by 23, alongside answer-file coverage, exceptions, dispatches, and provider-reported tokens. A budget stop is not automatically an incorrect answer: a valid file written before the stop is still graded. An exact-alias miss is not automatically a numismatic error; unlisted synonyms and different naming granularity require separate analysis. Published scores retain the frozen aliases.

The 23 examples are selected public development specimens, not a representative sample or a sealed test split. Twenty come from one museum. Labels are grounded in source catalogues but have not received independent expert adjudication. Public source images, watermarks, source lookup and prior exposure can affect results. One attempt cannot establish repeat-run stability. No authenticity or diagnostic-evidence score has been measured.

## Reproduce

Install Python 3.12+, Docker and Harbor 0.27.0. The base data-fetching and grading tools also run on Python 3.9+. No model weights are needed. Read [data rights](DATA_RIGHTS.md) and the original source terms before retrieving images.

```sh
uv venv --python 3.12
source .venv/bin/activate
uv pip install 'harbor==0.27.0'
python3 -m unittest discover -s tests -v
python3 tools/fetch_assets.py --manifest data/active_image_manifest.json
python3 tools/build_tasks.py --spec data/terminal_task_specs.json --out tasks_terminal --agent-timeout-sec 180
python3 tools/run_terminal.py --model gpt-6.2-sol --protocol responses --provider sidereus --dry-run
```

The launcher resolves paths from the repository root and defaults to environment admission capacity 2. It locates the installed Harbor Python from the CLI shebang; unusual installations can use `--harbor-python /path/to/venv/bin/python`. It fixes the measured agent budgets, validates the full Harbor configuration, and records the resolved job configuration. Set `NUMI_API_BASE` and `NUMI_API_KEY` securely in your shell before removing `--dry-run`; the key is never stored in the configuration or mounted into the task container. Use the base service URL for Responses, or its `/v1` root for Chat. For example, the Sidereus base is `https://codex.sidereus-ai.com`.

```sh
python3 tools/run_terminal.py \
  --model gpt-6.2-sol --model gpt-6-sol \
  --protocol responses --provider sidereus \
  --job-name numi-reproduction
```

`--task coin-id-001` selects a single specimen. `--protocol chat` selects an OpenAI-compatible Chat endpoint; compatibility and model identity must be checked for each new provider. Model availability and prices can change. Reproduction calls incur the selected provider's normal fees.

Images are hash-pinned and downloaded into a private cache. They are not redistributed with this repository. Source-page URLs, exact image URLs and hashes, task instructions, accepted aliases and all submitted names remain auditable through the [task catalogue](TASK_CATALOG.md) and [result table](LEADERBOARD.md).

## Historical conditions

`tasks/` contains the original eight engineering fixtures. `tasks_identity/` and `data/active_task_specs.json` preserve version 0.2.1, whose instructions forbid online lookup. Earlier native-Codex and direct-image probes used other scaffolds and budgets. They remain historical diagnostics and are not pooled into the version 0.3.0 table. Current gold and media bindings are unchanged; the network instruction and agent protocol are versioned separately.
