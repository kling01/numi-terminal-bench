# 古钱来源目录与选题

核验日期：2026-12-04。当前为 **23 枚古钱识别开发样本、25 个原始图像文件**，不是专家鉴定测试集。区域登记表包含 **49 条来源／对象候选**（34 条中国相关、15 条中亚及比较来源）；[真伪与改刻候选](EVIDENCE_SCORING.md)另有 12 组。候选、图片、物理标本和可执行任务分别计数，不能相加冒充合格题量。

## 已形成开发题的对象

20 枚来自中国国家博物馆，另有 CNG、Ashmolean 与维也纳／KHM 展览来源各一枚。机构集中是明确局限。来源归属支持币种标注，并不自动支持真假标签。

| 任务 | 当前类型标注 | 原始记录 |
|---|---|---|
| coin-id-001 | 大历元宝 | [中国国家博物馆](https://www.chnmuseum.cn/zp/zpml/hb/202203/t20220301_253939.shtml) |
| coin-id-002 | 建中通宝 | [中国国家博物馆](https://www.chnmuseum.cn/zp/zpml/hb/202203/t20220301_253940.shtml) |
| coin-id-003 | 开元通宝 | [中国国家博物馆](https://www.chnmuseum.cn/zp/zpml/201812/t20181218_25401.shtml) |
| coin-id-004 | 于阗汉佉二体钱 | [中国国家博物馆](https://www.chnmuseum.cn/zp/zpml/kgfjp/202110/t20211029_252014.shtml) |
| coin-id-005 | 一刀平五千 | [中国国家博物馆](https://www.chnmuseum.cn/zp/zpml/hb/202208/t20220817_257039.shtml) |
| coin-id-006 | 大布黄千 | [中国国家博物馆](https://www.chnmuseum.cn/zp/zpml/hb/202106/t20210607_250154.shtml) |
| coin-id-007 | 国宝金匮直万 | [中国国家博物馆](https://www.chnmuseum.cn/zp/zpml/201812/t20181218_25694.shtml) |
| coin-id-008 | 大泉五千 | [中国国家博物馆](https://www.chnmuseum.cn/zp/zpml/hb/202202/t20220228_253671.shtml) |
| coin-id-009 | 宋元通宝 | [中国国家博物馆](https://www.chnmuseum.cn/zp/zpml/hb/202202/t20220228_253681.shtml) |
| coin-id-010 | 洪武通宝 | [中国国家博物馆](https://www.chnmuseum.cn/zp/zpml/hb/202106/t20210607_250162.shtml) |
| coin-id-011 | 天赞通宝 | [中国国家博物馆](https://www.chnmuseum.cn/zp/zpml/hb/202203/t20220301_253866.shtml) |
| coin-id-012 | 天策府宝 | [中国国家博物馆](https://www.chnmuseum.cn/zp/zpml/hb/202203/t20220301_254016.shtml) |
| coin-id-013 | 保大元宝 | [中国国家博物馆](https://www.chnmuseum.cn/zp/zpml/hb/202203/t20220301_253997.shtml) |
| coin-id-014 | 广政通宝 | [中国国家博物馆](https://www.chnmuseum.cn/zp/zpml/hb/202203/t20220301_253996.shtml) |
| coin-id-015 | 天德重宝 | [中国国家博物馆](https://www.chnmuseum.cn/zp/zpml/hb/202203/t20220301_253980.shtml) |
| coin-id-016 | 天德通宝 | [中国国家博物馆](https://www.chnmuseum.cn/zp/zpml/hb/202203/t20220301_253978.shtml) |
| coin-id-017 | 咸康元宝 | [中国国家博物馆](https://www.chnmuseum.cn/zp/zpml/hb/202203/t20220301_253977.shtml) |
| coin-id-018 | 光天元宝 | [中国国家博物馆](https://www.chnmuseum.cn/zp/zpml/hb/202203/t20220301_253975.shtml) |
| coin-id-019 | 天汉元宝 | [中国国家博物馆](https://www.chnmuseum.cn/zp/zpml/hb/202203/t20220301_253974.shtml) |
| coin-id-020 | 乾亨重宝 | [中国国家博物馆](https://www.chnmuseum.cn/zp/zpml/201812/t20181218_23425.shtml) |
| coin-id-021 | 突骑施钱 | [Classical Numismatic Group (CNG)](https://cngcoins.com/Lot.aspx?BACK_URL=%2FLots.aspx%3FAUCTION_ID%3D229%26PAGE%3D14%26PAGE_NUM%3D20&LOT_ID=199887) |
| coin-id-022 | 喀喇汗王朝迪拉姆 | [Ashmolean Museum, Heberden Coin Room](https://hcr.ashmus.ox.ac.uk/coin/hcr14514) |
| coin-id-023 | 怛密王德拉克马 | [Kunsthistorisches Museum Wien (KHM), museum-led exhibition hosted by University of Vienna](https://data1.geo.univie.ac.at/projects/dasantlitzdesfremden/coins/coin154%3Fref=showcases%252Fshowcase10&language=en.html) |

来源、原图 URL、SHA-256 与字段逐项保留在 `data/active_image_manifest.json`、`data/IDENTITY_ANNOTATIONS.json` 和 `data/regional_expansion_candidates.json`。于阗输入是一张照片与拓片的合成图；开元和于阗保留国博水印。所有图均未人为修补，原始字节仅在本地研究缓存。

## 继续扩充的电子博物馆与拍卖来源

| 来源 | 可用入口 | 下一步价值与限制 |
|---|---|---|
| 中国国家博物馆 | [古代钱币线上展](https://www.chnmuseum.cn/portals/0/web/zt/202102gdqianbi/) | 大历、建中、西域双文及五代十国；大德、定平一百、大蜀通宝因字迹／分辨率问题暂未入题 |
| 上海博物馆 | [高昌吉利](https://www.shanghaimuseum.net/mu/frontend/pg/article/id/CI00000493) | 西域与常见币的其他来源；结构化字段可能与正文不同，HTTP抓取也可能返回网站壳，需逐页核对 |
| 对外经济贸易大学博物馆 | [龟兹五铢钱](https://museum.uibe.edu.cn/gncp/gcxy/2e3b2777554f436fba62fdfe4dac3515.htm) | 龟兹双文类型；图片落实不足，保留来源候选 |
| 河南博物院 | [汉代半两钱](https://www.chnmus.net/ch/collection/boutique/details.html?id=7066670990616432640) | 常见大政权对照与跨来源检验 |
| 华东师范大学数字博物馆 | [开元通宝](https://digitalmuseum.ecnu.edu.cn/b3/05/c37317a439045/page.htm) | 相同币型不同来源对照 |
| 开平市博物馆 | [蚁鼻钱](https://www.kaiping.gov.cn/kpswhgdlytyj/kpbwg/gzww/qb/content/post_2372614.html) | 异形钱与文字形制 |
| Ashmolean | [喀喇汗 HCR14514](https://hcr.ashmus.ox.ac.uk/coin/hcr14514) | 双面高清与阿拉伯／回鹘文；馆藏身份不等于鉴伪金标 |
| CNG | [突骑施 LOT199887](https://cngcoins.com/Lot.aspx?BACK_URL=%2FLots.aspx%3FAUCTION_ID%3D229%26PAGE%3D14%26PAGE_NUM%3D20&LOT_ID=199887) | 石国、布哈拉、突骑施、西辽等条目，带参考号；须核对旧归属与同币重复拍卖 |
| 维也纳／KHM线上展 | [Termez Shah coin154](https://data1.geo.univie.ac.at/projects/dasantlitzdesfremden/coins/coin154%3Fref=showcases%252Fshowcase10&language=en.html) | 中亚地方铸币、嚈哒、Afrighid、Tobazini等；部分展品来自私人JPR收藏，不能统称公立博物馆藏品 |

新疆地方博物馆有数字展示线索，但尚未核实可逐件下载的公开馆藏；[阿克苏博物馆介绍](https://wlt.xinjiang.gov.cn/wlt/hydt/202305/847656141ab144668cfcdc9780a15e8e.shtml)不等于可采集物件库。地域不限制于新疆。

## 大历和中亚材料的归属边界

[大历元宝](https://www.chnmuseum.cn/zp/zpml/hb/202203/t20220301_253939.shtml)馆方归于安西都护府，正文写769–779。保留原始说法与年号／历史解释的区别；不把它直接称为独立小政权发行，也不从罕见推出当年铸量极少。

CNG突骑施类型为匿名可汗，不能自动指定苏禄。西辽候选存在此前被归为原始喀喇汗的历史；Met候选的373/374AH字段有冲突。这些未解决项保留在候选记录，未硬塞进精确身份金标。Termez题不要求来源自己都说不清的完整巴克特里亚铭文或确切铸地。

## 哪些来源能解释真假疑点

[Spurlock的Philip II现代伪品](https://www.spurlock.illinois.edu/collections/search-collection/details.php?a=1900.63.0022)有明确馆录标签，但仅凭标签不能给模型设不可见的诊断点。[Bhandare的Ashmolean案例](https://www.carc.ox.ac.uk/XDB/DMS/rediscoveryAndReceptionOfGandharanArt.pdf)讨论复制、重复缺陷和材料证据；两组重复币均为伪品，不是一真一假。[Awianowicz的Roman改刻研究](https://mnk.pl/wp-content/uploads/2026/05/NN-XIX-11-Awianowicz.pdf)提供铭文和版式差异的具体分析，可用于证据点设计。

当前只有两组Roman图版做过诊断可见性检查，尚无已冻结图片和合格真品阴性控制。详见[逐项评分与教学例](EVIDENCE_SCORING.md)。模型不必判死真假，但必须指出确实可见的特征、说明其推论范围。锈色、颜色均匀或粗糙表面均不能独立作通用真假规则。

## 使用与权利

拍卖描述、评级公司名称、号码、成交状态与真实性分别记录；未核号码不写“已认证”，有图片不写“已成交”。[数据权利说明](DATA_RIGHTS.md)区分研究查看、再分发、训练与商业许可。仓库仅保留事实、链接和自制评分材料，第三方图片不进入Git。

`data/candidates.json`和`data/forgery_museum_candidates.json`是v0.1历史资料，含已排除现代钱币及非钱币文物。当前选样以`data/SCOPE.json`、`active_*`及本目录为准。
