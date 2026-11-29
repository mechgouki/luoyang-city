# R20 淡彩鸟瞰交付证据

当前状态：**R20正式发布与验收完成。PR已通过并合并，main的build、deploy、verify-live全部success；最终线上任务于北京时间2026-11-29 20:21:37完成。**

| 项目 | 记录 |
| --- | --- |
| 图稿提交 | `13268bb69522c58c948867ff65bbf6d663a2aaa1` |
| 网页实现提交 | `a3ab51edd5e25d88ebfa419cb2a25e9d904e961d` |
| PR | [#94](https://github.com/mechgouki/luoyang-city/pull/94)，已合并 |
| PR run | [46257769996](https://github.com/mechgouki/luoyang-city/actions/runs/46257769996)，build成功 |
| PR测试合并提交 | `05d0f355abb3fffaa34c1d4186af201d612a8234` |
| 正式main | `de21a7daf7df7eecb625f4c7c7f2ff194368a7c5` |
| 生产run | [46259280753](https://github.com/mechgouki/luoyang-city/actions/runs/46259280753)，completed / success |
| 研究／实现版本 | R20 / `city-panorama-r20.1` |
| 正式HTTPS | 1,133项清单内实际文件；505,214,236字节；0重试 |
| 正式浏览器 | 桌面7组、手机6组；15份原生下载、11张截图；两端无JavaScript错误 |
| 正式页面 | [全城淡彩鸟瞰](https://mechgouki.github.io/luoyang-city/luoyang-city-panorama-r20.html#view=city) |

## 下载修复与图稿

R19全城无材质体量、核心放大对照和两页正式PDF已重新交付；R20全城淡彩、核心区淡彩对照和两页A3横版PDF已交付。六个入口见`delivery-files.json`。`delivery-readback.json`记录实际取回的文件身份、版本、大小和哈希：四张PNG逐字节一致；两份PDF因附加来源信息改变整文件字节，但页面内容流、页面尺寸与90dpi逐像素渲染均与源副本一致。源文件与实际交付文件的SHA-256分列，避免将不同元数据版本混为同一文件。

R20保留237项地面图元、230个绘制部件和四个正式视窗相机。11项材料映射到已有部位，3项仅保留材料卡。朱色只用于塔初层的条件墙面，石材只用于地上塔座侧壁，白土只用于西院墙两段。R20专项清单登记24项资源，另有发布metadata文件；同一构建中的1,106项前驱资源受保护。

## 已长期保存的证据

`pr-46257769996/`保存run/jobs/artifacts元数据、3,761行完整build日志、focused原始ZIP、下载完整性记录、专项和浏览器报告、11张截图及独立复核。ZIP为4,699,945字节、31成员，SHA-256`39d96d0e7ccae9629f397111d26a1b5dcb01544217aee914fdc249b9d822517a`匹配GitHub artifact digest。PR分支head与测试合并提交已明确分开；PR中的deploy/verify-live跳过不计为生产验收。

`production-46259280753/`保存最终run/jobs/artifacts、build/deploy/verify-live三份完整日志、build和live两份完整focused ZIP、下载完整性记录、各端报告与截图。两包分别31和30成员，包含实际15份原生下载。`download-crosscheck.json`逐项核对live原生下载、生产build原件和正式公开清单；离线包18成员的原字节一致，PDF两页及源码元数据正确。`downloads/`另留正式PDF与离线包的便于使用副本。

生产build ZIP：4,699,939字节，SHA-256`e916f14100cf0d4b44d5158bb260a7fb0ff6d2e528263de3a3a3194cc8f2a3b7`。生产live ZIP：4,768,072字节，SHA-256`72960135f731e279b8a8c312fc8a4fff427cf25329dbf9963de81721617c17d5`。两者均匹配GitHub artifact digest，归档后不依赖Actions附件到期前再次下载。

全站HTTP报告1133项的路径和SHA-256严格等于正式公开清单1134项减去`.nojekyll`。`root-http/`另保留主代理直接读取的build-info、metadata、manifest、release及28项本轮资源核验，源码均为`de21a7d`。`root-browser-review.md`记录主代理实际操作：首页入口、两视图、150%刷新恢复、R19白模往返与R17塔依据回查。

`local/`保存50项新旧专项检查与本地增量出版记录，其临时源标识`ec84c8e`不作为正式main证据。`browser-gates.json`保存完整48条build与48条live浏览器命令。`files-sha256.json`覆盖本目录全部其他文件。

## 当前接续点

本轮“同一地面、体量与相机上的淡彩鸟瞰”已完成。下一阶段从`next-stage.md`继续对已有建筑做有据的形体与材料细节深化；R19白模继续用于对照。未定位项、残部、未知古高和古地形继续保留。下一研究阶段尚未开始，[Issue #52](https://github.com/mechgouki/luoyang-city/issues/52)保持打开。
