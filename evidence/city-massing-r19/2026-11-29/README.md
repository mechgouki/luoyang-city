# R19 交付证据

当前状态：**PR 已验收；main build、deploy、HTTPS 和 root 实际页面操作已通过，完整 live 浏览器批次待完成。**

| 项目 | 记录 |
| --- | --- |
| 图稿提交 | `d5b2290be07a9c182b5ee26f23417e5e2bd72c26` |
| 网页实现提交 | `14b3976dbef4d74825629942c32dcda36af09d02` |
| PR | [#93](https://github.com/mechgouki/luoyang-city/pull/93)，已合并 |
| PR run | [46246491195](https://github.com/mechgouki/luoyang-city/actions/runs/46246491195)，build 成功 |
| PR 合并测试树 | `744e5f2fd69494775fc46b8af8af2f174e1fb4cc` |
| 正式 main 提交 | `db18dec6f8b9f8b04c3f9a0f1fec321cc84b60a0` |
| 生产 run | [46248097518](https://github.com/mechgouki/luoyang-city/actions/runs/46248097518)，完整 live 浏览器批次运行中 |

## 已保存

`pr-46246491195/` 保存实际 run/jobs/artifacts 元数据、build 完整日志、focused artifact ZIP、下载完整性记录、专项与浏览器报告、截图及视觉复核。ZIP 保留全部 29 个原始成员，包含实际 SVG/PNG/PDF/JSON/ZIP 下载；`reports/` 和 `screenshots/` 提供便于直接查看的副本。下载哈希与 GitHub artifact digest 一致。

`local/` 为 PR 前本地检查，其发布来源仍是临时前驱构建的 `ec84c8e`。本地报告不代替当前 main 的 CI 或正式 HTTPS 验收。

`browser-gates.json` 保存本版本原样保留的 47 条 build、47 条 live 浏览器命令。`next-stage.md` 说明后续从本版图稿、场景、相机与显示参数接续鸟瞰，保留共同地面及未定内容。

`production-46248097518/` 已保存生产构建的 focused ZIP、build/deploy 日志、实际报告与截图；`root-http/` 保存直接从正式站读取的 build-info、metadata、manifest、release 和 26 项本轮新增／修改资源核验，全部对应 main `db18dec`。`root-browser-review.md` 记录正式站实际入口、切换、150% 刷新恢复与对象回查。`downloads/` 的 PDF 和离线包来自生产构建原生下载，已与正式 HTTPS 哈希逐项对应。

## 当前接续点

继续等待生产 main 的完整 live 浏览器批次，补存最终 jobs/run/artifacts、verify-live 日志、focused live ZIP 与 HTTPS 全站报告，并以 live 原生下载核对直取 PDF／离线包。全部通过后更新本目录终态，在长期接续 Issue #52 追加最终评论，保持 Issue 打开。
