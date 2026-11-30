# R21 首页 r21-home-3：盛时洛阳首图与接续文档长期证据

研究版本继续为 `roads-water-r21.1`；首页实现修订为 `r21-home-3`。
首页采用用户指定的既有“盛时洛阳” `panorama-approved-v9` 原图，保留道路水系研究图、
G01—G03 研究重点和接续文档入口。本次没有新增考古坐标、改写研究几何或提高历史定位等级。

[正式首页](https://mechgouki.github.io/luoyang-city/) ·
[R21 全城道路水系](https://mechgouki.github.io/luoyang-city/luoyang-roads-water-r21.html#view=city) ·
[接续文档原件](https://mechgouki.github.io/luoyang-city/roads-water-r21/roads-water-r21-handoff.md)

## 源码与实际测试身份

- 实施 [PR #98](https://github.com/mechgouki/luoyang-city/pull/98)，head `328d5fd6c56020d79267d4fa13d7a9051e57e150`。
- PR [run 46393924172](https://github.com/mechgouki/luoyang-city/actions/runs/46393924172)，attempt 1；
  build job `141762987854` 成功，deploy/verify-live 按 PR 条件跳过。
- PR 实际 checkout 为 `af9883df9f504e8745abed8a450ef4d6406c2e99`，由原始 checkout 日志、
  发布报告及浏览器报告共同绑定；不是把 Actions 的 head SHA 当作测试合并提交。
- 正式生产提交 `eb21718e9d088ffc20070218ef0a55a2e41acb1b`；生产树与 PR 实际受测树同为
  `2c035df85ef7a6bceddaea16fe55a9676e77e2d0`。
- 生产 [run 46396586864](https://github.com/mechgouki/luoyang-city/actions/runs/46396586864)，attempt 1；
  build `141772045366`、deploy `141782098485`、verify-live `141782263878` 均为 completed / success。
  线上整套验收完成时间为北京时间 **2026-11-30 18:36:58**。

## 已完成的验收

PR 与生产构建各自的 R21 十项单测及发布核验通过；三个阶段均保存实际桌面 8 组／16 次原生下载、
手机 7 组／3 次原生下载的报告。PR、生产构建、生产线上共 **45 张原始 PNG** 全部保留，
图片没有裁切、重采样、重新编码或拼贴；每张图片都与原始报告中的 SHA256 一致。

正式站完整 HTTP 验证通过 **1160 项公开资源**，重试 **0 次**。
根独立 HTTPS 回读 **19 项**通过，重试 **0 次**；
实际首页、两个既有原图、接续文档、十页 PDF 的生产提交戳及离线包 20 个成员分别核对。
根还实际打开正式首页及“查看全幅”原图入口，记录与 CI 完整浏览器验收分别保存。

首图沿用 1672×941 的既有原图及 960×540 的既有手机版原图：

- 全图 SHA256：`6465657667ba740d3fc99cde2495a864d3a8a446e2086c25984c0c547eed5825`。
- 手机版 SHA256：`98459529d0a2d8210aaf2728b0c1673ca38b46df2f7b761c9064f1c21fe053b6`。
- 接续文档为 27,115 bytes，SHA256 `485cdc1fde6e0bbe9199d58743b24e4074cfb64f9b5ef369e391070cb0ce1415`。

## 分包范围

| 文件 | ZIP 成员 | 字节数 |
| --- | ---: | ---: |
| pr-desktop-evidence.zip | 9 | 5,801,518 |
| pr-mobile-evidence.zip | 8 | 875,237 |
| production-build-desktop-evidence.zip | 9 | 5,801,768 |
| production-build-mobile-evidence.zip | 8 | 875,461 |
| production-live-desktop-evidence.zip | 9 | 5,801,854 |
| production-live-mobile-evidence.zip | 8 | 875,535 |
| root-and-shared-records.zip | 72 | 4,460,004 |

六个 device 包各自保存对应阶段、对应设备的原始 PNG 和原始报告；共享 records 包保存所有阶段
的 API 原文、已完成 job 的完整日志、单位测试／发布／HTTP 报告、artifact 的 API 摘要与实际 ZIP
摘要、成员账、真实下载验证、离线包全部成员 SHA256、根审阅与独立 HTTPS 原件、接续文档、
一份实际线上浏览器下载的生产 PDF，以及明确单列的本地 preflight。

本地 preflight 的生成物提交戳仍为 `b8e7bc3ff8dc015031ac0e403286ac8d0b61fa7b`，
当时工作树已被测试且十个源码文件与 PR head 逐字节一致；原件没有改写，该材料不充作 PR 或生产 CI。

这是 **聚焦 R21 必需证据的长期副本，不是全部巨大 Actions 原包的镜像**。
重复下载的大图、SVG、PDF、离线 ZIP 不在三个阶段各存一遍；真实下载 bytes/SHA256、PDF 页数及提交戳、
离线成员与生产 manifest 的校验记录完整保留。外层 Actions ZIP 容器也不重复入档，真实摘要及完整成员账保留。
原始浏览器报告含当时 CI 路径和 loopback 地址，均未改写；构建地址不代表线上访问。

## 文件身份与远端回读

`bundle-manifest.json` 固定本 README 和七个 ZIP 的 bytes、SHA256、Git blob，以及所有 ZIP 成员身份。
共享 records 包内的 `archive-inventory.json` 再固定其每项原始记录。清单自身的身份由外部冻结
`upload-manifest.json` 与最终远端 Git 回读固定，避免自引用。

证据提交以正式生产提交为唯一 parent，仅新增 `evidence/roads-water-r21-home-3/2026-11-30/`，
不合并回 main，也不覆盖 home-2 或更早档案。根须独立读取最终证据 commit，核对唯一 parent、
完整 tree 差异及每个外层文件的实际字节，再在 PR 与 #52 登记永久提交链接。
本说明不预填尚未产生的证据 commit 或独立远端回读结论。

技术发布通过不表示道路、水系已完全复原。古洛水岸线、城南桥头、东阳渠—鸿池陂连接和外郭道路
末端仍按 R21 接续文档列明的原图、分期与共同定位要求推进，2022 年渠系报告继续延期。
