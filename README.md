# Numi Terminal Bench · Numi-TB

**Evaluating Coin Identification and Evidence-Grounded Authenticity Assessment**

Harbor-compatible development prototype for **artifact identification** and **authenticity assessment with evidence**. The first tasks focus on Chinese coins; the source registry also tracks modern forgeries of Chinese antiquities.

Status: **v0.1 development prototype, 2026-12-04**. Eight executable task definitions, seven locally materialized research images, and a traceable source registry. These counts describe engineering artifacts, not an expert-validated benchmark or a model leaderboard. Third-party photographs are excluded from Git.

[Validation and independent review](docs/VALIDATION.md) · [Source directory](docs/SOURCES.md) · [Protocol manuscript](paper/main.pdf) · [Research overview](https://chatgpt.com/space/page_c7a028a415f48191904ff9ab9d972a07)

## What the tasks measure

| Track | Tasks | Output |
|---|---|---|
| Identity | Coin inscriptions, reading order, matching an image to reference cards | Structured identification |
| Catalog evidence | Conflicting date fields; specimen versus type-level measurements | A record that preserves the evidence |
| Authenticity | An institution-labeled genuine/counterfeit image pair; interpretation of reported measurements | Genuine / counterfeit / insufficient evidence, or a supported evidence conclusion |
| Auction due diligence | Description versus metadata, certificate verification, sale evidence | What is and is not established by the available records |

The visual authenticity task currently uses **one pair of modern collectible coins** from an NGC educational article. It is a pipeline control, not evidence of general antique authentication performance. Museum collection status alone is not used to create a genuine/forged binary label.

Independent review identified instruction/reference shortcuts in `coin-reference-003` and `auction-evidence-006`. These two tasks are retained for debugging and **excluded from performance aggregation**. The other tasks still need scientific validation; see [evaluation status](data/EVALUATION_STATUS.json). Executable does not mean benchmark-qualified.

## Run locally

Requirements: Python 3.9+, Docker, and Harbor 0.27.0. The Python container base is pinned by digest. No model weights are required.

```sh
python3 -m unittest discover -s tests -v
# Read source terms and docs/DATA_RIGHTS.md before retrieving images.
python3 tools/fetch_assets.py
python3 tools/build_tasks.py --spec data/task_specs.json --out tasks
```

See [Harbor execution notes](docs/harbor_engine.md) for the tested network profile and oracle/nop commands. Every task writes `/app/output/answer.json`; its verifier runs in a separate environment and emits `/logs/verifier/reward.txt` plus field-level diagnostics. The agent image contains neither the expected answers nor the reference solution.

For Claude Code, begin with [CLAUDE.md](CLAUDE.md). The user-provided Sidereus service lists no Claude model. Its `gpt-6.2-sol` short Responses call succeeded; `gpt-5.4-mini` was listed but rejected by the actual route. [Full API inventory](docs/API_MODELS.md).

## Repository contents

- `data/candidates.json`: candidate records, source URLs, observed facts, limitations, image and authentication status. A multi-object article is a source record, not one independently verified specimen.
- `data/forgery_museum_candidates.json`: museum-labeled forgery candidates, where available.
- `data/image_manifest.json`: exact source-image URLs and hashes; image bytes stay local.
- `data/task_specs.json`: public development specifications, including scoring definitions and oracle answers. **This is not a sealed test split.**
- `tasks/`: Harbor task packages built from the specifications.
- `tools/`: builder, strict verifier, pinned-image fetcher, and bounded API connectivity client.
- `docs/PROTOCOL.md`: capability definitions, scoring, leakage controls, and expansion plan.
- `docs/SOURCES.md`: primary source directory and the most useful starting points.
- `paper/`: protocol manuscript draft; author information and empirical validation remain to be supplied.

## Research and commercial scope

The proposed product is a reproducible evaluation workflow: identify an object, retrieve the right references, examine conflicting evidence, and issue a conclusion at the level the available evidence supports. It can support cataloging and authentication triage after domain validation. It currently cannot certify an object, estimate market value, or substantiate commercial reliability.

Image access, redistribution, training use, and commercial use are tracked separately. An auction listing or a visible certificate number does not establish a completed sale, a matched certificate, or ground-truth authenticity. Open-access policies are checked **per object and per image**.

No public license is granted for this prototype. Repository ownership and distribution are kept separate from third-party content rights; see [data rights](docs/DATA_RIGHTS.md). The current intended GitHub owner is `kling01`.
