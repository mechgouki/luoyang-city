# 初秋城事　R35.4 发布复核

北魏洛阳　／　研究图 1.0　／　网站 seasons-r354.1　／　2026 年 12 月 14 日

[首页](https://mechgouki.github.io/luoyang-city/)　[初秋图廊](https://mechgouki.github.io/luoyang-city/seasons-r354/index.html)　[永宁寺](https://mechgouki.github.io/luoyang-city/seasons-r354/index.html#03)　[城郊](https://mechgouki.github.io/luoyang-city/seasons-r354/index.html#field)　[全城植被图](https://mechgouki.github.io/luoyang-city/seasons-r354/map/vegetation.svg)　[十四页图册](https://mechgouki.github.io/luoyang-city/seasons-r354/atlas.pdf)　[风雨、草木与农时](https://mechgouki.github.io/luoyang-city/seasons-r354/study.html)　[离线 ZIP](https://mechgouki.github.io/luoyang-city/seasons-r354/offline.zip)

[研究基线与图件](https://github.com/mechgouki/luoyang-city/tree/2b8419d282ef94b69ef430f39f3961f24709fb96/research/seasons-r354)　[PR #117](https://github.com/mechgouki/luoyang-city/pull/117)　[合并前检查](https://github.com/mechgouki/luoyang-city/actions/runs/49298166207)　[正式发布](https://github.com/mechgouki/luoyang-city/actions/runs/49302150377)　[各项作业与证据来源](actions.json)

## 版本与实站

| 阶段 | 版本 | 结果 |
|---|---|---|
| R35.3 | d88d57d84276493e029099811411daec95a3df7d | 暮春旧稿保留 |
| 研究分支 | 0ee9c885c969c1bcefbdb02499397e2deb66bfa8 | 七幅初秋图版与校读 |
| 合并前 | 8888c93ddfc0ee003b4c302f1d4c763dd4b02612 | 构建、浏览器检查通过 |
| 正式版 | 2b8419d282ef94b69ef430f39f3961f24709fb96 | 构建、部署、实站检查通过 |
| 实站 HTTPS | 2026-12-14T14:14:34Z | 1668 项公开资源的 SHA-256 通过，含本专题 50 项 |

[正式站清单](live/build-info.json)和[全站 HTTPS 报告](live/live-http.json)指向相同提交。[专题结果](live/seasons.json)涵盖七幅图、十四页图册、分层图、校读文件、四份前版控制文件及四十五项内容的[离线包](https://mechgouki.github.io/luoyang-city/seasons-r354/offline.zip)。[独立 HTTPS 复核](live/independent-https.json)另取首页、专题、原图和下载等 29 个文件，检查 SHA-256、解码、PDF 页数和离线内容。校验时对缓存的重取地址单独记录。

- [前版对照](preserved.json)记录两幅首页图和 R33.9、R34、R35.1 至 R35.3 的 82 项图件与下载，对应文件均与上版一致。[正式提交七图备用地址](fallback.json)和[审阅分支七图地址](pr-raw.json)的原图均与正式站逐一相符。
- [图册检查](atlas-links.json)确认七张主图的 JPEG 数据与原图相同，排查 59 处站内链接对应的文件。另列 68 条外部链接，外部网站不计入本站可用性。仓库复用 JPEG 发布图册时不对图像重编码。
- [断网检查](offline.json)在 320、390、768、1120、1440 像素核对七幅图和图层，另在 390 像素禁用脚本验证原图入口。取 [测试文件](verify_offline.py)时可替换 Chromium 路径，运行目录先建 proof354，传入已下载的离线包。旧专题及原典网站仍需联网。
- [全城索引再生成](map-check.json)以 R35.1 资料包、R35.3 地图和 R32 试排表逐项验证 474 个图元，包括 419 个植被图元，保留全部 24 处缺口。断网时以[桌面点击](map1440.png)和[手机触摸](map390.png)逐一从 SVG 六个编号打开相应景别，核对图像解码。图中示意数量不等于史实数量。
- [改绘记录](review/sequence.json)保留十一份图稿摘要和前四幅初稿，推绘提示与理由见[来源目录](https://github.com/mechgouki/luoyang-city/tree/2b8419d282ef94b69ef430f39f3961f24709fb96/research/seasons-r354/sources)。修订了太极殿和门阙前的行人比例、院树层次和铜驼街驮运。九道塔檐另在原图三条纵带检验瓦面明暗，见[测试](https://github.com/mechgouki/luoyang-city/blob/2b8419d282ef94b69ef430f39f3961f24709fb96/tests/test_seasons_r354_semantics.py)。

## 浏览器记录

每阶段的桌面和手机各查 19 个入口及 64 幅截图的哈希。本档保留两端完整报告与每端十幅新专题截图。点七个景别、重载永宁寺和附图、拖动六组对照、展开九檐与放大窗、逐区关闭六层、检索地点与史料，实际下载原图、分层 SVG 与离线 ZIP。核对七幅原图在内的十三项资源。

| 检查 | 桌面 | 手机 |
|---|---|---|
| 合并前 | [报告](pr/desktop.json) | [报告](pr/mobile.json) |
| 正式构建 | [报告](build/desktop.json) | [报告](build/mobile.json) |
| 线上操作 | [报告](live/desktop.json) | [报告](live/mobile.json) |
| 数九檐 | [大屏](live/desktop-r354-count.png) | [小屏](live/mobile-r354-count.png) |
| 铜驼街对照 | [大屏](live/desktop-r354-comparison.png) | [小屏](live/mobile-r354-comparison.png) |
| 河岸分层 | [大屏](live/desktop-r354-bank-off.png) | [小屏](live/mobile-r354-bank-off.png) |
| 城郊田畴 | [大屏](live/desktop-r354-field.png) | [小屏](live/mobile-r354-field.png) |

- [前版到本次审阅](baseline-to-pr.json)。桌面共有 54 幅，其中 52 幅逐字节相同，新增 10 幅。手机共有 54 幅，其中 52 幅逐字节相同，新增 10 幅。
- [审阅到正式构建](pr-to-build.json)。桌面共有 64 幅，其中 63 幅逐字节相同，新增 0 幅。手机共有 64 幅，其中 61 幅逐字节相同，新增 0 幅。
- [正式构建到线上](build-to-live.json)。桌面共有 64 幅，其中 62 幅逐字节相同，新增 0 幅。手机共有 64 幅，其中 61 幅逐字节相同，新增 0 幅。
- [前版到线上](baseline-to-live.json)。桌面共有 54 幅，其中 51 幅逐字节相同，新增 10 幅。手机共有 54 幅，其中 53 幅逐字节相同，新增 10 幅。

R35.4 新增的 20 幅桌面和手机截图在三轮中逐一相同。旧页面的浏览器截图另列差异。与上一版线上记录相比，手机版首页增加「初秋城事」入口，三幅既有桌面页各有 11、108、5 个像素不同，差异位置见前版到线上报告。未以截图代替源文件哈希检查。

## 画面能回答的范围

这是一组取 516 至 528 年河阴之变前资料的旧历七月合成图。史书中的灾害不能直接充当同一天的天气。30 条风雨物候线索和 29 条植被及土地条目中包括类例、异文与排除项。青槐遮阴和寺内竹草有地点依据，冠幅、单株位置、农作进度和人物活动仍是推绘。门外水线与桥头保持未定，附图不给地块定址。原有 24 处断口保留，未增加水路连接或实测点。分层针对可见区块，隐去区域不推算被遮挡物。街树间距、篮筐、车载与豆荚仍有局部相似，详见校读。

校验文件请在本目录运行 `sha256sum -c SHA256SUMS`。
