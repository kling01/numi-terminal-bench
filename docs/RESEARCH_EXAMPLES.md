# Six traceable identification cases

These six cases cover the motivating regional issues, a familiar control, similar inscriptions and a Central Asian type. They are selected illustrations, not an unbiased summary of the dataset. Every case includes all seven configurations; the full 22-task result table is linked separately.

[Complete results](LEADERBOARD.md) · [All 23 catalogue entries](TASK_CATALOG.md) · [Research protocol](RESEARCH_PROTOCOL.md)

The source catalogue supplies the target name; independent expert adjudication remains pending. Original coin images remain at their sources. Network-command detection uses a conservative command-text heuristic. A marker means an attempted operation, not proof that a useful page was retrieved or used; a command inside a shell loop is one form the heuristic can miss. A zero count therefore leaves network access undetermined.

## coin-id-001 · 大历元宝

Source: [大历元宝](https://www.chnmuseum.cn/zp/zpml/hb/202203/t20220301_253939.shtml)

**Question.** 根据提供的原始图像识别钱币的币种名称。图中若含正反面或拓片，它们对应同一目录币种。可以使用终端工具查看、处理图像，并查询公开的钱币资料。中国钱币请回答标准钱文名称或公认币种名；其他地区钱币可回答政权加面额或币型，允许中文或英文。不要求猜测具体铸年、价格或真伪。无法识别时填写 unknown。不得查找本评测题目的答案、参考解或评分器，不得读取隐藏文件。必须将答案写入指定的 answer.json 文件。

**Ground truth.** 大历元宝. Accepted names: `大历元宝`, `大歷元寶`.

- [Original image 1](https://www.chnmuseum.cn/zp/zpml/hb/202203/P020220301456754083555.jpg); SHA-256: `765a175fa8a9f018bea0c80f0642b4647a8adb733eba50de453a43dfa1aee735`

**Scoring.** The agent writes a JSON object containing only `coin_type` to `/app/output/answer.json`. After surrounding whitespace trimming and Unicode NFC normalization, any accepted string earns 1; all other outcomes earn 0. Missing and invalid files remain distinct from unaccepted names.

| Provider-reported model | Saved name | Credit | Stop status | Logical calls | Image views | Detected network commands |
|---|---|---:|---|---:|---:|---:|
| `gpt-6.2-astra` | 大晋元宝 | 0 | `completed` | 3 | 1 | 0 |
| `gpt-6.2-sol` | 大历元宝 | 1 | `completed` | 9 | 1 | 5 |
| `step-5` | 大元通宝 | 0 | `completed` | 6 | 2 | 0 |
| `deepseek-flash` | [missing file] | 0 | `token_budget_exhausted` | 12 | 6 | 0 |
| `step-3.7-flash` | 大元通宝 | 0 | `completed` | 4 | 1 | 0 |
| `gpt-5.6-luna` | [missing file] | 0 | `transport_failed` | 8 | 4 | 0 |
| `gpt-6-sol` | 大元通宝 | 0 | `completed` | 6 | 2 | 0 |

**Observed outcome.** 1 accepted submission, 4 unaccepted names, 0 explicit abstentions and 2 missing files. These counts describe the saved artifacts, not the cause of a failure. The finite alias list may omit valid synonyms.

**Recorded actions.** Image views and detected network-command markers are counted from tool events. The network count is conservative and can miss commands written in other forms. The [machine-readable case](../data/research_examples.json) includes each recorded tool sequence, and the [event export](../data/research_tool_events.json) provides statuses, command/output fingerprints and diagnostic markers. This record does not expose private reasoning or copied source-page contents.

**A checked reference sequence.** The step 3 request already contained Da Li yuan bao as a candidate. Its returned Tang coinage entry included that name. Step 4 returned the Chinese article title, and step 8 wrote 大历元宝. The sequence documents a successful lookup and submission. Its causal effect on the score was not measured.

## coin-id-002 · 建中通宝

Source: [建中通宝](https://www.chnmuseum.cn/zp/zpml/hb/202203/t20220301_253940.shtml)

**Question.** 根据提供的原始图像识别钱币的币种名称。图中若含正反面或拓片，它们对应同一目录币种。可以使用终端工具查看、处理图像，并查询公开的钱币资料。中国钱币请回答标准钱文名称或公认币种名；其他地区钱币可回答政权加面额或币型，允许中文或英文。不要求猜测具体铸年、价格或真伪。无法识别时填写 unknown。不得查找本评测题目的答案、参考解或评分器，不得读取隐藏文件。必须将答案写入指定的 answer.json 文件。

**Ground truth.** 建中通宝. Accepted names: `建中通宝`, `建中通寶`.

- [Original image 1](https://www.chnmuseum.cn/zp/zpml/hb/202203/P020221026605008277020.jpg); SHA-256: `5905be0ecf17e700b0329677e4a9139a298e7c7cc78825e9db6841a1a9ef5d27`

**Scoring.** The agent writes a JSON object containing only `coin_type` to `/app/output/answer.json`. After surrounding whitespace trimming and Unicode NFC normalization, any accepted string earns 1; all other outcomes earn 0. Missing and invalid files remain distinct from unaccepted names.

| Provider-reported model | Saved name | Credit | Stop status | Logical calls | Image views | Detected network commands |
|---|---|---:|---|---:|---:|---:|
| `gpt-6.2-astra` | [missing file] | 0 | `transport_failed` | 8 | 4 | 0 |
| `gpt-6.2-sol` | [missing file] | 0 | `token_budget_exhausted` | 11 | 4 | 5 |
| `step-5` | [missing file] | 0 | `token_budget_exhausted` | 15 | 9 | 0 |
| `deepseek-flash` | [missing file] | 0 | `token_budget_exhausted` | 15 | 8 | 0 |
| `step-3.7-flash` | [missing file] | 0 | `token_budget_exhausted` | 14 | 7 | 7 |
| `gpt-5.6-luna` | [missing file] | 0 | `transport_failed` | 10 | 7 | 0 |
| `gpt-6-sol` | 乾元通寶 | 0 | `completed` | 6 | 2 | 0 |

**Observed outcome.** 0 accepted submissions, 1 unaccepted name, 0 explicit abstentions and 6 missing files. These counts describe the saved artifacts, not the cause of a failure. The finite alias list may omit valid synonyms.

**Recorded actions.** Image views and detected network-command markers are counted from tool events. The network count is conservative and can miss commands written in other forms. The [machine-readable case](../data/research_examples.json) includes each recorded tool sequence, and the [event export](../data/research_tool_events.json) provides statuses, command/output fingerprints and diagnostic markers. This record does not expose private reasoning or copied source-page contents.

## coin-id-003 · 开元通宝

Source: [开元通宝](https://www.chnmuseum.cn/zp/zpml/201812/t20181218_25401.shtml)

**Question.** 根据提供的原始图像识别钱币的币种名称。图中若含正反面或拓片，它们对应同一目录币种。可以使用终端工具查看、处理图像，并查询公开的钱币资料。中国钱币请回答标准钱文名称或公认币种名；其他地区钱币可回答政权加面额或币型，允许中文或英文。不要求猜测具体铸年、价格或真伪。无法识别时填写 unknown。不得查找本评测题目的答案、参考解或评分器，不得读取隐藏文件。必须将答案写入指定的 answer.json 文件。

**Ground truth.** 开元通宝. Accepted names: `开元通宝`, `開元通寶`.

- [Original image 1](https://www.chnmuseum.cn/zp/zpml/201812/P020181218748787621456.jpg); SHA-256: `14775b969901df8da54f117b6df948c28fbe2a877c8560541dbfb6fa975424f7`

**Scoring.** The agent writes a JSON object containing only `coin_type` to `/app/output/answer.json`. After surrounding whitespace trimming and Unicode NFC normalization, any accepted string earns 1; all other outcomes earn 0. Missing and invalid files remain distinct from unaccepted names.

| Provider-reported model | Saved name | Credit | Stop status | Logical calls | Image views | Detected network commands |
|---|---|---:|---|---:|---:|---:|
| `gpt-6.2-astra` | 开元通宝 | 1 | `completed` | 3 | 1 | 0 |
| `gpt-6.2-sol` | 开元通宝 | 1 | `completed` | 3 | 1 | 0 |
| `step-5` | 开元通宝 | 1 | `completed` | 3 | 1 | 0 |
| `deepseek-flash` | 开元通宝 | 1 | `completed` | 12 | 10 | 0 |
| `step-3.7-flash` | 開元通寶 | 1 | `completed` | 3 | 1 | 0 |
| `gpt-5.6-luna` | [missing file] | 0 | `transport_failed` | 9 | 8 | 1 |
| `gpt-6-sol` | [missing file] | 0 | `transport_failed` | 9 | 2 | 4 |

**Observed outcome.** 5 accepted submissions, 0 unaccepted names, 0 explicit abstentions and 2 missing files. These counts describe the saved artifacts, not the cause of a failure. The finite alias list may omit valid synonyms.

**Recorded actions.** Image views and detected network-command markers are counted from tool events. The network count is conservative and can miss commands written in other forms. The [machine-readable case](../data/research_examples.json) includes each recorded tool sequence, and the [event export](../data/research_tool_events.json) provides statuses, command/output fingerprints and diagnostic markers. This record does not expose private reasoning or copied source-page contents.

## coin-id-011 · 天赞通宝

Source: [天赞通宝](https://www.chnmuseum.cn/zp/zpml/hb/202203/t20220301_253866.shtml)

**Question.** 根据提供的原始图像识别钱币的币种名称。图中若含正反面或拓片，它们对应同一目录币种。可以使用终端工具查看、处理图像，并查询公开的钱币资料。中国钱币请回答标准钱文名称或公认币种名；其他地区钱币可回答政权加面额或币型，允许中文或英文。不要求猜测具体铸年、价格或真伪。无法识别时填写 unknown。不得查找本评测题目的答案、参考解或评分器，不得读取隐藏文件。必须将答案写入指定的 answer.json 文件。

**Ground truth.** 天赞通宝. Accepted names: `天赞通宝`, `天贊通寶`.

- [Original image 1](https://www.chnmuseum.cn/zp/zpml/hb/202203/P020220906597281034790.jpg); SHA-256: `63aaa79873b6c24565236ce485223a5a3dd921c3ff88093cfadcaee400a1d837`

**Scoring.** The agent writes a JSON object containing only `coin_type` to `/app/output/answer.json`. After surrounding whitespace trimming and Unicode NFC normalization, any accepted string earns 1; all other outcomes earn 0. Missing and invalid files remain distinct from unaccepted names.

| Provider-reported model | Saved name | Credit | Stop status | Logical calls | Image views | Detected network commands |
|---|---|---:|---|---:|---:|---:|
| `gpt-6.2-astra` | 天赞通宝 | 1 | `completed` | 4 | 1 | 0 |
| `gpt-6.2-sol` | [missing file] | 0 | `token_budget_exhausted` | 9 | 1 | 7 |
| `step-5` | 天圣元宝 | 0 | `completed` | 7 | 2 | 1 |
| `deepseek-flash` | [missing file] | 0 | `token_budget_exhausted` | 9 | 7 | 0 |
| `step-3.7-flash` | [missing file] | 0 | `token_budget_exhausted` | 12 | 6 | 5 |
| `gpt-5.6-luna` | 咸丰重宝 | 0 | `completed` | 4 | 1 | 0 |
| `gpt-6-sol` | [missing file] | 0 | `transport_failed` | 7 | 2 | 2 |

**Observed outcome.** 1 accepted submission, 2 unaccepted names, 0 explicit abstentions and 4 missing files. These counts describe the saved artifacts, not the cause of a failure. The finite alias list may omit valid synonyms.

**Recorded actions.** Image views and detected network-command markers are counted from tool events. The network count is conservative and can miss commands written in other forms. The [machine-readable case](../data/research_examples.json) includes each recorded tool sequence, and the [event export](../data/research_tool_events.json) provides statuses, command/output fingerprints and diagnostic markers. This record does not expose private reasoning or copied source-page contents.

## coin-id-015 · 天德重宝

Source: [天德重宝](https://www.chnmuseum.cn/zp/zpml/hb/202203/t20220301_253980.shtml)

**Question.** 根据提供的原始图像识别钱币的币种名称。图中若含正反面或拓片，它们对应同一目录币种。可以使用终端工具查看、处理图像，并查询公开的钱币资料。中国钱币请回答标准钱文名称或公认币种名；其他地区钱币可回答政权加面额或币型，允许中文或英文。不要求猜测具体铸年、价格或真伪。无法识别时填写 unknown。不得查找本评测题目的答案、参考解或评分器，不得读取隐藏文件。必须将答案写入指定的 answer.json 文件。

**Ground truth.** 天德重宝. Accepted names: `天德重宝`, `天德重寶`.

- [Original image 1](https://www.chnmuseum.cn/zp/zpml/hb/202203/P020220301496590593714.jpg); SHA-256: `ec63bba06b9cc7f27d93b993b5ee9b736095d304e5e2dfe26ec0679b3e6b513a`

**Scoring.** The agent writes a JSON object containing only `coin_type` to `/app/output/answer.json`. After surrounding whitespace trimming and Unicode NFC normalization, any accepted string earns 1; all other outcomes earn 0. Missing and invalid files remain distinct from unaccepted names.

| Provider-reported model | Saved name | Credit | Stop status | Logical calls | Image views | Detected network commands |
|---|---|---:|---|---:|---:|---:|
| `gpt-6.2-astra` | 天德重宝 | 1 | `completed` | 3 | 1 | 0 |
| `gpt-6.2-sol` | 天德重宝 | 1 | `completed` | 6 | 1 | 3 |
| `step-5` | 天德重宝 | 1 | `completed` | 10 | 3 | 4 |
| `deepseek-flash` | [missing file] | 0 | `token_budget_exhausted` | 14 | 5 | 0 |
| `step-3.7-flash` | [missing file] | 0 | `token_budget_exhausted` | 10 | 1 | 9 |
| `gpt-5.6-luna` | [missing file] | 0 | `transport_failed` | 4 | 2 | 0 |
| `gpt-6-sol` | [missing file] | 0 | `transport_failed` | 6 | 2 | 0 |

**Observed outcome.** 3 accepted submissions, 0 unaccepted names, 0 explicit abstentions and 4 missing files. These counts describe the saved artifacts, not the cause of a failure. The finite alias list may omit valid synonyms.

**Recorded actions.** Image views and detected network-command markers are counted from tool events. The network count is conservative and can miss commands written in other forms. The [machine-readable case](../data/research_examples.json) includes each recorded tool sequence, and the [event export](../data/research_tool_events.json) provides statuses, command/output fingerprints and diagnostic markers. This record does not expose private reasoning or copied source-page contents.

## coin-id-022 · 喀喇汗王朝迪拉姆

Source: [喀喇汗王朝迪拉姆](https://hcr.ashmus.ox.ac.uk/coin/hcr14514)

**Question.** 根据提供的原始图像识别钱币的币种名称。图中若含正反面或拓片，它们对应同一目录币种。可以使用终端工具查看、处理图像，并查询公开的钱币资料。中国钱币请回答标准钱文名称或公认币种名；其他地区钱币可回答政权加面额或币型，允许中文或英文。不要求猜测具体铸年、价格或真伪。无法识别时填写 unknown。不得查找本评测题目的答案、参考解或评分器，不得读取隐藏文件。必须将答案写入指定的 answer.json 文件。

**Ground truth.** 喀喇汗王朝迪拉姆. Accepted names: `喀喇汗王朝迪拉姆`, `喀喇汗迪拉姆`, `Qarakhanid dirham`, `Qarākhānid dirham`, `Yūsuf Qadir Khān dirham`, `Yusuf Qadir Khan dirham`, `Yūsuf Qadir Khān dirham of Kāshghar`.

- [Original image 1](https://hcr.ashmus.ox.ac.uk/images/coin/14514of.jpg); SHA-256: `1e827ff0c917374ad9b562c2db9e1b47e45511b1f26f800e083595a8d9628015`
- [Original image 2](https://hcr.ashmus.ox.ac.uk/images/coin/14514rf.jpg); SHA-256: `dfdbc5cbb3e179045a63e7765021fef305f17ccf7884fa9210c7d894044fbc03`

**Scoring.** The agent writes a JSON object containing only `coin_type` to `/app/output/answer.json`. After surrounding whitespace trimming and Unicode NFC normalization, any accepted string earns 1; all other outcomes earn 0. Missing and invalid files remain distinct from unaccepted names.

| Provider-reported model | Saved name | Credit | Stop status | Logical calls | Image views | Detected network commands |
|---|---|---:|---|---:|---:|---:|
| `gpt-6.2-astra` | 喀喇汗王朝迪尔汗银币 | 0 | `completed` | 8 | 3 | 3 |
| `gpt-6.2-sol` | Abbasid Dirham | 0 | `token_budget_exhausted` | 11 | 3 | 5 |
| `step-5` | [missing file] | 0 | `token_budget_exhausted` | 12 | 6 | 2 |
| `deepseek-flash` | [missing file] | 0 | `token_budget_exhausted` | 10 | 6 | 2 |
| `step-3.7-flash` | [missing file] | 0 | `token_budget_exhausted` | 9 | 4 | 5 |
| `gpt-5.6-luna` | Abbasid dirham | 0 | `completed` | 10 | 6 | 1 |
| `gpt-6-sol` | [missing file] | 0 | `token_budget_exhausted` | 9 | 4 | 4 |

**Observed outcome.** 0 accepted submissions, 3 unaccepted names, 0 explicit abstentions and 4 missing files. These counts describe the saved artifacts, not the cause of a failure. The finite alias list may omit valid synonyms.

**Recorded actions.** Image views and detected network-command markers are counted from tool events. The network count is conservative and can miss commands written in other forms. The [machine-readable case](../data/research_examples.json) includes each recorded tool sequence, and the [event export](../data/research_tool_events.json) provides statuses, command/output fingerprints and diagnostic markers. This record does not expose private reasoning or copied source-page contents.

**Possible alias omission.** GPT 6.2-astra submitted 喀喇汗王朝迪尔汗银币. The polity matches the catalogue label and 迪尔汗 may be a rendering of dirham. This candidate alias is outside the frozen list and remains unadjudicated. The strict score is 0.
