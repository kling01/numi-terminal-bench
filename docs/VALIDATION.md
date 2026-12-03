# Validation and research readiness

Checked 2026-12-04. **The active 23-specimen pack is a development resource. It has no expert-adjudicated release set, ancient-authentication accuracy or model leaderboard.** Current version is 0.2.1; frozen v0.2 audit findings and all pilot failures are retained.

## Engineering and audit evidence

| Check | Observed result | Interpretation |
|---|---|---|
| Repository unit tests | 34/34 pass | Builder, strict scorer, schemas, image/secret boundaries and direct-diagnostic logic |
| Budget proxy integration tests | 11/11 pass, including published copy | Loopback fixtures verify persistent 4-per-trial/8-total caps, duplicate reservations, crash handling, model mismatch, deadline and received-token latch |
| Independent engineering CLI checks | 745 actual verifier invocations across 23 tasks | Canonical answers pass; wrong/malformed variants behave as specified; explicit source aliases exposed two fairness failures |
| Independent science checks | 78 actual scorer CLI invocations; 25 media hashes and 23 source links checked | Source mapping and simple priors; not expert authentication or model calibration |
| Independent task reviews | 46 recorded reviews, 10 criteria each, from two fresh contexts | Two contexts of the same assistant system, not two vendor models or domain experts |
| v0.2.1 alias correction | Seven formerly rejected source-backed names now earn 1; two revised native oracle tasks each earn 1 with no exception | Only `coin-id-004/tests/expected.json` and `coin-id-005/tests/expected.json` changed; frozen pilot task bytes unchanged |
| Native offline oracle | 23/23 reward 1.0, zero exceptions; revised 004/005 separately rechecked | Engineering execution only; 23 physical specimens, not 25 |
| Native GPT 6.2 trial | One attempted task, reward 0, missing answer and agent exception | Budget-limited integration failure, not valid-submission identification accuracy |
| Independent native recomputation | 24 checks agree; 12 input artifact hashes unchanged | Requests, usage, delivered-image hash, output failure, reward and budget stop independently reconciled |
| Manuscript | Six-page PDF compiled, visually checked on all pages; source archive matches | Protocol/development draft, authors pending; no third-party image figures |

The full 23-task native offline oracle result is recorded in `data/ORACLE_VALIDATION.json`. It is an execution check, not a model score. Its agent environment adds the documented offline Docker Compose overlay to the public-agent task files; the task-file binding and that difference are retained. Earlier v0.1 native oracle/nop evidence is historical and is not added to the current sample count.

Harbor 0.27.0, Docker Engine 27.5.1 and pinned `python:3.11.9-slim-bookworm@sha256:8fb099199b9f2d70342674bd9dbccd3ed03a258f26bbd1d556822c6dfc60c317` were used. The default agent profile permits general internet access. The separate verifier is statically offline. Task files keep gold outside the agent build context, but adversarial isolation and source/background controls are not claimed complete.

## Frozen audit and source-backed correction

The frozen v0.2 audit concluded `needs_revision` for 004/005 and `needs_evidence` for the other 21 tasks. It found false negatives for explicitly documented aliases: 和阗马钱 and 错金刀／金错刀／金刀. Version 0.2.1 adds these and their listed traditional-script forms. Before/after receipts and the original judgments remain separate. No judged model response drove the amendment.

Open naming questions include whether the historical reading 宋通元宝 counts as a current type name, and the acceptable granularity of names such as 大泉五千铜钱. International issuer/denomination/type depth also requires expert agreement. Exact aliases do not accept every semantically correct paraphrase.

The audit's built-in runtime adapter supports a different Sparkflare contract; all 23 actual built-in probes returned unsupported, so `runtime_checks_complete=false` remains. Custom CLI and native Harbor evidence are attached separately. No automated audit all-clear, scientific pass or release qualification is claimed.

`data/AUDIT_SUMMARY.json` is the current compact summary. The prior summary is retained as `data/AUDIT_SUMMARY.v0.1.json`. Raw snapshots, role-specific sources, cited evidence and sealed review records remain in private local storage.

## Model evidence and cost

[MODEL_PILOT.md](MODEL_PILOT.md) distinguishes the two direct-image diagnostics from the native Codex attempt. Both direct diagnostics produced valid but wrong v0.1 answers. In the native attempt the model inspected the exact original JPEG, tried an unavailable shell command and failed to write its required answer. After three requests, 41,545 received tokens exceeded the frozen future-dispatch stop threshold; the later request and common control were not forwarded. Reward 0 is a missing-output result, not pure visual accuracy.

There were no upstream retries or model switches. The initial setup failure had zero model requests and was repaired with the same pinned official client package. Model-capability metadata defaults and public networking are documented limitations. Actual provider billing is unknown; Harbor's USD 0.0740884 figure is an estimate. The host proxy has been stopped.

Mini was advertised but rejected by the actual route; no repeat inference was made merely because inventory still listed it. Claude was not listed and was not tested. WorkBuddy authentication had failed; zero WorkBuddy scout outputs are counted. Completed source searches and native research/audit contexts supplied the actual materials.

## Remaining research requirements

Independent numismatic labels and image-sufficiency judgments, source diversity, rights-cleared media, matched normal/uncertain controls, source/object/forgery-family splits and adequately calibrated baselines remain pending. The 12 diagnostic source cases and two teaching keys are not executable tests. Generic caution, source forgery labels and museum membership do not substitute for observable diagnostic evidence.

Local task contracts use reserved research IDs. The general Harness validator does not recognize this task-specific provider preflight or the local-only task registration; no global Harness READY or scientific-claim promotion is asserted. This bookkeeping limit did not change the user-authorized route, sealed-data boundary or observed local execution evidence.
