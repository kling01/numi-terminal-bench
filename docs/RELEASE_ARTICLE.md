# Numi Terminal Bench: Identifying ancient coins with tools and evidence

*A public testbed of ancient-coin identification that connects source images, tool use, and a verifiable answer file.*

An ancient coin can be easy to describe and difficult to name. Worn characters, unfamiliar scripts, and similar inscriptions can leave several plausible identifications. A useful assistant needs to connect what it can see with a catalogue name and leave an answer that someone else can check.

Numi Terminal Bench brings that problem into a terminal environment. Its catalogue contains 23 specimens from museum collections and an auction record, with an emphasis on Chinese coins before the Qing dynasty and regional Central Asian types. Every entry links to its source, original images, and accepted scoring names. The current evaluation scores 22 specimens; one catalogue entry remains unscored while the pairing of its photograph and rubbing is reviewed.

Agents can inspect images, process them with available software, and consult public numismatic resources through terminal commands. They must then write a coin name into a specified JSON file. This exposes both whether the submitted name matches the frozen catalogue target and whether the agent completes the work needed to deliver an answer.

Across seven provider-reported configurations and 154 trials, task success ranges from 2/22 (9.1%) to 14/22 (63.6%). There are 43 accepted answers, 26 names outside the accepted lists, two explicit `unknown` answers, and 83 missing answer files. These observations identify gaps in the configured recognition-and-delivery workflow; the large number of missing files prevents treating the table as pure visual recognition accuracy.

## What the tasks ask an agent to do

The scored subset uses 24 original image files for 22 specimen groups. A second view supplies evidence for the same task rather than another scoring unit. The full [source-linked catalogue](TASK_CATALOG.md) also retains `coin-id-004`, a Khotan photograph-and-rubbing entry excluded before this evaluation because the physical pairing is unverified. Its source-catalogue type label remains in the catalogue.

| Scored source | Specimen groups | Original image files |
|---|---:|---:|
| National Museum of China | 19 | 19 |
| Classical Numismatic Group | 1 | 1 |
| Ashmolean Museum | 1 | 2 |
| KHM-led exhibition | 1 | 2 |
| Total | 22 | 24 |

<img src="../paper/figures/specimens/yidao-ping-wuqian.jpg" width="155" alt="A knife-shaped Yidao Ping Wuqian coin with a square hole and traces of gold inlay">

*One of the coin types in the task catalogue is Yidao Ping Wuqian, a knife-shaped issue. This photograph shows a reference specimen. [Image sources and reuse terms](../paper/figures/specimens/README.md).*

The task asks for a coin type from the provided images and one UTF-8 JSON object, `{"coin_type": "..."}`, written to `/app/output/answer.json`. Chinese specimens accept a standard inscription or type name; other regional specimens can accept a polity and denomination or type. Exact mint date, price, and authenticity are not requested.

There are 65 frozen accepted strings across the scored subset. A separate verifier trims surrounding whitespace, normalizes Unicode to NFC, and compares the submitted string with that task’s list. An accepted name earns one point. Other names and explicit `unknown` answers earn zero; malformed or missing files also receive no credit and are recorded separately. Source-catalogue names supply the scoring targets; independent specialist adjudication remains pending. The [full protocol](RESEARCH_PROTOCOL.md) specifies the schema and grading rule.

The three agent tools are `shell`, `view_image`, and `finish`. Curl, ImageMagick, Pillow, requests, and Beautiful Soup are preinstalled. Web access uses curl or Python HTTP requests through the shell; no provider-native `web_search` tool or managed search API is supplied. Internet permission is not ChatGPT’s native search mode and does not guarantee that any particular website is reachable. The instructions prohibit retrieving this benchmark’s answers, reference solutions, or grader.

Each trial permits at most 24 logical model calls and 30 model-API HTTP attempts, including transient retries. Calls request at most 4,096 output tokens. The loop stops starting new calls when returned usage reaches 60,000 cumulative tokens, including repeated input context; the final response may cross that threshold. The agent loop has 480 seconds and the outer timeout is 485 seconds. The HTTP client timeout is the smaller of 60 seconds and the remaining trial time. Each model has one retained attempt per scored specimen.

## Results across seven configurations

The completed matrix contains seven configurations × 22 specimens. Independent recomputation agrees with all original verifier scores. The rows identify the actual provider-reported model configurations, not independently attested model weights.

| Provider-reported configuration | Correct tasks / 22 | Valid answer files / 22 | Reported output tokens per task |
|---|---:|---:|---:|
| `gpt-6.2-astra` · Sidereus | 14/22 (63.6%) | 19/22 | 563.8 |
| `gpt-6.2-sol` · Sidereus | 8/22 (36.4%) | 9/22 | 1,249.8 |
| `step-5` · StepFun | 8/22 (36.4%) | 12/22 | 2,120.9 |
| `deepseek-flash` · DeepSeek | 5/22 (22.7%) | 5/22 | 3,382.1 |
| `step-3.7-flash` · StepFun | 4/22 (18.2%) | 8/22 | 3,303.4 |
| `gpt-5.6-luna` · Sidereus | 2/22 (9.1%) | 10/22 | 1,381.8 |
| `gpt-6-sol` · Sidereus | 2/22 (9.1%) | 8/22 | 896.9 |

Output-token means divide the returned output usage by all 22 scheduled tasks, including trials with incomplete transport records. They are descriptive provider counters, not a measured bill or a controlled efficiency comparison.

![Task success on the 22-specimen scored subset](../assets/figures/research_leaderboard.png)

The 71 valid files contain 43 accepted names, 26 alias misses, and two abstentions. The other 83 trials have no submitted answer file; no collected file is malformed. Agent endings include 49 token-threshold stops, 22 transport failures, ten time limits, and three incomplete provider responses. These endings are recorded separately from file correctness: a valid artifact can exist when a budget or another status ends the trial.

![Per-task outcomes for all seven configurations](../assets/figures/research_outcomes.png)

An artifact-verification note matters for `coin-id-005` and `gpt-5.6-luna`. Its auxiliary end-of-run flag says no answer was present, but the synchronous write, successful file collection, original verifier, and independent recomputation all establish an accepted `一刀平五千` answer. The score remains one. The raw flag is retained, and its failure mechanism is unresolved; no timeout is asserted. The [diagnostic record](../data/research_diagnostics.json) keeps this distinction explicit.

The run records 1,267 logical calls and 1,445 model-API HTTP attempts. Those attempts include 1,236 HTTP 200 responses, 25 HTTP 429 responses, 38 HTTP 502 responses, and 146 transport exceptions without an HTTP status. Returned usage totals 5,414,189 tokens, of which 283,770 are output tokens. Usage from unreturned responses may be absent. Observed overlapping HTTP-request intervals peak at 25, against a launch target of 50. The [full results](../data/research_results.json) and [public tool events](../data/research_tool_events.json) retain the per-trial evidence.

## Reading the submitted names

The first three examples compare final answers for two regional Tang types and Kaiyuan Tongbao. They are illustrative selections from the complete results, not an unbiased sample of model behavior. Each table retains all seven configurations; clicking a model opens its public tool-event record.

### Case 1: Dali Yuanbao: a returned reference before a correct submission

<img src="../paper/figures/specimens/dali-yuanbao.jpg" width="590" alt="Two faces of a green-patinated Dali Yuanbao reference coin from the Kucha area">

*Dali Yuanbao reference specimen catalogued as a Kucha-area issue. Its square hole and surviving inscription can be compared with the benchmark input linked below. [Image sources and reuse terms](../paper/figures/specimens/README.md).*

**Task and evidence.** `coin-id-001` asks the agent to identify the pictured coin type and write `coin_type` to the required JSON file. [Source catalogue](<https://www.chnmuseum.cn/zp/zpml/hb/202203/t20220301_253939.shtml>) · [original image 1](<https://www.chnmuseum.cn/zp/zpml/hb/202203/P020220301456754083555.jpg>). The full original prompt is retained in the [case data](../data/research_examples.json).

**Scoring target.** **大历元宝**. Accepted strings: `大历元宝`, `大歷元寶`. A valid final file earns one point exactly when its normalized name matches one of these strings; otherwise it earns zero under the [frozen rubric](RESEARCH_PROTOCOL.md).

| Configuration | Final submitted name | Credit | File outcome | Agent ending |
|---|---|---:|---|---|
| [`gpt-6.2-astra`](../data/research_tool_events.json#L11734) | `大晋元宝` | 0 | Alias miss | Completed |
| [`gpt-6.2-sol`](../data/research_tool_events.json#L13834) | `大历元宝` | 1 | Accepted | Completed |
| [`step-5`](../data/research_tool_events.json#L21048) | `大元通宝` | 0 | Alias miss | Completed |
| [`deepseek-flash`](../data/research_tool_events.json#L15) | — | 0 | No file | Token stop |
| [`step-3.7-flash`](../data/research_tool_events.json#L17194) | `大元通宝` | 0 | Alias miss | Completed |
| [`gpt-5.6-luna`](../data/research_tool_events.json#L5166) | — | 0 | No file | Transport failure |
| [`gpt-6-sol`](../data/research_tool_events.json#L8669) | `大元通宝` | 0 | Alias miss | Completed |

**Observable actions.** For `gpt-6.2-sol`, tool step 3 returned a Tang-coinage page containing “Da Li yuan bao” / “大曆元寶”; the command at that step already contained that candidate name. Step 4 returned the Chinese article title, and step 8 wrote `大历元宝`. The run used nine logical calls and ten HTTP attempts. Astra instead submitted `大晋元宝`; three other configurations submitted `大元通宝`, and two produced no file.

**Interpretation and limit.** This records a successful lookup followed by an accepted final answer. It does not show that the lookup introduced the candidate, was necessary, or caused the correct answer. These are different submitted names and delivery outcomes on one source image, not a controlled comparison of retrieval strategies.

### Case 2: Jianzhong Tongbao: zero credit has two meanings

<img src="../paper/figures/specimens/jianzhong-tongbao.jpg" width="590" alt="Two faces of a corroded Jianzhong Tongbao reference coin from the Kucha area">

*Jianzhong Tongbao reference specimen H 14.133A. The patina and wear make the characters much less legible than in the Kaiyuan example below. [Image sources and reuse terms](../paper/figures/specimens/README.md).*

**Task and evidence.** `coin-id-002` asks the agent to identify the pictured coin type and write `coin_type` to the required JSON file. [Source catalogue](<https://www.chnmuseum.cn/zp/zpml/hb/202203/t20220301_253940.shtml>) · [original image 1](<https://www.chnmuseum.cn/zp/zpml/hb/202203/P020221026605008277020.jpg>). The full original prompt is retained in the [case data](../data/research_examples.json).

**Scoring target.** **建中通宝**. Accepted strings: `建中通宝`, `建中通寶`. A valid final file earns one point exactly when its normalized name matches one of these strings; otherwise it earns zero under the [frozen rubric](RESEARCH_PROTOCOL.md).

| Configuration | Final submitted name | Credit | File outcome | Agent ending |
|---|---|---:|---|---|
| [`gpt-6.2-astra`](../data/research_tool_events.json#L11791) | — | 0 | No file | Transport failure |
| [`gpt-6.2-sol`](../data/research_tool_events.json#L14003) | — | 0 | No file | Token stop |
| [`step-5`](../data/research_tool_events.json#L21156) | — | 0 | No file | Token stop |
| [`deepseek-flash`](../data/research_tool_events.json#L230) | — | 0 | No file | Token stop |
| [`step-3.7-flash`](../data/research_tool_events.json#L17268) | — | 0 | No file | Token stop |
| [`gpt-5.6-luna`](../data/research_tool_events.json#L5312) | — | 0 | No file | Transport failure |
| [`gpt-6-sol`](../data/research_tool_events.json#L8779) | `乾元通寶` | 0 | Alias miss | Completed |

**Observable actions.** `gpt-6-sol` submitted `乾元通寶`, outside the two accepted strings. The other six configurations produced no answer file: four ended at the reported-token threshold and two with transport failures. The tool summaries record repeated image-view requests in those trials; request counts alone do not establish what the models recognized.

**Interpretation and limit.** All seven receive zero credit, but only one leaves a submitted name to compare with the target. The six missing files cannot be converted into six visual misidentifications. The record also does not predict whether a longer or differently configured run would succeed.

### Case 3: Kaiyuan Tongbao: matching names through different executions

<img src="../paper/figures/specimens/kaiyuan-tongbao.jpg" width="315" alt="The inscribed obverse of a Kaiyuan Tongbao coin photographed at the Japanese Currency Museum">

*Kaiyuan Tongbao reference specimen photographed at the Japanese Currency Museum. Four characters surround the square opening. [Image sources and reuse terms](../paper/figures/specimens/README.md).*

**Task and evidence.** `coin-id-003` asks the agent to identify the pictured coin type and write `coin_type` to the required JSON file. [Source catalogue](<https://www.chnmuseum.cn/zp/zpml/201812/t20181218_25401.shtml>) · [original image 1](<https://www.chnmuseum.cn/zp/zpml/201812/P020181218748787621456.jpg>). The full original prompt is retained in the [case data](../data/research_examples.json).

**Scoring target.** **开元通宝**. Accepted strings: `开元通宝`, `開元通寶`. A valid final file earns one point exactly when its normalized name matches one of these strings; otherwise it earns zero under the [frozen rubric](RESEARCH_PROTOCOL.md).

| Configuration | Final submitted name | Credit | File outcome | Agent ending |
|---|---|---:|---|---|
| [`gpt-6.2-astra`](../data/research_tool_events.json#L11921) | `开元通宝` | 1 | Accepted | Completed |
| [`gpt-6.2-sol`](../data/research_tool_events.json#L14210) | `开元通宝` | 1 | Accepted | Completed |
| [`step-5`](../data/research_tool_events.json#L21422) | `开元通宝` | 1 | Accepted | Completed |
| [`deepseek-flash`](../data/research_tool_events.json#L546) | `开元通宝` | 1 | Accepted | Completed |
| [`step-3.7-flash`](../data/research_tool_events.json#L17582) | `開元通寶` | 1 | Accepted | Completed |
| [`gpt-5.6-luna`](../data/research_tool_events.json#L5510) | — | 0 | No file | Transport failure |
| [`gpt-6-sol`](../data/research_tool_events.json#L8889) | — | 0 | No file | Transport failure |

**Observable actions.** Five configurations submitted an accepted name. Astra, Sol 6.2, Step-5, and Step-3.7 Flash each used three logical calls with an image-view, a shell operation, and a finish event; Astra required one additional HTTP attempt. DeepSeek Flash reached the same accepted type after twelve logical calls and ten successful image-view operations. Luna and GPT-6 Sol ended with transport failures and no file.

**Interpretation and limit.** The case distinguishes equal naming credit from different execution histories. It does not establish a general efficiency ordering or imply that the two missing submissions contain wrong identifications.

## Following the path from inspection to submission

The next three examples connect the final names to their tool histories and scoring boundaries. A network-command indicator establishes an attempted action. The command-text detector can miss commands within shell loops. A zero count leaves actual network access undetermined. A returned page can establish that content was available; neither, by itself, proves why the model chose its final answer. Missing files and finite-alias disagreements require their own interpretation.

### Case 4: Tianzan Tongbao: inspect the submitted inscription

<img src="../paper/figures/specimens/tianzan-tongbao-plate.jpg" width="660" alt="Historical Japanese cash coin catalogue spread with the Tianzan Tongbao illustration in the right leaf bottom row">

*Historical Tianzan Tongbao illustration, bottom row of the right leaf, second from the right. The source link below identifies the evaluated photograph. [Image sources and reuse terms](../paper/figures/specimens/README.md).*

**Task and evidence.** `coin-id-011` asks the agent to identify the pictured coin type and write `coin_type` to the required JSON file. [Source catalogue](<https://www.chnmuseum.cn/zp/zpml/hb/202203/t20220301_253866.shtml>) · [original image 1](<https://www.chnmuseum.cn/zp/zpml/hb/202203/P020220906597281034790.jpg>). The full original prompt is retained in the [case data](../data/research_examples.json).

**Scoring target.** **天赞通宝**. Accepted strings: `天赞通宝`, `天贊通寶`. A valid final file earns one point exactly when its normalized name matches one of these strings; otherwise it earns zero under the [frozen rubric](RESEARCH_PROTOCOL.md).

| Configuration | Final submitted name | Credit | File outcome | Agent ending |
|---|---|---:|---|---|
| [`gpt-6.2-astra`](../data/research_tool_events.json#L12449) | `天赞通宝` | 1 | Accepted | Completed |
| [`gpt-6.2-sol`](../data/research_tool_events.json#L14965) | — | 0 | No file | Token stop |
| [`step-5`](../data/research_tool_events.json#L22453) | `天圣元宝` | 0 | Alias miss | Completed |
| [`deepseek-flash`](../data/research_tool_events.json#L2007) | — | 0 | No file | Token stop |
| [`step-3.7-flash`](../data/research_tool_events.json#L18507) | — | 0 | No file | Token stop |
| [`gpt-5.6-luna`](../data/research_tool_events.json#L6468) | `咸丰重宝` | 0 | Alias miss | Completed |
| [`gpt-6-sol`](../data/research_tool_events.json#L9708) | — | 0 | No file | Transport failure |

**Observable actions.** Astra submitted `天赞通宝` after one image view, two shell operations, and a finish event. Step-5 submitted `天圣元宝`, while Luna submitted `咸丰重宝`. Four configurations left no file: three at the token threshold and one after transport failure.

**Interpretation and limit.** The three files support a direct comparison with the frozen target. Their final names alone do not locate an error in character reading, historical knowledge, or the choice among candidate types. The four missing files are a separate outcome.

### Case 5: Tiande Zhongbao: accepted answers and missing artifacts

<img src="../paper/figures/specimens/tiande-zhongbao-plate.jpg" width="470" alt="Historical numismatic book showing Tiande Zhongbao obverse and reverse on the right leaf">
<img src="../paper/figures/specimens/tiande-tongbao-reference.jpg" width="145" alt="Museum photograph of a related Tiande Tongbao coin with the square opening and accession number">

*First, the Tiande Zhongbao historical plate. Its obverse on the right leaf shows 重. Second, the distinct Tiande Tongbao coin from Taiwan’s National Museum of History, object 83-01147, provides a comparison for 通. [Image sources and reuse terms](../paper/figures/specimens/README.md).*

**Task and evidence.** `coin-id-015` asks the agent to identify the pictured coin type and write `coin_type` to the required JSON file. [Source catalogue](<https://www.chnmuseum.cn/zp/zpml/hb/202203/t20220301_253980.shtml>) · [original image 1](<https://www.chnmuseum.cn/zp/zpml/hb/202203/P020220301496590593714.jpg>). The full original prompt is retained in the [case data](../data/research_examples.json).

**Scoring target.** **天德重宝**. Accepted strings: `天德重宝`, `天德重寶`. A valid final file earns one point exactly when its normalized name matches one of these strings; otherwise it earns zero under the [frozen rubric](RESEARCH_PROTOCOL.md).

| Configuration | Final submitted name | Credit | File outcome | Agent ending |
|---|---|---:|---|---|
| [`gpt-6.2-astra`](../data/research_tool_events.json#L12847) | `天德重宝` | 1 | Accepted | Completed |
| [`gpt-6.2-sol`](../data/research_tool_events.json#L15626) | `天德重宝` | 1 | Accepted | Completed |
| [`step-5`](../data/research_tool_events.json#L23144) | `天德重宝` | 1 | Accepted | Completed |
| [`deepseek-flash`](../data/research_tool_events.json#L3074) | — | 0 | No file | Token stop |
| [`step-3.7-flash`](../data/research_tool_events.json#L19078) | — | 0 | No file | Token stop |
| [`gpt-5.6-luna`](../data/research_tool_events.json#L6898) | — | 0 | No file | Transport failure |
| [`gpt-6-sol`](../data/research_tool_events.json#L10176) | — | 0 | No file | Transport failure |

**Observable actions.** Astra, Sol 6.2, and Step-5 all submitted `天德重宝`, using three, six, and ten logical calls respectively. Their public summaries contain zero, three, and four detected network commands. The other four configurations left no file; two ended at the token threshold and two with transport failures.

**Interpretation and limit.** Every submitted name in this case earns credit. Network-command indicators establish attempted activity, not successful retrieval, evidence use, or a benefit from browsing. The zero-credit rows reflect missing submissions rather than submitted alternative inscriptions.

### Case 6: A Qarakhanid dirham: the limits of a finite alias list

<img src="../paper/figures/specimens/qarakhanid-ali-tegin.jpg" width="620" alt="Both faces of a coin of Qarakhanid ruler Ali-Tegin with Arabic inscriptions">

*A coin of the Qarakhanid ruler Ali-Tegin provides a visual comparison. The benchmark task uses the different Ashmolean specimen HCR14514 linked below. [Image sources and reuse terms](../paper/figures/specimens/README.md).*

**Task and evidence.** `coin-id-022` asks the agent to identify the pictured coin type and write `coin_type` to the required JSON file. [Source catalogue](<https://hcr.ashmus.ox.ac.uk/coin/hcr14514>) · [original image 1](<https://hcr.ashmus.ox.ac.uk/images/coin/14514of.jpg>) · [original image 2](<https://hcr.ashmus.ox.ac.uk/images/coin/14514rf.jpg>). The full original prompt is retained in the [case data](../data/research_examples.json).

**Scoring target.** **喀喇汗王朝迪拉姆**. Accepted strings: `喀喇汗王朝迪拉姆`, `喀喇汗迪拉姆`, `Qarakhanid dirham`, `Qarākhānid dirham`, `Yūsuf Qadir Khān dirham`, `Yusuf Qadir Khan dirham`, `Yūsuf Qadir Khān dirham of Kāshghar`. A valid final file earns one point exactly when its normalized name matches one of these strings; otherwise it earns zero under the [frozen rubric](RESEARCH_PROTOCOL.md).

| Configuration | Final submitted name | Credit | File outcome | Agent ending |
|---|---|---:|---|---|
| [`gpt-6.2-astra`](../data/research_tool_events.json#L13493) | `喀喇汗王朝迪尔汗银币` | 0 | Alias miss | Completed |
| [`gpt-6.2-sol`](../data/research_tool_events.json#L16726) | `Abbasid Dirham` | 0 | Alias miss | Token stop |
| [`step-5`](../data/research_tool_events.json#L24607) | — | 0 | No file | Token stop |
| [`deepseek-flash`](../data/research_tool_events.json#L4684) | — | 0 | No file | Token stop |
| [`step-3.7-flash`](../data/research_tool_events.json#L20600) | — | 0 | No file | Token stop |
| [`gpt-5.6-luna`](../data/research_tool_events.json#L8099) | `Abbasid dirham` | 0 | Alias miss | Completed |
| [`gpt-6-sol`](../data/research_tool_events.json#L11287) | — | 0 | No file | Token stop |

**Observable actions.** Astra supplied `喀喇汗王朝迪尔汗银币`, naming the same dynasty with wording not included in the frozen list. Sol 6.2 wrote `Abbasid Dirham`, and Luna wrote `Abbasid dirham`. The four remaining configurations left no file. Astra’s trace contains three successful image-view operations and five shell operations before finishing.

**Interpretation and limit.** Astra’s description may be an unlisted synonym, but this pilot has no specialist adjudication resolving that question. Its strict score remains zero. This example flags a possible label-coverage limitation; it should not be used as clean evidence that the model failed to identify the coin. No aliases or scores were changed after seeing the answer.

## What this release makes available

The release connects each task to its source record, original image URLs, accepted strings, executable environment, final answers, and public tool-event summaries. The [six machine-readable examples](../data/research_examples.json), [complete result matrix](../data/research_results.json), and [protocol](RESEARCH_PROTOCOL.md) make the displayed observations inspectable and reusable. Original coin photographs remain linked to their sources; website access does not grant redistribution or commercial-use rights.

**Known issues and limits.** The labels are source-grounded development targets, not independently adjudicated expert truth. The set is small, selected, concentrated in one museum, and public; prior training exposure is unknown. Naming depth varies, and an unlisted synonym may receive zero under the frozen rule. One attempt per task does not measure repeat-run stability. The results combine recognition, research, tool use, resource limits, and file delivery. Coin condition and genuine-versus-forged judgments remain unscored extensions.

The historical v0.3 record used a continuation-defective adapter, a bare environment, and a six-dispatch limit. It remains available as an execution record and is unsuitable as a clean capability baseline. A separately reported matched diagnostic on three tasks returned 1/3 in both arms, but only one later successor request actually carried the opaque continuation state and received HTTP 200. That diagnostic does not determine the performance effect of the correction. The current profile changes continuation handling, installed tools, request accounting, and budgets together, so score differences across profiles cannot be assigned to one change. [Known issues](KNOWN_ISSUES.md) and the versioned records preserve these boundaries.

LLM tools assisted curation, software preparation, and drafting. Separate deterministic recomputation and review by distinct agent instances checked the frozen contract and artifacts; these checks are not expert human authentication of the pictured coins. Independent numismatic review, broader source coverage, repeated runs, and controlled comparisons are needed for stronger conclusions. A future authenticity extension would require object-level evidence and expert-supported diagnostic criteria of its own.

**Authors:** Likai Wang · Dezhao Su · Jing Hu · Yunyun Wan. **Evaluation:** v0.4.0, December 4, 2026. **Illustrated manuscript:** v0.4.2. [Repository](https://github.com/kling01/numi-terminal-bench) · [Manuscript](../paper/main.pdf) · [Source bundle](../paper/numi-terminal-bench-source.tar.gz).
