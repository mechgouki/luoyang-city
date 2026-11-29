# R20 PR #94 CI 证据独立复核

日期：2026-11-29（北京时间）。复核者：`verify_massing_layout`。本记录整理已经完成的只读复核；没有重跑本地测试、修改图稿或执行发布。范围仅限本次 PR 构建证据，不替代随后 main 的生产验收。

## 结论

**独立复核通过，未发现合并阻塞。** 已核对 focused 原始证据包、全部保留下载和截图哈希，实际查看桌面与手机 opening／core 四张截图，并对原生下载 PDF 重新渲染。文件、报告、离线 manifest 和审阅图稿相互对应。

## 运行与提交身份

| 项目 | 实际记录 |
| --- | --- |
| PR | [#94](https://github.com/mechgouki/luoyang-city/pull/94) |
| Actions | [46257769996](https://github.com/mechgouki/luoyang-city/actions/runs/46257769996)，`completed / success` |
| build job | `141330233303`，`completed / success` |
| PR 分支 head | `a3ab51edd5e25d88ebfa419cb2a25e9d904e961d`，来自 run/jobs/artifacts 原始记录 |
| PR 测试合并树 | `05d0f355abb3fffaa34c1d4186af201d612a8234`，来自桌面／手机报告、出版核验、下载 manifest 与 PDF 元数据 |

分支 head 与 PR 测试合并树具有不同用途。图稿下载和浏览器证据绑定的是上述测试合并树，不应写成分支 head，也不能作为随后正式 main 已通过验收的证明。

## 原始包完整性

`city-panorama-r20-build-evidence.zip` 实际大小为 **4,699,945 字节**，包含 **31 个成员**，没有重复名称。独立计算的 SHA-256 与 `artifacts.json` 中 GitHub artifact digest 完全一致：

`39d96d0e7ccae9629f397111d26a1b5dcb01544217aee914fdc249b9d822517a`

`extracted/` 下的全部 31 个文件均与原 ZIP 成员逐字节相同。核对的是实际文件，不以解压成功或报告状态代替完整性验证。

## 截图与界面

桌面报告为 **7 组检查通过**，手机报告为 **6 组检查通过**，两者 `errors` 均为空，summary 为 passed。桌面视窗 1440 × 960，手机视窗 390 × 844。

全部 **11 张截图**的实际 SHA-256 均与各自报告匹配。本次实际打开以下四张新截图：

- `desktop-opening.png`
- `desktop-core-panorama.png`
- `mobile-opening.png`
- `mobile-core-panorama.png`

入口标题、视图切换与缩放控件显示正常，没有横向溢出、文字重叠或缺图。核心平面与淡彩对照完整。手机适合画幅模式下图版较小，放大阅读由已通过的浏览器交互检查覆盖；本次没有重新执行浏览器操作。

## 原生下载与离线 manifest

实际保留 **15 份原生下载**：桌面 13 份、手机 2 份。逐份读取真实文件，确认长度、SHA-256 与 `retained_downloads` 和 `downloads` 两处记录一致。

| 下载范围 | 实际核查 |
| --- | --- |
| 桌面 13 份 | 两组 SVG／PNG、PDF、scene、camera、display-parameters、material-application、composition-review、sources、review 与离线 ZIP 全部齐全 |
| 手机 2 份 | 核心区 SVG、PNG 完整，逐字节等于相应桌面文件 |
| 非 ZIP 下载 | 共 14 份，每份均逐字节等于下载 ZIP 中对应文件，且 SHA-256 与 manifest 一致 |
| ZIP 本身 | 与桌面保留下载记录的长度及 SHA-256 一致 |
| ZIP 内容 | 18 个成员，无重复名称；17 项内容加 1 项 manifest；成员集合精确相符，17 项内容哈希全部通过 |
| 版本绑定 | 桌面、手机、出版核验、manifest 与 PDF 均绑定 `05d0f355abb3fffaa34c1d4186af201d612a8234` |

实际下载离线 ZIP 的 SHA-256：

`0fa8445d386070ac8c69778d3aff8d05f79d5503c203ac9a11453f44147ea40c`

CI 报告另记录了实际下载 ZIP 的本地打开、两图加载、视图／缩放操作与无脚本阅读通过。本次独立复核检查其保留文件和报告，未把报告中的操作冒称为本次重新执行。

## 原生下载 PDF

实际下载 PDF 为 **两页 A3 横版**。两页页面尺寸及实际内容流与已审研究源 PDF 相同，元数据写入正确的 PR 测试合并树。

对这份真实下载文件另用 Poppler 以 90 dpi 渲染两页；渲染结果与之前实际查看的研究源 PDF 两页图像 **逐像素完全相同**，没有由 CI 盖署或下载引入字体、图面、裁切或页面变化。

实际下载 PDF 的 SHA-256：

`49d3b5d68de4deaaeed0d9c66d53db8bf9edb205037befb4ea3f3cbffc0af070`

该哈希属于盖署本次 PR 测试合并树后的下载 PDF，不与研究源 PDF 或随后生产提交的 PDF 哈希混写。

## 接续边界

本次 PR 证据已经满足合并前复核要求。随后须将正式 main 的 build、deploy、verify-live、公开资源、真实下载与永久证据绑定到正式提交；PR 的本地服务地址和本次文件哈希不自动证明生产站状态。
