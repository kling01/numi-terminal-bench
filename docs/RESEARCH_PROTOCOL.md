# Research profile · v0.4.0

Numi Terminal Bench uses a custom multimodal agent through Harbor 0.27.0. This is an identification pilot with terminal tools and public research access. It is not an official Terminal-Bench score or an evaluation of a native Codex/Terminus2 agent.

## Inputs and scoring

The catalogue contains 23 coin-type groups. The research profile scores 22 of them, using 24 original image files. `coin-id-004` is retained as an unscored catalogue example: its museum label is supported, but the physical pairing of its photograph and rubbing has not been independently verified. This exclusion was declared before the successor model runs. Historical 23-task results remain unchanged.

Agents receive neutral local image paths and the question. They may inspect images, crop or enlarge them, and consult public references. They must not retrieve this benchmark's answers, reference solutions, or hidden evaluation files. The model must write `/app/output/answer.json`, containing one string field, `coin_type`. A separate verifier with static Docker networking disabled applies the frozen accepted-name list after whitespace trimming and Unicode NFC normalization.

A correct accepted name earns one point. `unknown`, an unaccepted name, a malformed file and a missing file earn no credit, with their distinct outcomes retained. A final chat message or a search query is not a submitted answer. The exact-name rubric has different taxonomic depth for Chinese inscription names and Central Asian polity/type names; the collection is not an expert-adjudicated authentication dataset.

## Harbor task layout

Each coin type is a Harbor v1.0 directory task. The [example job](../examples/research_job.json) configures the adapter and task list for the [v0.4.0 run](../data/research_run_provenance.json).

```text
tasks_research/coin-id-001/
├── instruction.md                 # prompt and required response file
├── task.toml                      # timeouts, resources and artifact collection
├── environment/
│   ├── Dockerfile                 # agent image and tools
│   └── assets/                    # local source photograph(s)
├── solution/
│   ├── solve.sh                   # oracle entry point
│   └── answer.json                # reference answer for the oracle
└── tests/
    ├── Dockerfile                 # separate verifier image
    ├── docker-compose.yaml        # verifier network_mode: none
    ├── expected.json              # accepted names
    ├── test.sh                    # verifier entry point
    └── verifier.py                # strict JSON and exact-alias grading
```

The adapter is `tools.numi_terminal_agent_v3:NumiVisionTerminalAgentV3`. The task environment requests 1 CPU, 1,024 MB RAM and 2,048 MB storage. The image build limit is 300 seconds and the verifier execution limit is 60 seconds. `task.toml` leaves the verifier's Harbor dynamic network setting public for Docker kernel compatibility. The separate verifier actually runs with networking disabled by `tests/docker-compose.yaml`.

## Tools and limits

The agent can call `shell`, `view_image` and `finish`. Public retrieval runs through commands in the task container; the scaffold does not supply a provider-native `web_search` tool or a managed search API. Website reachability and retrieved content vary, so permission to access the internet is not a guarantee of successful search. Original image bytes enter the model context after a successful `view_image` call. The environment includes curl, CA certificates, ImageMagick, Pillow 12.0.0, requests 2.32.5 and beautifulsoup4 4.14.2. These tools support public retrieval and image inspection without spending task turns installing them.

| Setting | Every scored trial |
|---|---:|
| Attempts per coin type | 1 |
| Logical model requests | At most 24 |
| HTTP attempts including retries | At most 30 |
| Transient retries per logical request | At most 3 |
| Requested output tokens per response | At most 4,096 |
| Cumulative reported-token stopping threshold | 60,000 |
| Agent loop | 480 seconds |
| Harbor outer agent timeout | 485 seconds |
| Concurrent-trial launch target | 50 |
| Concurrent environment setup / verifier phases | 2 |

The completed run observed a peak of 25 overlapping HTTP request intervals. This is a different measure from the configured pool of 50 trials. The job makes one attempt per model and task and disables trial-level retries. The transient HTTP retries in the table are internal to an individual trial.

Transport retries preserve the payload and do not consume additional logical turns. A failed HTTP attempt still consumes the separate transport-attempt limit and wall time. Each HTTP request retains the original 60-second timeout ceiling. Authentication, quota and model-identity errors do not silently switch providers or models. The token threshold is checked after a response, so one response can cross it. Reported cumulative tokens include repeated context; they are not unique text tokens or a currency invoice.

The successor preserves all Responses output items in order and returned Chat `reasoning_content` where applicable. It does not change the provider's default reasoning-effort setting. Responses and Chat are distinct API transports; the task, tools, limits and deterministic grading are shared. Model identifiers are checked against provider responses, which do not independently attest to underlying weights.

Every model first completes a separate synthetic multi-round fixture requiring it to read a marker file, view an image and save a correctly graded JSON answer. Compatibility success does not establish benchmark performance. Formal results retain all dispatched trials; no outcome-based reruns or post-hoc alias changes are allowed.

## Reproduction

Install Python 3.12+, Docker and Harbor 0.27.0. Obtain source images according to their terms, then materialize the historical source pack and the research successor:

```sh
python3 tools/fetch_assets.py --manifest data/active_image_manifest.json
python3 tools/build_tasks.py --spec data/terminal_task_specs.json --out runs/source_tasks --agent-timeout-sec 180
python3 tools/build_research_tasks.py --source runs/source_tasks --out runs/research_tasks
python3 tools/run_research.py --tasks-dir runs/research_tasks --model gpt-6.2-sol --protocol responses --provider sidereus --job-name numi-research-demo --dry-run
```

The examples build into fresh `runs/` directories because the public task metadata already exists and the successor builder refuses to overwrite an existing pack. Choose new output directories if these example directories already exist. The launcher selects the 22 scored tasks and the frozen research profile. To use another compatible route, change the exact `--model`, `--protocol` (`responses` or `chat`) and `--provider` arguments. Repeat `--model` for models sharing the same route. Set `NUMI_API_BASE` and `NUMI_API_KEY` securely in the host shell. Choose a new job name for each independently declared run; the launcher refuses an existing output directory.

Run with the Python interpreter in the environment where Harbor was installed:

```sh
python3 tools/run_research.py --tasks-dir runs/research_tasks --model gpt-6.2-sol --protocol responses --provider sidereus --job-name numi-research-live
```

The published run used host-side `DOCKER_BUILDKIT=0` after the local BuildKit metadata resolver stalled on a cached base image. This changes host build orchestration, not the task files or model payloads. A zero-model Harbor environment/verifier control passed with that host setting. Use the same host setting for the recorded build route, or document a different working builder.

The generated task pack contains source images only after local retrieval. They are not included in the public repository. Source URLs, original-image hashes and labels remain available in the [task catalogue](TASK_CATALOG.md).

## Interpretation

The score measures correct file delivery under this bounded research configuration. It combines identification, tool use, research and submission. The public collection has no held-out split, has unknown training exposure, is concentrated in one museum source and has no repeat-run stability estimate. Do not infer general model superiority, numismatic rarity, or authenticity from it.

The six-request v0.3.0 profile is historical and affected by a continuation defect. The successor changes continuation handling, environment, prompt and budgets together; differences between releases do not identify the causal contribution of any one change. A separate three-pair continuation diagnostic found identical observed scores, with too little exposure to the repaired mechanism to estimate its performance effect. See [evaluation status](KNOWN_ISSUES.md).
