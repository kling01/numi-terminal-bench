> Historical v0.1 source note, including noncoin antiquities. Current ancient-coin diagnostic cases and scope are in [EVIDENCE_SCORING.md](EVIDENCE_SCORING.md). These historical candidates are not counted as active tasks.

# 中国馆藏伪作来源核验

本轮核验了 **10 件具体藏品**：9 件有馆方伪作证据，另 1 件为同馆对照候选。其中 6 件由题名、年代字段或说明正文直接认定为伪作；另外 3 件仅在馆方关键词中标为 forgery，真实制造年代仍需核对。图片层面，4 件伪作候选和 1 件对照有具体图片的开放许可证据。**这不是 5 件可立即盲测的现代假古董数据集。**

机器可读记录见 [forgery_museum_candidates.json](../data/forgery_museum_candidates.json)。全部记录均为候选，`evaluation_ready=false`；本轮未下载图片、未调用模型 API。原始 API、页面和 IIIF 快照及其 SHA-256 保存在本地 `.private/forgery_sources/`，不随公共仓库发布。

## 已核验的具体记录

| 馆藏号与官方记录 | 馆方证据和年代含义 | 具体图片许可 | 使用建议 |
|---|---|---|---|
| Met [22.141.14：仿古铜镜](https://www.metmuseum.org/art/collection/search/61401) | 正文明确认定伪作；实际年代可能从明代至 19 世纪 | API `isPublicDomain=true`，主图存在；页面明确 Public Domain | 最清晰的开放图片候选；不可称为 20 世纪伪作 |
| Met [59.150.1：陶质头像](https://www.metmuseum.org/art/collection/search/61751) | Period 明确为仿六朝的现代伪作；制造年代为 20 世纪 | API `isPublicDomain=false`；主图字段为空 | 保留标签证据；图片需另行许可 |
| Met [50.61.12：鸟兽纹壶](https://www.metmuseum.org/art/collection/search/48350) | 正文明示伪作；制造年代为 20 世纪早期，混仿战国和汉代特征 | API `isPublicDomain=false`；主图字段为空 | 保留标签证据；图片需另行许可 |
| Smithsonian [FSC-M-82：龙](https://asia-archive.si.edu/object/FSC-M-82/) | 历史时期字段明示 20 世纪伪作，仿战国至汉代风格 | 当前图片 Usage 为使用受限；媒体 FS-8458_12 | 不能因为页面出现 CC0 字样就下载再分发 |
| Smithsonian [S2012.9.246：琮](https://asia-archive.si.edu/object/S2012.9.246/) | 明示 20 世纪仿商代伪作；材质为 Jade? | 当前图片 Usage 为使用受限；媒体 FS-7642_36，192×158 | 保留材质问号；分辨率也不适合细节鉴定 |
| Smithsonian [FSC-P-23：所谓辉县黑陶人物之一](https://asia-archive.si.edu/object/FSC-P-23/) | 题名明示 forgery；制造年代为 20 世纪早期 | 当前图片 Usage 为使用受限；媒体 FS-FSC-P-23 | 文献线索明确，图片需另行许可 |
| Smithsonian [F1910.13：佛教三尊圆形石牌](https://asia-archive.si.edu/object/F1910.13/) | 关键词含 forgery，并列真伪鉴别研究；页面的 500 CE 不等于已知实际制造年 | 当前图片 Usage 明确 CC0；主图 FS-7423_18 | 可核对图片；先读所列文献再冻结真假与年代标签 |
| Smithsonian [F1914.3：佛教三尊像](https://asia-archive.si.edu/object/F1914.3/) | 关键词含 forgery；页面显示 550 CE，实际制造年代未解决 | 当前图片 Usage 明确 CC0；主图 FS-7756_29 | 标签需专家复核 |
| Smithsonian [F1909.93：立菩萨](https://asia-archive.si.edu/object/F1909.93/) | 关键词含 forgery；同时标北魏和 550–577，与其北魏年代范围不一致 | 当前图片 Usage 明确 CC0；主图 FS-7734_04 | 保留来源内部冲突；不能自行补出真实年代 |
| Smithsonian [F1909.289：佛像碑](https://asia-archive.si.edu/object/F1909.289/) | 页面无 forgery 标签，著录为 551 CE | 当前图片 Usage 明确 CC0；主图 FS-8535_11 | 仅作为同馆对照候选；未独立鉴真，也不能误列为伪作 |

### 开放图片的直接证据

Met 铜镜的 [单件 API](https://collectionapi.metmuseum.org/public/collection/v1/objects/61401) 同时给出公共领域标记和 [主图 URL](https://images.metmuseum.org/CRDImages/as/original/LC-22_141_14.jpg)。另外两件 Met 伪作的 [头像 API](https://collectionapi.metmuseum.org/public/collection/v1/objects/61751) 与 [壶 API](https://collectionapi.metmuseum.org/public/collection/v1/objects/48350) 则明确不是开放图片，不能拿页脚的全馆开放政策代替单件核验。

Smithsonian 四件开放图片的媒体清单分别为 [FS-7423_18](https://ids.si.edu/ids/manifest/FS-7423_18)、[FS-7756_29](https://ids.si.edu/ids/manifest/FS-7756_29)、[FS-7734_04](https://ids.si.edu/ids/manifest/FS-7734_04) 和 [FS-8535_11](https://ids.si.edu/ids/manifest/FS-8535_11)。**许可判定来自各藏品页实际显示的 `dl#Usage` 图片说明**，不是 IIIF 的 `Metadata Usage` 字段。这些清单的通用 `license` 都指向 Smithsonian 条款页，本身不足以证明图片 CC0。

旧版 Smithsonian 页面同时嵌入 CC0 和使用受限两种隐藏弹窗模板。搜索摘要或全文关键词匹配会把受限图片误判为 CC0；解析时必须定位当前藏品实际使用的 Usage 区块，再与媒体 ID 对应。此处仅确认所列主图，不自动扩展到其他视角。

## 钱币方向的补充线索

以下是官方索引可读、尚未完成具体图片资产核验的线索，与上述 10 件完整抓取记录分开计数。

| 官方记录 | 可以支持的标签 | 尚缺什么 |
|---|---|---|
| Smithsonian [nmah_935884：王莽刀币伪作](https://www.si.edu/es/object/forgery-knife-money-china-7-22%3Anmah_935884) | 馆方明示 forgery | 实际制造年代不明确；图片使用受限，元数据 CC0 |
| Smithsonian [nmah_1842335：刀币伪作](https://www.si.edu/es/object/counterfeit-knife-money-china-7-22%3Anmah_1842335) | 馆方明确区分制造年代 19 世纪、币上年代 7–22 | 图片使用受限，尚未解析精确媒体 ID |
| Smithsonian [nmah_1837506：现代仿制刀币](https://www.si.edu/object/modern-imitation-knife-money-china-7-22%3Anmah_1837506) | 明示 modern imitation | 不能由仿制自动推断欺诈意图；图片使用受限 |
| Smithsonian [nmah_1837503：真伪存疑刀币](https://americanhistory.si.edu/collections/object/nmah_1837503) | 馆方只认定真伪存疑 | 不能强标为假；需要专家裁定与图片许可 |
| Fitzwilliam [CM.1454-2015：嘉庆通宝](https://data.fitzmuseum.cam.ac.uk/id/object/238703) | 记录为当时流通的伪币，与嘉庆、太原相关 | 图片与许可未核验；本轮直接访问遇到证书主机名错误，只读取了官方索引 |

另有 Fitzwilliam 276323 的现代仿王莽钱线索，但本轮未完成完整条目与图片核验，不计入上述已验证清单；276324 未独立确认。

## 对 benchmark 的直接影响

“假”至少要拆成：现代仿古伪作、较早时期的仿古伪作、历史流通伪币、公开复制品，以及真伪未定。历史流通伪币本身可能是真实古物；馆藏仿古器的题铭年代也可能不是实际制作年代。单一真假标签会把模型识别能力和标签错误混在一起。

第一版可用铜镜做**有出处的伪作识别案例**，把馆方鉴定依据与模型可见视觉证据分开。三件只有 forgery 关键词的开放雕塑应先完成专家审读，不宜直接当作确定的现代伪作金标准。要测视觉鉴伪，还需同材质、同类型、尽量同馆同摄影条件的真品/伪作对照，避免模型靠背景、摄影风格或馆名猜答案。

题目输入中应去除藏品名、forgery 标记、馆藏号、来源 URL 和其他直接泄露答案的文件名；按实物与关联图像分组划分数据。公开图片不能保证未进入模型训练，必须记录检索/记忆污染风险。以上候选只证明存在可追溯来源，尚不能证明 benchmark 足够难、模型具备实物鉴定能力或论文已达到发表标准。
