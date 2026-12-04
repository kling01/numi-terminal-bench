# Harbor task engine

> Historical v0.2.1 record. For the current v0.3.0 protocol and full23-task pilot, see [Terminal evaluation](TERMINAL_EVALUATION.md) and [results](LEADERBOARD.md).

The active v0.2.1 pack checks 23 ancient-coin identity answers. Diagnostic evidence scoring is a separate draft. This engine does not establish expert gold labels or visual-authentication performance. A reference answer scoring 1.0 is an engineering consistency check; observed model pilots are reported separately in [MODEL_PILOT.md](MODEL_PILOT.md).

The generator targets Harbor 0.27.0. The default image is the official `python:3.11.9-slim-bookworm`, pinned to the locally observed digest `sha256:8fb099199b9f2d70342674bd9dbccd3ed03a258f26bbd1d556822c6dfc60c317`. `--base-image` can override this explicitly. Neither Dockerfile installs packages. The verifier uses only Python's standard library.

## Build locally

From the repository root:

```sh
python3 tools/build_tasks.py --spec data/active_task_specs.json --out tasks_identity
```

This default uses the `public-agent` compatibility profile: a container-based model client can reach its API, while the separate verifier uses Docker's static `network_mode: none`. **The evaluated agent can reach other internet hosts too; this profile does not enforce a closed-book benchmark.** Network profiles are selected explicitly with `--network-profile` and recorded in `build_manifest.json`.

The spec can be a JSON array of task objects, or an object containing a `tasks` array. With the conventional `data/active_task_specs.json` path, image paths resolve relative to the repository root. Use `--repo-root PATH` for a different layout. No URL is fetched by the generator.

```json
{
  "id": "example-reading",
  "title": "Read an inscription",
  "category": "inscription",
  "modality": "image",
  "instruction": "Inspect the supplied image and report the inscription.",
  "materials": [
    {"path": "context.txt", "content": "Original task context goes here."}
  ],
  "image_assets": [
    {
      "filename": "specimen_a.jpg",
      "path": ".private/assets/source-image.jpg",
      "source_id": "source-record-id",
      "url": "https://example.invalid/original-source",
      "sha256": "REPLACE_WITH_THE_ACTUAL_64_CHARACTER_SHA256"
    }
  ],
  "answer_schema": {"inscription": "string", "source_id": "string"},
  "expected": {
    "inscription": {"accepted": ["EXAMPLE_LABEL"], "weight": 0.75, "allowed_types": ["string"]},
    "source_id": {"accepted": ["source-record-id"], "weight": 0.25, "allowed_types": ["string"]}
  },
  "oracle_answer": {"inscription": "EXAMPLE_LABEL", "source_id": "source-record-id"}
}
```

This is a format illustration, not a real coin sample or runnable manifest. Text tasks use `modality: "text"` and may set `image_assets: []`. Each image's public filename is independent of its source filename. Use neutral filenames when source names would reveal answers.

`answer_schema` contains human-readable field descriptions and is shown in the instruction. Its keys must match `expected`. It is not a JSON Schema interpreter. Each field requires a nonempty `accepted` array and a positive finite `weight`; weights must sum to 1 within numerical tolerance. Declare `allowed_types` independently of accepted gold values, choosing from `string`, `integer`, `number`, `boolean`, `array`, `object`, and `null`. This preserves legal union types such as `["integer", "null"]` when the gold value is only `null`. For compatibility with older manifests, a missing `allowed_types` still derives type constraints from accepted values; new benchmark specs should declare it explicitly. Every accepted value must belong to its declared type union. Put citations in an explicit top-level answer field with its own accepted values; there is no implicit `required_citations` rule.

Image `path` is a local relative path. If omitted, it defaults to `assets/cache/<source_id>/<filename>`. An optional `sha256` is checked before copying. The copied file is checked again against the observed hash. Missing images cause an error by default. `--allow-missing-assets` creates an explicitly **incomplete** task, records missing filenames in `build_manifest.json`, and leaves the asset absent. The generated Dockerfile checks for each declared image and fails to build if one is absent. An incomplete task must not enter evaluation.

Materials are UTF-8 text provided inline. Task IDs and paths are validated; duplicate IDs and filenames, traversal paths, paths outside the repository, invalid scoring contracts, and reference answers that cannot earn full credit are rejected. Rebuilds replace only directories marked as generator-owned and leave unrelated files alone. Existing unowned task directories cause an error.

## Separation of agent and verifier

Each task has this layout:

```text
instruction.md
task.toml
environment/
  Dockerfile
  materials/             # public task text only
  assets/                # locally materialized images with neutral filenames
tests/
  Dockerfile
  test.sh
  verifier.py
  expected.json
solution/
  solve.sh
  answer.json
```

The agent image's build context is `environment/`. Its Dockerfile copies only `materials/` and `assets/` into `/app`. It contains no grading rules, reference answer, or verifier. Input material paths appear in the instruction as `/app/materials/...` and image paths as `/app/assets/...`.

The task declares `environment_mode = "separate"` for the verifier, with `artifacts = ["/app/output/answer.json"]` at the task level. Harbor builds the verifier from `tests/`, collects the agent's answer after execution, and restores that artifact to the same path in the verifier container. `tests/test.sh` grades it there.

| Profile | Agent container | Separate verifier | Intended use |
| --- | --- | --- | --- |
| `public-agent` (default) | Ordinary Docker networking; provider APIs and other internet hosts remain reachable | Static Docker Compose `network_mode: none` | Local client compatibility; no enforced closed-book claim |
| `offline` | Static Docker Compose `network_mode: none` throughout its lifecycle | Static Docker Compose `network_mode: none` | Oracle and nop engineering checks; cannot call a model API from inside the container |
| `provider-allowlist` | Harbor evaluated-phase hostname allowlist: `api.anthropic.com`, `codex.sidereus-ai.com`, `api.openai.com`; setup baseline remains public | Harbor `no-network` phase policy | Hosts whose kernel supports Harbor's egress-control sidecar; unavailable on the observed development host |

For the two static Docker profiles, task-level Harbor policies remain consistently `public` to avoid asking Harbor for its unsupported dynamic firewall implementation. The `docker-compose.yaml` overlay is the enforcement mechanism for each container listed as statically offline above. This is an explicit, versioned configuration choice, not a silent fallback from a requested allowlist. The generator never silently changes `provider-allowlist` to another profile.

On 2026-12-04, the actual development host reported Docker Desktop 4.38.0, Engine 27.5.1, and LinuxKit 6.12.5. Harbor's pinned Alpine probe exited 1. Reading the same daemon kernel's `/proc/config.gz` showed `# CONFIG_NFT_FIB_INET is not set`. Therefore Harbor 0.27.0 rejects both its own hostname-allowlist and no-network capabilities on this host. Merely making setup and agent phase policy strings agree would not solve that missing capability. No installed Harbor source, kernel, or Docker daemon configuration was modified.

The native parser and Docker Compose consumer tests verify phase policies, separate build contexts, artifact paths, and effective static Compose settings. Actual container checks are recorded under `reports/harbor/`. API-host allowlisting is **not effective on the observed host**, and public-agent results cannot be labeled as enforced closed-book results. Static verifier isolation preserves the gold-material boundary but does not prevent a publicly networked agent from retrieving outside information.

An agent must produce `/app/output/answer.json`. The `solution/` files are for Harbor's oracle engineering check and must never be copied into an evaluated agent's image. Repository access itself is not a sealed evaluation environment; keep the evaluation gold separate when running models outside Harbor.

## Scoring contract

```sh
python3 tools/verifier.py \
  --expected tasks_identity/TASK_ID/tests/expected.json \
  --answer /path/to/answer.json \
  --out /path/to/verifier-logs
```

The expected file is the task's `expected` object, without an additional wrapper. The command writes `reward.txt` and `details.json`; under Harbor their directory is `/logs/verifier`.

The generated instruction exposes each field's weight in a scoring table without exposing accepted gold values. This disclosure was added after an independent alignment review and a failing regression test.

- Each top-level field is matched against a complete accepted JSON value. Matching earns that field's weight; a wrong value earns zero.
- Strings are compared after trimming surrounding whitespace and Unicode NFC normalization. There is no substring matching, case folding, transliteration, synonym inference, or fuzzy matching.
- Arrays preserve order. Objects preserve exact keys; object key order does not matter. Comparisons recurse through values. Finite JSON numbers compare numerically, so `1` and `1.0` agree; booleans never equal numbers.
- Missing fields earn zero without renormalizing the remaining weights. An incomplete answer cannot receive full credit.
- A value of a declared legal type but factually wrong receives zero for that field, preserving other correct fields' credit. For example, if a field permits `integer` or `null` and its gold is `null`, submitting integer `999` is incorrect, not a schema failure. An explicit `integer` requires a JSON integer token; booleans and fractional/float tokens are not integers. `number` accepts finite integer and float values, excluding booleans.
- Unknown keys, incompatible types, non-object answers, duplicate JSON keys at any level, malformed UTF-8 or JSON, and non-finite numbers invalidate the whole answer and yield zero. Numeric overflow such as `1e9999` is rejected as well as literal `NaN` and `Infinity`.
- Missing/nonregular answer files, symbolic links, and answers exceeding 1 MiB fail closed. Submitted strings are never executed as code or commands.
- An invalid answer exits 0 after emitting its zero score so Harbor can record an ordinary evaluation failure. An invalid **expected configuration** emits zero and exits 2, distinguishing a broken task from a wrong answer.

The details file reports schema errors and per-field status without including accepted gold values. This deterministic score is not a confidence calibration metric or a substitute for expert adjudication.

## Verification

Run the complete repository test suite:

```sh
python3 -m unittest discover -s tests -p 'test_*.py'
```

The tests invoke the real command-line tools against temporary, hand-authored fixtures. They cover full and partial credit, missing fields, type coercion, unknown keys, duplicate keys, non-finite values, invalid weight sums, non-execution of submitted strings, image hash mismatches, missing assets, path traversal, regeneration, and separation of oracle labels from the agent build context. The fixtures have no scientific status and never become benchmark samples.

The implementation was developed after observing failing tests for the missing generator and verifier, then made to pass. The network-profile regression tests first failed on the missing profile argument/default behavior and then passed after implementation. Harbor 0.27.0's own `Task` loader and `resolve_verifier_environment_definition` are exercised on a generated fixture: they select `separate`, the `tests/` build context, bundled tests, and the declared answer artifact. Docker Compose itself consumes the static overlays in configuration tests.

For a fully materialized task set, build a separate offline copy for engineering verification:

```sh
python3 tools/build_tasks.py --spec data/active_task_specs.json --out reports/harbor/offline-tasks --network-profile offline
harbor run --path reports/harbor/offline-tasks --agent oracle --env docker --n-concurrent 2 --jobs-dir reports/harbor
```

Read the resulting per-task rewards and errors; do not infer success from job creation. Public releases should include code, original instructions, metadata/provenance, and materialization instructions. Museum/auction image files require their own rights decision; local copying does not confer permission to redistribute them. Preserve the private asset and generated-image exclusions in the repository's publishing rules.
