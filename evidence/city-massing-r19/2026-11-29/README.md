# R19 交付证据

当前状态：**R19 正式站验收完成。PR 已通过并合并，main 的 build、deploy、verify-live 全部 success；最终线上任务于北京时间 2026-11-29 18:02:37 完成。**

| 项目 | 记录 |
| --- | --- |
| 图稿提交 | `d5b2290be07a9c182b5ee26f23417e5e2bd72c26` |
| 网页实现提交 | `14b3976dbef4d74825629942c32dcda36af09d02` |
| PR | [#93](https://github.com/mechgouki/luoyang-city/pull/93)，已合并 |
| PR run | [46246491195](https://github.com/mechgouki/luoyang-city/actions/runs/46246491195)，build 成功 |
| PR 合并测试树 | `744e5f2fd69494775fc46b8af8af2f174e1fb4cc` |
| 正式 main 提交 | `db18dec6f8b9f8b04c3f9a0f1fec321cc84b60a0` |
| 生产 run | [46248097518](https://github.com/mechgouki/luoyang-city/actions/runs/46248097518)，completed / success |
| 研究／实现版本 | R19 / `city-massing-r19.1` |
| 正式 HTTPS | 1,108 个实际公开资源；498,376,729 字节；0 次重试 |
| 正式浏览器 | 桌面 6 组、手机 5 组；13 份原生下载、11 张截图；两份报告无 errors |

## 已保存

`pr-46246491195/` 保存实际 run/jobs/artifacts 元数据、build 完整日志、focused artifact ZIP、下载完整性记录、专项与浏览器报告、截图及视觉复核。ZIP 保留全部 29 个原始成员，包含实际 SVG/PNG/PDF/JSON/ZIP 下载；`reports/` 和 `screenshots/` 提供便于直接查看的副本。下载哈希与 GitHub artifact digest 一致。

`local/` 为 PR 前本地检查，其发布来源仍是临时前驱构建的 `ec84c8e`。本地报告不代替当前 main 的 CI 或正式 HTTPS 验收。

`browser-gates.json` 保存本版本原样保留的 47 条 build、47 条 live 浏览器命令。`next-stage.md` 说明后续从本版图稿、场景、相机与显示参数接续鸟瞰，保留共同地面及未定内容。

`production-46248097518/` 保存生产终态 run/jobs/artifacts、build/deploy/verify-live 三份完整日志、build 与 live 两份完整 focused ZIP、下载完整性记录、实际报告与截图。`reports/live/live-http.json` 的 1,108 个实际公开文件，严格等于公开清单 1,109 项减去 `.nojekyll`；所有路径及 SHA-256 一致。完整 ZIP 分别保留 29 与 28 个原始成员，包含全部 R19 截图和真实下载。

`root-http/` 保存直接从正式站读取的 build-info、metadata、manifest、release 和 26 项本轮新增／修改资源核验，全部对应 main `db18dec`。`root-browser-review.md` 记录实际入口、切换、150% 刷新恢复与对象回查。`download-crosscheck.json` 逐项记录 13 份 live 原生下载与生产构建原件及公开清单的核对；`downloads/` 提供其中正式 PDF 与离线包的便于使用的副本。`focused-evidence-verification.json` 汇总正式终态，`files-sha256.json` 覆盖本目录所有其他文件。

两个生产 focused ZIP 的 SHA-256 均匹配 GitHub artifact digest：build 为 `014711abff3eadafbbf7a6fa3dfb180ae9570f4e041206549ff4d7b82becda28`；live 为 `8a159a113537dc2d590a2b8381f18246a6ce72667b1b6cf64523d456aa852b0e`。这些原始文件已经纳入 Git 长期档案，后续不依赖 Actions 附件到期前再次下载。

## 当前接续点

以正式 main `db18dec`、本目录终态和 `next-stage.md` 为起点，在同一地面与归档相机上深化下一阶段淡彩鸟瞰；保留本次无材质图作对照。该深化尚未开始。长期接续位置为 [Issue #52](https://github.com/mechgouki/luoyang-city/issues/52)，保持打开。
