# GPT 6.2 pilot results

> Historical v0.2.1 record. For the current v0.3.0 protocol and full23-task pilot, see [Terminal evaluation](TERMINAL_EVALUATION.md) and [results](LEADERBOARD.md).

Checked 2026-12-04. The selected reference route is native Harbor/Codex using provider-reported `gpt-6.2-sol`. **One native task was attempted and received reward 0 because no answer file was produced; it is an integration failure, not a valid coin-identification submission.** Two earlier direct-image diagnostics are reported separately. No leaderboard or ancient-authentication score is available.

## Native Harbor trial

| Field | Observed result |
|---|---|
| Task | `coin-id-001`, Dali Yuanbao |
| Runner | Harbor 0.27.0; Codex CLI 0.162.0; Docker; separate verifier |
| Model route | Sidereus Responses; requested and returned `gpt-6.2-sol` on all three forwarded requests |
| Image inspection | `view_image` called on `/app/assets/specimen_a.jpg`; delivered JPEG bytes/hash match the original 800 × 1858 input |
| Agent text | Described the coin as 大元通宝; this text was not substituted for an answer file |
| Submission | No `/app/output/answer.json` |
| Observed failure | Shell command `apply_patch` was unavailable; the next model request was blocked by the received-token stop policy |
| Native verifier | Reward 0.0, `invalid_answer`, missing/nonregular answer file |
| Agent exception | `NonZeroAgentExitCodeError` |
| Forwarded requests | 3; one later dispatch blocked; no upstream retry or model fallback |
| Reported usage | 41,211 input + 334 output = **41,545 tokens**; 6,144 input tokens marked cached |
| Cost | Provider invoice unknown; Harbor estimated USD 0.0740884, which is not a billing receipt |
| Second planned task | `coin-id-003`, Kaiyuan control: **not dispatched**, because the token stop had been reached |

The first setup attempt timed out while installing dependencies and forwarded zero model requests. Its original receipt is preserved. An official, registry-integrity-verified copy of the same pinned Codex client was then mounted read-only; an offline container confirmed `codex-cli 0.162.0`. Task instructions, images, scorer, model, reasoning setting and call limits were unchanged. This was a zero-call setup recovery, not a second sample after a wrong model answer.

Codex warned that exact model metadata was unavailable and used default capability metadata. The provider model was not switched. The observed tool path was `view_image → exec_command → exec_command`; no external source lookup was observed. Public agent networking nevertheless remained permitted, so this does not establish a firewall-enforced closed-book evaluation.

Do not interpret the native reward as “GPT identifies 0/1 coins”: the required output was missing and execution did not complete normally. The incorrect name in the trace is a qualitative observation. The common-type control was not run, so these results cannot compare rare versus common coins.

## Frozen budget and stopping behavior

The contract allowed at most two predefined tasks, one model attempt per task, serial execution, four upstream requests per trial and eight overall. A durable SQLite proxy reserved each dispatch before sending it and retained counts across restarts. Requested output limit was 2,048 tokens, reasoning `low`, request deadline 90 seconds and agent timeout 180 seconds; upstream and whole-model-attempt retries were disabled.

A separate policy stops **future** dispatches once received usage reaches 30,000 tokens. It is not an absolute token/currency ceiling: request 2 brought the known cumulative total to 26,943; request 3 brought it to 41,545; request 4 was rejected before forwarding. The budget was not enlarged and the control was not sampled. All three completed requests returned usage; there are no unknown-usage dispatches in this native run. The host proxy was stopped after the trial.

The native client input overhead was substantial (12,440 input tokens in its first request). Any future cost comparison needs a new, explicit protocol accounting for client overhead and caching. Do not reset this ledger, retry this task to obtain a passing answer, or silently use a cheaper/different model.

## Earlier direct-image diagnostics

These used the original v0.1 inscription-and-reading-order tasks, with one request each and no terminal/tool use. They do not measure the current one-field Harbor task under the same conditions.

| Specimen | Submitted inscription | Source-supported inscription | v0.1 reward | Reported tokens |
|---|---|---|---|---|
| Dali Yuanbao | 大元通寶 | 大历元宝 | 0; inscription and reading order both wrong | 2,676 |
| Jianzhong Tongbao | 开元通宝 | 建中通宝 | 0; inscription and reading order both wrong | 2,718 |

Both HTTP responses completed with the requested model ID, and their raw answers were recomputed through the actual scorer CLI. Total reported usage was 5,394 tokens; actual provider cost was not supplied. The Jianzhong response reported 2,170 output tokens despite a requested 1,024-token limit, so a requested output setting alone did not establish spend control.

The two images were deliberately selected development examples. They do not establish accuracy across Xinjiang coins, ancient coins, rare types or authenticity tasks. No model-specific gold/alias amendments were made from these answers.

## Mini and model inventory

The provider advertised 31 IDs, including `gpt-5.4-mini`, `gpt-6.2-sol` and `gpt-6.2-astra`, with no Claude ID. The Mini Responses route previously returned HTTP 400 unsupported. A fresh inventory read confirmed the advertisement but did not make another inference request. Mini was therefore not used as a rehearsal model. The earlier successful 59-token GPT 6.2 text connectivity response is separate from both evaluations.

Current-turn generation calls: two direct diagnostics plus three native requests, 46,939 reported tokens combined. The earlier connectivity calls are not included in that sum. Actual aggregate billing remains unknown.

## Reproduction artifacts

Sanitized results are in `data/MODEL_PILOT_RESULTS.json` (direct diagnostic) and `data/NATIVE_HARBOR_PILOT_RESULTS.json` (native trial). Frozen task/image hashes, independent audit findings, source-backed alias amendments and the active manifest are separately versioned. Raw sessions, source-image bytes, budget ledger and setup failures remain private local research artifacts.

The native run used v0.2 tasks. v0.2.1 changes only accepted aliases in `coin-id-004` and `coin-id-005`; the pilot tasks are byte-identical. Diagnostic evidence scoring and binary ancient-coin authenticity were not evaluated.
