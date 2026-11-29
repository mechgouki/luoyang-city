# 下一阶段接续：同源全城鸟瞰体量图

本页只规定后续制作接口，不记录生产验收结果，也不表示鸟瞰已经生成。

## 接续基准与唯一地面输入

从已合并到 `main` 的 R18 提交 `ec84c8e9f2fda56c4fd07d27eca2a461d083482d` 接续。开工先 fetch、检查远端 `main` 与工作区；若已有后续提交，在保留这些修改的最新 `main` 上开研究分支，不回退、不强推。R18 图稿检查点为 `09b810b1394f9bcab5c61f5123ec8fc2760a7f1b`。

| 输入 | 读取接口与用途 |
| --- | --- |
| [R18 共同布局](../../../research/homepage-plan-r18/plan.json) | `frame` 与 `features` 是唯一地面几何；保留全部 237 项原 ID、角色、可见性及坐标。`coverage` 保留 339 项目录，不据目录数量生成建筑。 |
| [R18 显示约定](../../../research/homepage-plan-r18/view-contract.json) | `presentation_contract` 规定未定项与隐藏层；`publication_views` 提供既有全城／核心取景范围。不能从 SVG 屏幕像素反推或重摆地面。 |
| [R17 场景](../../../research/core-r17/scene.json) | 用 `objects[].id` 对接 R18 `core_objects[].id`；用 `r11_geometry_ids`、`model_parts[].geometry_id` 回指 R18 `features[].id`。其 34 项 `source_geometry_features` 只作一致性对照，不成为第二套可编辑地面。 |
| [R17 相机](../../../research/core-r17/camera.json)与[显示参数](../../../research/core-r17/display-parameters.json) | 读取相机方向、`objects[].model_parts` 对应的 `models`、条件墙面与高度假定，另存新阶段参数；不改写 R17 原文件。 |

R18 原始 `plan.json` SHA-256：`1b28a29f0220d7d9e6253d79f39209f4c38cef57c2e697aa3130c0aa307a20b7`。这是来源文件检查点；公开发布副本如含发布元数据，应分别记录其哈希。

## 第一项可见交付

先交**同源全城无材质体量图＋核心区放大对照**，附同一地面的正射参考。全城保留来源线、候选点和未定范围；上部只接入 R17 已声明的 7 个条件模型及条件墙面。图中必须区分来源基址、尺度片与显示体量；“全城”指取景覆盖全城，不表示全城建筑均已获得体量。

1. 新建独立生成器和阶段目录，读取上述 JSON；逐 ID 核对 34 项核心几何与 R18 完全一致。现有 `tools/core_r17_scene.py` 的 `Drawing`、`screen_transform` 可作接口参考，但其 `build()` 会重新读取 R11 并写入 R17，不能直接当作本阶段生成入口。
2. 以 R17 轴测方向 `azimuth_deg=15`、`elevation_deg=35` 为初始阅读角度。为全城重新计算统一取景，核心放大沿用同一方向；每个视窗只允许统一比例与平移，不逐栋调整位置、大小或高度以迁就画面。
3. 在新阶段 `camera.json` 保存 `ground_frame_id`、方向、原始投影矩阵、世界取景范围、画布、统一比例和平移；在新 `display-parameters.json` 保存各模型层数、层高、收分、屋顶及墙面显示值。继续明确 `xy_unit=source_frame_metre`、`z_unit=display_unit_not_metre`，不得将 R17 显示高度解释为米制古高。新 `scene.json` 记录输入路径／哈希、原 ID 映射和上述参数文件引用。
4. 输出全城与核心 SVG／PNG，实际目检标签、遮挡及完整取景；验证源几何未变、未定位点未挤出、隐藏层仍隐藏。提交图稿、参数、检查结果与下一接续点后即 commit、push。网页接入与正式发布随后遵守仓库 `AGENTS.md` 门禁。

## 必须保留的未定项

太极东堂、西堂及寺北门没有可接入占地；寺东门仅为来源标点；三号宫门只保留残部。不得镜像补齐、以候选点生成矩形院落、连续复制普通街坊，或将尺度片当成已恢复的殿身。缺失墙段、古岸线和完整古地形继续未定；来源框不是已验证的实地共同控制。R12 冻结变换、R17 既有参数及 R18 地面源文件均保留原样。

本阶段体量通过后，再用相同地面与已归档相机深化淡彩鸟瞰；颜色、材料范围及高度依据分别记录，不通过上色改变证据等级。
