# R20 正式页面实际操作记录

日期：2026-11-29（北京时间）。本记录来自主代理在真实正式站上的浏览器操作，不以DOM脚本模拟点击。

## 观察到的发布身份

首页显示“已核对在线发布 · de21a7d”；R20专题页显示完整发布来源 `de21a7daf7df7eecb625f4c7c7f2ff194368a7c5`。R19与R17回查页也显示同一正式发布来源。

## 实际执行与结果

1. 从 `https://mechgouki.github.io/luoyang-city/` 的“查看淡彩全景 →”进入 R20；首页仍可见 R18平面与R19白模入口。
2. 页面实际进入 `https://mechgouki.github.io/luoyang-city/luoyang-city-panorama-r20.html#view=city`，全城标签已选中，显示100%。
3. 点击核心区标签，再点击放大，实际URL变为 `https://mechgouki.github.io/luoyang-city/luoyang-city-panorama-r20.html#view=core&zoom=150`，核心标签已选中，PNG/SVG下载目标同步转为core-panorama。
4. 实际刷新页面，仍为核心区150%。
5. 点击“对照 R19 无材质图 →”，进入 `https://mechgouki.github.io/luoyang-city/luoyang-city-massing-r19.html#view=core`；返回恢复R20核心150%。
6. 点击“永宁寺九层塔”依据链接，进入 `https://mechgouki.github.io/luoyang-city/luoyang-core-r17.html#view=plan&object=r17-yongning-tower`；页面实际显示已选择塔与塔座，九层/地下基础/地上塔座及材料限制均可读。
7. 返回R20，点击适合画幅并切回全城，恢复100%；保留最终全城页面供用户查看。

## 留存与边界

最终页面：`https://mechgouki.github.io/luoyang-city/luoyang-city-panorama-r20.html#view=city`。

本次主代理实际操作验证入口、选中态、150%刷新恢复、白模对照往返与对象回查。桌面/手机实际截图、原生下载和无脚本检查由本轮固定浏览器CI分别记录；本记录不把上述操作冒充额外原生下载测试。
