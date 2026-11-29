# R18：正式生产验收档案

## 本检查点的实际状态

- 发布提交：`ec84c8e9f2fda56c4fd07d27eca2a461d083482d`。
- 正式运行：[46242344677](https://github.com/mechgouki/luoyang-city/actions/runs/46242344677)。
- build 与 deploy 已成功；verify-live 正在执行完整正式站浏览器回归。**本检查点尚不表示全部正式验收完成。**
- 已独立回读正式站 20 个响应；`build-info.json` 与本次提交一致，其余 19 个响应哈希全部匹配发布清单，离线 manifest 的 14 项内容全部匹配。

## 已保存的原件

`build/` 保存生产构建的完整 R18 专项 ZIP、GitHub artifact 元数据、原始 build job 日志、19 个 ZIP 成员的清单、逐项完整性复核和便于阅读的报告副本。ZIP SHA-256 为 `e8c9ea365b6fcd55cada80f76fbf808ef06ca30af7c8f4d89c6994f1f0d3138d`，与 GitHub digest 一致。

本次生产构建的电脑／手机、视图及深链接、原生下载、无脚本和实际离线包检查均通过；它们只代表生产构建环境，正式站结果另存 `live/`。已实际检查桌面／手机截图与下载 PDF 的两页渲染，PDF 记录正式发布提交，不使用 PR 合并预览 SHA 代替。

`public/` 保存公开 build-info、release、首页、专题页面、R18 metadata/manifest、实际 PDF 和逐个 HTTP 响应哈希记录。其余图稿与数据的原字节包含在原生下载的离线包中；该包由完整专项 ZIP 保存。

## 下一处接续

等待同一正式运行的 verify-live 终态；成功后下载并核对 R18 live 附件和完整 job 日志，保存终态 run/jobs/artifacts，核对正式站原生下载与当前公开字节，写入上级 `verified-state.json`，更新接续说明并 commit、push。失败时保留原结果并针对失败修复，不把 build 成功写成正式验收通过。

后续鸟瞰制作接口见上级 [next-stage.md](../next-stage.md)，地面唯一输入仍是 `research/homepage-plan-r18/plan.json`。本归档没有改变研究几何或证据等级。
