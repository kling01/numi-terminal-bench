# Numi Terminal Bench · Research profile v0.4.0

Seven configurations ran once on each of 22 selected public coin types. The score is correct answer-file delivery under the same tool and budget contract. All 154 trials are retained. It is not pure visual accuracy or a population model ranking.

![Task success for seven configurations on 22 selected coin types](../assets/figures/research_leaderboard.png)

| Provider-reported model | Correct / 22 | Task success | Valid files | Unaccepted names | Unknown | Missing / invalid | HTTP attempts | Reported tokens |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| `gpt-6.2-astra` | 14/22 | 63.6% | 19/22 | 3 | 2 | 3 / 0 | 131 | 276,328 |
| `gpt-6.2-sol` | 8/22 | 36.4% | 9/22 | 1 | 0 | 13 / 0 | 208 | 846,783 |
| `step-5` | 8/22 | 36.4% | 12/22 | 4 | 0 | 10 / 0 | 202 | 896,350 |
| `deepseek-flash` | 5/22 | 22.7% | 5/22 | 0 | 0 | 17 / 0 | 263 | 1,203,305 |
| `step-3.7-flash` | 4/22 | 18.2% | 8/22 | 4 | 0 | 14 / 0 | 196 | 1,050,651 |
| `gpt-5.6-luna` | 2/22 | 9.1% | 10/22 | 8 | 0 | 12 / 0 | 226 | 609,446 |
| `gpt-6-sol` | 2/22 | 9.1% | 8/22 | 6 | 0 | 14 / 0 | 219 | 531,326 |

GPT routes use Sidereus; DeepSeek and StepFun use their respective official routes. Model names are provider-reported identifiers, not independent verification of underlying weights. The same custom Harbor agent exposes `shell`, `view_image` and `finish`. Public research is permitted; the saved file is scored by a separate network-disabled verifier.

[Full protocol](RESEARCH_PROTOCOL.md) · [All questions, sources and accepted names](TASK_CATALOG.md) · [Detailed examples](RESEARCH_EXAMPLES.md) · [Results JSON](../data/research_results.json) · [Tool-event metadata](../data/research_tool_events.json)

## Every outcome

![All 154 outcomes, separating correct names, unaccepted names, explicit unknown, missing files and invalid files](../assets/figures/research_outcomes.png)

The 154 saved-file outcomes comprise 43 accepted names, 26 unaccepted names, 2 explicit abstentions, 83 missing files and 0 invalid files. The first three categories form the valid-file count. Each trial contributes one file outcome. The execution table reports stop status for the same trials as a separate measure.

A budget or API stop can occur after the agent writes a correct file. The [diagnostic record](../data/research_diagnostics.json) documents one contradictory auxiliary completion flag.

| Task and source label | `gpt-6.2-astra` | `gpt-6.2-sol` | `step-5` | `deepseek-flash` | `step-3.7-flash` | `gpt-5.6-luna` | `gpt-6-sol` |
|---|---|---|---|---|---|---|---|
| 001 · [大历元宝](https://www.chnmuseum.cn/zp/zpml/hb/202203/t20220301_253939.shtml) | **0** · 大晋元宝 | **1** · 大历元宝 | **0** · 大元通宝 | **0** · missing file | **0** · 大元通宝 | **0** · missing file | **0** · 大元通宝 |
| 002 · [建中通宝](https://www.chnmuseum.cn/zp/zpml/hb/202203/t20220301_253940.shtml) | **0** · missing file | **0** · missing file | **0** · missing file | **0** · missing file | **0** · missing file | **0** · missing file | **0** · 乾元通寶 |
| 003 · [开元通宝](https://www.chnmuseum.cn/zp/zpml/201812/t20181218_25401.shtml) | **1** · 开元通宝 | **1** · 开元通宝 | **1** · 开元通宝 | **1** · 开元通宝 | **1** · 開元通寶 | **0** · missing file | **0** · missing file |
| 005 · [一刀平五千](https://www.chnmuseum.cn/zp/zpml/hb/202208/t20220817_257039.shtml) | **1** · 一刀平五千 | **1** · 一刀平五千 | **1** · 一刀平五千 | **1** · 一刀平五千 | **0** · missing file | **1** · 一刀平五千 | **1** · 一刀平五千 |
| 006 · [大布黄千](https://www.chnmuseum.cn/zp/zpml/hb/202106/t20210607_250154.shtml) | **1** · 大布黄千 | **0** · missing file | **0** · missing file | **0** · missing file | **1** · 大布黄千 | **1** · 大布黄千 | **0** · missing file |
| 007 · [国宝金匮直万](https://www.chnmuseum.cn/zp/zpml/201812/t20181218_25694.shtml) | **1** · 国宝金匮直万 | **1** · 国宝金匮直万 | **0** · missing file | **1** · 国宝金匮直万 | **0** · missing file | **0** · missing file | **1** · 国宝金匮直万 |
| 008 · [大泉五千](https://www.chnmuseum.cn/zp/zpml/hb/202202/t20220228_253671.shtml) | **1** · 大泉五千 | **0** · missing file | **0** · missing file | **0** · missing file | **0** · missing file | **0** · missing file | **0** · missing file |
| 009 · [宋元通宝](https://www.chnmuseum.cn/zp/zpml/hb/202202/t20220228_253681.shtml) | **1** · 宋元通宝 | **0** · missing file | **1** · 宋元通宝 | **0** · missing file | **0** · missing file | **0** · 大观通宝 | **0** · 開元通寶 |
| 010 · [洪武通宝](https://www.chnmuseum.cn/zp/zpml/hb/202106/t20210607_250162.shtml) | **1** · 洪武通宝 | **1** · 洪武通宝 | **1** · 洪武通宝 | **1** · 洪武通宝 | **1** · 洪武通宝 | **0** · missing file | **0** · missing file |
| 011 · [天赞通宝](https://www.chnmuseum.cn/zp/zpml/hb/202203/t20220301_253866.shtml) | **1** · 天赞通宝 | **0** · missing file | **0** · 天圣元宝 | **0** · missing file | **0** · missing file | **0** · 咸丰重宝 | **0** · missing file |
| 012 · [天策府宝](https://www.chnmuseum.cn/zp/zpml/hb/202203/t20220301_254016.shtml) | **1** · 天策府宝 | **0** · missing file | **0** · missing file | **0** · missing file | **0** · missing file | **0** · missing file | **0** · missing file |
| 013 · [保大元宝](https://www.chnmuseum.cn/zp/zpml/hb/202203/t20220301_253997.shtml) | **0** · missing file | **0** · missing file | **1** · 保大元宝 | **0** · missing file | **0** · missing file | **0** · missing file | **0** · missing file |
| 014 · [广政通宝](https://www.chnmuseum.cn/zp/zpml/hb/202203/t20220301_253996.shtml) | **1** · 广政通宝 | **0** · missing file | **0** · 皇宋通宝 | **0** · missing file | **0** · missing file | **0** · missing file | **0** · missing file |
| 015 · [天德重宝](https://www.chnmuseum.cn/zp/zpml/hb/202203/t20220301_253980.shtml) | **1** · 天德重宝 | **1** · 天德重宝 | **1** · 天德重宝 | **0** · missing file | **0** · missing file | **0** · missing file | **0** · missing file |
| 016 · [天德通宝](https://www.chnmuseum.cn/zp/zpml/hb/202203/t20220301_253978.shtml) | **1** · 天德通宝 | **0** · missing file | **1** · 天德通寶 | **0** · missing file | **1** · 天德通宝 | **0** · missing file | **0** · missing file |
| 017 · [咸康元宝](https://www.chnmuseum.cn/zp/zpml/hb/202203/t20220301_253977.shtml) | **0** · missing file | **0** · missing file | **0** · missing file | **0** · missing file | **0** · 大泉五十 | **0** · missing file | **0** · 乾元重寶 |
| 018 · [光天元宝](https://www.chnmuseum.cn/zp/zpml/hb/202203/t20220301_253975.shtml) | **1** · 光天元宝 | **1** · 光天元宝 | **1** · 光天元宝 | **1** · 光天元宝 | **0** · missing file | **0** · 乾元重寶 | **0** · missing file |
| 019 · [天汉元宝](https://www.chnmuseum.cn/zp/zpml/hb/202203/t20220301_253974.shtml) | **1** · 天汉元宝 | **1** · 天汉元宝 | **0** · missing file | **0** · missing file | **0** · 天聖元寶 | **0** · 天圣元宝 | **0** · 天启元宝 |
| 020 · [乾亨重宝](https://www.chnmuseum.cn/zp/zpml/201812/t20181218_23425.shtml) | **0** · 乾元重宝 | **0** · missing file | **0** · 招财进宝 | **0** · missing file | **0** · 孝建五铢 | **0** · 元豐通寶 | **0** · 常平通寶 |
| 021 · [突骑施钱](https://cngcoins.com/Lot.aspx?BACK_URL=%2FLots.aspx%3FAUCTION_ID%3D229%26PAGE%3D14%26PAGE_NUM%3D20&LOT_ID=199887) | **0** · unknown | **0** · missing file | **0** · missing file | **0** · missing file | **0** · missing file | **0** · 大泉五十 | **0** · missing file |
| 022 · [喀喇汗王朝迪拉姆](https://hcr.ashmus.ox.ac.uk/coin/hcr14514) | **0** · 喀喇汗王朝迪尔汗银币 | **0** · Abbasid Dirham | **0** · missing file | **0** · missing file | **0** · missing file | **0** · Abbasid dirham | **0** · missing file |
| 023 · [怛密王德拉克马](https://data1.geo.univie.ac.at/projects/dasantlitzdesfremden/coins/coin154%3Fref=showcases%252Fshowcase10&language=en.html) | **0** · unknown | **0** · missing file | **0** · missing file | **0** · missing file | **0** · missing file | **0** · Sasanian drachm | **0** · missing file |

## Execution diagnostics

| Model | Stop status counts | Harbor exception trials |
|---|---|---:|
| `gpt-6.2-astra` | `completed`: 19, `transport_failed`: 1, `wall_timeout`: 2 | 0 |
| `gpt-6.2-sol` | `completed`: 8, `token_budget_exhausted`: 10, `transport_failed`: 1, `wall_timeout`: 3 | 0 |
| `step-5` | `completed`: 12, `token_budget_exhausted`: 9, `transport_failed`: 1 | 0 |
| `deepseek-flash` | `completed`: 5, `token_budget_exhausted`: 17 | 0 |
| `step-3.7-flash` | `completed`: 8, `provider_incomplete`: 3, `token_budget_exhausted`: 11 | 0 |
| `gpt-5.6-luna` | `answer_not_written`: 1, `completed`: 9, `transport_failed`: 10, `wall_timeout`: 2 | 0 |
| `gpt-6-sol` | `completed`: 8, `token_budget_exhausted`: 2, `transport_failed`: 9, `wall_timeout`: 3 | 0 |

The observed peak of overlapping recorded HTTP dispatch intervals was 25. The configured trial launch target was 50, with two concurrent environment setup/verifier phases. These are different concurrency measures.

Reported token totals come from returned provider usage and include context repeated across turns. An interrupted response may have unreported usage. Currency costs are unknown. Each trial permits 24 logical calls, 30 HTTP attempts, 4,096 requested output tokens per call, a post-response cumulative threshold of 60,000 tokens and 480 seconds.

## Interpretation and history

The collection is public, selected rather than randomly sampled, concentrated in one museum, and not independently adjudicated by numismatic experts. It has no held-out split or repeated-run variance estimate. Exact-name misses can include valid names missing from the frozen alias list. Identification does not establish authenticity.

The 23-entry catalogue retains coin-id-004 as unscored because its photograph/rubbing pairing is unverified; this exclusion predates the current dispatches. [Historical v0.3.0 scores](LEADERBOARD_v0.3.0.md) remain available with their evaluation notice. Multiple protocol factors changed between releases, so score differences do not measure the causal effect of a single repair.
