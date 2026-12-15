# 复核方法

正式站资源核验与持续集成测试分别保留。以下脚本均以此次版本为目标。网站更新后请直接复核留存的结果和发布提交，避免混用后续页面。

- verify_public.py 从正式站再次下载清单和选定资源，读取独立工作目录中的 prior.json。后者与 reports/prior-build-info.json 相同。REPO 指向本轮仓库。独立复核在旧版完整构建上追加 R36.4 最终阶段，因而 _site 中留有旧提交的 11 个内容寻址文件。若从全新环境复查，先以 fef6db0 的 GITHUB_SHA 生成旧版完整构建，再运行本轮的最后制图阶段。脚本用发布提交 SHA 重建每个新路径和字节后，与线上清单逐项比较。以发布提交完整 SHA 为参数。
- visit.py 使用同一仓库中的浏览器检查，依次用桌面、手机和 320 像素宽窗口运行。以发布提交 SHA 为参数，读取环境提供的 HTTPS 代理。没有参数时访问本地站点。
- extract_proof.py 仅读取已留存的七份 Actions 证据包与相应 GitHub 元数据，路径为 ci 下的 old、pr、first、build、prelive、live、http，扩展名为 .zip 和 .meta.json。参数按此顺序传入。其中 old 与 first 是两次整站旧地图测试超时前已生成的首页报告，只作追溯。prelive 为旧版 P4.6.8 页面超时前已通过的正式站首页报告。最终以成功重跑的 pr、build 及正式站 live 和 http 为准。新图的无损截图按内容散列去重。
- offtest.py 访问解压到 qa/unpack/R36 的离线总图集，浏览器断网。报告在 reports/offline-check.json。外部文献不计入离线检查。
- recheck34.py 从正式站打开旧版鸟瞰图，在两个宽度下分别对全部 11 个可见图层执行浏览器解码，并核对木塔图层的字节和尺寸。recheck468.py 重走 P4.6.6 至 P4.6.8 的入口并验证就绪状态、图数与页面散列。这两项单独复查不能替代原有整站作业。
- check_reports.py 在取回工作流附件与独立复测结果后，按正式提交和 PR 测试提交核对每份报告的归属、文件与截图。结果为 comparison.json。
