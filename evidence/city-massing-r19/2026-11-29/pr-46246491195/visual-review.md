# PR #93 实际浏览器截图复核

对应 run `46246491195`，build job `141294695118`，PR head `14b3976dbef4d74825629942c32dcda36af09d02`；PR 合并测试树为 `744e5f2fd69494775fc46b8af8af2f174e1fb4cc`。此处是合并前验收，PR 的 deploy 与 verify-live 按规则跳过，不能作为正式站上线证明。

root 实际查看 `desktop-opening.png` 和 `mobile-opening.png`：标题、正文、导航、两视图按钮、放大控件与图稿正常排列，无横向溢出或文字裁切。桌面主图在页面下方继续展开；手机显示完整图版缩略预览，可通过放大控件和完整矢量图细读。

r19_scene 实际查看 `desktop-core-comparison.png`、`mobile-core-comparison.png`、`desktop-homepage-entry.png` 和 `mobile-homepage-entry.png`：核心正射／轴测两栏、图例、页脚与说明完整；桌面与手机入口层级清楚，标题自然换行，按钮与文字没有越界。未发现视觉阻塞。

实际桌面／手机报告均为 passed，JavaScript errors 为空。桌面保存 11 份原生下载（两张 SVG、两张 PNG、PDF、五项 JSON、ZIP），手机保存核心 SVG/PNG 两份；每份均与当次发布清单哈希对应。真实下载 ZIP 已离线打开并完成视图切换与放大检查。

本轮复核没有更改已冻结图稿或网站源码。接续点：合并后检验正式 main 提交的 build、deploy、verify-live，并保留正式 HTTPS、截图与下载证据。
