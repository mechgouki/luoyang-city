# 盛时洛阳 R40 · 洛水北望

[正式首页](https://mechgouki.github.io/luoyang-city/) · [上版与 R40 同位对照](https://mechgouki.github.io/luoyang-city/river-r40/index.html#tower) · [画稿记录](https://mechgouki.github.io/luoyang-city/river-r40/art.json)

R40 是精绘和首页修订，网页版本为 `river-home-40.1`，画稿为 `luo-south-40.1`。历史研究沿用 [R39 盛时洛阳路水合图](https://mechgouki.github.io/luoyang-city/crossings-r39/index.html)，时段为 516 年至 528 年河阴之变前。几何封存基线为 v2.4。

## 固定视角与四处精绘

底图取自 [上版洛水北望](https://mechgouki.github.io/luoyang-city/luo-home/Luoyang-Study.png)，提交为 `d49b6819359e3f5a6a3df3a77d77b8291bd7ff43`。原始画布 1672 × 941 像素，精绘画布 3344 × 1882 像素。先等比放大底图，再以局部为参照进行图像生成和细节补绘，经色彩匹配，用 GIMP 四张独立蒙版合成。未重设相机，未对原画做整体三维重投影。四处之外仍受上版分辨率限制。

| 对照入口 | 主要变化 | 读图限制 |
| --- | --- | --- |
| [永宁寺塔](https://mechgouki.github.io/luoyang-city/river-r40/index.html#tower) | 理清九层檐口、柱间、塔刹与树冠交界 | 木构节点和色彩为推绘 |
| [西侧街口](https://mechgouki.github.io/luoyang-city/river-r40/index.html#west) | 补绘临街铺面、驮运、作坊和住家庭院 | 不据此判定具体街巷的名称、产权或用途 |
| [东侧里坊](https://mechgouki.github.io/luoyang-city/river-r40/index.html#east) | 横街有挑担与货车，门内保留空地和疏朗人群 | 街市经营场景不代表已有定址 |
| [城门与浮桥](https://mechgouki.github.io/luoyang-city/river-r40/index.html#bridge) | 桥面单车通行，门外篷车停靠，行人分组错行 | 南城门与两岸桥头仍未精确定址 |

南城门方向、北端和南端落点分别见 [D14](https://mechgouki.github.io/luoyang-city/crossings-r39/index.html#D14)、[D15](https://mechgouki.github.io/luoyang-city/crossings-r39/index.html#D15)、[D16](https://mechgouki.github.io/luoyang-city/crossings-r39/index.html#D16)。R39 的 24 组断口保留。R40 不增加古代定位点，也不补接道路或水系。

## 查看和维护

首页保留全城鸟瞰和 R29 原版近景。R40 的对照页可看上一幅《洛水北望》，在同一画面范围内切换单幅或拖动分界线。支持键盘、触屏、拖动和放大。首页的 18 个往期入口按三类收纳，展开状态在当前标签页中记忆。完整 JPG 和 PNG 都可从对照页下载，首页默认只取分档 WebP 预览。

画面记录中 `window` 为上版画幅内的显示范围，单位为像素，顺序为左、上、宽、高。保护框 `box` 按左、上、右、下记录，右下边界不计入。全幅按 2 倍换算坐标后，天际线、主殿、宫前中轴、城门屋顶和河面五个抽查区域的 RGB 摘要与等比放大底图一致。约 72.1% 的像素与等比放大底图完全一致。对照图中保留两版各自的笔触与色彩。放大后可以看到部分边缘过渡。

位于 `research/river-r40/media` 的 PNG 两段按文件名顺序拼合为完整无损图。构建在上版首页验证后、站点压缩前运行 `python tools/river_r40.py`。测试保留旧入口、上版画稿和 SHA-256 清单并逐层恢复验证。验收以对应主分支的构建、部署、正式站核验与合并记录为准。
