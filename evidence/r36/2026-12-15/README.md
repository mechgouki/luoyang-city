# 北魏洛阳 R36.1 全城审图与 R36.2 宫城、御道、永宁寺精绘

2026 年 12 月 15 日，研究版「宫城与御道 1.0」，网站版 `axis-r36.1`。这份资料保存在独立的验收分支，供复绘和复查。网站仍由 `main` 发布。

[盛时洛阳首页](https://mechgouki.github.io/luoyang-city/) · [全城审图](https://mechgouki.github.io/luoyang-city/axis-r36/index.html#audit) · [中轴精绘](https://mechgouki.github.io/luoyang-city/axis-r36/index.html#all) · [御道南段](https://mechgouki.github.io/luoyang-city/axis-r36/street.jpg) · [复原考证](https://mechgouki.github.io/luoyang-city/axis-r36/study.html) · [九页图册](https://mechgouki.github.io/luoyang-city/axis-r36/atlas.pdf)

## 两版怎样对读

R36.1 从 R35.6 的 15360 × 8640 全城画面中标出 16 处问题。图上保留旧貌，便于核查。选 01—05 查看同一位置的精绘，选 06 打开御道南段长图。07—09 分别涉及东阳门与东壕、宣阳门方向、永桥两岸，继续存疑。10—16 涉及宅院、大市、池岸、沙洲、洛水弯岸、北坡、东南田宅，列作后续工作。详见[逐区审图](qa/visual-review.md)。

R36.2 由南望北，左西右东。中轴精绘从原画 (6830, 2440) 起取 1650 × 2200 像素，等比放大 2.4 倍至 3960 × 5280。15 处地面参照的单轴换算差最大为 0.0048 像素，仅反映坐标计算与舍入。用「左右对照」观察太极殿与两堂、殿前庭与重门、阊阖门与双阙、铜驼街和永宁寺的变化。另幅南段街图保留原大比例，尺寸为 756 × 2570。旧图两组行旅与树影的重复在新图中减弱，原取样窗口的灰度相关系数由 0.9819 降至 0.4449。这项比较只涉及两段街景。[中轴核验](qa/axis-check.md)和[南段复查](qa/street-check.md)列出测法与局限。

取景时段为公元 516 年至 528 年河阴之变前。保留首页原画、原有研究版和 24 组留白，未增加实测点、寺址或水路连接。母图太极殿与阊阖门的图符中心相距 573.88 米，考古资料另载约 460 米，起算点仍须核定。此版沿用原位。殿宇上部、树木、行旅等属推绘。为便于逐层辨读，木塔在画面中加高，不能据图反量实高。九檐从下往上数，塔刹不计。

## 发布与复核

| 环节 | 版本与记录 |
| --- | --- |
| 前版 | [R35.6](https://github.com/mechgouki/luoyang-city/commit/cc804e5e5a2a4e4c3d08391ff70b8a0ea23f9656) · [发布前抽取记录](verify36/archive/baseline/previous-retrieval.json) |
| 预检 | [PR #120](https://github.com/mechgouki/luoyang-city/pull/120) · [运行 49516662896](https://github.com/mechgouki/luoyang-city/actions/runs/49516662896) · 分支 `474dd9494422acf84fc344588af255bac1014be2`，预合并构建 `53feb71bab48c4c8e9a821a7483bc1a39fec8d91` |
| 正式发布 | [运行 49520506671](https://github.com/mechgouki/luoyang-city/actions/runs/49520506671) · [330d9ca04067080c0fe25caf3f8181e57271fa53](https://github.com/mechgouki/luoyang-city/commit/330d9ca04067080c0fe25caf3f8181e57271fa53) |
| 结果 | [工作流](verify36/archive/actions.json) · [验收汇总](verify36/archive/acceptance.json) · [正式站文件清单](verify36/archive/live/live-http.json) · [独立下载复核](verify36/archive/live/independent-https.json) · [三种屏幕实测](verify36/archive/live/details.json) |

正式发布的 `build`、`deploy` 和 `verify-live` 均通过。线上核验覆盖 1,805 个公开文件，共 992,770,984 字节。`.nojekyll` 仅用于构建，`build-info.json` 单独读取。前版全部 297 个 JPG、JPEG、PNG、WebP 及 TIF 文件的[路径与摘要](verify36/archive/live/unchanged-images.json)均保持不变。

三阶段各有 178 张截图，本专题每阶段 22 张，分桌面和手机各 11 张。三阶段的专题截图逐张相同。预检与正式构建仅有一张旧版 R33.8 桌面总览存在差异，范围为阳渠标注附近的 108 个像素，最大单通道差 12。最终正式站与正式构建的 178 张截图中有 174 张逐字节相同，其余 4 张均属旧专题。已保存对应的 PNG，差异如下。表中的通道差以 8 位色值计算。

| 旧专题截图 | 差异像素数 | 最大单通道差 | 复核情况 |
| --- | ---: | ---: | --- |
| 桌面端池岸图 | 11 | 2 | 集中在下载按钮左边缘 |
| 桌面端 R33.8 总览 | 108 | 12 | 正式站与预检截图完全相同 |
| 桌面端 R35.6 御道 | 76 | 1 | 位于同一行，原图摘要未变 |
| 手机端 R35.6 宫城 | 22 | 1 | 位于同一列，原图摘要未变 |

首次构建在旧版 R34 全图解码 `pagoda.webp` 时中断。文件摘要与前版相同。保留了[初次错误和本地诊断](verify36/archive/local/initial-failure.json)，其中等候解码的改动只用于排查，未进入正式提交。重跑在相同提交上执行原有测试，未跳过旧版。

第一次正式站测试在旧版 R21 桌面端保存核心区 SVG 后中断，[错误记录](verify36/archive/attempt-2/review.json)中只有断言失败，不能确定原因。独立在正式站重做，桌面端 16 份和手机端 3 份下载全部匹配。独立手机复查时，测试环境获取版本清单的请求中断，改由同一浏览器直接打开清单并读取响应，文件下载仍由页面触发。最终在同一提交上重跑整套正式站验证，沿用仓库原测试。[正式 R21 验收记录](verify36/archive/live/roads-water-r21/summary.json)与[独立复核](verify36/archive/local/r21-public/)的下载清单已逐一对照。

[独立检查](verify36/public.py)在正式站下载前后各读一次 `build-info.json`，两次内容相同。142 个文件包括 R36 的 17 个、R35.6 的 120 个、首页两幅图及三份首页与版本文件。R35.6 中 116 个文件与上次发布逐字节相同，包含 64 张切片。另 4 份归档文件随构建重新生成，按原版本逐层回放查验。所有在线下载均对照 SHA-256。图册另做逐页文字、链接和渲染检查。

额外的正式站操作覆盖 1440 × 960、390 × 844、320 × 695 三种视口。每种逐一检查 16 项题名、现象和处理意见，直达 09，前进后退 15 与 16，刷新 16，再由 05 进入木塔并逐檐读数。每种通过页面菜单实际下载 8 项，内容与发布清单相同。手机结果来自 Chromium 触摸模拟。

## 复查已存材料

在本目录用 Python 3.11 执行下列命令。离线检查读取已存资料，核对文件、三阶段记录及下载摘要，无需仍能取得 Actions 压缩包。

```sh
sha256sum -c SHA256SUMS
python3 -B verify36/recheck.py
```

`verify36/archive/{pr,build,live}` 分别保留预检、主线构建、正式站的桌面及手机报告、R36 截图和出现差异的旧图。其他历史版本的截图摘要在两份设备报告中。报告附原始归档的编号、大小、到期时间与 SHA-256，未存入完整站点压缩包。可用 [逐像素对比记录](verify36/archive/shot-diff.json) 查阅每组差异。计数以 PNG 文件为单位。像素比较将图像解码为 RGBA，再按任意一个通道发生变化计一个像素。

如需在原始 Actions 包仍可下载时重查，请在副本中操作。把两个 `homepage-r28-build-evidence` 及正式站的 `homepage-r28-live-evidence`、`roads-water-r22-live-evidence` 分别保存成 `verify36/{pr,build,live,http}.zip`。以各阶段的 `artifact.json` 及 `live/http-artifact.json` 为对应的 `verify36/阶段名.meta.json`。核对文件编号，避开初次失败留下的局部截图。运行以下命令需要 Pillow 和 NumPy。

```sh
python3 verify36/accept.py all 330d9ca04067080c0fe25caf3f8181e57271fa53
mkdir -p work
python3 qa/diff-shots.py pr build live
```

要重做同期在线核验，可在副本中运行 `python3 verify36/public.py 提交号` 与 `python3 qa/verify-details.py 提交号 结果.json`。仅当正式站仍是本次提交时使用。前者需要 Pillow、pypdf 和 pdftoppm 或 PyMuPDF，后者使用 Playwright 1.57.0 与 Chromium。后续版本请使用留存记录或以 `--local 构建目录` 核对本地网站。

## 复绘与离线阅读

- [绘图环境](qa/environment.txt)列出软件版本，另需 Noto Sans CJK SC 字体。原始参考图在 `input/`，分区画稿、生成说明、合成程序与审图标注在 `art/`。分区画稿为情景推绘，复绘使用所存画稿。
- 在仓库根目录执行 `bash evidence/r36/2026-12-15/replay.sh --layers`。程序在独立临时目录中复绘，核对[四幅网页图和四份独立成果](qa/replay-all.txt)。省略 `--layers` 可只复绘网页图。原料依赖本次提交的 `research/light-r356` 与 `research/axis-r36`。建议单独运行，避免同时启动多个大幅栅格化任务。
- 临时目录内的 `work/exports/` 包含 7680 × 4320 全城审图、3960 × 5280 高质量精绘、预览与单文件分层页。分层页可导出带 21 个 Inkscape 图层的 SVG，其中有 9 层研究底稿、10 层按区域遮罩的画面和 2 层标注。木塔独立，其他画面区域不能逐栋拆开。运行 `python3 off/check.py` 可检查分层导出。
- 在同一临时目录中执行 `python3 off/make_offline.py 网站构建目录绝对路径 "$PWD/work/exports"` 后执行 `python3 off/test_pack.py`。完整解压 `北魏洛阳_R36.1-R36.2_离线图集.zip` 后打开根目录的 `index.html`。只有明确标出的站外资料和旧版全站入口需要联网。
- [离线测试](qa/pack-check.json)记录首次交付压缩包的摘要。[内容清单](qa/delivery.json)记录 22 个文件，两次打包后逐一相同。13 个与正式站相同，2 幅为高清输出，分层页替换本地链接后核验，其余是本地导航、脚本、说明与校验文件。ZIP 创建时间可变。可从本验收目录运行 `python3 qa/check-delivery.py 离线包.zip --rebuilt 重建包.zip` 对读，省略后两个参数可单独查验一份。
