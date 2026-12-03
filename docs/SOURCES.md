# Numi Terminal Bench：来源目录与首批选题

核验日期：2026-12-04。主登记表 `data/candidates.json` 含 34 条来源记录：20 条馆藏、7 条拍卖条目、6 条鉴定机构案例记录、1 篇检测研究。同一篇文章可能含多枚钱，一枚钱也可能有多张图；**34 条不等于 34 个独立、合格的测试样本**。新增博物馆伪作候选另见 `data/forgery_museum_candidates.json` 与 [逐件核验记录](forgery_sources.md)，暂不并入可执行任务。

## 先采哪些电子博物馆

| 来源 | 具体起点 | 适合测什么 |
|---|---|---|
| 中国国家博物馆 | [线上古代钱币展](https://www.chnmuseum.cn/portals/0/web/zt/202102gdqianbi/)；大历、建中、于阗汉佉、道光阿克苏样钱等单件页面 | 钱文识读、双文字系统、物件测量与类型描述的区分 |
| 上海博物馆 | [高昌吉利](https://www.shanghaimuseum.net/mu/frontend/pg/article/id/CI00000493)、饷金一钱/二钱、背蓝开元 | 归属判断、版式差异、馆藏字段与正文冲突 |
| 对外经济贸易大学博物馆 | [龟兹五铢钱](https://museum.uibe.edu.cn/gncp/gcxy/2e3b2777554f436fba62fdfe4dac3515.htm) | 容易混淆的西域钱币类型；本地原图抓取未成功，保留链接候选 |
| 河南博物院 | [汉代半两钱](https://www.chnmus.net/ch/collection/boutique/details.html?id=7066670990616432640) | 普通常见类型的对照，避免只挑模型失败的稀罕币 |
| 华东师范大学数字博物馆 | [开元通宝](https://digitalmuseum.ecnu.edu.cn/b3/05/c37317a439045/page.htm) | 来源变化与常见类型对照 |
| 开平市博物馆 | [蚁鼻钱](https://www.kaiping.gov.cn/kpswhgdlytyj/kpbwg/gzww/qb/content/post_2372614.html) | 异形钱、文字及形制识别 |
| 新疆地方博物馆 | [自治区文旅厅介绍阿克苏博物馆](https://wlt.xinjiang.gov.cn/wlt/hydt/202305/847656141ab144668cfcdc9780a15e8e.shtml) | 有馆内数字展示线索，尚不当作可批量访问的公开数字馆藏 |

## 新疆是长尾入口，不是唯一范围

[大历元宝馆藏页](https://www.chnmuseum.cn/zp/zpml/hb/202203/t20220301_253939.shtml)把这类钱归于安西都护府，正文年代为 769–779。它适合测钱文、读序与归属；不能从“少见”推出当年发行量极少，也不能直接称为独立地方政权铸币。

于阗汉佉二体钱与龟兹汉龟二体钱须分开。已入试点的于阗页面展示照片及拓片，不能宣称取得了两张钱币正反面实拍照。高昌吉利页面的结构化年代与正文归属存在差异，题目要求保留这种差异，不能由模型自行编造一个确切铸年。

## 拍卖图片与成交证据

中贸圣佳的大历、建中条目，匡时的新疆叁钱及饷银，以及 [Spink 2025-03-03 香港图录](https://storage.spink.com/source/Auto_Catalogue/CSS116A.pdf?v=11)提供版式和实物线索。Spink 的 PDF 第 68 页含 Lot 195 于阗马钱，第 82 页含 Lot 271、272 新疆银币。

目前这些记录能证明“图录/条目存在”，尚未独立核实每件成交或每个证书与实物匹配。匡时叁钱条目的“英国/2666”等字段与币名冲突；PCGS 证书访问被拒绝也不能反推是假币。`auction-evidence-006` 用它测试证据边界。

## 假样本怎么入库

| 来源与实物 | 已核验的证据 | 当前用途 |
|---|---|---|
| [NGC 2012 龙年 10 元](https://www.ngccoin.com/news/article/5673/counterfeit-2012-Year-of-the-Dragon-Silver-10-Yuan/) | 文中明确对应真钱/假币，取得各自正反面原图，共 4 张 | 已做一题真伪图像对照；现代收藏币，只验证流程 |
| [NGC 1912 黎元洪银元](https://www.ngccoin.hk/news/article/3744/) | 三枚高仿，文中分析重复模具缺陷；银质与重量正常也可能是假 | 高难度候选，图片尚未纳入；应按作伪模具家族分组 |
| [NGC 1990 马年 50 元](https://www.ngccoin.com/news/article/9452/counterfeit-detection-190-Chinese-50-Yuan/) | 个案假币 159 g、银含量 1%；参照 155.5 g、99.9% | 已做检测证据题；不是“看照片测出成分” |
| [PCGS 假币案例](https://www.pcgs.com/news/fake-or-real) | 机构对若干具体假币的解释 | 海外钱币控制候选，需逐件图像和标签映射 |
| [Al-Saad 与 Rababah 2020 检测研究](https://www.sci-cult.com/wp-content/uploads/6.2/6_2_2_Al-Saad-and-Rababah.pdf) | 23 枚拜占庭铜币的研究，文中报告 21 假、2 枚通过所做检测 | 古代币检测候选；“通过这些检测”不等于最终证明真品 |
| 海外博物馆收藏的中国伪作 | 现代仿古钱、伪铜器、陶塑等，见逐件报告 | 扩展古玩真伪范围；馆藏元数据开放与图片开放分别核验 |

分类必须保留“现代伪作”“当时的流通伪币”“明确披露的复制品”“改刻真品”“有争议/未知”。这些标签不能直接合并。博物馆收藏一件东西，也不能自动让它成为真品样本。

## 图片与商业使用

原图、页面可访问，不代表可发布商业数据集。本轮七张研究图保留在本机私有缓存，不进 Git；公开材料仅含链接、元数据和哈希。国博、上博、拍卖行、NGC/PCGS 的商业或再分发授权尚未取得。海外馆藏按单件媒体核验 CC0，不能把机构总体开放政策套到所有图片。

优先扩大已明确开放的馆藏媒体，同时准备机构授权与专家合作。完整的权利字段要求见 [DATA_RIGHTS.md](DATA_RIGHTS.md)。

## 机器可读主登记表索引

下表从 `data/candidates.json` 生成，详细事实、证据不足与图片状态以该 JSON 为准。

| ID | 物件/记录 | 核验状态 |
|---|---|---|
| `NMC-DALI` | [大历元宝](https://www.chnmuseum.cn/zp/zpml/hb/202203/t20220301_253939.shtml) | primary_page_checked |
| `NMC-JIANZHONG` | [建中通宝](https://www.chnmuseum.cn/zp/zpml/hb/202203/t20220301_253940.shtml) | primary_page_checked |
| `NMC-KHOTAN` | [于阗汉佉二体钱](https://www.chnmuseum.cn/zp/zpml/kgfjp/202110/t20211029_252014.shtml) | primary_page_checked |
| `UIBE-QIUCI` | [龟兹五铢钱](https://museum.uibe.edu.cn/gncp/gcxy/2e3b2777554f436fba62fdfe4dac3515.htm) | primary_page_checked |
| `SHM-GAOCHANG` | [高昌吉利](https://www.shanghaimuseum.net/mu/frontend/pg/article/id/CI00000493) | primary_page_checked |
| `NMC-DAOGUANG-AKSU` | [道光通宝样钱](https://www.chnmuseum.cn/zp/zpml/hb/202106/t20210609_250258.shtml) | primary_page_checked |
| `NMC-XIANGYIN` | [新疆饷银一两银币](https://www.chnmuseum.cn/zp/zpml/hb/202106/t20210610_250317.shtml) | primary_page_checked |
| `SHM-XIANGJIN-1` | [饷金一钱](https://www.shanghaimuseum.net/mu/frontend/pg/m/article/id/CI00000728) | primary_page_checked |
| `SHM-XIANGJIN-2` | [饷金二钱](https://www.shanghaimuseum.net/mu/frontend/pg/article/id/CI00000720) | primary_page_checked |
| `NMC-KAIYUAN-TURPAN` | [开元通宝钱](https://www.chnmuseum.cn/zp/zpml/201812/t20181218_25401.shtml) | primary_page_checked |
| `NMC-KNIFE5000` | [一刀平五千](https://www.chnmuseum.cn/zp/zpml/hb/202208/t20220817_257039.shtml) | primary_page_checked |
| `NMC-DABU` | [大布黄千](https://www.chnmuseum.cn/zp/zpml/hb/202106/t20210607_250154.shtml) | primary_page_checked |
| `NMC-GUOBAO` | [国宝金匮直万](https://www.chnmuseum.cn/zp/zpml/201812/t20181218_25694.shtml) | primary_page_checked |
| `NMC-DAQUAN5000` | [大泉五千铜钱](https://www.chnmuseum.cn/zp/zpml/hb/202202/t20220228_253671.shtml) | primary_page_checked |
| `NMC-SONGYUAN` | [宋元通宝](https://www.chnmuseum.cn/zp/zpml/hb/202202/t20220228_253681.shtml) | primary_page_checked |
| `NMC-DINGPING` | [定平一百](https://www.chnmuseum.cn/zp/zpml/hb/202202/t20220228_253664.shtml) | primary_page_checked |
| `HENAN-BANLIANG` | [汉代半两钱](https://www.chnmus.net/ch/collection/boutique/details.html?id=7066670990616432640) | primary_page_checked |
| `SHM-KAIYUAN-LAN` | [开元通宝（背蓝）](https://www.shanghaimuseum.net/mu/frontend/pg/m/article/id/CI00000457) | primary_page_checked |
| `ECNU-KAIYUAN` | [开元通宝](https://digitalmuseum.ecnu.edu.cn/b3/05/c37317a439045/page.htm) | primary_page_checked |
| `KAIPING-YIBI` | [蚁鼻钱](https://www.kaiping.gov.cn/kpswhgdlytyj/kpbwg/gzww/qb/content/post_2372614.html) | primary_page_checked |
| `AUC-DALI-5267` | [大历元宝大样](https://www.mxiqi.com/auction.item.info/4498815) | primary_page_checked |
| `AUC-JIANZHONG-5268` | [建中通宝大样](https://www.mxiqi.com/auction.item.info/4498816) | primary_page_checked |
| `AUC-KUANGSHI-2146` | [新疆喀造光绪银圆叁钱](https://www.mxiqi.com/auction.item.info/3004901) | primary_page_checked |
| `AUC-KUANGSHI-2362` | [新疆饷银一两无回文版](https://www.mxiqi.com/auction.item.info/2326899) | primary_page_checked |
| `SPINK-195` | [于阗汉佉二体六铢马钱](https://storage.spink.com/source/Auto_Catalogue/CSS116A.pdf?v=11#page=68) | primary_page_checked |
| `SPINK-271` | [新疆光绪银钱五分](https://storage.spink.com/source/Auto_Catalogue/CSS116A.pdf?v=11#page=82) | primary_page_checked |
| `SPINK-272` | [喀什湘平五钱](https://storage.spink.com/source/Auto_Catalogue/CSS116A.pdf?v=11#page=82) | primary_page_checked |
| `NGC-DRAGON-FAKE` | [2012龙年10元银币仿品](https://www.ngccoin.com/news/article/5673/counterfeit-2012-Year-of-the-Dragon-Silver-10-Yuan/) | primary_page_checked |
| `NGC-DRAGON-GENUINE` | [2012龙年10元银币真品参照](https://www.ngccoin.com/news/article/5673/counterfeit-2012-Year-of-the-Dragon-Silver-10-Yuan/) | primary_page_checked |
| `NGC-LIYUANHUNG-1912` | [黎元洪1912无帽银元高仿案例（3枚）](https://www.ngccoin.hk/news/article/3744/) | primary_page_checked |
| `NGC-HORSE-1990` | [1990马年50元真伪对照](https://www.ngccoin.com/news/article/9452/counterfeit-detection-190-Chinese-50-Yuan/) | primary_page_checked |
| `NGC-CHANG-1926` | [1926张作霖铜镍样币罕见真品案例](https://www.ngccoin.com/news/article/13511/copper-nickel-chang-tso-lin-dollar/) | search_lead_only |
| `PCGS-FAKE-REAL-2023` | [1914金鹰／1799银元等假币案例](https://www.pcgs.com/news/fake-or-real) | primary_page_checked |
| `ALSAAD-2020-23` | [23枚拜占庭古铜币检测研究](https://www.sci-cult.com/wp-content/uploads/6.2/6_2_2_Al-Saad-and-Rababah.pdf) | primary_page_checked |
