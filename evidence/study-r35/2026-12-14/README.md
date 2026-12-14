# 北魏盛时洛阳　R35.1 与 R35.2 验收档案

2026-12-14　全城二维空间校核 1.0 · 建筑图谱 1.0 · 网站 study-r35.2

[首页](https://mechgouki.github.io/luoyang-city/)　[空间叠合](https://mechgouki.github.io/luoyang-city/study-r35/index.html#map)　[图谱](https://mechgouki.github.io/luoyang-city/study-r35/index.html#types/taiji)　[永宁寺木塔](https://mechgouki.github.io/luoyang-city/study-r35/index.html#types/tower)　[图册](https://mechgouki.github.io/luoyang-city/study-r35/atlas.pdf)　[离线包](https://mechgouki.github.io/luoyang-city/study-r35/offline.zip)

[PR #115](https://github.com/mechgouki/luoyang-city/pull/115)　[合并前复核](https://github.com/mechgouki/luoyang-city/actions/runs/49216223669)　[正式发布](https://github.com/mechgouki/luoyang-city/actions/runs/49218886621)　[源代码](https://github.com/mechgouki/luoyang-city/tree/4a107777debfb8a09d7c4c3192a7398a19c462d0/research/study-r35)

- 上一版为 99bc5ab624ab10b186b0a3dd3285bac8ece8b275。修正后研究分支为 2d8d76c7f5a1b91e3284aebcb3f59b18d160350f。正式站提交为 4a107777debfb8a09d7c4c3192a7398a19c462d0。
- 构建、发布、正式验收均成功。校验时间为 2026-12-14T05:42:07Z。正式站 build-info.json 确认上述源提交，共 1578 项 HTTPS 资源通过 SHA-256 复核。专题含封存内容共 37 项。
- 桌面与手机各 17 个入口、46 张截图，浏览器无页面错误。每端切换两幅画和透视底稿，检查缩放、底图浓度、隐藏图层、深链接、全部 13 图与 6 项下载或资源。原首页两种分辨率均保留。
- review 保留首次审查的截图与记录。首次通过自动检查后，人工发现宫寺近景漏出寺南门读点。第二版放宽宫寺与洛水取景，补入标注边界检查。pr 是修改后 PR 的实际测试，build 是正式提交构建，live 是生产站。PR 的 source_commit 记录 Actions 测试的合并快照，与分支提交区分。
- 每阶段保留两端浏览器原始报告和本专题的截图。comparison.json 对照 R34 正式站，列出交互状态影响的旧截图及新资源与交付底稿的哈希对照。前版与新版 R33.8 总览的局部差别仅涉及青阳门道标签的强调状态，见 review/crop.png。首页入口新增链接，原画文件未换。
- live/live-http.json 是正式 HTTPS 全量报告，live/study.json 单列本次资源。actions.json 给出原 Actions 包的 ID、摘要及正式任务状态。SHA256SUMS 覆盖本目录除自身之外的所有文件。本分支仅留验收材料，不触发主站二次发布。

## 正式站公开下载摘要

| 文件 | 字节 | SHA-256 |
|---|---:|---|
| [index.html](https://mechgouki.github.io/luoyang-city/study-r35/index.html) | 239392 | 1bb0c591c852ae6fc051d25b47491a3108dbdbc8df3b29c611fa3032088ff79d |
| [atlas.pdf](https://mechgouki.github.io/luoyang-city/study-r35/atlas.pdf) | 9157605 | 056155fa28f5cbd6f6b147514660fdc2b89ebbdf7cab9e01db851e28988303cb |
| [offline.zip](https://mechgouki.github.io/luoyang-city/study-r35/offline.zip) | 15911879 | 3117c5ba39c6b34df2107e84aa001ee26c47003a0d3eaa9c1477d5f440398f94 |
| [data/QGIS.zip](https://mechgouki.github.io/luoyang-city/study-r35/data/QGIS.zip) | 1034821 | 44317fb3dae5fcdb008bfb17f9154a72b4561c14d6e10b4acc581e7342b6e21f |
| [data/residuals.csv](https://mechgouki.github.io/luoyang-city/study-r35/data/residuals.csv) | 4141 | 0604d1de9f135bc91dda900a0b97c655f85110b1b6d1bf968c2b152f4c33d469 |
| [data/registration.svg](https://mechgouki.github.io/luoyang-city/study-r35/data/registration.svg) | 188081 | e0f9e40af32f601a1e8c79b8b8885a42ae8ff3b1c3198522a6b73dfb08acbf10 |
| [ref/view.png](https://mechgouki.github.io/luoyang-city/study-r35/ref/view.png) | 3225832 | 4042b3240d027c7181f37a3fca1a12bd048204f551ce2de85602c3c4ff1b02ab |
| [ref/home.webp](https://mechgouki.github.io/luoyang-city/study-r35/ref/home.webp) | 842832 | 482a9932a0422d11b90ebfedc59c56e6cf7dc90e85f78774cc6f45045c6515b5 |
| [draw/tower.svg](https://mechgouki.github.io/luoyang-city/study-r35/draw/tower.svg) | 792713 | 52d76c32b148b7a5cd4fa7cdcef1889e8952ee44d59fed36d180278dd6c1346b |

## 研究边界

母框未增实测控制点。三种配准均显示第三稿夸大了殿门纵距。内城南部、桥头、洛水边缘及寺门开口仍保留不确定性，未将投影位移写回地理坐标。匿名屋舍与植被不赋新地名。九层和九檐各自编号，塔高只依候选方案。图谱没有替换首页全景。
