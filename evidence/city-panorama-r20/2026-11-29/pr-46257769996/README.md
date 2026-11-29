# R20 PR #94 构建验收归档

PR：https://github.com/mechgouki/luoyang-city/pull/94
运行：https://github.com/mechgouki/luoyang-city/actions/runs/46257769996

- 分支 head：`a3ab51edd5e25d88ebfa419cb2a25e9d904e961d`。
- PR 实际测试合并提交：`05d0f355abb3fffaa34c1d4186af201d612a8234`；本包内报告、PDF与离线包对应此提交，不能当作随后 main 生产证据。
- build job `141330233303` 于北京时间 2026-11-29 19:47:47 完成，success；PR 的 deploy / verify-live 按规则 skipped。
- 原有 47 条浏览器命令完整保留，新增 R20 后共 48 条 build 浏览器命令通过。
- R20 桌面 7 组/13 份原生下载/6 张截图；手机 6 组/2 份原生下载/5 张截图。两份报告 passed，JavaScript errors 为空。
- 原始 `run.json`、`jobs.json`、`artifacts.json` 和完整 3761 行 `build-job.log` 已保存。
- `city-panorama-r20-build-evidence.zip` 为原始 focused 包，4,699,945 字节，31 个成员；SHA-256 `39d96d0e7ccae9629f397111d26a1b5dcb01544217aee914fdc249b9d822517a` 与 GitHub artifact digest 完全相等。
- `extracted/` 是路径安全检查后的完整解包；截图、报告和真实下载位于 `extracted/city-panorama-r20-browser/`。
- 独立 reviewer 核对全部 ZIP 成员、11 张截图哈希、15 份真实下载及离线包 18 个成员；实看 desktop/mobile opening/core 四张截图，并将下载 PDF 两页重新渲染，与已审研究源 PDF 逐像素一致。

此目录仅记录 PR 构建验收。正式 main 的 build、deploy、verify-live 与实际公开资源须另存生产目录核验。
