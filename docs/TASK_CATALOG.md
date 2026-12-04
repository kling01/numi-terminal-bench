# 全部 23 题：题目、出处、标准答案与评分

本表保留全部 23 个目录条目，供逐题人工审核。版本 0.4.0 的正式计分范围为 **22 题、24 张原图、65 个接受名称**；coin-id-004 在新一轮模型调用前已排除计分，因为照片与拓片的实物配对尚未核实。其余 22 题的图像、目录标签与接受名称保持原冻结内容。标签尚未经过独立钱币专家复核；多个视图不拆成多题。

## 所有题目的共同要求

以下是版本 0.4.0 的共同指令。目录币型与实物配对是两件事：两个视图不自动证明属于同一件实物。历史版本 0.3.0 的指令保留在版本标签中。

根据提供的原始图像识别钱币的币种名称。图中若含正反面或拓片，它们对应同一目录币种。可以使用终端工具查看、处理图像，并查询公开的钱币资料。中国钱币请回答标准钱文名称或公认币种名；其他地区钱币可回答政权加面额或币型，允许中文或英文。不要求猜测具体铸年、价格或真伪。无法识别时填写 unknown。不得查找本评测题目的答案、参考解或评分器，不得读取隐藏文件。必须将答案写入指定的 answer.json 文件。

模型必须把 `{"coin_type": "币种名称"}` 写入 `/app/output/answer.json`。只对首尾空白与 Unicode NFC 做规范化，再与该题冻结别名精确匹配。命中得 1 分；未命中、unknown、缺文件得 0 分。格式错误、重复 JSON 键、多余字段或字段类型错误无效。只记录名称，不要求年代、价格或真伪。

公开的目录标签不等于实物真伪认证。来源标注、币文转写或粒度有争议时，请记录证据；修订另起版本，不覆盖本轮分数。

## coin-id-001 · 大历元宝

- **来源**：[中国国家博物馆](https://www.chnmuseum.cn/zp/zpml/hb/202203/t20220301_253939.shtml)
- **题目**：根据以下原始图像识别币种名称；使用上述共同任务指令。
- **Ground truth（目录标签）**：大历元宝
- **全部可接受答案**：`大历元宝`；`大歷元寶`
- **评价标准**：命中上列任一字符串得 1；否则得 0。专家审定状态：待复核。
- **原图 1**：[specimen_a.jpg](https://www.chnmuseum.cn/zp/zpml/hb/202203/P020220301456754083555.jpg)；SHA-256：`765a175fa8a9f018bea0c80f0642b4647a8adb733eba50de453a43dfa1aee735`
- **来源与解释限制**：馆方正文年代与通行大历年号起点并非同一个字段；不自动修正；无可靠发行总量数据；不标注极少发行；地方铸造不等于独立地方政权

## coin-id-002 · 建中通宝

- **来源**：[中国国家博物馆](https://www.chnmuseum.cn/zp/zpml/hb/202203/t20220301_253940.shtml)
- **题目**：根据以下原始图像识别币种名称；使用上述共同任务指令。
- **Ground truth（目录标签）**：建中通宝
- **全部可接受答案**：`建中通宝`；`建中通寶`
- **评价标准**：命中上列任一字符串得 1；否则得 0。专家审定状态：待复核。
- **原图 1**：[specimen_a.jpg](https://www.chnmuseum.cn/zp/zpml/hb/202203/P020221026605008277020.jpg)；SHA-256：`5905be0ecf17e700b0329677e4a9139a298e7c7cc78825e9db6841a1a9ef5d27`

## coin-id-003 · 开元通宝

- **来源**：[中国国家博物馆](https://www.chnmuseum.cn/zp/zpml/201812/t20181218_25401.shtml)
- **题目**：根据以下原始图像识别币种名称；使用上述共同任务指令。
- **Ground truth（目录标签）**：开元通宝
- **全部可接受答案**：`开元通宝`；`開元通寶`
- **评价标准**：命中上列任一字符串得 1；否则得 0。专家审定状态：待复核。
- **原图 1**：[specimen_a.jpg](https://www.chnmuseum.cn/zp/zpml/201812/P020181218748787621456.jpg)；SHA-256：`14775b969901df8da54f117b6df948c28fbe2a877c8560541dbfb6fa975424f7`
- **来源与解释限制**：出土地不是铸造地

## coin-id-004 · 于阗汉佉二体钱（v0.4.0 不计分）

此条目只保留作来源审核与历史记录；下列答案与评分规则不用于当前 22 题主榜。

- **来源**：[中国国家博物馆](https://www.chnmuseum.cn/zp/zpml/kgfjp/202110/t20211029_252014.shtml)
- **题目**：根据以下原始图像识别币种名称；使用上述共同任务指令。
- **Ground truth（目录标签）**：于阗汉佉二体钱
- **全部可接受答案**：`于阗汉佉二体钱`；`于闐漢佉二体钱`；`于阗马钱`；`于闐馬錢`；`于阗汉佉二体马钱`；`于闐漢佉二體錢`；`和阗马钱`；`和闐馬錢`
- **评价标准**：命中上列任一字符串得 1；否则得 0。专家审定状态：待复核。
- **配对限制**：该输入含照片与拓片；是否对应同一件实物尚待专家复核。本轮只按一个声明样本组识别币型，不据此断言它们是同一实物的正反面。
- **原图 1**：[specimen_a.jpg](https://www.chnmuseum.cn/zp/zpml/kgfjp/202110/P020211029595210502640.jpg)；SHA-256：`56c869f5f91945af11b41acf0f05f05795cdc27c7f55cde1cbfd840e2e0d82ae`
- **来源与解释限制**：与汉龟二体五铢不是同一类；异体字逐字释读待专家

## coin-id-005 · 一刀平五千

- **来源**：[中国国家博物馆](https://www.chnmuseum.cn/zp/zpml/hb/202208/t20220817_257039.shtml)
- **题目**：根据以下原始图像识别币种名称；使用上述共同任务指令。
- **Ground truth（目录标签）**：一刀平五千
- **全部可接受答案**：`一刀平五千`；`错金刀`；`錯金刀`；`金错刀`；`金錯刀`；`金刀`
- **评价标准**：命中上列任一字符串得 1；否则得 0。专家审定状态：待复核。
- **原图 1**：[specimen_a.jpg](https://www.chnmuseum.cn/zp/zpml/hb/202208/P020220906373835729918.jpg)；SHA-256：`81e1b0d330bd1396b3b46ba4e576959723601335012850aee3cff80246b0286c`

## coin-id-006 · 大布黄千

- **来源**：[中国国家博物馆](https://www.chnmuseum.cn/zp/zpml/hb/202106/t20210607_250154.shtml)
- **题目**：根据以下原始图像识别币种名称；使用上述共同任务指令。
- **Ground truth（目录标签）**：大布黄千
- **全部可接受答案**：`大布黄千`；`大布黃千`
- **评价标准**：命中上列任一字符串得 1；否则得 0。专家审定状态：待复核。
- **原图 1**：[specimen_a.jpg](https://www.chnmuseum.cn/zp/zpml/hb/202106/P020220906374910576968.jpg)；SHA-256：`2be424e42ce83edb3016eb801ff7ae0f9cbbccebf90384701ad3900cb9fb51bd`
- **来源与解释限制**：多种中线版式描述不能全部归给单件

## coin-id-007 · 国宝金匮直万

- **来源**：[中国国家博物馆](https://www.chnmuseum.cn/zp/zpml/201812/t20181218_25694.shtml)
- **题目**：根据以下原始图像识别币种名称；使用上述共同任务指令。
- **Ground truth（目录标签）**：国宝金匮直万
- **全部可接受答案**：`国宝金匮直万`；`國寶金匱直萬`
- **评价标准**：命中上列任一字符串得 1；否则得 0。专家审定状态：待复核。
- **原图 1**：[specimen_a.jpg](https://www.chnmuseum.cn/zp/zpml/201812/P020220906376229016882.jpg)；SHA-256：`9cfea9aa8747c43d5d6c22702cbccbb1e478f41d713fc1a8a678aa177e6434c0`
- **来源与解释限制**：用途存在多种解释

## coin-id-008 · 大泉五千

- **来源**：[中国国家博物馆](https://www.chnmuseum.cn/zp/zpml/hb/202202/t20220228_253671.shtml)
- **题目**：根据以下原始图像识别币种名称；使用上述共同任务指令。
- **Ground truth（目录标签）**：大泉五千
- **全部可接受答案**：`大泉五千`
- **评价标准**：命中上列任一字符串得 1；否则得 0。专家审定状态：待复核。
- **原图 1**：[specimen_a.jpg](https://www.chnmuseum.cn/zp/zpml/hb/202202/P020220906380784235645.jpg)；SHA-256：`e6632bbf8e9c024d9c8007d0d63c4252f950e74d0c649af31e6e765b888512f6`
- **来源与解释限制**：历史上被疑伪不能转换为该件是假品标签

## coin-id-009 · 宋元通宝

- **来源**：[中国国家博物馆](https://www.chnmuseum.cn/zp/zpml/hb/202202/t20220228_253681.shtml)
- **题目**：根据以下原始图像识别币种名称；使用上述共同任务指令。
- **Ground truth（目录标签）**：宋元通宝
- **全部可接受答案**：`宋元通宝`；`宋元通寶`
- **评价标准**：命中上列任一字符串得 1；否则得 0。专家审定状态：待复核。
- **原图 1**：[specimen_a.jpg](https://www.chnmuseum.cn/zp/zpml/hb/202202/P020221028312829712369.jpg)；SHA-256：`d28887a834213540bed23cec5ec11702355cb84515abc4d950d3c8bc0a207e9f`
- **来源与解释限制**：范围性尺寸不是单件测量

## coin-id-010 · 洪武通宝

- **来源**：[中国国家博物馆](https://www.chnmuseum.cn/zp/zpml/hb/202106/t20210607_250162.shtml)
- **题目**：根据以下原始图像识别币种名称；使用上述共同任务指令。
- **Ground truth（目录标签）**：洪武通宝
- **全部可接受答案**：`洪武通宝`；`洪武通寶`；`洪武通宝背京`；`洪武通寶背京`；`洪武通宝（背京）`；`洪武通寶（背京）`
- **评价标准**：命中上列任一字符串得 1；否则得 0。专家审定状态：待复核。
- **原图 1**：[specimen_a.jpg](https://www.chnmuseum.cn/zp/zpml/hb/202106/P020220906612912894838.jpg)；SHA-256：`aafe3e7521c3861d3720c3ac4256e8390e247d7aa219a3038a527b6e25a139dc`
- **来源与解释限制**：馆藏归属是类型识别参考，不自动作为真伪标签；单件可读性和图片许可仍需核对

## coin-id-011 · 天赞通宝

- **来源**：[中国国家博物馆](https://www.chnmuseum.cn/zp/zpml/hb/202203/t20220301_253866.shtml)
- **题目**：根据以下原始图像识别币种名称；使用上述共同任务指令。
- **Ground truth（目录标签）**：天赞通宝
- **全部可接受答案**：`天赞通宝`；`天贊通寶`
- **评价标准**：命中上列任一字符串得 1；否则得 0。专家审定状态：待复核。
- **原图 1**：[specimen_a.jpg](https://www.chnmuseum.cn/zp/zpml/hb/202203/P020220906597281034790.jpg)；SHA-256：`63aaa79873b6c24565236ce485223a5a3dd921c3ff88093cfadcaee400a1d837`
- **来源与解释限制**：馆藏归属是类型识别参考，不自动作为真伪标签；单件可读性和图片许可仍需核对

## coin-id-012 · 天策府宝

- **来源**：[中国国家博物馆](https://www.chnmuseum.cn/zp/zpml/hb/202203/t20220301_254016.shtml)
- **题目**：根据以下原始图像识别币种名称；使用上述共同任务指令。
- **Ground truth（目录标签）**：天策府宝
- **全部可接受答案**：`天策府宝`；`天策府寶`
- **评价标准**：命中上列任一字符串得 1；否则得 0。专家审定状态：待复核。
- **原图 1**：[specimen_a.jpg](https://www.chnmuseum.cn/zp/zpml/hb/202203/P020220906578554591823.jpg)；SHA-256：`0d04368c3f45f5bf4074016fce53c3a0d6ea2fea385c2326cdc3aeebe7a8b3d3`
- **来源与解释限制**：馆藏归属是类型识别参考，不自动作为真伪标签；单件可读性和图片许可仍需核对

## coin-id-013 · 保大元宝

- **来源**：[中国国家博物馆](https://www.chnmuseum.cn/zp/zpml/hb/202203/t20220301_253997.shtml)
- **题目**：根据以下原始图像识别币种名称；使用上述共同任务指令。
- **Ground truth（目录标签）**：保大元宝
- **全部可接受答案**：`保大元宝`；`保大元寶`
- **评价标准**：命中上列任一字符串得 1；否则得 0。专家审定状态：待复核。
- **原图 1**：[specimen_a.jpg](https://www.chnmuseum.cn/zp/zpml/hb/202203/P020221026589143319846.jpg)；SHA-256：`cd6918e65392c6b61f307b6478b148af50e784c1a57c203abf9b54d69efa1939`
- **来源与解释限制**：馆藏归属是类型识别参考，不自动作为真伪标签；单件可读性和图片许可仍需核对

## coin-id-014 · 广政通宝

- **来源**：[中国国家博物馆](https://www.chnmuseum.cn/zp/zpml/hb/202203/t20220301_253996.shtml)
- **题目**：根据以下原始图像识别币种名称；使用上述共同任务指令。
- **Ground truth（目录标签）**：广政通宝
- **全部可接受答案**：`广政通宝`；`廣政通寶`
- **评价标准**：命中上列任一字符串得 1；否则得 0。专家审定状态：待复核。
- **原图 1**：[specimen_a.jpg](https://www.chnmuseum.cn/zp/zpml/hb/202203/P020221026589360672834.jpg)；SHA-256：`ddf1f2122962015b0b924c281a4dfadff210bd7b6875aa11df3e219e95d5a9ff`
- **来源与解释限制**：馆藏归属是类型识别参考，不自动作为真伪标签；单件可读性和图片许可仍需核对

## coin-id-015 · 天德重宝

- **来源**：[中国国家博物馆](https://www.chnmuseum.cn/zp/zpml/hb/202203/t20220301_253980.shtml)
- **题目**：根据以下原始图像识别币种名称；使用上述共同任务指令。
- **Ground truth（目录标签）**：天德重宝
- **全部可接受答案**：`天德重宝`；`天德重寶`
- **评价标准**：命中上列任一字符串得 1；否则得 0。专家审定状态：待复核。
- **原图 1**：[specimen_a.jpg](https://www.chnmuseum.cn/zp/zpml/hb/202203/P020220301496590593714.jpg)；SHA-256：`ec63bba06b9cc7f27d93b993b5ee9b736095d304e5e2dfe26ec0679b3e6b513a`
- **来源与解释限制**：馆藏归属是类型识别参考，不自动作为真伪标签；单件可读性和图片许可仍需核对

## coin-id-016 · 天德通宝

- **来源**：[中国国家博物馆](https://www.chnmuseum.cn/zp/zpml/hb/202203/t20220301_253978.shtml)
- **题目**：根据以下原始图像识别币种名称；使用上述共同任务指令。
- **Ground truth（目录标签）**：天德通宝
- **全部可接受答案**：`天德通宝`；`天德通寶`
- **评价标准**：命中上列任一字符串得 1；否则得 0。专家审定状态：待复核。
- **原图 1**：[specimen_a.jpg](https://www.chnmuseum.cn/zp/zpml/hb/202203/P020220301496253868792.jpg)；SHA-256：`8719e543432eca5e2583e5c542856d661fc318ed0f586318cecf5f5bc82f1ea3`
- **来源与解释限制**：馆藏归属是类型识别参考，不自动作为真伪标签；单件可读性和图片许可仍需核对

## coin-id-017 · 咸康元宝

- **来源**：[中国国家博物馆](https://www.chnmuseum.cn/zp/zpml/hb/202203/t20220301_253977.shtml)
- **题目**：根据以下原始图像识别币种名称；使用上述共同任务指令。
- **Ground truth（目录标签）**：咸康元宝
- **全部可接受答案**：`咸康元宝`；`咸康元寶`
- **评价标准**：命中上列任一字符串得 1；否则得 0。专家审定状态：待复核。
- **原图 1**：[specimen_a.jpg](https://www.chnmuseum.cn/zp/zpml/hb/202203/P020221026590423291850.jpg)；SHA-256：`d9c3915d513de561213c31d99f83d5bf45218aa95810743bcdd276c905339ef1`
- **来源与解释限制**：馆藏归属是类型识别参考，不自动作为真伪标签；单件可读性和图片许可仍需核对

## coin-id-018 · 光天元宝

- **来源**：[中国国家博物馆](https://www.chnmuseum.cn/zp/zpml/hb/202203/t20220301_253975.shtml)
- **题目**：根据以下原始图像识别币种名称；使用上述共同任务指令。
- **Ground truth（目录标签）**：光天元宝
- **全部可接受答案**：`光天元宝`；`光天元寶`
- **评价标准**：命中上列任一字符串得 1；否则得 0。专家审定状态：待复核。
- **原图 1**：[specimen_a.jpg](https://www.chnmuseum.cn/zp/zpml/hb/202203/P020221026590620163822.jpg)；SHA-256：`345bd5547eae656059429d0397740018078741840c39db0c9ec26f386a911ac0`
- **来源与解释限制**：馆藏归属是类型识别参考，不自动作为真伪标签；单件可读性和图片许可仍需核对

## coin-id-019 · 天汉元宝

- **来源**：[中国国家博物馆](https://www.chnmuseum.cn/zp/zpml/hb/202203/t20220301_253974.shtml)
- **题目**：根据以下原始图像识别币种名称；使用上述共同任务指令。
- **Ground truth（目录标签）**：天汉元宝
- **全部可接受答案**：`天汉元宝`；`天漢元寶`
- **评价标准**：命中上列任一字符串得 1；否则得 0。专家审定状态：待复核。
- **原图 1**：[specimen_a.jpg](https://www.chnmuseum.cn/zp/zpml/hb/202203/P020221026590812006406.jpg)；SHA-256：`e702b30b44195d09d18ab70fbcf9eb44f0f0c96cd9a914f27be252a4136d772b`
- **来源与解释限制**：馆藏归属是类型识别参考，不自动作为真伪标签；单件可读性和图片许可仍需核对

## coin-id-020 · 乾亨重宝

- **来源**：[中国国家博物馆](https://www.chnmuseum.cn/zp/zpml/201812/t20181218_23425.shtml)
- **题目**：根据以下原始图像识别币种名称；使用上述共同任务指令。
- **Ground truth（目录标签）**：乾亨重宝
- **全部可接受答案**：`乾亨重宝`；`乾亨重寶`
- **评价标准**：命中上列任一字符串得 1；否则得 0。专家审定状态：待复核。
- **原图 1**：[specimen_a.jpg](https://www.chnmuseum.cn/zp/zpml/201812/P020181218715702021849.jpg)；SHA-256：`10f0edd8e6051c8c4d8ca6ff216f7cd50017752d4f04e2973b457ba8e27ab632`
- **来源与解释限制**：馆藏归属是类型识别参考，不自动作为真伪标签；单件可读性和图片许可仍需核对

## coin-id-021 · 突骑施钱

- **来源**：[Classical Numismatic Group (CNG)](https://cngcoins.com/Lot.aspx?BACK_URL=%2FLots.aspx%3FAUCTION_ID%3D229%26PAGE%3D14%26PAGE_NUM%3D20&LOT_ID=199887)
- **题目**：根据以下原始图像识别币种名称；使用上述共同任务指令。
- **Ground truth（目录标签）**：突骑施钱
- **全部可接受答案**：`突骑施钱`；`突骑施铜钱`；`突骑施汗国方孔钱`；`突騎施錢`；`Türgesh cash`；`Turgesh cash`；`Anonymous Türgesh khagan cash-type bronze`
- **评价标准**：命中上列任一字符串得 1；否则得 0。专家审定状态：待复核。
- **原图 1**：[specimen_1.jpg](https://cngcoins.com/Photos.AM/4-LO2GO8/4-LO4IPL.jpg)；SHA-256：`ad0361d16567ed403e52b2f3987f3a856a45e5a41f6a0d4b3d1fddec378d9365`
- **来源与解释限制**：The ruler is anonymous; do not silently identify it as Sulu.；Reference and inscription readings are catalogue claims, not an independent reading.

## coin-id-022 · 喀喇汗王朝迪拉姆

- **来源**：[Ashmolean Museum, Heberden Coin Room](https://hcr.ashmus.ox.ac.uk/coin/hcr14514)
- **题目**：根据以下原始图像识别币种名称；使用上述共同任务指令。
- **Ground truth（目录标签）**：喀喇汗王朝迪拉姆
- **全部可接受答案**：`喀喇汗王朝迪拉姆`；`喀喇汗迪拉姆`；`Qarakhanid dirham`；`Qarākhānid dirham`；`Yūsuf Qadir Khān dirham`；`Yusuf Qadir Khan dirham`；`Yūsuf Qadir Khān dirham of Kāshghar`
- **评价标准**：命中上列任一字符串得 1；否则得 0。专家审定状态：待复核。
- **原图 1**：[specimen_1.jpg](https://hcr.ashmus.ox.ac.uk/images/coin/14514of.jpg)；SHA-256：`1e827ff0c917374ad9b562c2db9e1b47e45511b1f26f800e083595a8d9628015`
- **原图 2**：[specimen_2.jpg](https://hcr.ashmus.ox.ac.uk/images/coin/14514rf.jpg)；SHA-256：`dfdbc5cbb3e179045a63e7765021fef305f17ccf7884fa9210c7d894044fbc03`
- **来源与解释限制**：Museum transcription and calendrical conversion accepted provisionally; no independent epigraphic check.；Noncommercial-use wording does not automatically authorise unrestricted public dataset distribution.

## coin-id-023 · 怛密王德拉克马

- **来源**：[Kunsthistorisches Museum Wien (KHM), museum-led exhibition hosted by University of Vienna](https://data1.geo.univie.ac.at/projects/dasantlitzdesfremden/coins/coin154%3Fref=showcases%252Fshowcase10&language=en.html)
- **题目**：根据以下原始图像识别币种名称；使用上述共同任务指令。
- **Ground truth（目录标签）**：怛密王德拉克马
- **全部可接受答案**：`怛密王德拉克马`；`怛密王打兰`；`Termez Shah drachm`；`Termez Shah billon drachm`；`Termes drachm`；`Drachm of the ruler of Termes`
- **评价标准**：命中上列任一字符串得 1；否则得 0。专家审定状态：待复核。
- **原图 1**：[specimen_1.jpg](https://data1.geo.univie.ac.at/projects/dasantlitzdesfremden/sites/default/files/images/coins/08a_288_MK_GR_040052_01.jpg)；SHA-256：`aa21a403dc8dc47b923686218a7e9045d2d5224ef5bc7811c121f49beaa96bd6`
- **原图 2**：[specimen_2.jpg](https://data1.geo.univie.ac.at/projects/dasantlitzdesfremden/sites/default/files/images/coins/08b_288_MK_GR_040052_02.jpg)；SHA-256：`cfedacb94ca5492ede891f29643681e752ec0c27e3a1db74d5055a1b144b6fc0`
- **来源与解释限制**：Termez mint has a question mark; exact mint not established.；The ruler title is a catalogue classification; the unclear legend should not become an exact reading task.；MK_GR_040052 is observed only in image filenames.
