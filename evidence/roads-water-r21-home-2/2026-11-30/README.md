# R21 首页 r21-home-2 长期验收证据

研究版本继续为 `roads-water-r21.1`；首页实现修订为 `r21-home-2`。
正式生产提交：`b8e7bc3ff8dc015031ac0e403286ac8d0b61fa7b`；源码树：`f1f2bcc6bd2d4dc6570256cea0f366a957293a9c`。
[实施 PR #97](https://github.com/mechgouki/luoyang-city/pull/97) ·
[生产 Actions 46366926324](https://github.com/mechgouki/luoyang-city/actions/runs/46366926324)，attempt 1。
`build`、`deploy`、`verify-live` 的原始 jobs 元数据均为 completed / success。

首页将 R21 全城道路水系图放在 R18、R20、R19 与 V16 之前，整幅显示，并提供
G01 城南洛水桥头、G02 东阳渠与鸿池陂、G03 外郭道路过水节点三项实际深链接。
[正式首页](https://mechgouki.github.io/luoyang-city/) ·
[R21 专题](https://mechgouki.github.io/luoyang-city/luoyang-roads-water-r21.html#view=city)。

## 存证范围

`r21-home-2-release-evidence.zip` 保存生产 run/jobs/artifacts/commit 原文、三个 job 的原始日志、
正式 HTTPS build-info/release/metadata 原字节、R21 测试和发布核验、全站 HTTP 报告、
构建与线上桌面及手机浏览器报告和全部截图。正式 HTTP 验证通过 1159 项公开资源。
预合并证据若有，独立放在 `pr-premerge/`；本地 loopback 地址不代表线上验收。

这是 R21 首页专项精简存证，不声称覆盖全部 Actions 材料。外层 ZIP 与重复下载原件在逐项核验
实际 bytes/SHA256 后省略，完整成员账、真实浏览器下载校验和省略原因保留于
`artifact-verification.json` 与 `archive-scope.json`；原始浏览器报告不改写。
`archive-inventory.json` 固定每份报告、日志、截图及内部索引的文件身份；
`bundle-manifest.json` 固定本 README 与证据 ZIP 的 bytes、SHA256 和 Git blob。

## 远端归档与研究边界

本轮证据提交应以正式生产提交为唯一 parent，仅新增本证据前缀，不合并回 main，
不覆盖旧 R21 研究归档。上传后必须独立读取精确归档 commit，核对 parent/tree/全部文件字节，
再将固定提交链接登记到 PR 与 #52；本地打包成功本身不等于远端归档验收。

本次是首页展示修订；源图、研究数据和几何保持不变。新增古代坐标为 0，古河岸、桥头与
部分渠池连接仍待原始资料和共同定位，技术发布通过不表示道路、水系已经完全复原。
