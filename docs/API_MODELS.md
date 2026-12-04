# API model inventory

> Historical v0.2.1 record. For the current v0.3.0 protocol and full23-task pilot, see [Terminal evaluation](TERMINAL_EVALUATION.md) and [results](LEADERBOARD.md).

Checked 2026-12-04. Provider: `https://codex.sidereus-ai.com`. Model IDs below are provider-advertised names; they do not independently establish the underlying model identity.

The endpoint lists **31 IDs** and no Claude ID. `gpt-5.4-mini` was advertised but its actual Responses route returned HTTP 400 unsupported. A fresh inventory read confirmed the IDs without another Mini inference. `gpt-6.2-sol` succeeded in the earlier 59-token text probe, two direct-image diagnostics and three requests in a native Harbor trial. The native trial ended without an answer file after a shell-tool failure and the frozen token stop; see [observed pilot results](MODEL_PILOT.md). No model fallback or upstream retry occurred.

Provider billing was not supplied. Harbor's native estimate is labeled as an estimate, not an invoice. Model IDs are provider self-reports.

| Advertised model ID | Observed call status |
|---|---|
| `codex-auto-review` | Listed; not tested |
| `gpt-4o-audio-preview` | Listed; not tested |
| `gpt-4o-realtime-preview` | Listed; not tested |
| `gpt-5.2` | Listed; not tested |
| `gpt-5.2-2025-12-11` | Listed; not tested |
| `gpt-5.2-chat-latest` | Listed; not tested |
| `gpt-5.2-pro` | Listed; not tested |
| `gpt-5.2-pro-2025-12-11` | Listed; not tested |
| `gpt-5.3-codex-spark` | Listed; not tested |
| `gpt-5.4` | Listed; not tested |
| `gpt-5.4-2026-03-05` | Listed; not tested |
| `gpt-5.4-mini` | HTTP 400; route not supported |
| `gpt-5.6` | Listed; not tested |
| `gpt-5.6-luna` | Listed; not tested |
| `gpt-5.6-sol` | Listed; not tested |
| `gpt-5.6-terra` | Listed; not tested |
| `gpt-6` | Listed; not tested |
| `gpt-6-astra` | Listed; not tested |
| `gpt-6-luna` | Listed; not tested |
| `gpt-6-sol` | Listed; not tested |
| `gpt-6.1-sol` | Listed; not tested |
| `gpt-6.1-terra` | Listed; not tested |
| `gpt-6.2-astra` | Listed; not tested |
| `gpt-6.2-sol` | HTTP 200; text, direct images and native tool requests; native trial did not complete a submission |
| `gpt-image-1` | Listed; not tested |
| `gpt-image-1.5` | Listed; not tested |
| `gpt-image-2` | Listed; not tested |
| `gpt-image-2.5-flare` | Listed; not tested |
| `gpt-image-2.5-sunburst` | Listed; not tested |
| `gpt-image-2.6-flare` | Listed; not tested |
| `gpt-image-2.6-sunburst` | Listed; not tested |

The inventory is not proof that every listed route works. The linked pilot distinguishes direct image diagnostics from native Harbor execution and retains all failures. No accuracy leaderboard, provider price calibration or throughput claim follows. Credentials remain outside Git with restrictive file permissions.
