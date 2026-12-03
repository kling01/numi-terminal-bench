# Bounded native Harbor pilot artifact

This directory contains the exact request-limiting proxy and its offline tests, frozen contract/task hashes, sanitized receipts and the observed failure summary. The original run root is local `reports/harbor_gpt62/TSK-20261204-323`; it is excluded from Git. Commands in the receipts are historical paths, not automatic launch instructions.

## What can be replayed without spending

From the repository root:

```sh
python3 experiments/harbor_gpt62/TSK-20261204-323/proxy/test_budget_proxy.py
python3 -m unittest discover -s tests -p 'test_*.py'
```

The proxy tests use only temporary loopback fixture servers, fake tokens and disposable offline ledgers. They do not read the user credential helper or call the real provider. Task assets must be independently obtained under their source terms before offline Harbor oracle execution; see the main README.

The proxy source is byte-identical to the executed version. Its directory-depth-relative credential helper resolves to `tools/api_smoke.py`; only explicit `--live` enters that branch. A live ledger is permanently distinct from an offline ledger, and all dispatch reservations count across process restarts.

## Recorded model run

The native trial inspected the original image but failed to produce `answer.json`. The actual separate verifier emitted reward 0. Three requests returned 41,545 total tokens; a later dispatch was blocked at the frozen received-token stop. The common control was not sent. See `RESULT_SUMMARY.json` and [the interpretation](../../../docs/MODEL_PILOT.md). This is not identification accuracy on a valid submitted answer.

The initial automatic client setup failed before any model request. The recorded recovery used the same Codex 0.162.0 binary from the official Linux ARM64 npm package, verified against registry SHA512 and checked in an offline container. The package provenance and version check are preserved as `CLIENT_*.json`. Client binaries and their dependency files are not distributed here. Read-only mounts are recorded in the recovery command. Task input/scorer bytes did not change.

## Future live reproduction boundary

Live runs need an authorized provider credential, an opaque temporary proxy token, an explicit new protocol/budget and preserved request ledger. The existing eight-request ceiling and 30,000 received-token stop must not be reset to obtain a better outcome. No additional sampling is performed by this artifact. It is not a daemon or an overnight scheduler.

Keep credentials in a private host-only configuration and never in command arguments. The container gets only the opaque proxy token through its environment. Start one proxy, bind Docker access deliberately, and stop it in a `finally` block after Harbor ends. Pin/check the client before inference. Preserve failures, unknown provider billing and the observed default model-metadata warning.

The public-agent network profile does not enforce closed-book use. The original eight v0.1 fixtures and two direct-image diagnostics have different protocols; do not merge them into this native score.
