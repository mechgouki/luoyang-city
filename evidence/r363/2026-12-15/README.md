# 北魏洛阳 R36.3 街坊与山水

2026 年 12 月 15 日，研究版「街坊与山水 1.0」，网站版 `places-r363.1`。复原时段为 516 年至 528 年河阴之变前。北在画面上方，西在左侧。本分支保存制图输入和验收记录。正式站由主分支发布。

[盛时洛阳首页](https://mechgouki.github.io/luoyang-city/) · [街坊与山水](https://mechgouki.github.io/luoyang-city/places-r363/index.html) · [网页图册](https://mechgouki.github.io/luoyang-city/places-r363/atlas.pdf) · [全城审图](https://mechgouki.github.io/luoyang-city/axis-r36/index.html#audit)

## 在全城图上找七处

以 R35.6 的 15,360 × 8,640 全城图为底稿。第 10 项的四对宅院各保留一处，重画另一处，连同 11 至 16 共十个画框。点击图号打开同一位置，可选原图、精绘或拖动左右分界线。

| 审图 | 取景 | 可对照处 |
| --- | --- | --- |
| [10A](https://mechgouki.github.io/luoyang-city/places-r363/index.html#10a) | 东郭树下作场 | 树影下的空地、错开的屋脊和院前巷道 |
| [10B](https://mechgouki.github.io/luoyang-city/places-r363/index.html#10b) | 西郭田边小圃 | 田边沟渠、圃地和朝向不同的屋舍 |
| [10C](https://mechgouki.github.io/luoyang-city/places-r363/index.html#10c) | 西郭果木庭院 | 树冠与院墙包围的小院 |
| [10D](https://mechgouki.github.io/luoyang-city/places-r363/index.html#10d) | 东郭临路晒场 | 路边的空地与院门 |
| [11](https://mechgouki.github.io/luoyang-city/places-r363/index.html#11) | 大市南缘 | 顺着横巷向南看树冠、房檐与后墙的遮挡 |
| [12](https://mechgouki.github.io/luoyang-city/places-r363/index.html#12) | 东北池岸 | 两段道路分止池边，有树影和浅滩，未补桥 |
| [13](https://mechgouki.github.io/luoyang-city/places-r363/index.html#13) | 洛水沙洲 | 沙洲间的水面、干湿沙面和零星草丛 |
| [14](https://mechgouki.github.io/luoyang-city/places-r363/index.html#14) | 洛水弯岸 | 柳影、芦苇、露滩与亮纹 |
| [15](https://mechgouki.github.io/luoyang-city/places-r363/index.html#15) | 北坡林缘 | 草地、灌丛和坡下的田畦 |
| [16](https://mechgouki.github.io/luoyang-city/places-r363/index.html#16) | 东南田宅 | 田垄止于宅旁空地，院落与田埂分开 |

《洛阳伽蓝记》[卷四](https://zh.wikisource.org/wiki/洛陽伽藍記/卷四)记大市相对西阳门、御道的位置及市南里坊。旧图方位签仍为 C 级候选。店棚、树丛和院门只能帮助理解场景，不能用来圈定市界。画中水色、沙洲和岸线不提供北魏水位或河床的位置证据。28 项参照和 24 组断口沿用旧图。07 至 09 三项疑问为东阳门与东壕、宣阳门方向和永桥两端。首页原图、R35.6 初秋全景与 [R36.2 宫城和御道](https://mechgouki.github.io/luoyang-city/axis-r36/index.html#all)均保留，中轴局部没有缩回全城图。

## 画面复核

[制图框坐标](art/areas.tsv)按图号、左、上、宽、高排列，起点为原幅左上角，单位为像素。十个框内合计改变 3,296,346 个 RGB 像素，框外差异为零。24 组未接续段共 48 个端点附近的 21 × 21 灰度像素也逐一核过。[逐框记录](qa/results.json)包含实际变更边界和取样位置。

| 样本 | R35.6 | R36.3 |
| --- | ---: | ---: |
| 10A | 0.9517 | 0.1470 |
| 10B | 0.9509 | −0.0964 |
| 10C | 0.9495 | −0.0286 |
| 10D | 0.9491 | 0.0912 |

每一对取样框均为 96 × 56。上表列出同一对灰度样本逐点计算的皮尔逊相关系数。四对原有重复图样出现了区别。不能据此估计全城重复率，也不能用此数值验证历史形制。

## 复绘与离线阅读

[七张分区画稿](art/)由生成工具参照既有画面制作。分区遮罩和合成逻辑保存在 [splice.cpp](art/splice.cpp)，其中只更换画框内部经过筛选的 JPEG 编码单元。精绘原图为 31,597,499 字节，SHA-256 为 `a15ffed896461f2efe12e9d6372c4dc0738f9f3368f19caaa362cf9c5729c082`。线上使用 856,900 字节的局部修订数据与旧图合成，浏览器分别核对两份输入与合成图的散列值。

在本目录的副本中，令环境变量 `REPO` 指向已经构建好 `_site` 的正式版检出目录。运行 `bash replay.sh` 会在新临时目录里复绘并核对原图、精绘、修订数据和测量记录。复绘使用 Bash、g++ 的 C++20 模式、libjpeg-turbo 2.1.5 开发库、ImageMagick 7.1.1-43 Q16、Node.js 和带 NumPy 的 Python 3.11。附[独立复绘记录](qa/replay.log)。

要重建离线包，在临时工作副本中使用以下次序。图册采用 Chromium 打印，重印会写入新的 PDF 时间戳。存档中的网页图册和交付版高清图册分开核对。

1. 把复绘产生的 `work/city.jpg` 放在此目录副本下同名位置，将 `REPO` 指向独立的可写项目工作副本。运行 `bash frames.sh` 取出十组局部。
2. 运行 `bash art/print.sh` 和 `python art/atlas.py` 生成两个画质的图册，使用 Playwright 1.57、Chromium 与思源宋体和黑体对应的 Noto CJK 字体。
3. 使用 libjpeg-turbo 的 jpegtran，依次运行 `bash off/tiles.sh`、`python off/tilecheck.py`、`python off/package.py`、`python off/check.py`。图块边缘保留 16 像素上下文，去除重叠后逐一对照全部 132,710,400 像素。按区域调回旧图的十张 PNG 也逐一比过。
4. 解压交付包后打开 `R36.3/index.html` 看局部，或打开 `R36.3/layers.html` 在全城切换。SVG 使用相对路径引用位图，可在 Inkscape 分层查看。地面参照可编辑，房屋和树木按画框保存为位图。详见[断网试验](offline/report.json)、[图块检查](qa/tiles.json)、[交付件校验](qa/pack.json)和[包内文件清单](offline/SHA256SUMS)。

本地增量构建沿用了上版主提交号。[本地记录](local/)只用于检查改动，正式发布状态以本版的工作流、正式站与独立浏览记录为准。

## 正式发布与长期验收记录

| 阶段 | 提交与运行 | 证据 |
| --- | --- | --- |
| 上版 | [330d9ca](https://github.com/mechgouki/luoyang-city/commit/330d9ca04067080c0fe25caf3f8181e57271fa53) | [发布前正式站清单](previous/build-info.json) |
| 合并前 | [PR #121](https://github.com/mechgouki/luoyang-city/pull/121) · [运行 49544669697](https://github.com/mechgouki/luoyang-city/actions/runs/49544669697) | [预检报告](actions/pr/summary.json) |
| 主分支 | [fef6db061cf29afa16009366d24db7b40a9f29d3](https://github.com/mechgouki/luoyang-city/commit/fef6db061cf29afa16009366d24db7b40a9f29d3) · [运行 49548628017](https://github.com/mechgouki/luoyang-city/actions/runs/49548628017) | [构建报告](actions/build/summary.json) · [工作流各步骤](actions/workflow.json) |
| 线上 | [正式站发布清单](live/build-info.json) · [全站逐件核验](actions/http/live-http.json) | [线上报告](actions/live/summary.json) · [专题截图](actions/screens/) |
| 独立复查 | [73 个重点文件](live/independent.json) · [3 种宽度](live/three-widths.json) | [桌面](live/desktop.json) · [手机](live/mobile.json) · [窄屏](live/compact.json) |

主分支的构建、部署和线上验收均通过。验收程序逐件比对 1,838 个公开文件，共 999,549,542 字节，未重试。另行读取正式站清单，开始和结束两次的提交号及清单摘要一致。构建标记文件不列入公开文件计数。

- 本版专题共 33 个公开文件，含 4 项构建时保存的上一层页面和清单。核对两个入口页时，移去「街坊与山水」链接即可还原本次构建中的上一层页面。
- 发布前后的 302 个位图摘要全部相同。R35.6 与 R36.1—R36.2 专题的 129 个非归档文件也保持一致。重建旧脚本和数据文件时，替换提交号和相应依赖摘要即可逐字节重现 11 个改名文件。旧版 1 幅 SVG 和 1 张 CSV 的差异也只涉及提交号，见[专项核对](live/asset-notes.json)。构建中生成的包、索引和 PDF 等文件会随构建更新。
- 三阶段各核过 202 张截图，每阶段桌面、手机各 101 张。R36.3 的桌面和手机各 12 张截图逐字节相同，保存一套，并在各阶段的索引里对应。原始摘要、图册和全城图等下载结果保存在同目录的 desktop.json 和 mobile.json。GitHub Actions 原始压缩包的编号、到期日、长度、SHA-256 见每个阶段的 artifact.json。这里保存相关报告、专题截图与有差异的旧版截图。
- 比对旧版截图时，预检与构建有两张文件不同，构建与线上有五张文件不同。后者分别为 R35.6 御道桌面 76 像素、手机 10 像素，大图总览的阳渠字样附近 108 像素，池岸图下载按钮边缘 11 像素，手机永宁寺按钮附近 13 像素。检查了相同位置的画面与相关源文件，没有发现道路、文字或水线移位。见[三阶段对比](actions/comparison.json)、[预检与构建像素差](actions/pr-to-build.json)和[构建与线上像素差](actions/build-to-live.json)。
- 独立浏览器检查按 1,440、390、320 像素宽度运行。三种视口共 36 幅局部及对照图均与相同环境下的本地截图一致。每种宽度都实点下载第 12 幅、网页图册和全城图，三件的 SHA-256 分别相符。手机使用 Chromium 移动设备模拟。图册网页轻量版与交付高清版均为十二页，逐页链接一致，图像压缩率不同。

## 后续复查

在本目录运行 `sha256sum -c SHA256SUMS` 可核对长期保存的 140 个文件。独立检查脚本以工作目录下的 `archive/` 作为本目录的副本，`ci/` 存放 Actions 下载的四份压缩包及各自的元数据，文件名前缀为 `pr`、`build`、`live` 和 `http`，后缀为 `.zip` 与 `.meta.json`。原始画稿和报告与正式网站分开保存，复绘不会向网站写入任何文件。
