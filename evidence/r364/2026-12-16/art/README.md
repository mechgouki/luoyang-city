# R36.4 线上七页图册的制版记录

使用发布时的项目文件。网页和 PDF 共用研究文字和两种投影，印刷页首另编取景索引。合订版有封面、卷内导航与两页补图，合订版校验值在上级目录的 deliverables.json。

从相应提交运行仓库构建。将 REPO 指向该工作树的绝对路径，工作目录切换到本目录的一份副本。需要 ImageMagick、Playwright 1.57 / Chromium 143、Noto Sans CJK SC、fontTools 及 PyMuPDF。先输出一份校样以收集所用字符，再生成嵌字版。

```sh
python diagram_exports.py
bash makeframes.sh
python print364.py lo
python tt.py
python print364.py
python pack364.py
```

work 中的六张 SVG 取自网页原始图线，印刷时只裁去视窗外的线段。原画裁切来自 R35.6 的 master.jpg。reduced-lo.pdf 为网站用版，reduced-hi.pdf 为高分辨率版。重新导出时字体文件、PDF 生成时间及压缩器可能不同，正式版本以发布提交内的原件及散列为准。分发的 PDF 已嵌入所需字形。
