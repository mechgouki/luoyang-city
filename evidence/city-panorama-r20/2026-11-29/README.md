# R20 淡彩鸟瞰交付证据

当前状态：PR #94 已通过完整构建与浏览器验收并合并。正式 main `de21a7daf7df7eecb625f4c7c7f2ff194368a7c5` 的生产运行 [46259280753](https://github.com/mechgouki/luoyang-city/actions/runs/46259280753) 正在执行；正式站终态待补录。

## 已完成的图稿与下载

R19 的全城无材质体量图、核心区放大对照和两页正式 PDF 已重新交付；R20 的全城淡彩、核心区淡彩对照和两页 A3 PDF 已交付。新入口与实际文件哈希见 `delivery-files.json`。

R20 沿用全部 237 项地面图元、230 个绘制部件和四个正式视窗相机。11 项材料实际映射、3 项只保留材料卡；朱色、石材、白土和屋面的适用范围逐部件记录。新增 24 项公开资源，1,106 项前驱资源按原字节保护。图稿提交 `13268bb`，网页实现提交 `a3ab51e`。

## PR 验收档案

[PR #94](https://github.com/mechgouki/luoyang-city/pull/94) 的 [run 46257769996](https://github.com/mechgouki/luoyang-city/actions/runs/46257769996) completed / success。分支 head 为 `a3ab51edd5e25d88ebfa419cb2a25e9d904e961d`；实际 PR 构建提交为 `05d0f355abb3fffaa34c1d4186af201d612a8234`。PR 内 deploy / verify-live 按规则跳过，不能把它们算作生产验收。

`pr-46257769996/` 保存完整 run/jobs/artifacts 元数据、3,761 行构建日志、focused artifact 原始 ZIP、下载完整性记录、专项／浏览器报告和11张截图。原始包4,699,945字节、31成员，SHA-256 `39d96d0e7ccae9629f397111d26a1b5dcb01544217aee914fdc249b9d822517a` 与 GitHub artifact digest 一致；ZIP包含全部15份真实原生下载。

桌面7组检查、13项下载、6张截图；手机6组检查、2项下载、5张截图，两端报告passed且无JavaScript错误。下载离线包18成员逐项一致；下载PDF两页，实际渲染与已审源图逐像素一致。

`local/` 保存50项新旧专项检查与本地增量出版记录。其临时源标识`ec84c8e`只用于本地实施检查，不作为正式main发布证据。

## 接续

完成生产验收并补入终态与长期原始包后，再从 `next-stage.md` 接续已有建筑的有据深化；Issue #52保持打开。
