# R19：全城无材质体量与核心对照接续

日期：2026-11-29（北京时间）。用户明确要求沿用已交付的 R18 布局，先交“全城无材质体量图＋核心区放大对照”。各阶段完成后 commit、push，并写明完成内容和下一处接续点。

## 接续基准

- 源码基准：`ec84c8e9f2fda56c4fd07d27eca2a461d083482d`，R18 / `homepage-plan-r18.1`。
- 上一正式运行：[46242344677](https://github.com/mechgouki/luoyang-city/actions/runs/46242344677)，build、deploy、verify-live 全部成功。
- 上一最终交接：[#52 / 7253412555](https://github.com/mechgouki/luoyang-city/issues/52#issuecomment-7253412555)。完整档案在 `evidence/homepage-plan-r18-20261129` 分支的 `5df57b019e418024d48955c91122a0bbf8bbd447`。
- 本轮独立分支：`research/city-massing-r19-20261129`。不改写 R11、R12、R17、R18 的研究源文件。

## 本轮范围与共同输入

唯一地面输入为 `research/homepage-plan-r18/plan.json` 的 `frame/features`；34 项核心地面与 15 个核心对象保留原 ID。上部读取 R17 已声明的 7 个条件模型和 7 段条件墙面。全城表示取景覆盖全城，未定位目录、候选点和资料不足的区域不自动产生建筑体量。

新阶段独立保存场景、相机、显示参数和来源校验。X/Y 保留来源框尺度，Z 继续使用显示单位，不能从图中量取米制古高。灰白中性明暗用于分辨体块，不表示历史材料、日照或置信等级。

## 分阶段交付

| 阶段 | 交付 | 状态与下一步 |
| --- | --- | --- |
| S1 图稿 | 全城体量 SVG/PNG；核心正射／轴测对照 SVG/PNG；两页 A3 PDF；场景、相机、参数与来源 | 已 commit、push：`d5b2290be07a9c182b5ee26f23417e5e2bd72c26`。8 项独立来源／实际几何验收通过。 |
| S2 网页 | 专题阅读、首页入口、对象回查、原图与 PDF/JSON 下载、离线包 | 已 commit、push：`14b3976dbef4d74825629942c32dcda36af09d02`；PR #93 完整构建与 47 条浏览器命令通过，实际桌面／手机截图复核通过。 |
| S3 正式验收 | main 部署、正式资源与桌面／手机／下载检查、长期证据 | main `db18dec6f8b9f8b04c3f9a0f1fec321cc84b60a0` 的 build、deploy、verify-live 全部 success；生产 run `46248097518` 于北京时间 18:02:37 完成最后线上任务。完整证据、实际下载与下一阶段接口已归档。 |

## 不补入的内容

太极东西堂与寺北门无可用占地；寺东门仅为来源点，三号宫门只保留残部。尺度片与条件模型分别标记；阊阖门两阙的开放轮廓不闭合，缺失墙段与古岸线不补全。普通街坊不因全城取景而连续复制。相机变换对每个视窗统一应用，不逐栋移动、变形或抬高以迁就画面。

## 本阶段之后

先审看同源体量图与核心对照，再以相同地面和归档相机深化淡彩鸟瞰；材料适用范围和上部形制另列依据。工程发布通过不改变历史证据等级。

## S1 可直接接续的成果

- 图版 01：`research/city-massing-r19/city-massing.svg` / `.png`，3200 × 2100；左侧完整全城取景，右侧同向核心放大。
- 图版 02：`research/city-massing-r19/core-comparison.svg` / `.png`，3200 × 2100；核心正射地面与同方向无材质体量并排。
- 合订图稿：`research/city-massing-r19/city-massing-r19-atlas.pdf`，两页 A3 横版矢量图。
- `scene.json` 保留全部 237 项原地面、15 个原对象、7 个条件模型、7 段条件墙面及 230 个绘制部件（188 个多边形与 42 条折线）；`camera.json` 明确 4 个视窗的统一变换，3 个轴测视窗使用相同 15° / 35° 方向。
- `display-parameters.json`、`sources.json` 和 `review.json` 保存显示条件、输入来源和最终图稿 SHA-256。重新生成图稿会将视觉审阅恢复为待验，须重新看实际 PNG/PDF 后发布。
- 独立验收命令：`python tests/test_city_massing_r19.py SourceGeometryAcceptance ProjectionAcceptance -v`。8 项通过，直接检查实际 SVG 顶点、原 R17 参数重算的曲面及错误输入反例。

S1 完成时的接续点是 R19 专题与首页入口、桌面／手机与下载测试，以及 `main` 的正式发布。这些工作由下列 S2、S3 记录继续承接；S1 提交本身只证明图稿阶段完成。

## S2 本地实施与验证范围

专题 `luoyang-city-massing-r19.html` 提供全城／核心两视图、100%—800% 缩放、可刷新恢复的视图和比例，以及 15 个原 R17 对象入口。无脚本时两张图同时显示。完整离线包包含页面、图稿、PDF、场景与参数；外部来源仍需联网。

完整构建按原顺序经过所有前驱阶段，末尾接 R19。最终审阅图稿重新接入后，R19 出版器验证了 22 项新增资源、1,083 项受保护前驱资源，首页新增层可精确剥离，离线包与实际发布文件逐字节一致。此处为本地临时构建结果；正式源码 SHA、浏览器与 HTTPS 结果须以随后 PR 和 `main` 运行记录为准。

本地检查：R19 11 项专项、R18 10 项回归、R17 18 项回归全部通过；R18／R17 出版验证通过；JavaScript 语法与 Python 3.11 编译通过。旧的 46 条 build 与 46 条 live 浏览器命令及其参数完整保留，R19 各新增一条并前置。本地环境未运行浏览器；完整浏览器结果来自下列 S3 的实际 CI 与正式站记录。

## S3：PR 与正式站验收完成

[PR #93](https://github.com/mechgouki/luoyang-city/pull/93) 已合并。PR run [46246491195](https://github.com/mechgouki/luoyang-city/actions/runs/46246491195) 的 build job `141294695118` 于北京时间 2026-11-29 17:31:29 成功；47 条浏览器命令全通过，原有命令和参数未删减。PR 合并测试树为 `744e5f2fd69494775fc46b8af8af2f174e1fb4cc`，不能与随后正式生产提交混写。

本轮 PR 桌面／手机报告均 passed，JavaScript errors 为空。桌面 11 份原生下载、手机 2 份下载的真实字节对应当次发布哈希；实际下载的 ZIP 离线打开与视图操作通过。两张入口截图与两张核心截图另做实看复核，无裁切、文字溢出或入口层级阻塞。

生产提交 `db18dec6f8b9f8b04c3f9a0f1fec321cc84b60a0` 的 [run 46248097518](https://github.com/mechgouki/luoyang-city/actions/runs/46248097518) 已 completed / success。build `141299760998` 于北京时间 17:49:17 成功，deploy `141303510349` 于 17:49:37 成功，verify-live `141303595374` 于 **18:02:37** 成功。完整 47 条 build 与 47 条 live 浏览器命令均通过，原有 46 条命令及参数未删减。

全站 HTTPS 报告实际读取 **1,108 项公开文件、498,376,729 字节，0 次重试**。正式 `build-info.json` 的 1,109 项清单减去唯一构建控制文件 `.nojekyll`，与实际 HTTP 路径集合及逐项 SHA-256 完全一致。root 另核对本轮全部 26 项新增／修改资源及 build-info，并实际操作首页入口、核心视图、150% 刷新恢复和永宁塔对象回查，均通过。

正式站 R19 桌面 6 组、手机 5 组检查通过，两份报告的 errors 均为空；11 张截图保留。桌面 11 份、手机 2 份原生下载，共 13 份真实保留文件逐字节等于生产构建下载原件，且逐项 SHA-256 等于正式 HTTPS 清单。真实离线包打开、无脚本阅读、视图／缩放深链接、原 R17 对象回查均通过。

永久档案位于 `evidence/city-massing-r19-20261129` 分支的 `evidence/city-massing-r19/2026-11-29/`。保留 PR 和生产终态 run/jobs/artifacts、三个生产完整 job 日志、完整 focused ZIP、实际报告／截图、公开 build-info 与逐文件 HTTPS 记录。每份 ZIP 都与 GitHub artifact digest 一致：

| 原始证据包 | SHA-256 |
| --- | --- |
| PR build | `edd8786930b409a4ad26de08e08e0c6309c535ef7c37652700653eeddb35cacb` |
| 生产 build | `014711abff3eadafbbf7a6fa3dfb180ae9570f4e041206549ff4d7b82becda28` |
| 生产 live | `8a159a113537dc2d590a2b8381f18246a6ce72667b1b6cf64523d456aa852b0e` |

`production-46248097518/downloads/` 提供绑定正式 main 的 PDF 与离线包，已与 live 原生下载逐字节核对。正式 PDF SHA-256 为 `77b9502db66c7afba2e321f027b11ac6461539f9d85ee574e8dc03fecef5cf5d`，正式离线包为 `fb2d6f31d3006819857a8ffa88f193fc1819c9417cd018cf028055a5af9f9923`。源 PDF 和本地临时构建保留各自原哈希，不与盖署正式来源后的出版文件混写。

最终状态入口为档案中的 `status.json`，长期接续记录在 [Issue #52](https://github.com/mechgouki/luoyang-city/issues/52)，保持打开。下一处接续见同档案 `next-stage.md`：从 R18 唯一地面、R19 场景／相机／显示参数继续淡彩鸟瞰，并保留本次无材质图作对照；下一阶段尚未开始。
