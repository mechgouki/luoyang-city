# R18：首页全城平面已完成并上线

2026-11-29（北京时间）。正式发布提交为 `ec84c8e9f2fda56c4fd07d27eca2a461d083482d`，实现版本 `homepage-plan-r18.1`。生产运行 [46242344677](https://github.com/mechgouki/luoyang-city/actions/runs/46242344677) 的 build、deploy、verify-live 全部成功，最后线上任务于北京时间 **16:49:56** 完成。

正式入口：[首页](https://mechgouki.github.io/luoyang-city/) · [全城平面阅读页](https://mechgouki.github.io/luoyang-city/luoyang-homepage-plan-r18.html)。

## 已完成并推送的阶段

| 阶段 | 提交 |
| --- | --- |
| 全城与核心区图稿、两页 PDF、共同布局与取景约定 | `09b810b1394f9bcab5c61f5123ec8fc2760a7f1b` |
| 首页与阅读页、对象回查和下载 | `0f06ed73f7bff2f33e8a2b505af66ec6399a41c1` |
| 既有资源指纹规则兼容修复 | `da8e58dfac879757411f4afccaccaa72eb9ae762` |
| PR #92 合并与正式发布 | `ec84c8e9f2fda56c4fd07d27eca2a461d083482d` |
| 生产构建、公开文件回读及鸟瞰接续检查点 | `fcdf17ebc65e0927b265a8aa48f1e9b434896482` |

## 正式验收结果

公开 build-info 的来源提交与正式 main 一致。清单共 1,086 项，排除唯一构建控制文件 `.nojekyll` 后，严格对应实际检查的 **1,085 个 HTTPS 资源**；路径集合与全部 SHA 均一致。根节点独立回读 20 个公开响应，其中 19 个资源的哈希与发布清单一致。

正式桌面 6 组、390px 手机 5 组检查通过，均无浏览器错误；包括无脚本、视图与深链接、原生下载及实际离线打开。9 张截图和 5 个原生下载保存在完整 live 附件内；下载逐字节等于正式公开资源和生产构建原件，离线包 14 项内容全部核对。两页 A3 PDF 已实际渲染目检，生产构建、正式下载与公开 PDF 字节相同，元数据记录本次发布提交。根节点另实点正式首页入口、全城／核心切换及放大；正式图稿页已保留供用户查看。

## 永久证据

- [机器可读最终状态](verified-state.json)。
- [生产档案](production/README.md)：原始 API、三个完整 job 日志、build/live 两个专项 ZIP、截图／原生下载、逐成员哈希、完整 HTTP 校验、公开原件及人工复核。
- [PR 档案](pr/README.md)：保留通过记录和第一次资源指纹失败的原始证据。
- `inventory.json` 记录本目录所有其他文件的字节数和 SHA-256。

源码和历史检查点中的 pending 状态按其当时含义保留；当前终态读取本页与 `verified-state.json`，不从旧快照推断尚未完成。

## 下一处接续

见 [下一阶段执行说明](next-stage.md)：从远端 main 的 R18 基准及后续提交接续，读取 `research/homepage-plan-r18/plan.json` 的 frame/features 和核心原 ID，先交 **同源全城无材质体量图＋核心区放大对照**，再沿同一地面深化淡彩鸟瞰。高度、相机和上部形制另存。未定位对象、未证墙段和古岸线仍保留未定，新增已证古代坐标为 0。
