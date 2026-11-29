# R18：正式生产验收档案

## 成功终态

发布提交 `ec84c8e9f2fda56c4fd07d27eca2a461d083482d`；正式运行 [46242344677](https://github.com/mechgouki/luoyang-city/actions/runs/46242344677) completed / success。

| Job | ID | 结果 |
| --- | --- | --- |
| build | 141281752880 | success |
| deploy | 141285274849 | success |
| verify-live | 141285357217 | success；北京时间 16:49:56 完成 |

`run.json`、`jobs.json`、`artifacts.json` 为终态 GitHub API 原响应；三个 job 的完整解码日志分别保存在 `build/` 与本目录，不以成功摘录代替原日志。

## 两份完整专项附件

| 附件 | ID | 字节数 | ZIP 成员数 | SHA-256 |
| --- | --- | ---: | ---: | --- |
| build | 15302911492 | 3,984,468 | 19 | `e8c9ea365b6fcd55cada80f76fbf808ef06ca30af7c8f4d89c6994f1f0d3138d` |
| live | 15303127379 | 4,050,018 | 18 | `c9665c0ef898340e710478f5bf6b6330a2504cfe4d7cce41f137d04deb44b75f` |

ZIP 保存完整原件；每份 SHA 均等于 GitHub artifact digest。两目录内 `artifact-members.json` 逐项列出 ZIP 路径、大小与 SHA，`integrity-review.json` 记录实际核对，`reports/` 为原 ZIP 中报告的逐字节副本。截图及原生下载保留在原 ZIP 内，不重复复制。

生产构建与正式站各有桌面 6 组／手机 5 组检查、9 张截图和 5 个原生下载。桌面、手机、无脚本、深链接、放大、真实下载及实际离线打开全部通过。两页 PDF 的发布提交一致，真实下载与公开字节一致；离线包的 14 项文件与内部清单完全相符。生产构建 PDF 已重新渲染两页并目检；正式下载 PDF 与该已审原件完全相同。

## 公开资源与实际界面

`live/reports/live-http.json` 保存全站逐文件 HTTPS 校验：发布清单 1,086 项减去 `.nojekyll`，恰为 1,085 个实际抓取资源；路径集合和全部哈希均与 `public/build-info.json` 相符。`public/` 另存根节点独立回读的 build-info、release、首页、专题、R18 metadata/manifest、公开 PDF，以及 20 个响应的逐项记录。19 个可比资源哈希全部匹配。

`live/public-download-comparison.json` 记录 5 个原生下载与公开文件的逐字节对应；`manual-browser-review.json` 记录根节点在正式站实际点击首页入口、切换与放大的观察。build/live 的视觉复核记录分别保存，未把滚动视窗截取误认为图稿裁切。

## 接续与边界

最新完成状态见 [verified-state.json](../verified-state.json)，后续制作见 [next-stage.md](../next-stage.md)。地面仍由 R18 `plan.json` 提供，研究几何、未定对象与证据等级没有因工程验收升级。
