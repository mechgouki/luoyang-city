# 北魏盛时洛阳 · QGIS 工作图

请把整个压缩包解到同一文件夹，用 QGIS 3.40 打开 Luoyang.qgz。工程以相对路径引用 Luoyang.gpkg。建议安装思源黑体或 Noto Sans CJK SC。图层可在副本上编辑。布局管理器附一幅 A1 工作底图。定稿的图例、取舍与四幅分图以同版 plan.pdf 和 plan.svg 为准。

- 自定义局部等距方位投影沿用西安 1980 来源图椭球，横轴向东，纵轴向北，单位为图面米。原点及投影参数见 frame.json。原数据已投影，不要再指定经纬度坐标系。未作 WGS84 转换，未增加实测控制点。
- source 的 14 个图源参照点中，11 个通过 linked 关联目录。candidate 的 135 个空心点沿用文献题签位置。标签自动避让，缩放时显示数量会变化。不要把题签作遗址中心。old_signs 是单独封存的 148 条旧题签，默认隐藏。
- catalogue 是完整 339 条非空间目录，以 uid 为主键。relations 保留 302 条关系，linked 按“甲 | 乙”记录两端。各层可用 uid 回查原图号，name 为原名，caption 为短签，period、limits、source、url 分列年代、局限与出处。
- 197 笔路水资料分层保存。marks 与 notes 为单点门符和异图题签。对照线、尺度片与旧签默认关闭。breaks 按 D01-A、D01-B 等保留 24 对断口端点，严禁将同号端点自动连线。实体面只表示原图构件。
- 工作图以检查资料为目的。断口、岸线和来源图轮廓按原图保留。水面晕色、正图名称共签、局部放大和装饰线只用于出版。

底本见 https://mechgouki.github.io/luoyang-city/plan-r338/index.html ，正式图见 https://mechgouki.github.io/luoyang-city/plan-r339/index.html 。
