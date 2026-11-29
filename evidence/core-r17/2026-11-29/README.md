# R17 核心区：永久验收证据

本目录保存“太极殿组—宫门序列—御道—永宁寺”R17 的实际验收结果。原始 GitHub Actions 附件有到期日；本目录保存其全部专项成员、逐文件校验、工作流元数据和日志。存档分支为 `evidence/core-r17-20261129`，与生产源码分开，以免归档本身触发重复部署。

## 最新接续：R17.2 已部署，线上完整验收进行中

R17.2 的 [PR #91](https://github.com/mechgouki/luoyang-city/pull/91) 已通过 [46221746298](https://github.com/mechgouki/luoyang-city/actions/runs/46221746298) 并合并到 `main`，正式源为 `664f3423b592389af73f697978bd3a8d39368928`。对应生产运行 [46222717603](https://github.com/mechgouki/luoyang-city/actions/runs/46222717603) 的 build、deploy 已 success；公开资源与哈希检查通过，verify-live 的全版本浏览器回归仍在执行。当前不得称新版完整正式站验收完成。

- `r17-2/local-review/`：五页图册目检和18项专项测试原件；本地构建标识与最终CI提交分别说明。
- `r17-2/pr/`：PR专项附件、真实浏览器下载、桌面/手机报告及完整元数据；产物源为合并预览 `e54e0a213d5da6a92a3fb0a178b7f2e1483e42d0`，研究分支head为 `46d2d02c3724f22a30eee810f79302a53e62566c`。
- 源码检查点：E2 `a51a909`、G2 `2b71339`、W2 `46d2d02`，每项均已推送。
- `r17-2/production/`：正式664f342构建的全部专项原件和构建阶段历史元数据；最终线上原件另补，不能把build阶段快照改写成最终结果。
- `r17-2/live-manual-review.json`：正式网页首页入口、三视图、未定位北门刷新恢复、塔材料卡、距离说明与真实PDF下载的实际操作记录；该项不替代完整verify-live。
- `r17-2/final-pdf-review/`：正式664f342的五页PDF重新渲染并逐页目检通过，五张120dpi渲染图与先前已审版逐字节相同；PDF元数据与精确哈希独立记录。

## 已核实的上一正式版：R17.1

正式生产源 `3e124f860cb340d753002e1bf93dd29d82f3b6cf`，运行 [46216704330](https://github.com/mechgouki/luoyang-city/actions/runs/46216704330) 的 build、deploy、verify-live 均 success。`r17-1/` 保存全部生产R17专项构建/线上解包成员、运行与附件元数据、逐文件校验及说明。原 `pr/` 和 `local-review/` 原样保留。

R17.2石包塔座修订必须由自己的运行验收；此处R17.1通过结果不为其背书。最新发布后状态见 `verified-state.json`。

## 原PR检查点（后续生产结果见上方）

- PR：[#90](https://github.com/mechgouki/luoyang-city/pull/90)，已合并。
- 研究分支最终提交：`1d49c0427c7a034ba4790d4c88d724910bb7fd0d`。
- PR 验收：[46215560902](https://github.com/mechgouki/luoyang-city/actions/runs/46215560902)，build 成功；PR 的 deploy / verify-live 按工作流设计跳过。
- PR 实际构建采用 GitHub 合并预览提交 `1ffe72a8c5a041a1a9b6455b713928104add9ea2`。浏览器报告中的 source_commit 记录该提交，不能误写成研究分支 head。
- 生产合并提交：`3e124f860cb340d753002e1bf93dd29d82f3b6cf`。
- 生产验收：[46216704330](https://github.com/mechgouki/luoyang-city/actions/runs/46216704330)，在原PR检查点时尚在进行；现已完成，下列原记录保留用于追踪。

## PR 证据

`pr/` 保存专项附件 core-r17-build-evidence 的全部 22 个成员，以及工作流、jobs、附件元数据、成员清单和完整 build 日志。附件 ZIP 为 5,821,714 字节，SHA-256 为 `a42b8c4d7e80900e1e206295a0febcd1e9cb6f723ad0c4a5022fdf1dbefa096d`，原到期日为 2026-12-29。

桌面为 1440 × 960，8 组检查及 4 项真实下载；手机为 390 × 844，7 组检查及 1 项真实下载。均无浏览器错误，包含无 JavaScript 场景；桌面额外验证实际下载 ZIP 解包后以 file:// 打开的离线页面。下载的 SVG、CSV、PDF、ZIP 保留原字节；五页 A3 矢量 PDF 可解析并有可读中文。完整指标以原始 JSON 为准。

## 本地核验

`local-review/` 保存 545 项全站语义测试日志、最后补丁后 14 项专项测试日志，以及工作过程接续记录。根节点已目检五幅候选图、桌面预览及 PR 手机截图，并在预览实点首页入口、切换视图、选择对象、刷新深链接和真实下载 PDF。本机 Playwright 因 Chromium 二进制缺失未完成，不能记为本机浏览器通过；固定镜像中的实际浏览器结果由 CI 报告证明。

## 研究限制

本轮没有新增已证古代坐标、实测建筑高度或考古测色。516—528 年为综合研究窗口；未定位关系、残存尺度片、地下范围、条件上部体量及材料适用部位均保留各自身份。低饱和屏幕配色不是历史色值证明。V16 首页大图原字节保留，新图作为独立专题候选。
