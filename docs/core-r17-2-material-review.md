# R17.2 核心区材料应用复核

日期：2026-11-29（北京时间）。范围：当前本地生成成果的材料范围与视觉表达，不涉及正式站或发布验收。

## 结论

**本地材料应用复核通过，未发现必须修复的材料范围问题。** 已目视检查 `temple-detail.png`、`tinted.png`、`massing.png`，并独立解析对应 SVG 的 `data-material-id`、`data-part`、对象、几何和楼层属性，与材料登记逐项比对。另核对 `plan.svg` 的地下地基表达及场景的院地显示参数。未重跑全站测试，也未把他人报告的测试结果计作本次独立运行。

## 实际绑定结果

完整淡彩场景 `tinted.svg` 的实际材料集合与登记的 11 项 `rendered` 完全相等；3 项 `card_only` 均没有图面绑定。所有绑定部位均落在该材料登记的 `rendering.parts` 内。体量图保留相同的材料追溯属性，但使用中性体量色，并不展示全部材料色。细图 SVG 保留整个场景再裁切，所以节点计数不能当作细图画框中实际可见的构件数量。

| 核查项 | 实际观察 |
| --- | --- |
| 塔座石包台壁 | 4 个 `plinth-side` 均绑定 `mat-stone-plinth`，归属 `r11-yongning-YN11-TOWER-PLINTH`；仅作用于地上台壁 |
| 塔座台面 | 1 个 `plinth-top` 绑定 `mat-unknown-neutral`；与侧壁材料分开，不以灰色证明白石或白灰铺装 |
| 塔初层朱色 | 4 个 `wall` 均归属塔第 1 层；没有朱色 `body-top`、`plinth-top`、屋面或上层墙面 |
| 塔上层与顶盖 | 第 2—9 层 32 个立面使用未定上层色；各层几何顶盖为未知中性占位，不能当历史顶面涂料 |
| 西墙白土 | 2 个墙面及对应描边，仅为西墙南、北两段；其余五段寺墙的土色仍明确为显示假设 |
| 地下地基 | `plan.svg` 中大框保留 `published_foundation_outline`，`fill=none`、虚线；没有石材绑定或地上台壁 |
| 院地与图纸底色 | `new_paving_polygon=false`、`white_court_paving_inferred=false`、`paper_background_is_not_ground_material=true`；底色不表示全院白灰铺装 |
| 仅材料卡 | 局部白灰地、太极抹面、寺门彩饰均无绘图节点；缺口分别是范围几何、目标时相对应、纹样与部位边界 |

登记依据：[材料 JSON](../research/core-r17/materials.json)、[材料 CSV](../research/core-r17/materials.csv)、[材料范围说明](core-r17-evidence.md)。绘图追溯：[淡彩 SVG](../research/core-r17/tinted.svg)、[寺院细图 SVG](../research/core-r17/temple-detail.svg)、[平面 SVG](../research/core-r17/plan.svg)、[显示参数](../research/core-r17/display-parameters.json)。

## 视觉限制

- 石包台壁在寺院细图中可辨，在核心区全景中缩为窄条；应借细图及对象卡审查，不能据屏幕像素量取历史台高。
- 塔初层红色与灰黑屋面、上层未定色可区分；初层全高红色仍是由残存约 0.4 米墙体记录延伸的条件显示，不是完整涂层高度实测。
- 院内留白是图纸背景；寺墙的浅色、土色与未定台面色均须连同材料说明阅读，不能仅凭外观推定历史原色。
- 未绘门楼彩画及太极抹面不表示历史上没有彩饰；低彩度是本次显示条件。体量、屋顶和高度的既有条件性没有因材质绑定而升级为考古定论。

## 本次复核文件指纹

以下 SHA-256 对应本次实际读取的文件字节；后续重新生成若改变文件，应以新的指纹另记复核。

| 文件（`research/core-r17/`） | SHA-256 |
| --- | --- |
| `materials.json` | `37c12b8ef9e13b883326aa5893656e36e1a626730596cf1dd048052bf6c1238f` |
| `materials.csv` | `9160ef3217bf907b2d3bb40ac9fe92d9a728951990345844048874ce84ddb9f4` |
| `evidence-contract.json` | `89114b5588c0c8ac3c1b843863b23ff2372370c7c31be87f4091af78de7504d0` |
| `scene.json` | `cc3c0d24e8d7e72c7a3ee6ece9fd4d0b16bef7ceae32d52670373c437aa05b9a` |
| `display-parameters.json` | `d30d09f1a9f417484081322136b66172bd0f06f735d2238462c8d00c06754dea` |
| `camera.json` | `c8be5106acf99baef2aac562bb8dbac226262979a92ff7826cca1b4c77b0bc4f` |
| `temple-detail.svg` | `2f35ab50d6814674eafd20d2d86840642e17bbb20cb01f5b820cda7b21dbf064` |
| `temple-detail.png` | `94b9947ceb73e0f0d717ab800e83f6e1a49ed58c28c16f776aef8e0063ee5a31` |
| `tinted.svg` | `71ec69904936cbdc0abf606ebeaa756e204763d76600a550c7995d8c32589d27` |
| `tinted.png` | `47ddb7c51a65070b3ad1722a25e949f8b10739e9bd8a669ce17f90b876d935ef` |
| `massing.svg` | `570d85eeb84bf7ed563bbb5c99b3d6e1b7f34ce12947285d8752696bac2202f9` |
| `massing.png` | `9cc128a8b104d117f2b3a50d30c6971c455e7bb3bfdd7f4c9f3ad372389ed44b` |
| `plan.svg` | `ed0a26084cfbb4be888bfaf6fc8397864e9a28ef36cacda74e5a0c52e1464027` |
| `plan.png` | `dd84e59ea4fe764c90a972ea042dbab80b72213c3385cf0f3a1d4f46cdff4e9b` |

本次仅新增本复核记录，没有修改图稿、模型或材料登记，没有执行 commit、push 或部署。
