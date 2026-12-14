# 北魏洛阳 · 初秋全景

**R35.6 写实精绘与对照图版**　研究版 1.1，网站版 light-r356.2。向北望去，洛水弯过城南，御道西侧是永宁寺。沿街向北，过宫前横街与阊阖门，三殿在宫城中部。取北魏 516 年至 528 年河阴之变前的盛时情景，采用 R35.4 的初秋物候与 R35.5 的当地真太阳时九时光照设定。首页原画保留。

[全城看图器](index.html)　[轻量图](mobile.jpg)　[4K 预览](preview.jpg)　[16K 母图](master.jpg)　[七页新旧对照](finish.pdf)　[十一页研究图册](atlas.pdf)　[精绘记录](finish.json)　[文件校验](manifest.json)

## 同位置对照

选“永宁寺”，按“标出九檐”。檐口从台基向上数，塔刹不计。塔身为辨识层数作纵向加高。切换“图层”中的精绘开关，保持相同地面位置与缩放倍率。关掉底稿的木塔，可见后方佛殿。方向键可平移，加减键可缩放，数字 0 可复位。手机可双指缩放。

默认精绘以整幅 4K 预览起读，在线放大调取原幅对应区域的高清切片。精绘作为整体关闭，原有 11 层为独立的 4K 研究底稿，包含可关闭的推定门桥、匿名宅院与林木等情景层。可用 Inkscape 打开 [分层底稿](zoom/drawing.svgz)。精绘无法逐屋拆分。对照册的每组左右画面采用同一像素范围。

[离线包](offline.zip) 解压后打开 index.html。断网仍可查看 4K 精绘、轻量图、底稿分层、两册 PDF、考证与旧构图习作。在线母图、高清切片、分层 SVGZ、外部文献和旧版本不随包附送。浏览器限制脚本时请直接查看 JPG 或 PDF。

## 画面与证据

R35.6 初版来源提交为 2e0f1c3fa7396a5e32d4cc29eac24519edda73b6。四点定向的画幅、28 个地面参照、原始 SVGZ 和 11 张底稿图层均未修改。[定位线](geometry/control.svg)与[证据表](geometry/anchors.json)记录原始线位和断口。[旧构图习作](dawn.jpg)放大了寺塔和殿堂，纵深、河岸与街坊也有位移，单独保留作风格比较。

新版在 15,360 × 8,640 的二维画幅上合成。以初版裁片为构图参考，生成九组不同分辨率的局部绘稿。宫殿和寺院以地面参照校正，九层塔直接取原 SVGZ 的九组塔身和檐口。屋面、道路、树冠与水波的明暗在全幅上计算。保留候选地段的间断，宫苑池面优先显示水色，重叠道路可在定位层对读。精绘只是对资料的一种视觉解释，不能据此新增遗址、推定街桥精确落点或统计户数。树、屋、船、行人有重复素材，部分屋院、细巷与地面轮廓有绘画偏移。日照和植被体现季节设定，无法指认具体一天的天气。

## 图上证据如何分开

| 画层 | 证据与限制 |
|---|---|
| 地色、院地、林丛、庭院树、无名街坊、远雾 | D。依 R32 组成、R35.3 的城内功能与 R35.4 的生境物候推绘。田块穿过个别候选位置时表示两层独立，不能认作遗迹覆盖关系。 |
| 水面与舟船 | 水线按来源分别核查，洛水两岸的候选笔画为 C，水色、岸宽、滩地和舟影为 D。保留水线缺口。 |
| 街道与墙线 | 在定位层区分原图参照及候选。地面路宽、路旁建筑与墙高均有推定成分。 |
| 宫殿门阙、塔 | A 只标底本参照，建筑上部按 B 或 C 方案绘制。关掉塔可单独检视佛殿。 |
| 推定门桥 | C。宣阳门只取方向，大市用方位签，永桥取候选笔画。画中桥头留缝，不把断口补成古岸实证。 |

主图不能解决太极殿与阊阖门间距的口径差异。两参照点在项目母图约相距 574 米，考古介绍约 460 米。保留两种数字待核。24 组断口、原有实体编号与岸线均未改写，新增实测点和水系接线均为零。

## 初版分层底稿的复绘

制图采用 Python 3.11、NumPy、SciPy、Matplotlib 的路径判断与 SVG，栅格化采用 librsvg、Cairo 和 WebP。准备 [R35.1 的 QGIS.zip](https://mechgouki.github.io/luoyang-city/study-r35/data/QGIS.zip)，在本目录运行下列命令。分层原稿以全部 SVG 图元为准。编码版本、抗锯齿与色彩管理可能影响导出的像素。

```sh
python drawing/city.py QGIS.zip plates
python drawing/combine.py plates city.svg
gzip -n -9 -c city.svg > city.svgz
g++ -O3 -std=c++17 drawing/paint.cpp -o painter -l:librsvg-2.so.2 -l:libcairo.so.2 -l:libwebp.so.7 -l:libgio-2.0.so.0 -l:libgobject-2.0.so.0 -l:libglib-2.0.so.0
./painter --list plates/layers.txt --width 15360 --png city.png --large
./painter --list plates/layers.txt --width 3840 --png proof.png --layers separate --large
```

[生成与校改记录](drawing/records.json)保留写实图各稿的输入说明、摘要和取舍，工作稿名称只供溯源。写实画面不参与底图投影或断口核算。分层主图采用固定随机种子，独立重画。图册脚本 print_atlas.py 需完整检出工程，并按脚本说明传入母图。图册取同一绘稿的高质量压缩样张，线上母图另行压缩。

## 复绘精绘图

[长期记录](https://github.com/mechgouki/luoyang-city/tree/evidence/r356-finish-20261215/evidence/r356-finish/2026-12-15)保存实际使用的九幅局部绘稿、摘要与验收资料。绘稿的提示和出处见 finish.json。仅重复提示无法得到相同的素材。

在工作目录准备项目检出 city/、原素材 assets/ 和 original/。把初版上述提交中 research/light-r356/chunks/master.jpg/ 的分块按文件名排序拼成 original/master.jpg，再把 chunks/zoom/drawing.svgz/ 拼成 original/drawing.svgz。核验两者与 finish.json 的输入摘要。运行以下命令，使用 ImageMagick 7、Inkscape、G++ 及 libwebp.so.7。

```sh
sh city/research/light-r356/finish/render.sh
```

输出在 work/ 下。平台、编译和编解码版本会影响像素。print_finish.py 从新旧母图裁取同范围的图窗，制作七页对照册。正式发行摘要以 manifest.json 为准。
