# R17.2 材料界面截图复核

复核日期：2026-11-29。范围：桌面／手机材料表，以及已选中永宁寺塔的淡彩工作台，仅判断文字、分类与布局是否可用。

## 图像来源与复核边界

本次查看的是 PR 91 的实际 CI 产物，来源提交为 **`e54e0a213d5da6a92a3fb0a178b7f2e1483e42d0`**。随附报告记录的预览地址是 `http://127.0.0.1:34909/luoyang-city/`。这些是 **PR 构建预览截图，不是合并后正式站截图**；本记录不证明部署完成，也不替代正式站验收。

原始解压目录：`/workspace/scratch/1c9fdef1d177/r17-2-pr-acceptance/extracted/core-r17-browser/`。下表链接指向本证据目录保存的副本，已逐一核对副本与所查看文件的 SHA-256 一致。

实际目视查看了四张不同图像：桌面和手机的 `materials`、`selected-tower`。同设备的 `tinted-workbench` 与 `selected-tower` 文件逐字节相同，因此不将其计为另一个独立视觉状态。只读检查了随附报告及表格的 CSS／DOM；未启动浏览器，未重跑测试。

## 结论

**本范围未发现必须修复的文字重叠、状态误标或页面整体溢出。** 桌面材料表的三列可同时阅读；手机默认截图显示表格左侧，完整范围与证据列需要在表格容器内横向滚动。截图未覆盖滚动后的状态，不能据此声称全部列在手机首屏同时可见，也不能将容器内滚动误判为文字被永久裁切。

| 检查对象 | 实际观察 | 结论与限制 |
| --- | --- | --- |
| 桌面材料表 | 14 行均在截图中；材料名称、色号、状态、支持范围、本图应用及证据限制分栏清楚。朱色行的约 0.4 米残存墙皮与全高条件延伸说明、石材行的仅台壁限制、未知色行的塔台面占位说明可读。 | 无严重重叠或截断。色号被标为显示参数，未包装为考古测色。 |
| 手机材料表 | 材料名称会自然换行，状态标签保持完整。14 行中可逐项辨认 11 个“图中已表达”和 3 个“仅保留证据卡”。第二列右侧超出默认可视区域，第三列在画外。 | 分类可辨。此截图不能证明手机全部范围文字无需滚动即可阅读。 |
| 三项仅证据卡 | 初层局部白灰硬面、寺门局部彩饰提示、太极殿组局部抹面记录均有“仅保留证据卡”文字及虚线边框；其余 11 行为“图中已表达”。桌面各行解释了范围、纹样或目标时相未定。 | 状态区分不只依赖色块。没有把未绘制写成古代不存在相应装修。页面按行表达分类，没有另设“11／3”合计数。 |
| 桌面淡彩工作台／选中塔 | 图面与右侧对象证据面板分栏；当前塔对象按钮有选中状态，塔证据标题清楚。来源支持内容中的石材仅绑定地上台壁、台面使用未知中性色等说明可读。 | 无明显覆盖。右侧证据较长，截图只覆盖面板上部；不能称为整张证据卡的全部截图。 |
| 手机淡彩工作台／选中塔 | 证据面板移至图下，对象按钮自然换行；塔标题、来源支持、本版表达、仍然不能确定、关联材料与来源链接顺次排列。朱色残皮约 0.4 米和首层全高着色的限制完整显示。 | 无严重溢出或遮挡。总览图缩小后图内小字不能替代详细阅读；本检查只确认下方 HTML 证据文字可读，不据手机总览判断台壁等细部颜色。 |

### 手机表格横向滚动的判定依据

`web/core-r17.css` 将 `.table-scroll` 设为 `overflow:auto`，在 760 像素以下将表格设为 `min-width:650px`。`web/core-r17.html` 的表格容器为带 `tabindex="0"` 的 region，并有“材料依据表，可横向滚动”的可访问名称。截屏中的截断发生在该容器右边界；其余正文、标题与下载按钮正常适应窄屏。

随附 `mobile-report.json` 的布局记录为 `document_width = client_width = inner_width = 390`，与容器内横向滚动、页面本身不扩宽的解释一致。桌面对应值均为 1440。报告中的材料截图检查确认了行数及状态；本次没有把这条检查扩写为已重新进行手机手势滚动测试。基于上述 DOM／CSS 和现有布局记录，未发现文字仅被裁切且无法触达的依据。

## 图像校验值

尺寸为截图本身的像素尺寸；桌面浏览器视口为 1440 × 960，手机视口为 390 × 844。材料区与工作台是元素截图，因此宽度小于视口，长表高度可超过视口。

| 文件 | 像素尺寸 | SHA-256 |
| --- | --- | --- |
| [desktop-materials.png](pr/extracted/core-r17-browser/desktop-materials.png) | 1368 × 2524 | `975c2b33d8480581af256256a8a6cff8a0169dd6ceb996db7716885cb5a1cf95` |
| [mobile-materials.png](pr/extracted/core-r17-browser/mobile-materials.png) | 358 × 3572 | `de8105c5d3039a270d176babe99f84c9099fc5db7930c05f6bcc4d35987eb339` |
| [desktop-selected-tower.png](pr/extracted/core-r17-browser/desktop-selected-tower.png) | 1368 × 902 | `ce343f7f5140dd8af592f124528a4ed35f00efa772e7badcf2f9ef0eb0baf795` |
| [mobile-selected-tower.png](pr/extracted/core-r17-browser/mobile-selected-tower.png) | 358 × 2010 | `06d2d301055b47a381acf596d1d7681981aa055d82dad8627da8e7ae19c2ffb4` |
| [desktop-tinted-workbench.png](pr/extracted/core-r17-browser/desktop-tinted-workbench.png) | 1368 × 902 | `ce343f7f5140dd8af592f124528a4ed35f00efa772e7badcf2f9ef0eb0baf795` |
| [mobile-tinted-workbench.png](pr/extracted/core-r17-browser/mobile-tinted-workbench.png) | 358 × 2010 | `06d2d301055b47a381acf596d1d7681981aa055d82dad8627da8e7ae19c2ffb4` |

追溯报告：[desktop-report.json](pr/extracted/core-r17-browser/desktop-report.json)、[mobile-report.json](pr/extracted/core-r17-browser/mobile-report.json)、[summary.json](pr/extracted/core-r17-browser/summary.json)。这些报告属于原 CI 运行，本记录仅补充上述针对性目视判断。
