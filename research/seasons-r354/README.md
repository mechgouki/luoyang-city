# R35.4　初秋城事

北魏洛阳　／　研究图 1.0　／　网站 seasons-r354.1　／　2026 年 12 月 14 日

[初秋图廊](index.html)　[全城植被分区](map/vegetation.svg)　[十四页图册](https://mechgouki.github.io/luoyang-city/seasons-r354/atlas.pdf)　[合并校读](study.html)　[正式站离线包](https://mechgouki.github.io/luoyang-city/seasons-r354/offline.zip)

## 哪个秋天

观察范围仍为 516 至 528 年河阴之变前，单独设想旧历七月前后的普通清晨。朝代内的年景有别，不能把正光年间的旱情、孝昌二年的风损、次年的京城大水叠在一起。选取日常活动，保留正常塔刹。天气的作用体现在水源、土壤、作物成熟度和人们对阴凉的利用。没有逐日仪器观测，阴影、叶色、风力和水位不作实测结论。R32 和 R34 的初夏设定、R35.3 的暮春画稿仍可独立查阅。

| 画幅 | 观察重点 | 图层 |
|---|---|---|
| [太极殿](art/01.jpg) | 庭前行人、双阶与殿后树冠，宫苑果林不移入正庭 | [SVG](layers/01.svg) |
| [阊阖门](art/02.jpg) | 负载横行、宅树与墙脚风化，保留阙前水的疑问 | [SVG](layers/02.svg) |
| [永宁寺](art/03.jpg) | 门外青槐下的行旅、檐木、阶草和竹丛，九层九檐 | [SVG](layers/03.svg) |
| [铜驼街](art/04.jpg) | 园池、菜圃、取水、晾晒、挑担、驮运和骑者 | [SVG](layers/04.svg) |
| [洛阳大市](art/05.jpg) | 树下菜摊、修补过的棚布、货院、驮畜和炊烟 | [SVG](layers/05.svg) |
| [永桥与洛水](art/06.jpg) | 载货舟与小舟、浮桥、岸草、裸滩和南岸田畦 | [SVG](layers/06.svg) |
| [附图 · 城郊田畴](art/field.jpg) | 不定址的早晚粟、豆、瓜、低畦和待播地 | [SVG](layers/field.svg) |

六区延续南向北的观察方向，附图无定位。近景可展示生活中的空间关系，不能直接按像素拼成全城。全城索引沿用 R35.1 的参照，宫门与寺院细图沿用 R32 试排。全城 24 处断口、未定水线和候选墙址均维持，详见[制图说明](map/README.md)。

## 证据和审查

- [风雨物候](sources/weather.md)共 30 条，含 9 条京师近郊材料、8 条农情与降雨时序、7 条环境参照与 6 条排除项。同一事件可以对应多条记载。
- [植被与土地利用](sources/flora.md)共 29 条，含 2 条排除项。地点文献与画中落位分开评级。[农事与区域气候](sources/ecology.md)说明了把北方农艺用于洛阳时的尺度限制。
- [城内复核](sources/city-review.md)与[市郊复核](sources/farm-review.md)保留人物比例、门楼塔檐、院落与水岸的可见性检查。第一至四幅在初秋稿上再改绘一次。[过程记录](sources/direction.json)保留指令与候选图摘要。历史图件经生成式图像工具参照旧画修绘，正式图以 JPEG 固定，未经超分。指令不能逐像素重现原稿。
- A 为底图参照，B 为文献关系，C 为解释与类比，D 为具体画面推演，E 指仅用于辨误的排除材料。每幅裁成六个可独立关闭的可见区块，另有默认关闭的读图标记。分区包含邻接的细枝、阴影和零星人物，不是单株蒙版。遮挡处不补造背景。SVG 可用 Inkscape 分层查阅。

## 复核与再编排

先解压离线包再打开 index.html。校读、图层、对照、原图、图册在本地可用。原典链接和往期专题需联网。浏览器方向键翻页，点画面放大，第三幅可点数九檐。

基线 d88d57d84276493e029099811411daec95a3df7d。使用仓库中的 Python 3.11、Shapely 2.1.2、Pillow 以及 Pandoc，运行 assemble.py 生成七份 SVG、数据与页面。借助 Playwright 1.57、Chromium 143 和 Noto CJK，用 print_atlas.py 排印。编辑后复核画面和文字，在仓库根目录运行 python tools/atlas_r354.py --pack，将图册内已另存的十一张 JPEG 替换为图像索引，保存为 atlas.layout。发布时逐字节还原图册并校验哈希。需要在源码目录复原 PDF 时，运行同一命令去掉 --pack 即可。最后在专题目录用 python assemble.py --freeze 更新 manifest.json。发布脚本 tools/seasons_r354.py 仅发布显式清单中的文件并生成离线 ZIP。已排妥的 PDF 和 JPEG 为固定输入。
