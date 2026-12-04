# Validation and research readiness

The current v0.4.0 release reports descriptive terminal-agent results on 22 public development tasks. Independent numerical verification does not replace expert numismatic label adjudication, which remains pending.

## Current checks

- All 154 formal trial outputs were independently rescored from the saved answer files. The saved-file scores, original separate-verifier rewards, schema outcomes, model/provider attribution, request counts and returned token totals agree. One auxiliary end-of-run existence flag disagrees with a documented correct saved file; it is retained and disclosed in the [diagnostic record](../data/research_diagnostics.json), with no score change.
- Each of seven provider/model routes completed a separate multi-round image/tool/file compatibility fixture. These synthetic checks are not coin-recognition scores.
- The frozen public source pack can be rebuilt locally: 310 compared task files match the formal profile, and the published dry-run launcher selects 22 tasks and excludes coin-id-004. This reproduction check called no model and started no Docker workload.
- The full repository test suite passed 95 tests after the research-profile adapter, launcher and public-result exporter were added. It covers state continuation, bounded retries, grading and complete/sanitized result export; it is not a scientific validity certificate.
- The public export retains 154 unique provider/model/task records, validates the independent QA bindings, and exports only selected answer, usage and tool-event metadata. It omits original images, request bodies, private reasoning and source-page contents.

See the [run provenance](../data/research_run_provenance.json), [public results](../data/research_results.json), [tool-event metadata](../data/research_tool_events.json), [protocol](RESEARCH_PROTOCOL.md) and [every source/ground-truth entry](TASK_CATALOG.md). The independent arithmetic tool is [recompute_terminal_results.py](../tools/recompute_terminal_results.py).

## Interpretation

This remains a small, purposefully selected, public development collection. It has no sealed test split, independent domain-expert adjudication or repeated-run variance estimate. Nineteen scored entries come from one museum. Different scripts and regions use different naming granularity. Exact aliases can reject valid unlisted synonyms. A correct name does not authenticate a specimen.

The score includes image inspection, tool use, internet access, API reliability, budget management and answer-file delivery. A missing file is not evidence of a wrong identification. Runtime and HTTP failures remain visible, including when an earlier saved answer earns credit.

## Historical evidence

The [v0.2.1 engineering and data audit](VALIDATION_v0.2.1.md) and [v0.3.0 results](LEADERBOARD_v0.3.0.md) remain separate. The original six-request adapter omitted returned continuation state; see [evaluation status](KNOWN_ISSUES.md). The current profile changes several factors together, so score differences cannot identify the effect of one repair. No outcome-based reruns or post-result alias changes were used.

## Recheck the public saved-answer scores

The public JSON contains every submitted `coin_type` that is safe to publish, the frozen alias lists and each recorded score. Recompute these without an API or Docker:

```sh
python3 - <<'PY'
import json
from pathlib import Path
from tools.verifier import grade_answer
results = json.loads(Path('data/research_results.json').read_text())
specs = {t['id']: t for t in json.loads(Path('data/research_task_specs.json').read_text())['tasks']}
for row in results['trials']:
    if row['answer_redacted']:
        raise SystemExit('An answer is redacted; this row requires the retained private audit.')
    reward = grade_answer(specs[row['task_id']]['expected'], row['answer'])['reward']
    assert reward == row['score'], (row['model'], row['task_id'])
print('All 154 published saved-answer scores agree.')
PY
```

This checks the published answers against the published gold, not the underlying provider identity, original task execution or label quality. The full private raw-artifact audit also reconciles original verifier output, requests and tool traces; its bindings are in the public provenance.
