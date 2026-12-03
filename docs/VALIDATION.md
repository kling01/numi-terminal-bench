# Validation and research readiness

Checked 2026-12-04. **The engineering prototype is runnable; the collection is not a scientifically qualified benchmark release.** No Claude or other model leaderboard has been run.

## Engineering checks

| Check | Observed result | Scope |
|---|---|---|
| Current repository unit tests | 30/30 pass | Builder, scorer, schemas, file boundaries, images, network-profile configuration |
| Direct scorer CLI probes | 260 probes across two independent engineering checks | Correct answers, partial credit, legal aliases, malformed inputs, type/number boundaries; no known incorrect full-credit submission |
| Native Harbor v3 oracle | 8/8 reward 1.0; no task exceptions | Frozen task version after nullable-type fix, before public weight table and revised project tag |
| Native Harbor v3 nop | 2/2 reward 0.0; no task exceptions | `coin-reading-001`, `auction-evidence-006`; absent output |
| Native Harbor v4 oracle | 2/2 reward 1.0; no task exceptions | Current weight-table/tag revision for `coin-reading-001`, `auth-visual-007` |
| Version binding | Only `instruction.md` and `task.toml` differ between the audit task snapshots | Expected answers, scorer, oracle, images, materials, and Docker/Compose files remain byte-identical |
| Static offline containers | Docker reports `network_mode: none`; external TCP attempt reports unreachable network | Actual agent and verifier containers using the offline overlay |
| Manuscript | Five-page PDF compiled and visually reviewed; source archive verified | Protocol draft, no third-party image figures or invented model scores |

Harbor 0.27.0 and Docker Engine 27.5.1 were used. The base is pinned to `python:3.11.9-slim-bookworm@sha256:8fb099199b9f2d70342674bd9dbccd3ed03a258f26bbd1d556822c6dfc60c317`.

The default model-client profile permits public internet access; it is not enforced closed-book evaluation. The separate verifier is statically offline. Host-side Harbor/LiteLLM may fetch public package or price metadata; container isolation does not imply that the whole host process makes no HTTP requests. V3's original launch stdout/argv was not separately archived; resolved job configs and per-trial result/reward/details are preserved. V4 has its own execution receipt. Earlier failed/superseded runs remain in the private history.

## Independent task review

Two fresh Codex subagent contexts separately reviewed engineering and scientific validity, without reading each other's initial judgments. This is independent context, not two different model vendors. All 16 reviews contain task hashes, criteria, evidence anchors, and sealed cited files.

| Task | Aggregate finding | Consequence |
|---|---|---|
| coin-reading-001 | needs_evidence | Needs expert review, image sufficiency, source controls and coverage |
| coin-reading-002 | needs_evidence | Same; validate readability at delivered resolution |
| coin-reference-003 | needs_revision | A card-only heuristic scores 1.0 without the image; diagnostic-only |
| catalog-reconcile-004 | needs_evidence | Simple extraction suffices; needs balanced conflicting/non-conflicting cases |
| catalog-scope-005 | needs_evidence | Field names expose scope; needs less preprocessed evidence and boundary cases |
| auction-evidence-006 | needs_revision | An instruction-only rule scores 1.0 without the supporting files; diagnostic-only |
| auth-visual-007 | needs_evidence | One modern pair; expert visual-sufficiency review, matched controls and image rights needed |
| auth-measurement-008 | needs_evidence | Measures interpretation of a report; methods, uncertainty and harder controls absent |

The shortcut controls were devised during an audit with access to gold. Their scores are diagnostics of these fixtures, **not blind model performance estimates**. In particular, high control scores do not mean an incorrect answer bypassed the scorer: the simplified rules happened to produce correct answers on this small set. The two revision items are excluded from performance aggregation in `data/EVALUATION_STATUS.json`.

The audit tool's built-in runtime adapter supports a different Sparkflare contract. Its automatic `runtime_checks_complete` field therefore remains false; native Harbor receipts and custom CLI checks were attached and inspected separately. No automated all-clear or scientific pass is claimed.

## Provider and scouting checks

Sidereus listed 31 model IDs and no Claude ID. Two bounded short requests were sent: `gpt-6.2-sol` succeeded (44 input and 15 output tokens), while advertised `gpt-5.4-mini` was rejected by the actual route. No retries, fallback, vision tests, or additional model calls were made. Charges were not returned. See [API inventory](API_MODELS.md).

WorkBuddy had one CLI probe returning `Authentication required`; the native UI tool also failed before yielding app state. Four scout lanes were planned, zero started, zero WorkBuddy sources returned. The actual source registry came from the completed primary-source searches and verification lanes.

## Evidence storage

Raw runtime logs, source captures, and the frozen audit live in private local storage. They include research image copies and are not copied into Git. `data/AUDIT_SUMMARY.json` contains a compact release-facing review summary. The manuscript remains a protocol draft pending authorship and empirical validation; no arXiv submission has occurred.
