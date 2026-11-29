# R18：首页全城平面验收接续点

## 当前已完成

第一阶段图稿 `09b810b1394f9bcab5c61f5123ec8fc2760a7f1b`、第二阶段首页接入 `0f06ed73f7bff2f33e8a2b505af66ec6399a41c1` 及兼容修复 `da8e58dfac879757411f4afccaccaa72eb9ae762` 均已推送。

[PR #92](https://github.com/mechgouki/luoyang-city/pull/92) 的完整构建与浏览器回归已通过，并合并为 `ec84c8e9f2fda56c4fd07d27eca2a461d083482d`。`pr/` 保存本次实际 PR 报告、原下载附件、完整日志、校验清单及修复前失败记录，详见其 README。

## 下一处接续

本检查点仅确认 PR 已通过，正式发布与线上验收仍需完成。继续跟进[正式运行 46242344677](https://github.com/mechgouki/luoyang-city/actions/runs/46242344677)：核对同一 main 提交的 build、deploy、verify-live 全部成功，取回生产 build/live 专项附件、公开 build-info 与真实下载，完成 PDF 审看及档案哈希核验后写入 `verified-state.json`，再在 #52 写最终接续。

后续鸟瞰直接沿用源码 `research/homepage-plan-r18/plan.json` 中的 frame/features 和核心原 ID；高度、相机与上部形制另存。未定位对象、未证墙段和古岸线仍保留未定，新增已证古代坐标为 0。
