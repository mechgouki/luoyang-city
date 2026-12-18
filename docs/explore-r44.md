# R44.1—R44.6　从洛水到宫城

[盛时洛阳](https://mechgouki.github.io/luoyang-city/) · [图集](https://mechgouki.github.io/luoyang-city/explore-r44/index.html#scale) · [上一版艺术稿](qinglan-r431.md)

研究时段为 516—528 年河阴之变前的合成层。实现版本为 `explore-44.1-6`。首页继续默认显示 `river-home-43.1` 的《晴岚》，原始 PNG 与三个 WebP 的内容、下载地址和原图视角保持不变。没有启动 R44.7 或增绘毁后场景。

## 如何读图

从首页打开“画中探索”后，可沿永桥、里坊、铜驼街进入宫城，也可选择永宁寺、景明寺、官署或舟运。八个位置按画中对象设置，仅为导航。切换首页视图会收起标记。第二入口 `v3.0-dual.html#home` 同步支持。

图集中有 10 张城市与建筑专题图和 18 张分寺院图。每张可缩放、隐藏注记、下载当前 SVG。五章都提供可直接恢复的链接。每个判断单独标识，A 为考古所见，B 为文献与考古互证，C 为方位推定，D 为类比推绘。单独的原文、年代表和模型计算另列。图内颜色用于区分对象，不能直接换算成证据等级。

## R44.1　尺度与间距

以二维 B 稿为共同基础。[全城底图](https://mechgouki.github.io/luoyang-city/explore-r44/index.html#scale) 可对任意两处院界量距。[御道](https://mechgouki.github.io/luoyang-city/explore-r44/index.html#avenue) 查参考点地面直线距离，[北望](https://mechgouki.github.io/luoyang-city/explore-r44/index.html#view) 查投影缩短，[立面](https://mechgouki.github.io/luoyang-city/explore-r44/index.html#heights) 将两座建筑在同一地平上并排比较。立面横向间隔不表达原址距离。

* `research/explore-r44/scene.json` 逐字节取自项目归档 Luoyang-R43.1-Studio.zip 的 src/map.json。SHA-256 为 `edd7faf2b992bb5b001acb6159da9246603d20debf8fd58d1fb52cd718b72e03`。reference.json 取 work/camera.json 的 B 组。建筑尺寸复核 src/ink.js，浮桥参数复核 src/banks.js。
* 阊阖门为原点，东、北为正。48 处院框、2 个市场模型框和 18 个寺院模型框合计 68 处。永宁寺以塔为起点，向塔北建筑偏转，中心沿轴北移 29.5 米。全城院框用旋转矩形。分寺图沿各自院轴摆正。
* `tools/r44_measure.py` 以分离轴判交，分离后对双向顶点至线段的距离取最小值。2,278 对全部复算。最小净距 9 米，见 C03/C04、C07/C08、C11/C12、C15/C16。它是院界净距，不能当作古代街宽。最近院址并非一一对应的发掘实体。
* 45 条道路、16 组水线与内城、宫城、金墉城墙线构成 285 段，按各段原宽与平端检查。内城墙取 17.5 米，其余墙线取 8 米。模型未见超过 5 毫米数值容差的院界侵入。检查不涉及转角补面、屋檐、树冠、城中所有民居或洛水主河槽。桥头另验与两岸线共点。全城没有新增实测点，未做统一地理配准。
* B 的虚拟视点高度 1,500 米，俯角约 22.82°，焦距 35 毫米。存档投影矩阵作用于东、北、常数项和相对高度。12 个点在归一画幅内复算后与档案相符。这是内部一致性检查，不衡量艺术稿的测绘误差。永宁寺塔高 147 米、太极殿殿顶约 32.8 米仅用于同尺推演。

## R44.2　宫城与官署

[宫门与太极殿](https://mechgouki.github.io/luoyang-city/explore-r44/index.html#palace) 沿用 0、95、175、460 米四点。旧太极殿参考点距阊阖门约 573.88 米，与现用试绘点相隔 113.894 米，可切换对照。按前两门间距推得三号门至殿 285 米，与报告记载约 300 米相差 15 米。端点定义和约数精度有待复查。东西堂与台基作模型比较。

[御道两侧](https://mechgouki.github.io/luoyang-city/explore-r44/index.html#offices) 以《洛阳伽蓝记》卷一的街侧序列和永宁寺四邻交叉阅读。衙署古名不写回试绘框。文献中的“宗正寺”属官署。两列纵向保持先后，横向对齐和院内配置为示意。

## R44.3　里坊与市井

[里坊](https://mechgouki.github.io/luoyang-city/explore-r44/index.html#homes) 同尺比较园宅、多种小院、前铺后作和仓院的入口、进深和装卸空间。该组合不复原具体的某坊。卷四市东的通商、达货与市南的调音、乐律提供职业线索。[大市](https://mechgouki.github.io/luoyang-city/explore-r44/index.html#market) 图仅使用原绘图框 320 × 251 米，不能据此裁定原文周回八里的边界。

## R44.4　寺院形制与年代

[寺院目录](https://mechgouki.github.io/luoyang-city/explore-r44/index.html#T01) 逐条读取封存的 R41 寺名、卷次、行标、年代、形制与推绘说明。86 条中，时限内有据 30 条，包含图源参照 1 处、方位候选 17 处及位置未定 12 条。另有年代未定 47 条、宅在寺先 7 条、仅存名号 2 条。后 56 条保留记录，不新增院图。

* 永宁寺的 212 × 301 米模型外框与勘探记述的约 215 × 305 米分别保留。塔北夯土为可能的佛殿基址。立寺年不等于竣工年。
* 景明寺以三池、重房、浮道和塔工表示。景明寺、冲觉寺只表达始造。明悬尼寺保留未加庄严的三层塔。平等寺 532 年始造的五层塔不进本期。
* 寺中有塔、起建未明、未设塔符各自分开。未画塔不等于已证明无塔。其余院图分别依据门塔、舍宅、讲院、客舍、林房等区别布局。坐标未定的条目只展示文献卡。

## R44.5　洛水、永桥与商运

[永桥](https://mechgouki.github.io/luoyang-city/explore-r44/index.html#bridge) 以两端共点核对 B 稿桥头直距 368.81 米。44 艘承桥舟、20.4 米舟长、10.51 米桥面宽均为示意参数。可关闭桥面单看舟列。卷三记浮桥和两岸华表，未确定北魏岸线的精确位置。

[舟运](https://mechgouki.github.io/luoyang-city/explore-r44/index.html#cargo) 区分洛南四通市所见鱼货与一般漕运背景。靠岸、仓储及陆运场景是功能推演。未把货运泊位、桥下通道或连通线写入地理图层。保留 R39 的 24 组断口，G01—G03 仍待桥岸、渠口及门外测点的同期证据，G04—G07 继续保留。

## R44.6　发布与复查

`tools/river_r40.py` 在旧版校验结束后调用 `tools/explore_r44.py`。新层归档两个入口和 release.json，并保存此前清单的摘要。正式站验收先逐件核对公开文件，再复原上一层输入，逐版复查。原 PNG SHA-256 为 `a496dcac08a79eeda3b098a69f89c8ae868c0ee7725d7fafc822fe6347ae139a`。

* 构建后在压缩前运行 `python -m unittest discover -s tests -p 'test_river_r40.py' -v`。已包含矩形距离、时间分组、归档还原、文件损坏和图稿保护测试。
* 桌面和触屏浏览器分别操作两个入口、切图与深链接、标记、量距、筛选、86 条记录、28 张图版、下载和宽度检查。见 `tests/browser_explore_r44.py`，由首页浏览器测试调用。
* 研究表可单独下载 [院址](https://mechgouki.github.io/luoyang-city/explore-r44/plots.csv)、[净距](https://mechgouki.github.io/luoyang-city/explore-r44/gaps.csv)、[佛寺](https://mechgouki.github.io/luoyang-city/explore-r44/temples.csv) 和 [研究数据](https://mechgouki.github.io/luoyang-city/explore-r44/study.json)。是否正式发布以对应主分支三项检查和实施 PR 的验收记录为准。

## 主要出处

1. 杨衒之《洛阳伽蓝记》[卷一](https://zh.wikisource.org/zh-hans/洛陽伽藍記/卷一)、[卷三](https://zh.wikisource.org/zh-hans/洛陽伽藍記/卷三)、[卷四](https://zh.wikisource.org/zh-hans/洛陽伽藍記/卷四)。各寺底本另附于目录。
2. 钱国祥，[汉魏洛阳城宫城调查中的新发现及其结构](https://iwate-u.repo.nii.ac.jp/record/14433/files/arhs-v5p1-22.pdf#page=14)。洛阳市考古研究院，[汉魏洛阳城宫城太极殿遗址](https://lykgyjy.museumcloud.com.cn/xueshu/739.html)。
3. 奈良国立文化财研究所，[北魏洛陽城永寧寺址の調査](https://repository.nabunken.go.jp/dspace/bitstream/11177/5227/1/AN00181387_1995_2_3.pdf#page=1)。
4. 李彦军，[《洛阳伽蓝记》的园林研究](https://ygx.sxu.edu.cn/db/学位/D324520.pdf#page=71)，天津大学建筑学院，2012 年。仅作都城水系与漕运背景。
