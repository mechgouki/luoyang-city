# 洛水北望 · 晴岚

2026 年 12 月 17 日确认采用 R43.1《晴岚》。[盛时洛阳首页](https://mechgouki.github.io/luoyang-city/)和[双图入口](https://mechgouki.github.io/luoyang-city/v3.0-dual.html#home)默认展示这幅画。选“全城鸟瞰”或“原版近景”可切换视角，选“洛水北望”回到《晴岚》。

## 画面与研究边界

从洛水南岸沿浮桥向北看，城南里坊延伸至宣阳门。沿铜驼街望去，永宁寺塔在西，宫城在北。画面延续 R42 选定的 B 视角，按 R43 二维底稿构图，表现 516—528 年间的洛阳。建筑轮廓、舟帆、烟霭及远山含艺术推绘。画中距离和局部位置不能用来反推考古坐标。

此次仅更换首页画作，研究版本沿用 [R41 全城佛寺](temples-r41.md)。[寺院分布](https://mechgouki.github.io/luoyang-city/temples-r41/index.html#map/T01)和[永宁寺旧图对照](https://mechgouki.github.io/luoyang-city/temples-r41/index.html#compare/T01)继续使用各自的图源。道路、水系、寺院定位与史料分级保持原状。

## 发布和回查

- 首页实现为 `river-home-43.1`，画作为 `luo-south-43.1`。[查看全幅](https://mechgouki.github.io/luoyang-city/qinglan-r431/Luoyang-R43.1-Qinglan.png)和下载共用[确认原件](../research/qinglan-r431/Luoyang-R43.1-Qinglan.png)，尺寸为 1672 × 941，SHA-256 为 `a496dcac08a79eeda3b098a69f89c8ae868c0ee7725d7fafc822fe6347ae139a`。
- 三档 WebP 预览由原件等比缩放生成，宽度为 960、1440 和 1672 像素。全幅图保留原始范围与色彩，无裁切、题字或水印。
- 构建先验证 R41，再由 `tools/qinglan_r431.py` 保存两个入口及发布清单至 `qinglan-r431/archive/`。验收时校验新资源、还原旧清单并继续检查历史版本。R41 原图仍在 [原地址](https://mechgouki.github.io/luoyang-city/temples-r41/Luoyang-R41.jpg)。
