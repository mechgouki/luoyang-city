# R22 道路—水系连接图正式验收

目标时层为公元 516—528 年。研究版 R22，网站 roads-water-r22.1，首页 r22-home-1。北京时间 2026-11-30T20:53:32+08:00 验收。

[正式首页](https://mechgouki.github.io/luoyang-city/) · [连接图与逐段表](https://mechgouki.github.io/luoyang-city/luoyang-roads-water-r22.html) · [图册 PDF](https://mechgouki.github.io/luoyang-city/roads-water-r22/atlas.pdf) · [研究 PR #99](https://github.com/mechgouki/luoyang-city/pull/99) · [图册修正 PR #100](https://github.com/mechgouki/luoyang-city/pull/100) · [受测 PR 运行](https://github.com/mechgouki/luoyang-city/actions/runs/46414200144) · [正式生产运行](https://github.com/mechgouki/luoyang-city/actions/runs/46416954151)。

生产提交 fcb4402f1b3f99896fefd322d1d98938ca4da2e8，树 caec6292bdf859f0e49813d83f2d2e7692691d04。PR 受测合并提交 77a887481cbb9ce090b1d92a983489b3bd89046b 与生产提交的源码树一致。build、deploy、verify-live 均成功。全站核验 1179 项公开文件，另独立回读 17 项 HTTPS 文件并逐项核对 SHA-256。每个视口实际下载六个文件，核验离线包成员、离线深链接、选段与切图。正式下载的图册逐页检查标题字形。两版首页呈现相同“盛时洛阳”图像，原图 SHA-256 为 6465657667ba740d3fc99cde2495a864d3a8a446e2086c25984c0c547eed5825。

83 条记录中，35 条同框线段共用 129 个顶点，两端分别登记。其余 48 条保留独立图框或文字接口。新增古代实测坐标为零。G01—G07 的未定连接保留，2011 和 1993 原刊图仍待取得，2022 年渠系报告延期。首页图下证据窗按来源绘出永宁寺 5 条边线。

正式提交的首次 verify-live 在 R10 的 R01.svg 原生下载时收到 canceled，单独从正式站下载与哈希核验通过，随后重跑整项线上验收。首轮专项原件、任务日志及独立哈希也收在 execution-records.zip。

三个专项 artifact.zip 为最终 PR 构建、生产构建、生产线上验收的 Actions 原始下载，哈希与 GitHub artifact 摘要一致；包含两种视口的浏览器报告、截图和真实下载。execution-records.zip 收录运行与任务元数据、日志、逐成员验证、公开 build-info、独立 HTTPS 和人工复核。superseded 保存研究 PR #99 的原始运行及首次发布记录，包括 V13 下载取消和图册标题修正缘由。inventory.json 可按路径、字节和 SHA-256 逐文件复验。

本存证提交以实际生产提交为唯一父提交。
