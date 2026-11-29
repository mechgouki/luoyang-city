# R19 正式站最终复核

日期：2026-11-29（北京时间）。正式源码 `db18dec6f8b9f8b04c3f9a0f1fec321cc84b60a0`；生产运行 `46248097518`。

## 独立复核结果

独立审查代理重新读取最终 run/jobs/artifacts、原始 ZIP、公开 build-info、完整 live-http 报告与真实下载文件，确认：

- build、deploy、verify-live 均 completed / success；最后线上任务于 10:02:37 UTC／18:02:37 北京时间结束。
- build ZIP 29 个成员、live ZIP 28 个成员与解压文件逐字节一致；两个 ZIP 的 SHA-256 都等于 GitHub artifact digest。
- 实际 HTTPS 的 1,108 个唯一公开路径严格等于 build-info 的 1,109 项去掉 `.nojekyll`，逐项哈希一致；实际 498,376,729 字节、0 次重试。
- 桌面 11 份、手机 2 份真实保留下载与生产构建原生下载逐字节一致；其 SHA-256 同时对应正式清单和实际 HTTPS 结果。PDF 为两页且绑定正式提交；实际离线包 16 项成员完整。
- 正式桌面核心对照截图 `screenshots/live/desktop-core-comparison.png` 与手机首屏 `screenshots/live/mobile-opening.png` 已实际打开目检：图文完整，两栏对照、手机控件没有溢出或叠压。

主代理另直接读取并核对本轮 26 项新增／修改公开资源及 build-info，并在正式站实际操作首页入口、视图切换、150% 缩放后刷新恢复、永宁塔对象回查。对应原始记录见 `root-http/` 和 `root-browser-review.md`。下载交叉核对的逐项结果见 `download-crosscheck.json`。

## 快照边界

正式离线包中的 handoff 和发布说明保留 `db18dec` 构建时的原始字节，其中早期待验收文字属于构建时快照。没有为更新最终状态改写 PDF、离线包、原始 ZIP 或下载文件。当前终态记录在本档案 README、status.json、证据分支的阶段交接文档及 Issue #52。

图稿来源和历史限制仍按 S1 独立审查保留。工程验收成功不增加已证古代坐标、实测古高或缺失建筑的依据。
