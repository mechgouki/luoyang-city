# R33.9 · 北魏盛时洛阳全城平面复原图

2026 年 12 月 13 日（北京时间）。研究版 1.0，网站版 plan-r33.9。

- [正式首页](https://mechgouki.github.io/luoyang-city/)　[全城复原图](https://mechgouki.github.io/luoyang-city/plan-r339/index.html)　[A1 印刷稿](https://mechgouki.github.io/luoyang-city/plan-r339/plan.pdf)　[离线全套](https://mechgouki.github.io/luoyang-city/plan-r339/offline.zip)
- [合并请求 #113](https://github.com/mechgouki/luoyang-city/pull/113)　[分支测试](https://github.com/mechgouki/luoyang-city/actions/runs/49044897633)　[正式发布与线上验收](https://github.com/mechgouki/luoyang-city/actions/runs/49046582430)
- 发布版本 [`a783acf36475dfc3fd87f4be07879016b22fe942`](https://github.com/mechgouki/luoyang-city/commit/a783acf36475dfc3fd87f4be07879016b22fe942)，研究输入承接 [R33.8](https://github.com/mechgouki/luoyang-city/commit/a6f6386e9b5fd77cbf8272d61e487c97e62833f7)。

## 实际验证

正式构建、部署和线上验收三个任务成功。对照正式发布包与线上 HTTPS 报告，1,485 项公开资源的路径、字节数和 SHA-256 一一对应。另核对 build-info.json 的发布提交，.nojekyll 不计入公开资源。正式站桌面与手机各有 15 个入口、34 张截图，逐张核对摘要，浏览器未报告页面异常。

全城图支持 9 个视窗与 7 组开关。检查方位候选、路水原笔、分期附记、仅录文献、断口、图上点选、链接恢复及 7 项下载。表中 339 条目录保留原编号，取图源参照 11 条，方位候选 135 条，路水图段 19 条，172 条仅录文献，另 2 条分期附记。图中将 132 条候选以单签或共签表达，其余 3 条仅在目录和工作图中核读。

保留原有 14 个首页入口。R33.0—R33.8 及 R30 图件中有 61 份 SVG、CSV、PDF 与 WebP 逐字节相同。两份旧离线包共 26 与 62 个成员，逐一比较仅含随构建更新的提交编号。另 11 个内部资源由新提交编号和内容散列重命名，逐项还原比较。首页仍为单幅原全景，手机导航多一行入口。三维继续暂停。

本次正式站的 10 张 R33.9 图件截图与生产构建逐字节相同。对照上一版，手机首页与入口栏因增加链接出现位移。另有桌面园池图 11 个像素、手机寺院图 13 个像素的微小差别，原图下载与相关检查通过。

## 长期留存

- `acceptance.json` 记录发布、测试作业、已核验源文件、原始工作流附件的摘要、下载校验和历版比较。工作流附件有保留期限，复核记录独立存放于本目录。
- `reports.zip` 包含完整正式站 HTTPS 逐件报告、构建清单、上一版及本次 PR、生产构建和正式站的桌面与手机报告、排字框和技术校样记录。
- `desktop-r339-*.png` 及 `mobile-r339-*.png` 是正式站整版、内城、宫门、永宁寺和断口的原始截图。摘要可同报告逐张比对。
- `plate.json` 复查 SVG 描线相对于图源的图面误差及 A1 PDF 四条实物比例尺。284 个字块的矩形包围盒仅在主比例尺末位和单位间交叠，300 dpi 字形仍有空白，见 `tick.png`。图面舍入精度不代表历史定位精度。
- `qgis.json` 与 `qgis.png` 记录从正式发布包异地解压 QGIS 工程后重新打开和渲染的结果。584 个几何对象、1,809 个顶点逐项保持原值，包含旧签、参照与断口端点，不能解读为遗址数量。
- 用 `sha256sum -c SHA256SUMS` 校核上述存档。

## 研究边界

本图为 516 年至 528 年河阴之变前的多年度合成。西安 1980 来源图局部等距方位投影仅供图面比较。24 处断口与 77 条待核关系保留。外郭线表示相关遗存范围，未补南墙、桥台或市界。图源的局部轮廓和位置符号仍有尺度差异，不能据此推定完整建筑占地。未增加实测点或水系接线。
