# Terminal-agent pilot · 4 December 2026

> **Evaluation notice (4 December 2026):** the historical results below are affected by a continuation-state defect and restrictive execution limits. They must not be interpreted as coin-recognition accuracy or a clean model-capability comparison. See [evaluation status](KNOWN_ISSUES.md). Corrected, separately versioned measurements are in progress.

The primary metric is exact-alias task success under the stated open-internet terminal protocol. Each model ran once on all 23 specimens. Counts below describe this selected development set; they are not estimates of general model quality.

![Pilot scores and all task outcomes](../assets/figures/terminal_leaderboard.png)

| Provider-reported model | Correct / 23 | Task success | Valid answer files | HTTP dispatches | Reported tokens |
|---|---:|---:|---:|---:|---:|
| `gpt-6.2-sol` | 7/23 | 30.4% | 8/23 | 117 | 254,027 |
| `gpt-6-sol` | 4/23 | 17.4% | 13/23 | 122 | 210,289 |

Both routes were served by Sidereus. The same custom Harbor agent used `shell`, `view_image`, and `finish`. Images entered the model context only after a `view_image` call; the agent had to write the answer file itself. The separate verifier scored the saved file. A budget stop can still have a correct saved answer.

See [protocol and reproduction](TERMINAL_EVALUATION.md), [machine-readable results](../data/terminal_results.json), and [all questions, source links and accepted answers](TASK_CATALOG.md). Historical native-Codex and direct-image probes used different conditions and are excluded.

## All 23 task outcomes

`1` means a frozen accepted name; `0` means no credit under the exact contract. The submitted strings below are retained, including `unknown` and potentially acceptable unlisted names.

| Task | Source label | `gpt-6.2-sol` | `gpt-6-sol` |
|---|---|---|---|
| coin-id-001 | [大历元宝](https://www.chnmuseum.cn/zp/zpml/hb/202203/t20220301_253939.shtml) | **0** · no valid answer file | **0** · 大元通宝 |
| coin-id-002 | [建中通宝](https://www.chnmuseum.cn/zp/zpml/hb/202203/t20220301_253940.shtml) | **0** · no valid answer file | **0** · no valid answer file |
| coin-id-003 | [开元通宝](https://www.chnmuseum.cn/zp/zpml/201812/t20181218_25401.shtml) | **1** · 开元通宝 | **1** · 开元通宝 |
| coin-id-004 | [于阗汉佉二体钱](https://www.chnmuseum.cn/zp/zpml/kgfjp/202110/t20211029_252014.shtml) | **0** · no valid answer file | **0** · no valid answer file |
| coin-id-005 | [一刀平五千](https://www.chnmuseum.cn/zp/zpml/hb/202208/t20220817_257039.shtml) | **1** · 一刀平五千 | **1** · 一刀平五千 |
| coin-id-006 | [大布黄千](https://www.chnmuseum.cn/zp/zpml/hb/202106/t20210607_250154.shtml) | **1** · 大布黄千 | **1** · 大布黄千 |
| coin-id-007 | [国宝金匮直万](https://www.chnmuseum.cn/zp/zpml/201812/t20181218_25694.shtml) | **1** · 国宝金匮直万 | **1** · 国宝金匮直万 |
| coin-id-008 | [大泉五千](https://www.chnmuseum.cn/zp/zpml/hb/202202/t20220228_253671.shtml) | **0** · no valid answer file | **0** · no valid answer file |
| coin-id-009 | [宋元通宝](https://www.chnmuseum.cn/zp/zpml/hb/202202/t20220228_253681.shtml) | **0** · no valid answer file | **0** · no valid answer file |
| coin-id-010 | [洪武通宝](https://www.chnmuseum.cn/zp/zpml/hb/202106/t20210607_250162.shtml) | **1** · 洪武通宝 | **0** · no valid answer file |
| coin-id-011 | [天赞通宝](https://www.chnmuseum.cn/zp/zpml/hb/202203/t20220301_253866.shtml) | **0** · 天眷通宝 | **0** · 元祐通宝 |
| coin-id-012 | [天策府宝](https://www.chnmuseum.cn/zp/zpml/hb/202203/t20220301_254016.shtml) | **0** · no valid answer file | **0** · 大元通宝 |
| coin-id-013 | [保大元宝](https://www.chnmuseum.cn/zp/zpml/hb/202203/t20220301_253997.shtml) | **0** · no valid answer file | **0** · no valid answer file |
| coin-id-014 | [广政通宝](https://www.chnmuseum.cn/zp/zpml/hb/202203/t20220301_253996.shtml) | **0** · no valid answer file | **0** · no valid answer file |
| coin-id-015 | [天德重宝](https://www.chnmuseum.cn/zp/zpml/hb/202203/t20220301_253980.shtml) | **0** · no valid answer file | **0** · 天德通宝 |
| coin-id-016 | [天德通宝](https://www.chnmuseum.cn/zp/zpml/hb/202203/t20220301_253978.shtml) | **0** · no valid answer file | **0** · 大元通宝 |
| coin-id-017 | [咸康元宝](https://www.chnmuseum.cn/zp/zpml/hb/202203/t20220301_253977.shtml) | **0** · no valid answer file | **0** · no valid answer file |
| coin-id-018 | [光天元宝](https://www.chnmuseum.cn/zp/zpml/hb/202203/t20220301_253975.shtml) | **1** · 光天元宝 | **0** · no valid answer file |
| coin-id-019 | [天汉元宝](https://www.chnmuseum.cn/zp/zpml/hb/202203/t20220301_253974.shtml) | **1** · 天汉元宝 | **0** · 天国元宝 |
| coin-id-020 | [乾亨重宝](https://www.chnmuseum.cn/zp/zpml/201812/t20181218_23425.shtml) | **0** · no valid answer file | **0** · 寛永通寶 |
| coin-id-021 | [突骑施钱](https://cngcoins.com/Lot.aspx?BACK_URL=%2FLots.aspx%3FAUCTION_ID%3D229%26PAGE%3D14%26PAGE_NUM%3D20&LOT_ID=199887) | **0** · no valid answer file | **0** · no valid answer file |
| coin-id-022 | [喀喇汗王朝迪拉姆](https://hcr.ashmus.ox.ac.uk/coin/hcr14514) | **0** · no valid answer file | **0** · Umayyad dirham |
| coin-id-023 | [怛密王德拉克马](https://data1.geo.univie.ac.at/projects/dasantlitzdesfremden/coins/coin154%3Fref=showcases%252Fshowcase10&language=en.html) | **0** · no valid answer file | **0** · 萨珊王朝德拉克马银币 |

## Stops and availability

- `gpt-6.2-sol`: `completed`: 7, `request_budget_exhausted`: 16; Harbor exceptions: 0.
- `gpt-6-sol`: `request_budget_exhausted`: 11, `completed`: 11, `token_budget_exhausted`: 1; Harbor exceptions: 0.

Of 239 actual HTTP dispatches, 231 returned HTTP 200 and 8 ended with transport errors. Failed dispatches consumed the same six-request budget. Reported usage covers returned responses; token usage or charges for an interrupted request are unknown.

Of 35 zero-credit outcomes, 25 had no regular answer file and 10 submitted a name outside the frozen aliases. This separates file-delivery failure from name mismatch; it does not identify the cause of either. The slim container does not preinstall Pillow, OpenCV, ImageMagick, curl or the file command. Missing-tool markers were observed in the traces; co-occurrence with failure does not prove causation.

Before the remaining 22 specimens could run, an initial batch of44 environment setups timed out with **zero model dispatches**. All 44 infrastructure records were retained. The recovery used the same frozen task/model inputs with a host-side capacity of2 for environment setup and verification; queue time was outside the model timeout. Final scores combine the first transport task with the recovery batch. No model answer was rerun or replaced.

Other candidates were unavailable before the main run: `gpt-5.4-mini` returned HTTP 400 (`model_not_found`); SiliconFlow's `Qwen/Qwen3-VL-8B-Instruct` and `Qwen/Qwen3-VL-32B-Instruct` returned HTTP 402 (insufficient balance). The discovered OpenRouter key had no remaining key allowance, so no inference was attempted there. These are availability outcomes, not zero recognition scores.

A separate `deepseek-flash` text probe was truncated. A second, explicitly versioned standalone text request completed a short methodological critique. Both attempts are retained in [provider status](../data/terminal_provider_status.json); the [auxiliary suggestions](DEEPSEEK_AUXILIARY.md) provide no vision or benchmark score.

Reported tokens are provider-returned usage, including cumulative context across calls; they are not unique task tokens or a currency invoice. Missing provider billing information is not imputed. The 20,000-token condition is a post-response stop threshold, so the final response may exceed it.
