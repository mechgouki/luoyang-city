# 北魏洛阳 · 初秋全景

**R35.5 光照、材质与远景 / R35.6 全城画幅与分层**　研究版 1.0，网站版 light-r356.1。底本为 R35.4 发布提交 2b8419d282ef94b69ef430f39f3961f24709fb96，建都盛时取 516 年至 528 年河阴之变前。首页保留原画。

[看全城](index.html)　[图册](atlas.pdf)　[写实图](dawn.jpg)　[4K 主图](preview.jpg)　[原幅与各层](plates.json)　[逐件摘要](manifest.json)

## 从哪里开始看

1. 从洛南向北看，先认河弯，再找偏西的寺塔和偏北的宫城。放大主图后可以用方向键平移、加减键缩放、数字 0 复位。触屏可双指缩放。选永宁寺，按“标出九檐”逐层对读，再关掉木塔观察北面的殿堂。
2. 全城图按地面投影逐层绘成。在线放大时只取可见区域的 16K 切片。开启分层比较时切换到 3840 × 2160 的独立画层，底色固定。光雾开关只控制全局空气色，局部阴影和受光面归各自的建筑、地形与树冠。使用 Inkscape 打开分层原稿可分别编辑十一层，建议在电脑上操作。
3. 离线包解压后打开 index.html。断网仍可看主图、写实、图册、考证文字和分层。浏览器限制本地脚本时可直接双击 preview.jpg、dawn.jpg 或 atlas.pdf。16K 母图、高清切片、SVGZ、外部文献和旧版本留在正式站。manifest.json 包含完整线上清单。
4. 晨光写实用全城构图和局部图版作参考，单独生成并校正木塔。九层九檐以塔身为准，刹盘不计。写实画面为辨识建筑放大了塔和殿堂，纵深、河岸与街坊有移位。它没有定位层，不能据以推算距离。主图塔高也作了显示处理。画中人物、树色、行舟与屋数均不可当作历史统计。

## 图上证据如何分开

| 画层 | 证据与限制 |
|---|---|
| 地色、院地、林丛、庭院树、无名街坊、远雾 | D。依 R32 组成、R35.3 的城内功能与 R35.4 的生境物候推绘。田块穿过个别候选位置时表示两层独立，不能认作遗迹覆盖关系。 |
| 水面与舟船 | 水线按来源分别核查，洛水两岸的候选笔画为 C，水色、岸宽、滩地和舟影为 D。保留水线缺口。 |
| 街道与墙线 | 在定位层区分原图参照及候选。地面路宽、路旁建筑与墙高均有推定成分。 |
| 宫殿门阙、塔 | A 只标底本参照，建筑上部按 B 或 C 方案绘制。关掉塔可单独检视佛殿。 |
| 推定门桥 | C。宣阳门只取方向，大市用方位签，永桥取候选笔画。画中桥头留缝，不把断口补成古岸实证。 |

主图不能解决太极殿与阊阖门间距的口径差异。两参照点在项目母图约相距 574 米，考古介绍约 460 米。保留两种数字待核。24 组断口、原有实体编号与岸线均未改写，新增实测点和水系接线均为零。

## 复绘与核对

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
