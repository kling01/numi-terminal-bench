# Evaluation status

## Historical v0.3.0 results

The published 7/23 (`gpt-6.2-sol`) and 4/23 (`gpt-6-sol`) are reproducible outcomes of the original six-request protocol. They are not reliable evidence of the models' underlying coin-recognition accuracy, nor a clean comparison of model capabilities.

A subsequent audit found a continuation defect in the original custom agent: it omitted provider-returned reasoning state when constructing later Responses API requests. In the GPT-6.2 run, 44 returned reasoning items had a subsequent request but were not forwarded. Tool-result text and supplied-image metadata were retained. The defect is corrected in a versioned successor adapter; the original adapter and results remain available for historical reproduction.

The original environment also lacked common image and retrieval tools. Requests spent discovering or installing tools consumed the six-dispatch budget. Four GPT-6.2 trials requested a crop on their final allowed dispatch, leaving no model request to inspect that crop. Transport retries counted toward the same limit. These conditions confound recognition, research, tool setup, and answer delivery.

Of GPT-6.2's 16 zero-credit trials, 15 submitted no answer file and one submitted a rejected name. Missing submissions do not establish an identification error. They also do not prove that additional time or a corrected adapter would produce a correct answer. The matched diagnostic below tests continuation handling under the old limits. The broader successor is a separate multi-factor configuration, not a causal test of one repair.

No historical score or accepted-name list has been changed. The separately versioned [v0.4.0 research profile](RESEARCH_PROTOCOL.md) now has [independently recomputed results](LEADERBOARD.md) on 22 scored types with seven configurations. It changes continuation handling, tools, budgets and pairing language together; score differences do not isolate any one factor.

## Matched continuation diagnostic

A separate diagnostic selected coin-id-002, 003 and 014 before dispatch, using the same model, source images, original environment, prompt and six-request budget. Both the original adapter and the continuation-preserving successor scored 1/3: 003 correct; 002 and 014 missing. All 30 HTTP calls returned 200, with 36,603 provider-reported tokens. Only one successor continuation carried nonempty opaque state before a later model response. The two missing-file pairs had no replayable reasoning before their stopping points. Equal observed scores therefore do not establish that the defect was harmless, nor a general performance effect. [All six outcomes and mechanism counts](../data/continuation_diagnostic.json) remain separate from the main table.

## Current-profile limitations

The research profile still has bounded wall time, per-request timeout and cumulative context-token usage. Transient API errors can consume time even when logical turns remain. Correct files, unaccepted names, abstentions, invalid files, missing files and execution stop statuses are reported separately. The expanded environment does not prove that every public site is reachable or that a network command retrieved useful evidence. Python package versions and the base image are pinned; OS/transitive dependencies are not fully locked.

## Data scope

The 23-entry catalogue, including 22 currently scored tasks, uses source-catalogue names, not independently adjudicated expert labels. Public image exposure during model training is unknown. The Khotan image includes a photograph and a rubbing whose physical pairing has not been verified. The active task tests coin-type identification, and this pairing must not be used as evidence about an individual object's condition or authenticity.

The current package does not establish a genuine/forged test set. A catalogue attribution or a successful identification is not an authentication verdict.

## One contradictory completion flag

For `gpt-5.6-luna` on coin-id-005, the adapter reported `answer_file_present=false` and `answer_not_written`, while the model's synchronous write-and-cat command, the collected regular file and the separate verifier all establish the correct saved answer `一刀平五千`. The saved file earns 1 under the unchanged rubric. The raw flag/status remain unchanged and are disclosed as an auxiliary diagnostic false negative. The final existence probe suppresses exceptions, so the precise cause of its failure is not recorded; a timeout is not asserted. [The diagnostic record](../data/research_diagnostics.json) keeps this separate from score arithmetic. The initial QA failure is retained privately alongside the reviewed successor verdict.

## A possible omitted name

On coin-id-022, GPT 6.2-astra submitted 喀喇汗王朝迪尔汗银币. The polity matches the catalogue label and 迪尔汗 may be a rendering of dirham. This candidate alias is outside the frozen list and remains unadjudicated. The strict score is 0. See the [task and submissions](RESEARCH_EXAMPLES.md#coin-id-022--喀喇汗王朝迪拉姆).
