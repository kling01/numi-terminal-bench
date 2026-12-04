# Research protocol and historical v0.2.1 condition

**Current executed protocol:** [version 0.3.0 open-internet terminal evaluation](TERMINAL_EVALUATION.md). This document retains the research design and historical v0.2.1 conditions. Current results are in the [terminal pilot table](LEADERBOARD.md).

Updated 2026-12-04. This is a development protocol, not an expert-validated or sealed benchmark.

## Research target and scope

The primary capability is identifying an ancient coin from supplied images. The secondary capability is finding and explaining evidence-supported diagnostic features: what is unusual, where it appears, how strongly it supports a hypothesis and what additional evidence could distinguish alternatives. A correct binary genuine/counterfeit verdict is not required for this secondary credit.

Eligible targets are premodern coin types across regions, with Chinese issues before Qing. Recent imitations of these types remain eligible as diagnostic candidates. Qing, Republican and modern collectible types are outside the active set. Prioritize regional and short-lived issues, cross-script types and ordinary controls. Do not equate a local mint with an independent polity, or few surviving examples with low historical mintage.

The active identification pack has 23 specimens and 25 original media files. Twenty specimens come from the National Museum of China, with one each from a CNG auction record, Ashmolean and the Vienna/KHM-led online exhibition. This source concentration limits generalization. Khotan is represented by a photograph plus a rubbing in one composite; these are not two photographic sides. Some images retain museum watermarks. All annotations remain pending independent numismatic review.

## Separate evidence conditions

| Condition | Agent receives | Valid interpretation |
|---|---|---|
| Visual only | Neutral filenames and original object images | Recognition and observations visible at delivered resolution |
| Reference assisted | Same images plus fixed comparison library | Selection and use of comparisons; not unaided visual knowledge |
| Measurement assisted | Images plus documented specimen-specific measurements | Interpretation of supplied measurements; not inferred XRF from pixels |
| Source reconciliation | Catalog descriptions, conflicts and lookup observations | Evidence handling, not direct physical authentication |

Version 0.2.1 identity tasks used the first condition in their instructions. Version 0.3.0 explicitly permits public research through terminal tools; it is a distinct open-internet condition. Evidence cases described in `EVIDENCE_SCORING.md` are draft follow-on material; no executable secondary score is claimed. If a diagnostic feature requires a reference or edge photograph, those inputs must be present in that task's condition. Lack of a detail in one photograph does not prove its physical absence.

## Primary score

Every active task writes `{"coin_type": "..."}` to `/app/output/answer.json`. The sole field has weight 1.0. Grading uses explicit accepted aliases, Unicode NFC and surrounding-whitespace removal. Missing/wrong answers receive 0. Duplicate keys, malformed JSON, nonfinite numbers, undeclared fields and wrong types invalidate the submission.

Accepted aliases are finite; unlisted correct wording can be rejected. Audit-discovered corrections require a separately versioned specification and retained old scores. Never add a model's answer merely to improve its score. Identity depth must be declared consistently: named type, issuer/denomination or broad type family are not interchangeable difficulty levels. The current Central Asian labels are development choices requiring domain review.

Report per-task outcomes and execution failures first. A future adequately sampled set should report per-type macro accuracy, hierarchically scored issuer/period/type and inscription character error rate as separate metrics. These extended metrics are not implemented in the current single-field scorer.

## Secondary evidence score

The draft human-reviewed rubric has three 0–2 dimensions: localized observation, proportionate inference and discriminating follow-up evidence. Keep the dimensions and unsupported-claim rate visible rather than folding them into primary identity accuracy. Detailed candidate keys are in [EVIDENCE_SCORING.md](EVIDENCE_SCORING.md).

Correctly identifying an observable inconsistency can earn credit even when final authenticity remains unknown. Generic caution earns no observation credit; an invented seam, corrosion color or chemical composition cannot earn evidence credit. A hypothesis should not become a certainty simply because the source labels an object a forgery. Penalize unsupported assertions, and use genuine/matched normal controls before reporting false-alarm or diagnostic performance. Present candidates lack an adjudicated genuine control set.

Each point must bind: specimen ID; source locator; exact image hash/version; observable region; allowed evidence condition; acceptable observation; valid and invalid inferences; alternative explanations; visibility limitations; reviewer disagreement. Historical evidence unavailable to the agent must not be a required visual answer.

## Label ontology

Record identity attribution, manufacturing period, authenticity status, determination source and image sufficiency separately. Distinguish historical official issue, historical circulating counterfeit, modern imitation/forgery, disclosed replica, altered genuine coin, and disputed/unknown object. An old circulating counterfeit may itself be a genuine historical artifact. An old base coin can have later recut letters.

A museum's holdings can include forgeries. An auction description, grading-company name or certificate number alone does not create a verified genuine label. Sale status, certificate match and physical authenticity are separate observations. Binary authenticity metrics require a defined contrast and independently reviewed specimen-level labels; they are not the current project's primary evaluation.

## Splits and controls

Group all views and repeat auctions of a physical object in one split. Group related transfer/cast copies and shared forgery families where appropriate. Include source-held-out and type-held-out conditions. Remove catalog titles, source URLs, authenticity labels, certificate numbers and oracle files from visual-only inputs; neutral filenames do not remove watermarks, background cues or prior exposure to public collection images.

Use image-free, OCR-only, source/background and fixed-reference baselines under matched budgets. Include worn genuine coins and ordinary manufacturing variation to measure false suspicion. Compare a deliberately selected difficult subset separately from a representative sample. Public development gold makes these examples unsuitable as a sealed test set.

## Historical v0.2.1 execution and evidence

Harbor 0.27.0 provides task containers, artifact transfer and separate verification. The agent image contains no gold or reference solution. The offline profile is used for reference execution; the public-agent profile permits model API access and other internet access. Instructions prohibit source lookup, but the latter is not a firewall-enforced closed-book setting. Native traces must demonstrate actual image access before attributing a result to vision.

The small paid pilot is frozen to provider-reported `gpt-6.2-sol`, native Codex 0.162.0, two predetermined tasks, one attempt each, serial execution, at most four upstream requests per task and eight total. A durable host proxy enforces request counts across crashes. Requested output tokens and a received-token stop threshold are not guaranteed currency limits. Preserve provider errors, unknown tokens/cost and parameter noncompliance. See `MODEL_PILOT.md` for observed outcomes.

Direct image API diagnostics and native terminal-agent scores must remain separate. Oracle success checks engineering consistency, not model ability. No model ranking, ancient-authentication accuracy or commercial reliability claim is supported by this development sample.

## Training and publication

A future training study should use rights-cleared images and records, physical-object deduplication, expert type/inscription/evidence annotations and source/object/family-separated splits. Compare supervised adaptation and retrieval-assisted inference. Measure transfer to unseen specimens and sources, supported observations, unsupported claims and useful abstention. Better recall of coin names alone does not imply better general reasoning.

For an ACL-oriented paper, the candidate contribution is evidence-grounded explanation and uncertainty under controlled evidence conditions. Terminal packaging and more unusual names are engineering/domain choices, not sufficient novelty. Direct comparison with relevant cultural-heritage benchmarks, adequate independent review, meaningful baselines and media rights remain required; no acceptance probability is asserted.
