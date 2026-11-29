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
| S3 正式验收 | main 部署、正式资源与桌面／手机／下载检查、长期证据 | main `db18dec6f8b9f8b04c3f9a0f1fec321cc84b60a0` 的 build、deploy、全站 HTTPS、root 实际页面操作均通过。生产 run `46248097518` 的完整 live 浏览器批次仍在运行。 |

## 不补入的内容

太极东西堂与寺北门无可用占地；寺东门仅为来源点，三号宫门只保留残部。尺度片与条件模型分别标记；阊阖门两阙的开放轮廓不闭合，缺失墙段与古岸线不补全。普通街坊不因全城取景而连续复制。相机变换对每个视窗统一应用，不逐栋移动、变形或抬高以迁就画面。

## 本阶段之后

先审看同源体量图与核心对照，再以相同地面和归档相机深化淡彩鸟瞰；材料适用范围和上部形制另列依据。工程发布通过不改变历史证据等级。

## S1 可直接接续的成果

- 图版 01：`research/city-massing-r19/city-massing.svg` / `.png`，3200 × 2100；左侧完整全城取景，右侧同向核心放大。
- 图版 02：`research/city-massing-r19/core-comparison.svg` / `.png`，3200 × 2100；核心正射地面与同方向无材质体量并排。
- 合订图稿：`research/city-massing-r19/city-massing-r19-atlas.pdf`，两页 A3 横版矢量图。
- `scene.json` 保留全部 237 项原地面、15 个原对象、7 个条件模型、7 段条件墙面及 230 个实际曲面；`camera.json` 明确 4 个视窗的统一变换，3 个轴测视窗使用相同 15° / 35° 方向。
- `display-parameters.json`、`sources.json` 和 `review.json` 保存显示条件、输入来源和最终图稿 SHA-256。重新生成图稿会将视觉审阅恢复为待验，须重新看实际 PNG/PDF 后发布。
- 独立验收命令：`python tests/test_city_massing_r19.py SourceGeometryAcceptance ProjectionAcceptance -v`。8 项通过，直接检查实际 SVG 顶点、原 R17 参数重算的曲面及错误输入反例。

本阶段之后的直接工程接续点是 R19 专题与首页入口的实际构建、桌面／手机与下载测试，然后按既有流程合并 `main` 并验收正式站。S1 图稿提交不代表正式站已经发布。

## S2 本地实施与待运行门槛

专题 `luoyang-city-massing-r19.html` 提供全城／核心两视图、100%—800% 缩放、可刷新恢复的视图和比例，以及 15 个原 R17 对象入口。无脚本时两张图同时显示。完整离线包包含页面、图稿、PDF、场景与参数；外部来源仍需联网。

完整构建按原顺序经过所有前驱阶段，末尾接 R19。最终审阅图稿重新接入后，R19 出版器验证了 22 项新增资源、1,083 项受保护前驱资源，首页新增层可精确剥离，离线包与实际发布文件逐字节一致。此处为本地临时构建结果；正式源码 SHA、浏览器与 HTTPS 结果须以随后 PR 和 `main` 运行记录为准。

本地检查：R19 11 项专项、R18 10 项回归、R17 18 项回归全部通过；R18／R17 出版验证通过；JavaScript 语法与 Python 3.11 编译通过。旧的 46 条 build 与 46 条 live 浏览器命令及其参数完整保留，R19 各新增一条并前置；完整浏览器运行尚待 CI，不将本地环境缺少浏览器运行时写作通过。

## S3：PR 通过与生产运行接续

[PR #93](https://github.com/mechgouki/luoyang-city/pull/93) 已合并。PR run [46246491195](https://github.com/mechgouki/luoyang-city/actions/runs/46246491195) 的 build job `141294695118` 于北京时间 2026-11-29 17:31:29 成功；47 条浏览器命令全通过，原有命令和参数未删减。PR 合并测试树为 `744e5f2fd69494775fc46b8af8af2f174e1fb4cc`，不能与随后正式生产提交混写。

本轮 PR 桌面／手机报告均 passed，JavaScript errors 为空。桌面 11 份原生下载、手机 2 份下载的真实字节对应当次发布哈希；实际下载的 ZIP 离线打开与视图操作通过。两张入口截图与两张核心截图另做实看复核，无裁切、文字溢出或入口层级阻塞。

生产提交 `db18dec6f8b9f8b04c3f9a0f1fec321cc84b60a0` 正由 [run 46248097518](https://github.com/mechgouki/luoyang-city/actions/runs/46248097518) 执行。build 于北京时间 17:49:17 成功，deploy 于 17:49:37 成功，全站 HTTPS 步骤于 17:50:12 成功。root 另核对本轮全部 26 项新增／修改资源及 build-info，并实际操作首页入口、核心视图、150% 刷新恢复和永宁塔对象回查，均通过。**当前仍待整批 live 浏览器回归终态，不能据此宣称完整正式站验收已经结束。**

永久档案位于 `evidence/city-massing-r19-20261129` 分支的 `evidence/city-massing-r19/2026-11-29/`。已保存 PR run/jobs/artifacts 元数据、完整 build 日志、focused ZIP、实际报告及精选截图。ZIP SHA-256 为 `edd8786930b409a4ad26de08e08e0c6309c535ef7c37652700653eeddb35cacb`，与 GitHub artifact digest 一致。下一处接续：补齐正式 build/deploy/verify-live、HTTPS、实际下载和截图，完成最终归档并追加 #52 交接。

生产 build focused ZIP 已保存，SHA-256 为 `014711abff3eadafbbf7a6fa3dfb180ae9570f4e041206549ff4d7b82becda28`，同样匹配 GitHub digest。`production-46248097518/downloads/` 中提供绑定正式 main 的 PDF 与离线包，其字节已与正式 HTTPS 清单核对；最终 live 原生下载完成后再与这些文件逐项对照。
