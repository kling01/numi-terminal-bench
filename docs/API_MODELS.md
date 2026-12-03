# API model inventory

Checked 2026-12-04. Provider: `https://codex.sidereus-ai.com`. Model IDs below are provider-advertised names; they do not independently establish the underlying model identity.

The supplied endpoint lists **31 IDs** and no Claude ID. Two bounded Responses requests were sent. `gpt-6.2-sol` returned HTTP 200 with the same model ID and the requested short JSON (44 input + 15 output = 59 tokens). `gpt-5.4-mini` returned HTTP 400: the actual Codex/ChatGPT account route does not support it. Charges were not returned by the service. No retries or fallback occurred.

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
| `gpt-6.2-sol` | HTTP 200; short text only |
| `gpt-image-1` | Listed; not tested |
| `gpt-image-1.5` | Listed; not tested |
| `gpt-image-2` | Listed; not tested |
| `gpt-image-2.5-flare` | Listed; not tested |
| `gpt-image-2.5-sunburst` | Listed; not tested |
| `gpt-image-2.6-flare` | Listed; not tested |
| `gpt-image-2.6-sunburst` | Listed; not tested |

This is a connectivity check, not a benchmark run, vision check, tool-use check, cost calibration, or throughput test. The user credential is stored outside the repository with restrictive file permissions. No credential is included here.
