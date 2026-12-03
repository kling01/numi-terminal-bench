# Numi Terminal Bench · Numi-TB

**Evaluating Coin Identification and Evidence-Grounded Authenticity Assessment**

Harbor-compatible development benchmark for ancient coin identification and supported diagnostic observations. The primary question is **what coin is this?** The secondary question is **which visible details support concern, and what remains uncertain?** A binary genuine/forged verdict is not required for evidence-point credit.

**v0.2.1 development prototype · 2026-12-04.** The active pack contains **23 source-linked specimens, 25 original image files, and 23 identity tasks**: 20 Chinese specimens before Qing and three Central Asian specimens. Images remain in a private research cache. These are development examples, with expert review and image-release permissions pending; they are not 23 scientifically qualified test items.

[Model pilot results](docs/MODEL_PILOT.md) · [Evidence-point rubric](docs/EVIDENCE_SCORING.md) · [Sources](docs/SOURCES.md) · [Validation](docs/VALIDATION.md) · [Research Page](https://chatgpt.com/space/page_c7a028a415f48191904ff9ab9d972a07)

## Current scope

The collection prioritizes regional issues, small polities, short-lived dynasties and cross-script coins, alongside common-type controls. Examples include Dali Yuanbao, Jianzhong Tongbao, Khotan bilingual cash, Chu, Min/Yin, Former/Later Shu, Southern Han, Türgesh, a Qarakhanid dirham and a Termez Shah drachm. “Rare” requires a documented measure; surviving rarity does not establish historical mintage.

Chinese Qing, Republican and modern collectible types are excluded from the active pack. Modern forgeries of eligible ancient types remain relevant. The original eight v0.1 tasks are preserved under `tasks/` as historical engineering fixtures; they are **not** the current evaluation set.

| Track | Current implementation | Status |
|---|---|---|
| Identification | One `coin_type` field per specimen; frozen accepted aliases; score 0 or 1 | 23 development tasks |
| Diagnostic evidence | Visible observation, proportionate inference, discriminating follow-up evidence | Source cases and rubric drafts; no reported model score |
| Authenticity verdict | Separate identity, manufacturing period, copy/alteration and certainty | No ancient-coin binary test set established |

A museum or auction attribution can support identity without establishing a genuine label. Color, patina, casting marks or rough surfaces are not universal forgery rules. Some Chinese ancient coins were cast originally. See the [protocol](docs/PROTOCOL.md).

## Run the active pack

Requirements: Python 3.9+, Docker, Harbor 0.27.0. No model weights are required. Read [image rights](docs/DATA_RIGHTS.md) and source terms before retrieving third-party images.

```sh
python3 -m unittest discover -s tests -v
python3 tools/fetch_assets.py --manifest data/active_image_manifest.json
python3 tools/build_tasks.py --spec data/active_task_specs.json --out tasks_identity
```

For an offline engineering check:

```sh
python3 tools/build_tasks.py --spec data/active_task_specs.json --out reports/oracle-tasks --network-profile offline
harbor run --path reports/oracle-tasks --agent oracle --env docker --n-concurrent 2 --max-retries 0 --jobs-dir reports/oracle
```

The agent writes `/app/output/answer.json`; a separate verifier emits reward and field diagnostics. Gold and solutions are excluded from the agent image. The model-client network profile allows general internet access, so closed-book behavior is not firewall-enforced. Full evidence is in [Harbor notes](docs/harbor_engine.md) and [validation](docs/VALIDATION.md).

The authoritative pilot uses the provider-reported **`gpt-6.2-sol` through native Harbor/Codex**. Direct image requests are separately labeled diagnostics, never terminal-agent scores. Mini was advertised but its actual route rejected it. No Claude model was advertised; see [API inventory](docs/API_MODELS.md) and [Claude handoff](CLAUDE.md). Paid sampling must retain its explicit request budget and all failures.

## Data and research use

- `data/active_task_specs.json`, `tasks_identity/`: current development tasks, including gold. **Not a sealed split.**
- `data/active_image_manifest.json`, `data/IDENTITY_ANNOTATIONS.json`: exact media hashes, source mapping and review status.
- `data/regional_expansion_candidates.json`: 49 regional source/object candidates; not 49 independent validated tasks.
- `data/authenticity_evidence_candidates.json`: ancient-type forgery, alteration and replica cases with evidential limits.
- `data/MODEL_PILOT_RESULTS.json`, `docs/MODEL_PILOT.md`: observed model results and their limits.
- `docs/RELATED_WORK.md`, `paper/`: related work and a protocol manuscript; not a submission-ready benchmark paper.

The research target is evidence-grounded identification and diagnosis under controlled evidence conditions. Adding obscure types or a terminal interface alone does not establish novelty, and current single-image tasks do not demonstrate long-horizon agent ability. A publishable study needs independent numismatic review, matched controls, source/object/family-separated splits and meaningful baselines.

The private repository is maintained for `kling01`. No public code/data license has been granted. Image redistribution, training and commercial use are tracked separately; local availability is not a commercial license. No arXiv submission has occurred.
