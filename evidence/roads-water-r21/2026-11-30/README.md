# R21 专项发布长期证据

正式生产提交：`327cbe7c24cc5e7b7cc5e2fe31d02732c8806011`。预合并 PR 构建提交：`d3232c8b3eecbb5d5e76873203de829dbf19efdf`。

生产运行：[Actions 46324673318](https://github.com/mechgouki/luoyang-city/actions/runs/46324673318)，attempt 1。
`build`、`deploy`、`verify-live` 的原始 jobs 元数据均为 completed / success。
正式站：[R21 道路水系专题](https://mechgouki.github.io/luoyang-city/luoyang-roads-water-r21.html)。

## 证据范围

`r21-release-evidence.zip` 保存正式 main 的 R21 测试与发布验证、构建浏览器 JSON、
正式站 HTTP 报告、桌面及手机 JSON 与其全部截图、workflow run/jobs/artifacts 元数据、
正式 build-info 原字节，以及能取得的原始任务日志（build, verify-live, deploy）。
独立 R21 HTTP 子集回读报告：已附带；只核验 R21 子集，不替代全站或浏览器验收。
预合并报告独立放在 `pr-premerge/`，其中 loopback 网址只代表构建测试，不代表正式站验收。

这是 **R21 专项精简长期存证**，不声称保存了全部 Actions 文件。全部旧版截图、已发表下载原件
和 Actions 外层 ZIP 不重复入包。浏览器报告中的真实下载 bytes / SHA256 原样保留；打包前已逐一
核验抽取目录内的下载原件和截图。范围与省略明细见 `archive-scope.json`。
研究源和发布生成器固定在[正式源码树](https://github.com/mechgouki/luoyang-city/tree/327cbe7c24cc5e7b7cc5e2fe31d02732c8806011)。
带提交戳的发布文件不因省略而被宣称与仓库研究源逐字节相同。

## 核对方法与固定链接

`bundle-manifest.json` 固定本 README 与证据 ZIP 的 bytes、SHA256、Git blob。
ZIP 内 `archive-inventory.json` 固定每份原始报告、日志和截图；所有原始报告保持原字节，
CI 的绝对路径也不改写。三任务通过、源码身份一致和截图/下载哈希一致的汇总见 `acceptance.json`。

归档提交应以正式生产提交为唯一 parent，只新增约定证据前缀；证据分支不合并回 main。
写入后独立回读归档 commit，再把该 **commit SHA 的永久链接**登记到 PR #96 与 Issue #52。
本地打包成功本身不等于已完成远端归档；本 README 不预填尚未创建的归档 SHA。

技术发布验收不改变研究限制：新增古代坐标为 0，古岸与城南桥头仍未定，尚未完成全城实测配准。
