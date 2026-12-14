# 洛水以北 · 初秋全景发布复核

北魏洛阳　/　R35.5—R35.6　/　研究版 1.0　/　网站版 light-r356.1

[盛时洛阳首页](https://mechgouki.github.io/luoyang-city/)　[全城与局部](https://mechgouki.github.io/luoyang-city/light-r356/index.html)　[数永宁寺九檐](https://mechgouki.github.io/luoyang-city/light-r356/index.html#tower)　[写实图](https://mechgouki.github.io/luoyang-city/light-r356/dawn.jpg)　[4K 整图](https://mechgouki.github.io/luoyang-city/light-r356/preview.jpg)　[16K 母图](https://mechgouki.github.io/luoyang-city/light-r356/master.jpg)　[图册](https://mechgouki.github.io/luoyang-city/light-r356/atlas.pdf)　[图层原稿](https://mechgouki.github.io/luoyang-city/light-r356/zoom/drawing.svgz)　[离线版](https://mechgouki.github.io/luoyang-city/light-r356/offline.zip)　[考证](https://mechgouki.github.io/luoyang-city/light-r356/study.html)

## 发布顺序

| 检查阶段 | 提交或检查时间（UTC） | 记录 |
|---|---|---|
| R35.4 | 2b8419d282ef94b69ef430f39f3961f24709fb96 | [已发布的初秋物候](https://mechgouki.github.io/luoyang-city/seasons-r354/index.html) |
| 初次检查 | 93d054e91116e1653893110e440f05b22b5afb4b | [分层操作解码失败](https://github.com/mechgouki/luoyang-city/actions/runs/49317876030) |
| 修订稿 | 29b8494e4272bca5bc3c1edcb42fb9f0f850f4f8 | [PR #118](https://github.com/mechgouki/luoyang-city/pull/118) |
| 合并前检查 | d849a2e0d711f0243e6007749b14588d5ca39da5 | [构建及网页交互通过](https://github.com/mechgouki/luoyang-city/actions/runs/49319801685) |
| 正式发布 | 2e0f1c3fa7396a5e32d4cc29eac24519edda73b6 | [构建、部署与线上验收通过](https://github.com/mechgouki/luoyang-city/actions/runs/49324583017) |
| 实站 | 2026-12-14T16:32:43Z | [公开资源逐件核对](live/live-http.json) |

[部署提交与图件](https://github.com/mechgouki/luoyang-city/tree/2e0f1c3fa7396a5e32d4cc29eac24519edda73b6/research/light-r356)　[作业步骤和原始归档标识](actions.json)　[实站清单](live/build-info.json)　[本次图件摘要](live/light.json)　[另一轮 HTTPS 下载](live/independent-https.json)

全站 1779 项公开资源通过 SHA-256 核验，共 967,697,666 字节。新专题占 111 项、108,842,215 字节，含四份前版控制文件。另取 114 项核验，含全部 64 张放大切片、主图、写实图、分层原稿和图册。首页两幅原图与原有版本的重点图件共 [104 项](preserved.json) 摘要保持一致。

## 看图检查

首次合并前检查在浏览器调用图像解码接口时失败。修订后按序加载可见图层，释放已经移出视野的切片。检查程序逐件创建位图，校验尺寸并读取像素确认非空，之后立即释放检查用的位图。保留全部显示、隐藏、截图与哈希检查。

首次生产构建在[旧版 R34 的图层解码](https://github.com/mechgouki/luoyang-city/actions/runs/49324583017/job/151776835464)处报错，未部署。该塔图与 R35.4 正式版的 SHA-256 相同，本地能完整解码。使用同一提交重试时通过了新版和 R34 的网页检查，[余下浏览器回归](https://github.com/mechgouki/luoyang-city/actions/runs/49324583017/job/151782657834)触及 16 分钟时限。随后重跑完整作业，不跳过旧图测试。

每个阶段都检查了桌面和手机。每台设备有 20 个入口、77 张截图。本专题每台设备 13 张，包括八个视图、九檐标记、定位线、关水层、缩放、全屏。检查 10 个开关、11 张图层和两项下载，重新加载塔基深链接，桌面另做拖动。已对完整截图集验算摘要。此处留存全部六份网页报告及本专题的 78 张截图。

| 阶段 | 桌面 | 手机 |
|---|---|---|
| 合并前 | [报告](pr/desktop.json) | [报告](pr/mobile.json) |
| 生产构建 | [报告](build/desktop.json) | [报告](build/mobile.json) |
| 实站 | [报告](live/desktop.json) | [报告](live/mobile.json) |

[实站全城](live/desktop-r356-all.png)　[定位线](live/desktop-r356-registered.png)　[关水层](live/desktop-r356-water-off.png)　[数九檐](live/desktop-r356-eaves.png)　[手机写实](live/mobile-r356-dawn.png)　[手机全屏](live/mobile-r356-expanded.png)

| 比较 | 设备 | 相同 / 共有 | 新增 | 变化的共有截图 |
|---|---|---:|---:|---|
| [baseline-to-pr](baseline-to-pr.json) | desktop | 62 / 64 | 13 | outer-pond, r338-overview |
| [baseline-to-pr](baseline-to-pr.json) | mobile | 63 / 64 | 13 | opening |
| [baseline-to-live](baseline-to-live.json) | desktop | 64 / 64 | 13 | 无 |
| [baseline-to-live](baseline-to-live.json) | mobile | 62 / 64 | 13 | high-temple, opening |
| [pr-to-build](pr-to-build.json) | desktop | 77 / 77 | 0 | 无 |
| [pr-to-build](pr-to-build.json) | mobile | 77 / 77 | 0 | 无 |
| [build-to-live](build-to-live.json) | desktop | 75 / 77 | 0 | outer-pond, r338-overview |
| [build-to-live](build-to-live.json) | mobile | 75 / 77 | 0 | high-temple, r356-road |

专题的 26 张生产构建截图与实站相比，25 张逐字节相同。手机铜驼街一张有 7 个像素不同，位于同一行，单个通道最大差 1。逐图看过该处，街道与建筑轮廓相同。其余差别出现在旧版截图，见上表。

[另一次公开网址操作记录](extra-live.json)使用 1280 和 375 像素宽的窗口，分别重开宫门、木塔、永桥、写实、全城深链接。塔身、檐口编号和关闭木塔的三张截图摘要相互不同。以键盘放大并平移后复位，检查已释放切片。

[离线检查](offline.json)解压线上同摘要的 40 个成员，用 320、390、768、1120、1440 像素宽窗口打开并检查。第六例在 390 像素下关闭脚本。六次都没有发出网络请求，控制台未记录页面脚本异常。离线浏览使用 4K 图层，16K 切片及分层原稿保留在线上。

## 画面与史料边界

[画面校对](drawing.json)和[复查脚本](crosscheck.py)保留两张成图的灰瓦带读数以及 PDF 链接。在仓库根目录完成正式构建后，用 Python 3.11、Pillow 和 pypdf 运行脚本。取指定横坐标区间的逐行平均值，统计至少连续两行的瓦带。两图各九道，金刹不计。主图瓦带下缘与檐口标记纵坐标最大差 0.80 像素。这只反映画面分离度。

R35.5 用地方真太阳时九时、太阳赤纬 +12° 作初秋算例。各年灾害不拼成某一日。R35.6 从洛水南面向北看，沿用地面投影并扩展画框。62 笔道路、26 笔水线和一笔过河段分读，保留 24 组断口。宫门与太极殿的量距端点尚需核对，宣阳门、大市和桥头仍有疑问。匿名院落、植物冠层、上部建筑、天空与水面均含推绘。没有新增测点或水线连接。写实图的建筑比例和纵深有调整，只供观察气氛，不能与定位线逐像素套用。

[归档摘要](SHA256SUMS)涵盖此目录中除摘要自身以外的所有文件。归档单独留存，生产提交不变。
