# 北魏盛时洛阳 · R35.6 写实精绘验收

[全景](https://mechgouki.github.io/luoyang-city/light-r356/index.html)　[手机图](https://mechgouki.github.io/luoyang-city/light-r356/mobile.jpg)　[原幅](https://mechgouki.github.io/luoyang-city/light-r356/master.jpg)　[七页对照](https://mechgouki.github.io/luoyang-city/light-r356/finish.pdf)　[研究底稿说明](https://mechgouki.github.io/luoyang-city/light-r356/study.html)　[离线包](https://mechgouki.github.io/luoyang-city/light-r356/offline.zip)

研究版 1.1，网站版 light-r356.2。主分支提交 [cc804e5e5a](https://github.com/mechgouki/luoyang-city/commit/cc804e5e5a2a4e4c3d08391ff70b8a0ea23f9656)，上一版 2e0f1c3fa7396a5e32d4cc29eac24519edda73b6。[PR 119](https://github.com/mechgouki/luoyang-city/pull/119) 已合并。[预检](https://github.com/mechgouki/luoyang-city/actions/runs/49417104669) 构建通过，[正式运行](https://github.com/mechgouki/luoyang-city/actions/runs/49420595612) 的构建、部署、实站验证均通过。

## 发行结果

- [正式站清单](live/build-info.json)与发布提交一致。全站校验 1788 项，专题共 120 项。独立复查另取 127 项，回查 127 项原有图件与数据。详见 [实站报告](live/live-http.json)、[专题摘要](live/light.json) 和 [独立复验](live/independent-https.json)。
- 15,360 × 8,640 母图 SHA-256 为 `6079a4304cded3b962437f365de06c7a6ef7fba431aeff9e225180115418b901`。64 张 1,920 × 1,080 切片各取 336 点，与全图 64 个区域逐一比较，最接近的区域全部为预期位置。两档预览与切片另有分区像素抽查。
- 从原始九组绘稿和初版底图重跑，工作像素、母图、两档预览、64 张切片全部相同。[复绘记录](local/repaint.json)包含 68 项文件摘要。离线包包含 49 项，桌面与手机尺寸断网测试均通过，包括永宁寺深链接、显隐木塔、恢复和旧构图切换。[离线检查](local/offline-result.json)。
- 研究首页主画及旧版定位线保持不变。[初版清单](prior-build-info.json)和[项目对照](preserved.json)可复核。R33.9 的原离线包与现包均按各自发布摘要核对，14 个成员中 13 个逐字节相同，余下的 sources/study.json 仅 source_commit 值改变。

## 浏览器复核

| 阶段 | 设备 | 全站截图 | 专题截图 | 专题文件核验 |
| --- | --- | ---: | ---: | ---: |
| [预检](pr/desktop.json) | 桌面 | 78 | 14 | 22 |
| [预检](pr/mobile.json) | 手机 | 78 | 14 | 22 |
| [正式构建](build/desktop.json) | 桌面 | 78 | 14 | 22 |
| [正式构建](build/mobile.json) | 手机 | 78 | 14 | 22 |
| [正式站](live/desktop.json) | 桌面 | 78 | 14 | 22 |
| [正式站](live/mobile.json) | 手机 | 78 | 14 | 22 |

预检、正式构建、正式站三份原始浏览器报告各自保存所有截图的摘要，另存本次专题的全部实图。两类尺寸分别检查各取景、九檐、定位、整图切换、逐层开关、缩放、全屏、下载与重载。历史页面也同步检查。图像差异按每一张比较。

- [预检与构建](pr-to-build.json)的专题截图中，桌面 14/14 张、手机 14/14 张完全一致。全站分别有 0 张、3 张存在像素差异，范围和数量已逐张列入对照表。
- [构建与实站](build-to-live.json)的专题截图中，桌面 14/14 张、手机 14/14 张完全一致。全站分别有 0 张、0 张存在像素差异，范围和数量已逐张列入对照表。

## 研究约束与复绘

本作是初秋九时的二维情景合成，参考公元 516 年至 528 年河阴之变前的洛阳。塔身为了读图而加高，塔刹另计。匿名住宅、植物、人物、舟船、屋面材质与光影属推绘，部分纹理重复。精绘全幅可关闭，十一层研究底稿另存。不从画面量取距离。来源中太极殿与阊阖门间距仍有约 574 米与约 460 米两种口径。宣阳门仅取方向，大市仅取方位，永桥保留桥头缺口。28 个地面参照、24 组断口不变，未增加实测点或推定水系接线。详见 [独立审图](fine-review.md)。

复绘时取本目录的 [九组原始绘稿](assets/)，依研究目录 README.md 还原旧母图和分层底稿，按 finish/render.sh 运行。素材尺寸与 SHA-256、局部图像生成说明、证据与处理限制均在 [精绘记录](https://mechgouki.github.io/luoyang-city/light-r356/finish.json)。本分支独立存证，不再触发网站部署。

[验收汇总](acceptance.json)记录四套运行产物的原始摘要。[校验清单](SHA256SUMS)覆盖本目录其他文件。
