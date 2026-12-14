# R35.3　北魏洛阳六区鸟瞰验收档案

研究图 1.0　／　网页 quarters-r353.1　／　2026 年 12 月 14 日

[正式站首页](https://mechgouki.github.io/luoyang-city/)　[六区鸟瞰](https://mechgouki.github.io/luoyang-city/quarters-r353/index.html)　[永宁寺九檐](https://mechgouki.github.io/luoyang-city/quarters-r353/index.html#03)　[全城方位索引](https://mechgouki.github.io/luoyang-city/quarters-r353/map/index353.svg)　[十页图册](https://mechgouki.github.io/luoyang-city/quarters-r353/atlas.pdf)　[离线包](https://mechgouki.github.io/luoyang-city/quarters-r353/offline.zip)

[图稿改绘前后](review/README.md)　[研究资料与四项独立审查](https://github.com/mechgouki/luoyang-city/tree/d88d57d84276493e029099811411daec95a3df7d/research/quarters-r353)　[PR #116](https://github.com/mechgouki/luoyang-city/pull/116)　[合并前检查](https://github.com/mechgouki/luoyang-city/actions/runs/49278829706)　[正式发布](https://github.com/mechgouki/luoyang-city/actions/runs/49282220310)

## 发布与验收

| 阶段 | 核对对象 | 结果 |
|---|---|---|
| 上一版 | 4a107777debfb8a09d7c4c3192a7398a19c462d0 | R35.1 与 R35.2 正式站 |
| 研究分支 | f141b2db15128b6f428be0cfde688bb47b501bf9 | 通过审阅后合并 |
| 合并前检查 | 1323fce1b21749a4e6581a17a7b6213fca3a7117 | 通过 GitHub 测试快照构建 |
| 正式版本 | d88d57d84276493e029099811411daec95a3df7d | 构建、发布、正式站复验三项成功 |
| 正式站 HTTPS | 2026-12-14T12:27:53Z | 1618 项资源通过 SHA-256 核验，六区含封存内容 40 项 |

- [正式站版本清单](live/build-info.json)与 [HTTPS 全站报告](live/live-http.json)指向同一发布提交。[专题摘要](live/quarters.json)单列六区文件。[独立复验](live/independent-https.json)从正式网址另读版本和 24 项资源，复核图像尺寸、图册页面及离线包内部的逐项文件。
- 正式站首页的全幅和小幅图片保留不变。[前版对照](preserved.json)列出两种首页画幅及 R33.9、R34、R35.1 与 R35.2 的文件，共 68 项。本次添加 40 项专题文件，原有页面和下载路径都在。另有 10 个脚本和 1 个数据文件按照本次内容的哈希重新命名，旧名与新名均记入独立复验。
- [构建复核](rebuild.json)记录另一个工作目录的复建摘要。[备用下载](fallback.json)核对固定发布提交里的六幅原图和图册。
- [离线复查](offline.json)以正式包相同的文件在断网环境运行。宽度 320、390、768、1440 像素均逐幅加载，检查放大、九檐、图层及首尾翻页。另在 390、1440 像素关闭脚本，检查六个原图链接可见。用 Playwright 1.57 和 Chromium 143 运行 `python verify_offline.py offline.zip replay.json` 可以复验，系统另装 Chromium 时可通过 CHROMIUM 指定路径。
- [图册链接核验](atlas-links.json)核对十页图册中 44 个站内链接的文件路径。首页六幅缩略图分别链接六幅原图。以与正式站哈希相同的网页，在桌面和手机分别新开 13 个深链接，检查六处地图定位、六幅画和木塔图谱。

## 浏览器图像比对

三轮各有桌面和手机两组检查。每组共 18 个入口和 54 张截图，本专题每端 8 张。逐一查看六幅原图，检查第三幅数九檐、放大窗以及第六幅关闭候选城墙，核验各幅六个区域开关和 03、06 号深链接。每端核对 11 项资源。两端均无页面报错。

| 阶段 | 桌面 | 手机 |
|---|---|---|
| PR 合并前 | [报告](pr/desktop.json) | [报告](pr/mobile.json) |
| 正式构建 | [报告](build/desktop.json) | [报告](build/mobile.json) |
| 线上访问 | [报告](live/desktop.json) | [报告](live/mobile.json) |
| 线上九檐标记 | [大屏](live/desktop-r353-count.png) | [小屏](live/mobile-r353-count.png) |
| 线上关闭候选城墙 | [大屏](live/desktop-r353-wall-off.png) | [小屏](live/mobile-r353-wall-off.png) |

- [上一版到 PR](baseline-to-pr.json)，桌面 45 / 46 张相同，手机 43 / 46 张相同。
- [PR 到正式构建](pr-to-build.json)，桌面 53 / 54 张相同，手机 54 / 54 张相同。
- [正式构建到正式站](build-to-live.json)，桌面 54 / 54 张相同，手机 53 / 54 张相同。
- [上一版到正式站](baseline-to-live.json)，桌面 46 / 46 张相同，手机 44 / 46 张相同。

[首页导航比对](review/legacy-navigation.png)上排为前版，下排为 PR。手机首页增设「六区鸟瞰」后，后续入口随之下移。[两处旧图局部](review/legacy-detail.png)左边为全城平面标题，右边为永宁寺选项，均为上旧下新。出现差异的像素限于局部字缘和边框。六区的十六张专题截图在 PR、正式构建及线上验收之间均相同。

## 正式图件

| 文件 | 字节 | SHA-256 |
|---|---:|---|
| [index.html](https://mechgouki.github.io/luoyang-city/quarters-r353/index.html) | 48679 | 59a93b48f94ef7cfa49831c5b781035971e015c7ed56fec546b0d56ce6bcfb6c |
| [art/01.jpg](https://mechgouki.github.io/luoyang-city/quarters-r353/art/01.jpg) | 943819 | af12f10c045c5139cf29630b8df7f8613856621cc1f69c7e5349182a60d6a221 |
| [art/02.jpg](https://mechgouki.github.io/luoyang-city/quarters-r353/art/02.jpg) | 1059542 | 5d864b3ecc0fccf8d1d72666432552a6d5e3eabf91e7586ed44a6ccf4edb2104 |
| [art/03.jpg](https://mechgouki.github.io/luoyang-city/quarters-r353/art/03.jpg) | 1147091 | f42badaabb653b9faf62809f1f9191709a4f555d170f21ff2dd3539665afe620 |
| [art/04.jpg](https://mechgouki.github.io/luoyang-city/quarters-r353/art/04.jpg) | 1060055 | d6f1ab4f3642008e8f92a2121359099c5636c93f6ed31b1b8fb793fc076ed99f |
| [art/05.jpg](https://mechgouki.github.io/luoyang-city/quarters-r353/art/05.jpg) | 1083403 | 80551504273270d5e0c348a76cf59c7c504f9434d1f7e30af55a5afab4146066 |
| [art/06.jpg](https://mechgouki.github.io/luoyang-city/quarters-r353/art/06.jpg) | 1041118 | 56f6ca06349d734e64ce9767a1deb105a2be1491c0f6c1d4ca7900e8a80d09c5 |
| [map/index353.svg](https://mechgouki.github.io/luoyang-city/quarters-r353/map/index353.svg) | 51774 | d88de09ac0fbd803fdaff4a22e557d379ee5644581064aaa21a0d8698f4bfe2e |
| [atlas.pdf](https://mechgouki.github.io/luoyang-city/quarters-r353/atlas.pdf) | 8691823 | 59269efdca2e4ae2dc05418e1acfcd5a43d1c2f9bca4498b93f055e8398d3b93 |
| [offline.zip](https://mechgouki.github.io/luoyang-city/quarters-r353/offline.zip) | 23840204 | 0857e0865f6f685aee358b400291e797ec227018c9e8f920af733e2a5138d18b |

## 研究范围

六幅均自南向北，以 516 至 528 年为合成时段。分区视距各异，不作统一量距。第三幅可数九层九檐，首层分间尚未完整表达。第二幅未落实阙前水，第六幅南墙、岸线和桥头为候选。大市不落四至、园宅不指宅主。六区各设六个可关闭的画面分区，隐藏后留白，不能复原被遮挡的背景。方位索引沿用 17 个参照、7 个旧稿读点，保留 24 处断口。未增实测地面点、水系连接或具名住宅。

[运行记录](actions.json)列出任务及原始包的编号、摘要和到期时间。三个阶段均保留两端原始浏览器报告和专题全套截图。SHA256SUMS 覆盖本目录除自身之外的所有文件。本分支只存验收材料，不触发正式站再次发布。
