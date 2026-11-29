# R17.2 PR #91 验收原件档案

日期：2026-11-29（北京时间）。本目录保存[PR #91](https://github.com/mechgouki/luoyang-city/pull/91)的R17专项CI原件及其复核记录。对应[run 46221746298](https://github.com/mechgouki/luoyang-city/actions/runs/46221746298)：`build`为success，`deploy`与`verify-live`按PR流程为skipped。这是合并前的构建与浏览器验收，不是正式站发布验收。

## 三个提交必须分开

| 角色 | 提交SHA | 本目录中的依据 |
| --- | --- | --- |
| PR head与workflow metadata的head | `46d2d02c3724f22a30eee810f79302a53e62566c` | `run.json`、`artifacts.json`、`pull-request.json` |
| CI实际构建的合并预览／artifact内部source_commit | `e54e0a213d5da6a92a3fb0a178b7f2e1483e42d0` | 出版检查、桌面／手机报告、`acceptance-review.json` |
| PR后续合并产生的正式源提交 | `664f3423b592389af73f697978bd3a8d39368928` | 归档任务提供的接续信息；须由对应生产流水线另外验收 |

`pull-request.json`是PR创建时的官方快照，其`state`仍为open、`merged`为false，`merge_commit_sha`指合并预览e54e0a2。它按原字节保存，不能覆盖成后来已合并的状态。此目录也不把内部source_commit替换成PR head或正式源提交。`acceptance-review.json`保留`production_deployment_accepted: false`。

## 原件范围

| 路径 | 保存内容 |
| --- | --- |
| `extracted/` | artifact `core-r17-build-evidence`的全部22个解包成员，目录结构和内容不变 |
| `run.json`、`jobs.json`、`artifacts.json` | 官方流水线、jobs与artifacts元数据 |
| `pull-request.json` | 官方PR原始快照 |
| `download-verification.json` | 外层artifact ZIP的官方digest、下载大小与原核验结果 |
| `acceptance-review.json` | 原复核记录，含截图／下载文件哈希与明确的PR验收边界 |
| `inventory.json` | 逐件相对路径、字节数及SHA-256，仅清单自身排除 |

原artifact ID为`15293978521`，外层ZIP大小为6,409,979字节，官方SHA-256为`50b01e223a9de7771c753ed8dfcac01bb69697db7ed371491ebd4d5d3260b18d`。下载ZIP再次核对官方digest一致；全部22个解包成员逐字节匹配ZIP，六份顶层原JSON也与来源一致。外层ZIP不重复归档。

浏览器实际下载的`extracted/core-r17-browser/desktop-download-core-r17-offline.zip`是原证据成员，完整保留；它的SHA-256为`8b81f116da31f8029ad0d2855e8117334748221140ad2c4e00b065ee16701328`。16份原复核记录列出的截图／下载文件也已逐件核对SHA-256。

## 结果与边界

原报告记录18项专项测试通过；桌面1440×960、手机390×844的浏览器报告均passed且errors为空，覆盖对象与视图选择、深链接、键盘、无JavaScript阅读及下载，桌面还验证实际离线包。出版检查记录五页图册、15个对象、14项材料、1029项受保护公开文件及离线包一致性。原复核另记录25项离线清单文件核验、11项已绘材料和3项仅资料卡材料。

本次长期归档执行原件与哈希核对，未重新运行测试或发布。其他全站artifact大包未镜像；其列表与完整job状态保留在官方元数据中。工程passed不等于历史准确率，不新增实测古代坐标、历史高度或共享现场控制；正式源664f342的发布验收须在其自身生产记录中核对。原报告的运行时临时路径保留为环境注记，不作为永久下载地址。
