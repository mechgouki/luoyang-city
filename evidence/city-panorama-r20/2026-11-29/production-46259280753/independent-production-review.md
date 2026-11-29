# R20 正式生产证据独立复核

日期：2026-11-29（北京时间）。复核者：`verify_massing_layout`。本轮只处理实际生产证据，没有重跑既有本地测试、修改生产源码、提交或发布评论。

## 结论

**正式生产证据独立复核通过，没有发现交付阻塞。** build、deploy、verify-live 三个任务全部成功；构建、公开 HTTP、线上浏览器、实际下载及 PDF 元数据均对应正式 main：

`de21a7daf7df7eecb625f4c7c7f2ff194368a7c5`

这个提交与 PR #94 的分支 head `a3ab51edd5e25d88ebfa419cb2a25e9d904e961d`、PR 测试合并树 `05d0f355abb3fffaa34c1d4186af201d612a8234` 分别记录。本报告的下载哈希属于正式 main，不沿用 PR 或临时本地构建的哈希。

## 运行终态

生产运行：[46259280753](https://github.com/mechgouki/luoyang-city/actions/runs/46259280753)，`completed / success`。原始 run/jobs/artifacts JSON 已读取，并独立核对 job 数量、名称、终态、run ID 和 head SHA。

| 任务 | Job ID | 终态 | 完成时间（北京时间） |
| --- | --- | --- | --- |
| build | `141334990198` | completed / success | 2026-11-29 20:08:39 |
| deploy | `141339534334` | completed / success | 2026-11-29 20:09:05 |
| verify-live | `141339649413` | completed / success | 2026-11-29 20:21:37 |

## 原始 focused 证据包

两份 ZIP 的实际字节数、独立 SHA-256 均与 GitHub artifact 记录相符。包内没有重复名称；共 **61 个解压成员**与原 ZIP 成员逐字节相同。

| 证据包 | 字节数 | 成员数 | SHA-256 |
| --- | ---: | ---: | --- |
| `city-panorama-r20-build-evidence.zip` | 4,699,939 | 31 | `e916f14100cf0d4b44d5158bb260a7fb0ff6d2e528263de3a3a3194cc8f2a3b7` |
| `city-panorama-r20-live-evidence.zip` | 4,768,072 | 30 | `72960135f731e279b8a8c312fc8a4fff427cf25329dbf9963de81721617c17d5` |

## 构建、公开资源与源码一致性

构建出版核验为 passed，绑定正式 main，记录 24 项新增公开文件、1,106 项受保护前驱文件与 11 份已审图稿输出。build 和 live 两组桌面／手机报告均通过，errors 均为空，源码提交相同。live summary 的实际地址为正式 HTTPS 站点。

`root-http` 中保存的 build-info、metadata、manifest、release 与其核对记录已经读取；metadata 与 build-info 的 R20 项相等，metadata、manifest、release 的实际文件字节与公开清单哈希一致。

两层 HTTP 核查范围分别记录：

| 证据 | 准确范围 | 本次独立复核 |
| --- | --- | --- |
| 主线程 HTTP 核对记录 | 28 项资源；公开清单含 1,134 项 | 28 项无重复，所有记录哈希匹配正式公开清单，源码为正式 main |
| CI 全站 live HTTP 记录 | 1,133 项实际公开文件，505,214,236 字节，0 次重试 | 完整路径集合等于 1,134 项清单减去唯一构建控制文件 `.nojekyll`；1,133 项状态及逐项哈希全部匹配 |

这里核对的是归档的实际 HTTP 记录与正式公开清单，本代理没有再次下载全站 505,214,236 字节，也没有把主线程的 28 项核对称为全站扫描。

## 15 份线上原生下载

build 与 live **各有 15 份**原生下载：桌面 13 份，手机 2 份。逐份读取保留文件并核对如下：

- live 文件的实际长度、SHA-256 与其 retained/downloads 报告一致。
- 每份 live 下载均逐字节等于同次正式 main 的 build 原生下载，合计 **15 份匹配**。
- 每份 live 下载 SHA-256 均等于正式公开 build-info 的对应哈希，合计 **15 份匹配**。
- 除 ZIP 本身以外的 **14 份文件**，均逐字节等于实际下载 ZIP 中对应成员。

桌面内容为两组 SVG／PNG、两页 PDF、scene、camera、display-parameters、material-application、composition-review、sources、review 与完整离线 ZIP；手机为核心区 SVG 和 PNG。详细逐文件长度、build/live/public 哈希与匹配结果写入同目录 `download-crosscheck.json`。

## 离线包与正式 PDF

实际下载离线包包含 **18 个成员**，没有重复名称；其 **17 项内容加 1 项 manifest** 的集合精确匹配。ZIP 内 manifest 与主线程从正式站保留的 manifest 逐字节相同；17 项内容哈希均等于 manifest 和正式公开清单。

正式下载 PDF 为 **两页 A3 横版**，元数据包含正式 main 提交。两页页面尺寸及实际内容流均等于先前已审研究源 PDF；同时，整个 live PDF 与同次 build PDF 已逐字节比较相等。本轮按约定未重复源图全套审查或渲染。

| 正式下载 | SHA-256 |
| --- | --- |
| `city-panorama-r20-atlas.pdf` | `a4a2498e2a2732d9f71c98e12cec5019f13f370cf04809a0ff3814ec013109cc` |
| `city-panorama-r20-offline.zip` | `12dce8d8bf0626c6794d91406c88fade87dff53ba405bb8a2f73824101921aba` |

## 新线上截图检查

build 的 11 张和 live 的 11 张，共 **22 张截图文件**的实际哈希均与各自报告一致。这是文件完整性核对数量，不是本轮目视数量。

本次按约定实际打开 **2 张线上截图**：

- `extracted-live/live-city-panorama-r20-browser/desktop-opening.png`
- `extracted-live/live-city-panorama-r20-browser/mobile-core-panorama.png`

桌面入口的导航、文字、切换和缩放控件正常，图稿已经加载；手机核心区保留完整对照图与说明，未见横向溢出、标签相撞或缺图。已审源图未变化，没有重复全套源图视觉检查。

## 完成范围

本次独立复核已完成：3 个 job 终态、2 份原始 focused ZIP、61 个解压成员、build/live 源码一致性、15 份 live 原生下载、18 成员离线包、2 页 PDF、22 张截图哈希和 2 张新线上截图目视，以及 28 项主线程 HTTP 记录与 1,133 项 CI HTTP 记录的清单对应。

此结果可用于本阶段正式交付和永久归档。它不改变既有历史研究边界：材料与高度仍有显示条件，未定位对象、残部、古岸线和普通街坊仍按原阶段保留。
