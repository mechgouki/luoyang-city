# R17.2 正式发布与最终验收档案

日期：2026-11-29（北京时间）。正式源为`664f3423b592389af73f697978bd3a8d39368928`，对应[生产run 46222717603](https://github.com/mechgouki/luoyang-city/actions/runs/46222717603)。终态`run.json`为completed/success，`jobs.json`中的build、deploy、verify-live三个job均success；最后的verify-live完成于2026-11-29 12:27:30（北京时间）。

正式专题：[核心区可回查复原](https://mechgouki.github.io/luoyang-city/luoyang-core-r17.html)。本目录保存此次**正式构建、部署与正式站验收**的原件及最终复核。PR head、PR合并预览和本地工作树记录属于其他档案，不充作本次生产source。

## 原件及版本层次

| 路径 | 内容与用途 |
| --- | --- |
| `build/` | 专项构建artifact全部22个解包成员，包括来源／场景检查、18项测试日志、出版检查、桌面／手机报告、截图及实际下载文件 |
| `live/` | 专项正式站artifact全部20个解包成员，包括1063项HTTP资源记录、桌面／手机报告、截图及实际下载文件 |
| `run.json`、`jobs.json`、`artifacts.json` | 官方终态生产元数据，最终验收依据 |
| `run-build-stage.json`、`jobs-build-stage.json`、`artifacts-build-stage.json` | 较早的build阶段官方快照，原样保留当时in-progress状态，不用于覆盖终态结论 |
| `build-download-verification.json`、`live-download-verification.json` | 两个官方artifact ZIP的digest、大小与下载核验 |
| `build-acceptance-review.json`、`live-acceptance-review.json`、`acceptance-review.json` | 构建阶段原复核、最终正式站复核及最终汇总；阶段报告中的pending不改写 |
| `published-build-info.json` | 主节点从正式站另取的实际发布清单与source_commit |
| 三份`*-job-*.log` | build、deploy、verify-live完整原始job日志，分别3336、71、789行 |
| `evidence-inventory.json` | 复核工作目录的原始清单，包含两个外层ZIP的元数据及哈希；清单自身除外 |
| `inventory.json` | 本永久目录实际保存文件的逐件路径、大小与SHA-256，清单自身除外 |

58份原件按原字节保存。原工作目录清单包含两个外层artifact ZIP，永久目录不重复保存这两份封装；它们的官方digest与大小仍可从原清单和artifact元数据回查。浏览器实际下载的离线ZIP属于解包原件，在build与live中均完整保留。

## 正式清单与HTTP记录的核对

`published-build-info.json`为846,212字节，SHA-256为`64345f732fb9c3bf497fbca9627970610f8feef94c44a592edcc34b9971ed38e`，其source_commit为664f342、专题版本为core-r17.2。

正式清单含**1064项**；仅排除构建控制文件`.nojekyll`后，路径集合严格等于`live/live-http.json`中实际核验的**1063个唯一公开资源**，每项SHA-256也完全一致。不存在其他未解释的差项，HTTP重试数为0。1064是清单项数，1063是实际HTTP资源核验数，两个数字不得互换。

## Artifact完整性

| artifact | ID | 外层ZIP字节数 | SHA-256 |
| --- | --- | ---: | --- |
| core-r17-build-evidence | 15295435220 | 6,409,995 | `2035f1953320fefb8abede6f5855642cf38c546e11978f984aadb7bd95bed64d` |
| core-r17-live-evidence | 15294914954 | 6,473,693 | `db9c24e10b317230fe13bad6fd2537a7de66a11506576b20a3be17c21f9764b9` |

两个ZIP的下载digest、大小匹配官方终态metadata，42个解包成员逐字节匹配对应ZIP。build与live的全部成员也分别匹配原复核列出的22项和20项SHA。其余元数据、复核、清单和完整日志均与冻结的来源文件一致。

实际下载的五页图册SHA-256为`06da4d4db656b3c71c770c2de7fa4f90a263e00ca2944bfa9d40b668b82b7272`；离线ZIP为`2b4a91172ba1d6a011bd87133f2050ba6c88661278645983a3205b7fc7f8dadb`。正式站五份保留下载与构建下载一致，且与实际HTTP哈希一致；原复核还核验了离线包内25个清单文件。

## 验收范围与解释边界

18项专项测试通过。构建及正式站桌面1440×960、手机390×844报告均passed、errors为空，覆盖对象／视图选择、深链接、键盘、无JavaScript阅读、下载及桌面离线包。正式站原复核核对11份截图与5份下载。出版检查记录15个对象、14项材料、5页图册、31个新增公开文件、1029项受保护公开文件及离线包一致性。

场景检查包括960个地面顶点、3429个共用相机顶点、石包台侧壁、台面材料未知、首层与台顶接触，以及11项已绘材料与3项仅资料卡材料的区分。**工程passed与发布验收不代表历史准确率**；本批没有新增实测古代坐标、历史高度或共享现场控制，上部体量及古色仍受既有条件边界约束。

本次长期归档执行冻结原件和哈希核验，没有改写早期in-progress快照。最终报告冻结时间为2026-11-29T04:30:15.360542+00:00。其他全站大包未镜像，但完整job日志、终态metadata、公开清单及1063项HTTP记录均保留。运行时临时路径仅为环境注记。本目录不改动总档案README、verified-state、final-pdf-review、manual-review或源码。
