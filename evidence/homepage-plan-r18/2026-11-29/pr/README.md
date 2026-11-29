# R18 / PR #92：构建与回归永久证据

本目录保存本次 PR 的真实验收证据及先前失败记录。**这里的成功仅指 PR 构建与浏览器回归；正式 main 的部署和线上验收由 production 目录另行记录。** PR 工作流按既有规则跳过 deploy 和 verify-live，不把 skipped 写成成功发布。

## 已通过的最终 PR

- [PR #92](https://github.com/mechgouki/luoyang-city/pull/92) 已关闭并合并。
- 研究分支 head：`da8e58dfac879757411f4afccaccaa72eb9ae762`。
- 实际测试的 GitHub 合并预览：`75ff038da69773801e80d7bf2a797094ba020ff7`。专项发布报告、两设备报告、PDF 元数据及离线 manifest 均记录此 SHA。
- 正式 main 合并提交：`ec84c8e9f2fda56c4fd07d27eca2a461d083482d`。它与 PR 合并预览是不同提交，正式部署必须用自己的生产运行验收。
- [最终 PR 运行 46240948993](https://github.com/mechgouki/luoyang-city/actions/runs/46240948993)：completed / success。
- build job `141277373476` 成功；deploy `141281381760`、verify-live `141281381561` 按 PR 条件 skipped。

`pull-request.json`、`run.json`、`jobs.json`、`artifacts.json` 保存 GitHub API 实际返回内容。`artifact-15302556633.json` 是从完整 artifacts 原响应取出的本次专项记录。`build-job-141277373476.log` 保存工具取得的完整解码 job 日志，包含全站语义与浏览器回归，不截成成功摘录。

## 专项附件及已核验内容

原附件 `homepage-plan-r18-build-evidence`，artifact ID `15302556633`，保存为 `homepage-plan-r18-build-evidence.zip`。

- ZIP：3,984,473 字节。
- SHA-256：`3deb35511063462da92db94ed50a1ba589e3f4364ea1bde2e34f0f3abe1560ff`，与 GitHub artifact digest 一致。
- **实际 ZIP 内为 19 个文件，无目录成员。** `artifact-members.json` 保存每个成员的原路径、字节数及 SHA；所有文件均完整保留在原 ZIP。
- 10 项 R18 专项测试通过；实际发布验证通过。
- 桌面 6 组、手机 5 组检查通过，两设备均无浏览器错误。
- 9 张实际截图、5 个原生下载保存在原 ZIP；5 个下载逐个比对设备报告中的 SHA。
- 实际 PDF 为 2 页，来源 metadata 指向上述合并预览 SHA。
- 实际下载的离线包含 14 个 manifest 文件及 manifest 自身，共 15 个成员；所有文件按内部 SHA 清单逐项核对，来源提交一致。浏览器报告另记录实际 file:// 打开与交互结果。

为便于后续直接阅读，`reports/` 单独复制了原 ZIP 中的专项测试、发布验证、浏览器总结果、桌面报告和手机报告，共 5 个文件，均逐字节等于 ZIP 原成员。截图和原生下载未另行重复复制，其完整原件在保留的 ZIP 中。

## 先前失败必须保留为失败

`failed-46239922639/` 保存运行 [46239922639](https://github.com/mechgouki/luoyang-city/actions/runs/46239922639) 的 run/jobs 原件、完整 build 日志、当时的专项 ZIP 和失败说明。

- 当时分支 head：`0f06ed73f7bff2f33e8a2b505af66ec6399a41c1`。
- 实际测试合并预览：`afb4b94d4c22fa4b2dc80dc8ce273d19b9ad0a77`。
- build job `141274173670` 失败；deploy、verify-live skipped。
- 失败发生在 `tests/browser_v29.py`：首页执行脚本及样式须使用 `./_assets/` 指纹资源，新 R18 首页 CSS 原路径未符合该既有要求。
- 修复提交 `da8e58d` 将首页 CSS 发布到内容指纹路径，增加专项回归，保留旧规则和全部旧浏览器检查。
- 失败 ZIP 只有 2 个文件，包含当时通过的 R18 测试／发布验证，不能当作浏览器全回归或发布成功的证据。ZIP SHA 为 `57f7da8f1ddf5d31212d528e80d566626b421c76083cb7e918f6e28718e63064`。

## 清单与接续

`acceptance-review.json` 汇总最终 PR 的实际结果；`inventory.json` 对本目录所有其他文件记录大小和 SHA，排除自身以免循环。正式完成状态应读取上级 `verified-state.json` 和 production 档案，不从本目录推断生产已完成。

源图稿、R11/R17 几何及研究限制按对应源码提交保留。PR 工程通过没有新增已证古代坐标、共同现场测量控制或实测历史色值。
