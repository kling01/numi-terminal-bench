# Evaluation status

## Historical v0.3.0 results

The published 7/23 (`gpt-6.2-sol`) and 4/23 (`gpt-6-sol`) are reproducible outcomes of the original six-request protocol. They are not reliable evidence of the models' underlying coin-recognition accuracy, nor a clean comparison of model capabilities.

A subsequent audit found a continuation defect in the original custom agent: it omitted provider-returned reasoning state when constructing later Responses API requests. In the GPT-6.2 run, 44 returned reasoning items had a subsequent request but were not forwarded. Tool-result text and supplied-image metadata were retained. The defect is corrected in a versioned successor adapter; the original adapter and results remain available for historical reproduction.

The original environment also lacked common image and retrieval tools. Requests spent discovering or installing tools consumed the six-dispatch budget. Four GPT-6.2 trials requested a crop on their final allowed dispatch, leaving no model request to inspect that crop. Transport retries counted toward the same limit. These conditions confound recognition, research, tool setup, and answer delivery.

Of GPT-6.2's 16 zero-credit trials, 15 submitted no answer file and one submitted a rejected name. Missing submissions do not establish an identification error. They also do not prove that additional time or a corrected adapter would produce a correct answer. A matched, separately reported diagnostic and a uniform successor evaluation are needed to measure those effects.

No historical score or accepted-name list has been changed. Live successor results will be published only after independent recomputation, with their own protocol and version.

## Data scope

The 23 public development tasks use source-catalogue names, not independently adjudicated expert labels. Public image exposure during model training is unknown. The Khotan image includes a photograph and a rubbing whose physical pairing has not been verified. The active task tests coin-type identification, and this pairing must not be used as evidence about an individual object's condition or authenticity.

The current package does not establish a genuine/forged test set. A catalogue attribution or a successful identification is not an authentication verdict.
