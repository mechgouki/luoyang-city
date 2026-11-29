# R19 之后：沿用同一布局深化鸟瞰

本记录是接续说明，不表示鸟瞰深化已经开始。用户本轮先要全城无材质体量图与核心区放大对照；当前交付图稿作为后续依据。

本阶段正式源码起点为 `main` 的 `db18dec6f8b9f8b04c3f9a0f1fec321cc84b60a0`，对应 [生产运行 46248097518](https://github.com/mechgouki/luoyang-city/actions/runs/46248097518)。完整验收状态见同目录 [README](README.md) 与 [status.json](status.json)；下一轮仍先检查远端是否已有更新。

## 直接打开

- 全城图稿：`research/city-massing-r19/city-massing.svg` / `.png`。
- 核心对照：`research/city-massing-r19/core-comparison.svg` / `.png`。
- 两页合订：`research/city-massing-r19/city-massing-r19-atlas.pdf`。
- 实际场景：`research/city-massing-r19/scene.json`。
- 相机与视窗：`research/city-massing-r19/camera.json`。
- 显示参数：`research/city-massing-r19/display-parameters.json`。
- 来源／审图：`research/city-massing-r19/sources.json`、`review.json`；独立审查见 `docs/city-massing-r19-scene-review.md`。

## 不重新摆放的共同地面

R18 `research/homepage-plan-r18/plan.json` 仍是唯一地面输入，SHA-256 为 `1b28a29f0220d7d9e6253d79f39209f4c38cef57c2e697aa3130c0aa307a20b7`。完整保留 237 个图元、339 条目录、34 项核心地面和 15 个核心对象的身份与关系。25 项原隐藏图元不能因后续画面需要变为已复原建筑。共同框架是 `r11-xian1980-source-local-aeqd`，尚未取得全城实地测量配准意义。

R19 的地面和上部绘制部件均带可验证顶点。三个轴测窗口复用同一组 230 个世界空间部件（188 个多边形与 42 条折线），只改变整视窗比例和平移；正射窗口展示原地面。后续从 15° 方位／35° 仰角这一已归档方向起步。若整幅取景需要相机调整，另记相机参数并重新核验；不能逐栋搬移、拉伸或改高来迁就构图。

## 下一项可见成果

在共同场景上深化淡彩鸟瞰全景，并保留本次无材质图作为对照。先处理整体景别、核心轴线与遮挡，再根据已存在的依据区分屋面、墙身和基座的表现。材料适用范围、文本说明和显示选择分别记录，不能让表面颜色暗示已经解决的建筑史结论。

太极主殿与佛殿仍有占位性质；二号门仍是尺度框，三号宫门仍是残部。太极东西堂和寺北门缺占地，寺东门只有点，地下塔基不能挤出为塔身。7 道条件墙面沿原中心线，缺段保留。既有层数不证明层高、屋顶形制或结构做法；Z 继续是显示单位，不能从图中量取米制古高。

全城空白区域和候选点仍可作为空间范围参考，普通街坊、古河岸和古地形须另有依据后才进入场景。现代地表不能直接替代北魏地面。毁后场景依既定路线后置。

## 接续执行方式

先读本次正式运行和证据索引，确认远端 `main`、生产提交与未合并修改，再开展下一阶段。研究源图与网页版本分别记录；每阶段仍先形成可审图稿、commit／push，并写清接续点。发布依现有 `build → deploy → verify-live` 链；保持 47 条现有 build 和 47 条 live 浏览器命令及其参数，新增阶段以可逆层接入。完整通过并保存实际下载、浏览器截图与 HTTPS 核验的长期副本后，才报告上线验收完成。

长期接续 Issue 为 #52，保持打开；新增最终交接评论记录源码、运行、归档分支和下一阶段输入。
