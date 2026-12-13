# R34 · 从洛南望北邙

北魏盛时洛阳全城鸟瞰图，研究图 1.0，网站版 bird-r34.0。2026 年 12 月 13 日（北京时间）。

[正式首页](https://mechgouki.github.io/luoyang-city/)　[全城](https://mechgouki.github.io/luoyang-city/bird-r34/index.html)　[宫城与御道](https://mechgouki.github.io/luoyang-city/bird-r34/index.html#axis)　[永宁寺](https://mechgouki.github.io/luoyang-city/bird-r34/index.html#tower)　[洛水永桥](https://mechgouki.github.io/luoyang-city/bird-r34/index.html#bridge)　[写实画意稿](https://mechgouki.github.io/luoyang-city/bird-r34/index.html#art)

[9600 × 5400 全图](https://mechgouki.github.io/luoyang-city/bird-r34/panorama.webp)　[图层原稿和数据](https://mechgouki.github.io/luoyang-city/bird-r34/source.zip)　[考证和复核](https://mechgouki.github.io/luoyang-city/bird-r34/notes.md)　[R33.9 平面](https://mechgouki.github.io/luoyang-city/plan-r339/index.html)

## 发布记录

- 正式提交 [`99bc5ab624ab10b186b0a3dd3285bac8ece8b275`](https://github.com/mechgouki/luoyang-city/commit/99bc5ab624ab10b186b0a3dd3285bac8ece8b275)，承接 [R33.9](https://github.com/mechgouki/luoyang-city/commit/a783acf36475dfc3fd87f4be07879016b22fe942)。合并请求 [#114](https://github.com/mechgouki/luoyang-city/pull/114)。
- [分支复验](https://github.com/mechgouki/luoyang-city/actions/runs/49054621115) 通过。首次试验中发现换图时的解码问题，限制并行载入的图层数并在整组就绪后切换，加入木塔、地名、画意稿和原稿包的回归测试。
- [正式构建、部署和线上验收](https://github.com/mechgouki/luoyang-city/actions/runs/49056279662) 三个任务均成功。正式站 HTTP 报告时间为 2026-12-13T02:47:24Z。线上构建清单的提交号与合并结果一致。
- 逐项核对了 1,541 项 HTTPS 正式资源的路径和 SHA-256，逐条记录字节数。站点控制文件 .nojekyll 单独处理。新增 56 个路径，其中 52 个为专题页面、图层和下载资源，其余为构建还原副本。原稿 ZIP 内的 14 项内容逐一复核。

### 复核方法

整站工作流压缩包未能单独下载，附件 ID、大小与摘要按 GitHub 的记录保留。改从正式站读取公开的 build-info.json、鸟瞰图留存的上一阶段清单和版本记录，以及三代平面图留存的清单。线上验收程序实际下载全部公开资源并逐件核对，另将验收报告中的每一条摘要和正式清单匹配。对其中 1,386 项再用本地原稿、直接读取的清单、已验证的上一版原件或按发布编号更新后的内容，逐一比对在线摘要与字节数。此项复查覆盖所有 R34 文件。另 155 个既有版本文件只做了线上校验和报告复查。范围见 reports.zip 中的 matched.json。

## 正式站图像与操作

桌面和手机分别走查 16 个入口、核验 39 张截图，均无未捕获页面异常。检查全城、宫城与御道、永宁寺、洛水永桥各视图，核对图层切换、仅留底图、木塔的独立隐藏和恢复、地名、深链接刷新、画意稿切换及全幅图、考证说明、原稿包的浏览器下载。

构建与正式站同一取景的 10 张新增截图有 10 张逐字节相同。桌面 39 张中有 39 张相同。手机 39 张中有 39 张相同。

相对上版保留所有 15 个既有入口。桌面 34 张中有 33 张相同，差异为 desktop-outer-pond.png 11 像素。手机 34 张中有 33 张相同，差异为 mobile-opening.png 623 像素。 手机首页的差异集中于新增“盛时鸟瞰”文字所在位置，原首页画面保持。桌面园池图的 11 个差异像素限于左下方 2 × 33 像素的区域，原始图件摘要一致。

对照上一版，78 项图件、数据表和制图文件的摘要不变，含原首页图、R33.9 纸图、矢量与 GIS 下载。R33、R33.8 和 R33.9 三份离线包逐项还原构建编号与关联资源名后对应，成员数依次为 26、62、14。另有 11 个运行文件因嵌入提交编号或关联文件名而改名，均还原核对。

## 研究与图示边界

采用 516 年至 528 年河阴之变前的跨年合成，表现木塔落成后的城市。499 条对位记录中有 474 条继承 R32。图源参考点、遗址解释、方位候选、匿名屋舍和植被补绘保留分级。图中使用 62 条道路段和 26 条独立水线，保留 24 处断口。没有新增地面实测点或接通未定水路。

二维原稿由 11 层构成，网页有 4 个分层取景共 44 张图层。塔身 9 层、出檐 9 道，刹、平坐与基座另计。塔高、地上构造、宣阳门示意位置、浮桥两端及两市边界仍有不确定性。网页另有写实画意稿，比例和局部衔接经过艺术处理，不作量算依据。首页保持原有单幅全景，三维工作暂停。

## 文件说明

- `desktop-r34-*.png` 和 `mobile-r34-*.png` 为正式站全城、中轴、木塔、永桥及底图截图。
- `acceptance.json` 记录版本、工作流和原始附件摘要、下载、已验证图件及旧版比较。原始工作流附件设有保留期。
- `comparisons.json` 记录截图的逐像素差异。图层和视角的手工审查另见专题说明。
- `reports.zip` 含构建清单、线上逐件 HTTP 记录、上一版与本次 PR、生产构建、正式站的两端浏览器报告、复核脚本及图面依据。复核脚本再运行需配合相应版本的源仓库和工作流原始附件。
- 在本目录使用 `sha256sum -c SHA256SUMS` 核对长期副本。
