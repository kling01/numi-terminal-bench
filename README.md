# Numi Terminal Bench

**Identifying ancient coins with terminal tools and public references.**

22 scored coin types · 24 original images · 7 configurations · Harbor 0.27.0 · v0.4.0

An ancient coin can be easy to describe and difficult to name. Worn inscriptions, unfamiliar scripts and similar coin legends make exact identification a useful test of how an agent inspects evidence and delivers a checkable answer.

Numi Terminal Bench supplies source-linked photographs in an isolated task environment. An agent can inspect and process the images, consult public references, and write a coin name to a JSON file. A separate verifier grades the saved answer against frozen accepted names.

The collection emphasizes Chinese coins before the Qing dynasty and Central Asian types. Its 23-entry catalogue retains every source and accepted name; 22 entries are scored, with one photograph/rubbing entry excluded before the current evaluation while its physical pairing is reviewed.

Across 154 trials, 43 submitted names earned credit and 71 trials delivered a valid answer file. 83 trials had no regular answer file. These selected public development examples measure task success under the stated tool and budget contract; they do not estimate general model quality or authenticity expertise.

[Release article](docs/RELEASE_ARTICLE.md) · [Full results](docs/LEADERBOARD.md) · [Questions, sources and ground truth / 人工审核表](docs/TASK_CATALOG.md) · [Paper](paper/main.pdf)

## Results across seven configurations

![Task success for all seven configurations](assets/figures/research_leaderboard.png)

| Provider-reported model | Correct / 22 | Task success | Valid files | Unaccepted names | Unknown | Missing / invalid |
|---|---:|---:|---:|---:|---:|---:|
| `gpt-6.2-astra` | 14/22 | 63.6% | 19/22 | 3 | 2 | 3 / 0 |
| `gpt-6.2-sol` | 8/22 | 36.4% | 9/22 | 1 | 0 | 13 / 0 |
| `step-5` | 8/22 | 36.4% | 12/22 | 4 | 0 | 10 / 0 |
| `deepseek-flash` | 5/22 | 22.7% | 5/22 | 0 | 0 | 17 / 0 |
| `step-3.7-flash` | 4/22 | 18.2% | 8/22 | 4 | 0 | 14 / 0 |
| `gpt-5.6-luna` | 2/22 | 9.1% | 10/22 | 8 | 0 | 12 / 0 |
| `gpt-6-sol` | 2/22 | 9.1% | 8/22 | 6 | 0 | 14 / 0 |

All models ran once on the same 22 tasks. GPT identifiers are reported by Sidereus; DeepSeek and StepFun use official routes. Provider-returned names do not independently verify the underlying weights. Unavailable routes are not assigned zero recognition scores.

![All 154 outcomes with correct, unaccepted, unknown, missing and invalid answers distinguished](assets/figures/research_outcomes.png)

[Per-trial answers and scores](data/research_results.json) and [tool-event metadata](data/research_tool_events.json) retain every outcome. A missing answer is distinct from a submitted incorrect name. Stop status, API failures, token use and valid-file counts accompany the [full table](docs/LEADERBOARD.md).

## Six examples to inspect

The [six detailed cases](docs/RESEARCH_EXAMPLES.md) include the exact task, source page and original-image links, all accepted answers, every model's submitted name, and recorded tool actions:

1. **大历元宝 / Dali yuanbao** — the regional Tang issue that motivated this pilot.
2. **建中通宝 / Jianzhong tongbao** — another regional Tang type with a different inscription.
3. **开元通宝 / Kaiyuan tongbao** — a familiar-type control.
4. **天赞通宝 / Tianzan tongbao** — identifying a particular inscription rather than a similar name.
5. **天德重宝 / Tiande zhongbao** — distinguishing 重宝 from 通宝.
6. **喀喇汗王朝迪拉姆 / Qarakhanid dirham** — a Central Asian polity-and-denomination target.

These cases illustrate coverage and outcomes; they are not a balanced sample of successes and failures. The complete catalogue and all 154 outcomes are available alongside them.

## What agents do

| Component | Research profile |
|---|---|
| Input | Local original image files and a shared identification instruction |
| Tools | `shell`, `view_image`, `finish`; public internet research allowed |
| Environment | curl, ImageMagick, Pillow, requests and Beautiful Soup preinstalled |
| Output | Model-written `/app/output/answer.json` with one `coin_type` string |
| Scoring | Exact accepted alias after surrounding whitespace trimming and Unicode NFC |
| Budget | 24 logical requests, 30 HTTP attempts, 4,096 output tokens per call, 480 seconds |
| Token stop | 60,000 reported cumulative tokens, checked after each response |
| Authenticity | No validated genuine/forged scoring set in this release |

Retries use the same payload and consume HTTP attempts and wall time, but not another logical turn. A final response may cross the cumulative-token threshold. Image bytes reach the model only after `view_image`; final chat text is not converted into an answer file. Public retrieval uses terminal commands; no provider-native `web_search` connector is supplied. This is a custom Harbor agent, not an official Terminal-Bench submission or a native Codex/Terminus2 score.

## Run the research profile

Use Python 3.12+, Docker and Harbor 0.27.0. Review source terms before retrieving third-party images. No model weights are required.

```sh
uv venv --python 3.12
source .venv/bin/activate
uv pip install 'harbor==0.27.0'
python3 tools/fetch_assets.py --manifest data/active_image_manifest.json
python3 tools/build_tasks.py --spec data/terminal_task_specs.json --out runs/source_tasks --agent-timeout-sec 180
python3 tools/build_research_tasks.py --source runs/source_tasks --out runs/research_tasks
python3 tools/run_research.py --tasks-dir runs/research_tasks --model gpt-6.2-sol --protocol responses --provider sidereus --job-name numi-reproduction --dry-run
```

Set `NUMI_API_BASE` and `NUMI_API_KEY` securely in the host shell, then remove `--dry-run`. The launcher accepts exact compatible model identifiers and `responses` or `chat` routes. Credentials remain on the host. See the [complete protocol](docs/RESEARCH_PROTOCOL.md) for limits, image acquisition and reproduction details.

## Scope and reuse

The images and catalogue labels are public, with unknown prior model exposure. Most examples come from one museum. Labels await independent expert review, the accepted-name lists are finite, and each task has only one trial per model. Chinese inscriptions and Central Asian polity/type labels have different taxonomic depth. Identification does not certify authenticity, original mintage or market value.

The repository provides code, metadata, [audit details](docs/VALIDATION.md), a [source-linked catalogue](docs/TASK_CATALOG.md), [related work](docs/RELATED_WORK.md) and a [draft evidence rubric](docs/EVIDENCE_SCORING.md). The [historical six-request results](docs/LEADERBOARD_v0.3.0.md) remain available with their [evaluation notice](docs/KNOWN_ISSUES.md). Differences between versions combine several protocol changes and cannot isolate one cause.

Third-party coin photographs and source books are not redistributed. Retrieve images separately according to the [data-rights notes](docs/DATA_RIGHTS.md). No commercial image-use permission or general code/data license is granted by this release. The [manuscript status](paper/README.md) distinguishes a prepared PDF from a completed arXiv submission.
