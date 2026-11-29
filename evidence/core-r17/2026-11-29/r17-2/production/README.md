# R17.2 正式源构建原件：build阶段快照

日期：2026-11-29（北京时间）。本批档案对应正式源提交`664f3423b592389af73f697978bd3a8d39368928`及[生产run 46222717603](https://github.com/mechgouki/luoyang-city/actions/runs/46222717603)，只保存已经完成的**构建原件与build阶段元数据快照**。

**本批不能声明verify-live通过或最终正式验收完成。** 封存的`run-build-stage.json`仍为in_progress、conclusion为null；`jobs-build-stage.json`中build、deploy为success，verify-live为in_progress。后续最终metadata及live原件应另行补充，不能改写这份历史快照。

## 保存范围

| 路径 | 原件 |
| --- | --- |
| `build/` | `core-r17-build-evidence`的全部22个解包成员：来源／场景及出版检查、18项测试日志、桌面／手机报告、截图和实际下载文件 |
| `run-build-stage.json`、`jobs-build-stage.json`、`artifacts-build-stage.json` | 官方生产流水线在build阶段的三份原始元数据 |
| `build-download-verification.json` | 下载的官方digest、大小及成员记录 |
| `build-acceptance-review.json` | 对构建artifact的原复核记录，明确final workflow acceptance pending |
| `inventory.json` | 本批逐件相对路径、字节数及SHA-256；仅清单自身排除 |

全部27份原件保持原字节，未更新其状态、时间或source_commit。归档不修改源码、总档案README、verified-state或final-pdf-review。

## 完整性核验

官方artifact ID为`15295435220`，名称`core-r17-build-evidence`，外层ZIP大小6,409,995字节，SHA-256为`2035f1953320fefb8abede6f5855642cf38c546e11978f984aadb7bd95bed64d`。下载ZIP与官方digest、大小一致；22个解包成员与ZIP逐字节匹配，且与`build-acceptance-review.json`列出的22个文件SHA-256全部一致。五份顶层原JSON与来源也逐字节相同。

外层artifact ZIP不重复归档。浏览器实际下载的`build/core-r17-browser/desktop-download-core-r17-offline.zip`作为原成员完整保留，其SHA-256为`2b4a91172ba1d6a011bd87133f2050ba6c88661278645983a3205b7fc7f8dadb`。实际下载的五页图册SHA-256为`06da4d4db656b3c71c770c2de7fa4f90a263e00ca2944bfa9d40b668b82b7272`。

## 构建验收所证明的内容

原件记录18项专项测试通过；桌面1440×960与手机390×844浏览器报告均passed，errors为空，内部source_commit均为正式源664f342。出版检查记录15个对象、14项材料、5页图册、31个新增公开文件、1029项受保护公开文件及离线包一致性。原复核包含11份截图、5份下载文件及25项离线清单文件核验。

场景检查包括石包台侧壁、台面未知材料、首层与台顶接触以及11项已绘／3项仅资料卡材料的区分。工程passed不等于历史准确率，不新增实测古代坐标、历史高度或共享现场控制。

本次只执行原件归档与哈希核验，未重新运行测试或发布。其他全站大包未镜像，完整job及artifact列表保留在官方元数据中。未来正式站验收须读取最终run／jobs及live报告；本README与inventory描述的是当前这一批build阶段证据，不能用in-progress快照代替最终结果。运行时临时路径仅保留为环境注记。
