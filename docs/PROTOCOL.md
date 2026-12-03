# Numi Terminal Bench protocol v0.1

## Two primary questions

1. Can an agent identify an unfamiliar artifact from visible details, and improve its identification when given relevant reference material?
2. Can it distinguish genuine objects, forgeries, and cases where the supplied evidence cannot support a conclusion?

Chinese coins are the first domain, with Xinjiang examples used as a source of long-tail inscriptions, regional issues, and cross-script ambiguity. The benchmark is not restricted to Xinjiang. Modern collectible coins currently provide a small authenticity control; they must be reported separately from ancient coins and other antiques.

## Tasks and evidence conditions

| Condition | Inputs | What a score can support |
|---|---|---|
| Visual only | Neutral filenames, original object images | Photo-based identification or discrimination on those images |
| With references | The same images plus a fixed reference library | Reference selection and evidence use |
| With measurements | Images and documented weight, size, composition or microscopy | Interpretation of supplied measurements |
| Source reconciliation | Catalog records, auction metadata, certificate-query observations | Correct evidence handling and catalog decisions |

These conditions must have distinct results. Providing a chemical assay cannot be reported as visual authentication. A blocked certificate page cannot be labeled counterfeit. A museum page or auction description may support a type attribution while lacking a truth label for authenticity.

## Authenticity ontology

Store `identity_attribution`, `manufacture_period`, `authenticity_status`, `label_basis`, and `visual_sufficiency` separately. The expanded corpus will distinguish:

- Authentic ancient or historical object.
- Modern forgery made to pass as an older object.
- Contemporary counterfeit: an old counterfeit made for circulation, which may itself be a genuine historical artifact.
- Disclosed replica or later copy.
- Altered genuine object, including modified dates or added marks.
- Disputed or unknown status.

Only cases with an explicit specimen-level determination are eligible for binary authenticity scoring. Museum-labeled forgeries and expert case articles are candidate label sources; the level of evidence is retained. Unknown and disputed cases form a separate abstention test after expert adjudication. Do not silently force all copies or all old counterfeit coins into one binary category.

## Present scoring

The development tasks require a UTF-8 JSON object with declared fields. The verifier checks types and exact accepted values after NFC normalization and surrounding-whitespace removal. Each field has an explicit weight; the weights sum to one. Missing fields earn no credit. Malformed JSON, duplicate keys, nonfinite numbers, wrong types, and undeclared fields invalidate the submission.

The present score is a task-specific engineering measure. It does not assess the quality of a free-form explanation. Accepted aliases are explicit and may be expanded after independent review, with a new task version. Reference-answer success proves packaging and scorer consistency; it does not establish difficulty or scientific validity.

## Proposed full evaluation

For identification, report per-type macro accuracy, inscription character error rate, and confusion among visually similar types. Report rare/common strata only under a documented coverage measure; historical mintage, surviving population, auction frequency, and frequency in the collected corpus are different variables.

For authenticity, report genuine and counterfeit recall, balanced accuracy, the rate of fakes incorrectly accepted as genuine, and risk versus answer coverage when abstention is permitted. Keep undisclosed modern forgeries, disclosed replicas, and contemporary counterfeits separate. Obtain uncertainty intervals at the physical-object or forgery-family level, rather than treating multiple photographs as independent observations.

Before reporting a model ranking, freeze a sample manifest, prompts, image preprocessing, reference access, budgets, model/provider versions, and failure handling. Preserve failed calls and abstentions. Compare visual-only, OCR-only, text-only, and reference-assisted controls under matched data and budgets. Include a source-background baseline and a filename/metadata leakage check.

## Splits and contamination

All photographs of the same physical object belong to one split, including repeat auctions. Related counterfeit dies or transfer-die families should also be grouped. The NGC article with three 1912 Li Yuan-Hung counterfeits explicitly discusses repeated die defects; splitting those siblings independently would overstate generalization.

Use source-held-out and type-held-out evaluations in addition to ordinary object splits. Do not put page titles, source URLs, authenticity captions, slab labels, certificate numbers, or oracle material into a visual-only input. Neutral filenames help but do not remove photographic or watermark cues. A newly taken photograph does not guarantee that the model has never seen the same object.

The current eight tasks are public development cases. A future sealed test set must be separately collected and adjudicated. This repository cannot be used as evidence that the model has not encountered the examples in training.

The independent development audit identified evidence-avoiding shortcuts in `coin-reference-003` and `auction-evidence-006`. Both are diagnostic-only and excluded from performance aggregation. Their continued presence supports debugging and redesign, not a claim that all eight tasks qualify for a scientific test set. The other six tasks also remain scientifically uncalibrated.

## Label review and scope

Preserve source facts and expert interpretations separately. Two independent numismatic reviewers should resolve identity and authenticity labels, with disagreements retained. For disputed objects, expert agreement on what the supplied images can justify matters as much as the final object-level verdict. Lab conclusions must be attached to the exact specimen and method.

The initial pilot deliberately includes source conflicts and ordinary controls. It is not sampled to estimate the prevalence of fakes in the market. Selecting only examples a model fails on creates a stress test; such a collection should not be presented as representative accuracy.

## How training could use this resource

A prospective training pipeline is: rights-cleared object images and catalog records → specimen-level deduplication → expert inscription/type/evidence annotations → train/dev/test split by object and forgery family → supervised adaptation for structured identification and evidence use → held-out and source-shift evaluation. Retrieval over a curated reference library is a separate arm, not evidence of memorized recognition.

Measure whether improvement transfers to unseen types, sources, and counterfeit families, and whether correct abstention improves without simply suppressing all answers. This design can test domain improvements. It cannot establish a gain in general reasoning merely because a model learns more coin names.

## Publication stage

The repository is a reproducible prototype and source study. A full benchmark paper still needs adequate independently reviewed specimens, rights-cleared release assets, baseline calibration, uncertainty analysis, and explicit novelty comparison. A protocol preprint must clearly identify that stage and contain no invented performance table.
