# 盛时洛阳 R38　全城层次与御道导览

研究版《盛时洛阳 · 御道与四郭校读》1.0，网站版 `route-r38.1`，首页图 `shengshi-r38.1`。承接 [R37](https://github.com/mechgouki/luoyang-city/commit/63f07678c6fa8b30bf647886bfc62b6cbd98b209)。本卷叠合熙平元年至河阴之变前的材料（516—528），初秋光色与水位为观画设定。

[全城](https://mechgouki.github.io/luoyang-city/route-r38/index.html) · [御道八站](https://mechgouki.github.io/luoyang-city/route-r38/index.html#tour1) · [四区对读](https://mechgouki.github.io/luoyang-city/route-r38/index.html#zones) · [查依据](https://mechgouki.github.io/luoyang-city/route-r38/index.html#catalog) · [断口表](https://mechgouki.github.io/luoyang-city/route-r38/gaps.csv)

## 七阶段交付

| 阶段 | 操作与复核 |
| --- | --- |
| R38.1 底稿 | 固定 20 个原视角、28 处参照及 24 组的 48 个原笔端点。沿用 R35.6 相机与 124 笔图线。 |
| R38.2 两份样稿 | 西郭大市与东郭作场各取 1,536 × 960 原画像素同尺对读。[永桥北岸](https://mechgouki.github.io/luoyang-city/route-r38/index.html#D15) 可切到同号平面，查张炜图 3.6 后回到原倍率。 |
| R38.3 御道和横街 | 五组纵向、四组横向。由洛南四馆四里，过永桥，向宣阳门，循铜驼街，西望永宁寺，在宫前看横街，经宫城阊阖门至太极殿。塔基与九檐分开读，第三站不恢复已撤下的门址。 |
| R38.4 余下路水 | 东侧六组、西侧五组、北侧四组。共 24 条校读逐条列原笔、端点、图号、断代、问题、处理和仍缺的证据。全部留口，未移动控制点。 |
| R38.5 四区 | 沿街棚铺、后院商仓，东侧染布与陶场，金墉近邻与山麓，洛南岸畔与疏落聚居。11 幅局部以生成式图像辅助，按控制线与边缘蒙版合成。市界、作坊遗址、桥台、山林及园界均不从画面反推。 |
| R38.6 目录 | 339 个编号一一对应 R33.9 目录。11 条图源参照可查参照点。135 条方位候选用题签附近宽景，画界外四馆四里转平面分组。19 条路水图段只给已录部分。172 条仅录文献、2 条分期附记均不设点。 |
| R38.7 发布 | 首页三个入口与旧版并存。桌面、手机测试均从首页进入，检查八站、四组分界、D15 回跳、目录与下载。公开站逐文件对照构建清单，另行重组并校验全幅。 |

## 校读边界

D14 分属图 06a 与张炜图 3.6。D15、D16 位于同一复原图的过河段两端。卷三可核永桥和洛南馆里的关系，图中越水一笔没有单独的桥名。D17 不以遗存总长反推两笔间路面。D13 与另处青阳门至西明门道路的交会分开。D06 只讨论西垣门外，和宫城门分开。D11、D12 的投影越出可见路段。D23、D24 对照卷二的桥市方位语及孝昌三年桥损记载，保留桥况的时间差。取舍见 `research/route-r38/review.json`，图源、页行和链接在生成的校读表及网页逐条提供。

## 图像与复现

原画 15,360 × 8,640，37,757,995 字节，SHA-256 `7f0e32c93b577a614f027a3154a55135d0301785ed21826b3a3d23b7117df13d`。原幅下载无叠线。近看宫前与寺塔仍可调用比原画密度更高的 R36 中轴底稿。

从空目录按仓库流程执行 `python tools/build_all.py`，或在已经生成 R37 的构建目录下执行 `python tools/route_r38.py`。构建读取封存的 R35 工程、R33.9 目录与 R37 图块。三个 paint 包按编号串读，依 painting.json 中的前缀、后缀与替换长度重建局部 JPEG。只发布有变化的 16 像素行带，保留 79 幅完整旧图块。浏览器和 Python 各自独立拼回 90 幅，校验全图并比对局部像素。原图、旧入口和下载可由归档的首页、版本清单及校验值还原。原图、图册和离线全卷随里程碑另行交付。

## 正式站的历史文件

R38 的研究版和图版保持原编号。完整构建和历史回归检查结束后，运行 `python tools/compact_pages.py` 即可生成与 Pages 相同的发布目录。浏览器测试、部署和 HTTPS 验收使用这份目录。原仓库、历版发布记录、地图、正文及下载包均保留。

| 原单独文件 | 在正式站取回原件 |
| --- | --- |
| V15 至 R36.3 的 28 份 `*/archive/build-info.json` | [历史清单合集](https://mechgouki.github.io/luoyang-city/history/build-inventories.tar.xz) 中的同名路径 |
| `dual/modern-relative-height-1km.tif` 与 `dual/modern-terrain-reading-classes.tif` | [双图资料包](https://mechgouki.github.io/luoyang-city/downloads/dual-map-package.zip) 中的同名路径 |
| `historical-frame/frame-summary.svg` 与 `dual/maps/T4-north.svg` | [城北 B4 资料包](https://mechgouki.github.io/luoyang-city/downloads/dual-north-b4-package.zip) 中的同名路径 |

上述文件的旧独立地址退出发布。[当前清单](https://mechgouki.github.io/luoyang-city/build-info.json) 的 `files_sha256` 只列发布文件，`pages_cleanup.recovered_sha256` 保留合集内各原件的校验值。验收先下载并校验全部公开文件，再从三个已校验的包中按原路径读取旧文件，重建完整清单并核对其 SHA-256，随后执行各版校核。现代地形栅格仍只供现代地貌判读。
