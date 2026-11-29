#!/usr/bin/env python3
"""R21: source road/water evidence in the frozen R20 city views.

This is an evidence/display continuation, not a new survey. The immutable
237-feature ground and all four formal cameras remain byte-for-byte sourced
from R18/R20. Five archived Yongning lines join the core reading windows.
"""
from __future__ import annotations
import argparse
import copy
import hashlib
import io
import json
import re
import shutil
import unicodedata
import xml.etree.ElementTree as ET
from collections import Counter
from pathlib import Path
import city_massing_r19_scene as r19

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "research/roads-water-r21"
PREVIOUS = ROOT / "research/city-panorama-r20"
VERSION = "roads-water-r21.1"
BASELINE = "de21a7daf7df7eecb625f4c7c7f2ff194368a7c5"
DATE = "2026-11-30"
SVG = "http://www.w3.org/2000/svg"
ET.register_namespace("", SVG)
ROAD, WATER, INK, MID, PAPER = "#98733f", "#327c8c", "#243b35", "#5c7067", "#fffdf8"
ROADS = ["geo-tongtuo-avenue", "geo-tongtuo-cross-street", "geo-road-east-west-south",
         "geo-road-east-west-middle", "geo-road-east-west-north", "geo-road-north-south-east",
         "geo-road-north-south-mid-east", "geo-road-north-south-west"]
ADDED = ["r11-yongning-YN11-ROAD-JINYANG-W", "r11-yongning-YN11-ROAD-JINYANG-E",
         "r11-yongning-YN11-DITCH-E-W", "r11-yongning-YN11-DITCH-E-E",
         "r11-yongning-YN11-ROAD-LANE-E"]
DITCHES = [x for x in ADDED if "DITCH" in x]
OUTPUTS = ["city-water-roads.svg", "city-water-roads.png", "core-water-roads.svg", "core-water-roads.png",
           "luoyang-roads-water-r21-atlas.pdf", "study.json", "camera.json", "source-audit.json", "gaps.json"]
SOURCES = ["research/homepage-plan-r18/plan.json", "research/city-panorama-r20/scene.json",
           "research/city-panorama-r20/camera.json", "research/city-panorama-r20/city-panorama.svg",
           "research/city-panorama-r20/core-panorama.svg", "research/roads-r62/catalog.json",
           "research/prosperity-v4/hydro-roads-anchor-p46.json",
           "research/city-plan-r11/yongning-published-plan.json",
           "research/city-plan-r11/palace-2013-published-plan.json",
           "research/roads-water-r21/renderer-audit.json",
           "research/roads-water-r21/road-acquisition-audit.json",
           "research/roads-water-r21/water-acquisition-audit.json",
           "tools/roads_water_r21_scene.py"]


def read(path):
    return json.loads(Path(path).read_text(encoding="utf-8"))


def dump(path, value):
    Path(path).write_text(json.dumps(value, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")


def digest(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def source_audit():
    return {
        "schema": "luoyang-roads-water-r21-source-audit-v1", "version": VERSION,
        "checked_at_beijing": DATE, "baseline_commit": BASELINE,
        "new_primary_geometric_sources_obtained": 0,
        "method": "既有证据去重后检查原图身份、分期、共同图框与实际显示；本轮原页复读不计新增发现。",
        "sources": [
            {"id": "SOURCE06A", "title": "汉魏洛阳城遗址保护管理规划（2012）图06a",
             "url": "https://whc.unesco.org/uploads/nominations/1442.pdf#page=3457",
             "locator": "PDF第3457页；沿用R11/R18来源折线与转换",
             "status": "retained_previously_verified_source_geometry",
             "findings": ["八项地下道路图示保留原始多段折线，R21统一道路专色。"],
             "limits": ["概略遗存线不是完整道路边界；线宽不表示路宽。",
                        "原图断笔不自动等于古路在该处中断；也不得跨断笔补线。",
                        "相同图框不增加独立现场定位精度。"]},
            {"id": "DPM2025-HK-P61-F2R", "title": "杭侃《〈洛阳伽蓝记〉慧嶷故事四论》图二右图",
             "url": "https://img.dpm.org.cn/Uploads/file/2026/03/03/1772531673ogEopWUYs218985.pdf",
             "locator": "《故宫博物院院刊》2025年第11期，印页061／PDF第9页；重刊1996年永宁寺报告第7页总平面",
             "status": "previously_traced_primary_page_reopened_and_visually_checked_in_r21",
             "findings": ["本轮实际查看该原页；来源图可辨津阳门大道、寺东水沟及坊间道路。",
                          "沿用三条道路边线、两条水沟边线的既有坐标；把五项纳入三个既有核心阅读窗。",
                          "纠正R19/R20水沟中文点划线未被识别而显示为实线的问题。"],
             "limits": ["候选绑定、真北与现场共同控制未独立验证。",
                        "仅有图示段；东侧坊间路只有一条边，不能镜像生成另一边。",
                        "水沟双线不作实测净宽；不自动填水面或外接阳渠。",
                        "遗址516—534年使用期与目标516—528年相交；各线没有逐年独立分期。"]},
            {"id": "NARA2012-WEST", "title": "钱国祥：宫城西侧汉晋河渠与北魏改造资料",
             "url": "https://www.kuba.co.jp/nabunken1020/img/nabunken20121020.pdf",
             "locator": "2012年国际学术报告集，相关章节印页22—31，重点印页30；既有water-468审计",
             "status": "retained_prior_phase_audit_not_new_discovery",
             "findings": ["宫西大型早期河渠与北魏道路、砖砌暗渠必须分期表达。"],
             "limits": ["局部发掘不能推出整条宫西渠在北魏同时废弃。",
                        "早期宽大渠槽不能直接作为516—528年明渠画入。",
                        "暗渠的局部断面量值不能据此延伸完整线路。"]},
            {"id": "NARA2013-PALACE", "title": "奈良文化财研究所2013宫城合作调查图",
             "url": "https://repository.nabunken.go.jp/dspace/bitstream/11177/6157/1/BA67898227_2013_052_053.pdf",
             "locator": "图69及既有palace-2013-published-plan.json",
             "status": "retained_independent_source_frame",
             "findings": ["24项独立比较图形继续作为独立资料；其中五项为道路带。"],
             "limits": ["SW5是调查位置点，不是水池中心或新水道测线。",
                        "独立图框未完成共同控制与目标时相验证，继续不进入默认全景。"]},
            {"id": "GEOMORPH2024", "title": "尹玲玲、罗丽娟：从地质背景看汉魏隋唐时期洛阳盆地的河道变迁",
             "url": "https://www.lsdlyj.com.cn/EN/abstract/article/2096-6822/56666",
             "locator": "《历史地理研究》2024年第44卷第1期，第1—16页；DOI 10.20166/j.issn.2096-6822.L20230083",
             "status": "retained_prior_regional_geomorphology_evidence",
             "findings": ["区域构造与河道迁移资料用于校核历史河流走廊和时相范围。"],
             "limits": ["宽时段地貌示意不提供516—528年精确河岸、逐段断面或常年水面。",
                        "现代洛河参考线继续从目标年代水面中排除。"]},
            {"id": "WUHOUCI1973-ENTRY", "title": "成都武侯祠博物馆：1973《汉魏洛阳城初步勘查》及平面实测图附件入口",
             "url": "https://www.wuhouci.net.cn/ycdc_list_Detail?id=665250624719294464",
             "locator": "报告详情与图片详情665250625642041344；2026-11-30实际访问",
             "status": "new_official_entry_found_attachments_404_original_not_obtained",
             "findings": ["新核到官方附件链；报告页可读，但所链PDF与实测图图片均返回404。"],
             "limits": ["不标记原图已读；不从目录或OCR量取道路端点。",
                        "仅是资料取得状态的新增，不是测绘证据新增。"]},
            {"id": "HXKG2011001003", "title": "汉魏洛阳城东阳渠、鸿池陂考古勘察简报",
             "url": "https://www.ncpssd.org/Literature/articleinfo?id=HXKG2011001003&type=journalArticle&langType=1",
             "locator": "《华夏考古》2011年第1期，第20—25页；优先核22—23页及全部原图",
             "status": "original_six_pages_and_complete_figures_not_obtained",
             "findings": ["本轮定向追索仍未取得六页原刊；后出引文不能替代原图核验。"],
             "limits": ["图例、比例尺、钻探点、北魏使用层位和可配准控制点尚待原刊。",
                        "东阳渠—鸿池陂不能因此升级成精确同层岸线。"]}
        ],
        "acquisition_audit_refs": ["road-acquisition-audit.json", "water-acquisition-audit.json"],
        "renderer_audit_ref": "renderer-audit.json",
        "deferred_source": "2022年渠系报告继续遵从既有延期安排；本轮未追索、未向用户索取。",
        "new_field_coordinates": 0, "new_shoreline_geometries": 0, "confidence_upgrades": 0}


def make_gaps():
    rows = [
        ("G01", "洛水古槽—南垣—宣阳门—永桥", "needs_joint_survey_and_phase",
         "文献方向和距离关系已经归档，南墙、古岸与桥头尚未形成同一尺度和同一时相的独立联测。2020年的内城南部道路发掘不等于南墙已定位。",
         "取得南部原始探沟总平面、孔位与剖面分期；把桥头、岸线与城墙关系分别验证后，再评估共同控制。"),
        ("G02", "东阳渠—鸿池陂—城东排水", "needs_2011_original_figures",
         "2011简报原图、图例与断面未到手；北魏使用及后续阶段不能混成一套常年水面。",
         "优先取得2011年第1期20—25页完整原刊，核22—23页、残存池岸、毁坏区和东侧出水位置；保留与外部图框的区别。"),
        ("G03", "外郭御道末端与过水节点", "needs_1993_original_complete_plan",
         "1993报告完整602—608页仍缺。门内、门外及同一路段的文献记录存在重叠，84记录不能视为84条独立街道。",
         "取得完整原图和末测点、图例、年代注记；逐门建立道路末测点—水工—桥头的证据表，不由门中心补桥。"),
        ("G04", "宫城西侧道路与暗渠", "phase_separation_required",
         "汉晋宽渠与北魏改造已有局部分期证据；相邻区段的功能和改造范围不能整体外推。",
         "从公开局部平剖面继续核对北魏道路、暗渠及旧渠填积的直接关系；另列早期残留、北魏使用、范围未定三类。"),
        ("G05", "永宁寺东沟—城内干渠接口", "local_lines_ready_global_connection_unverified",
         "两条水沟图线已具同源候选坐标，本轮准确纳入核心图；沟宽、水深、流向及与阳渠的连接仍无直接定位依据。",
         "继续查寺东沟原始剖面、出入口和地层；遇到有完整来源的连接证据后，单独建立候选方案和误差范围。"),
        ("G06", "华林园诸池与地下水工", "relational_evidence_only",
         "池名、容纳关系及石窦联系已入索引；目前候选点不能推出池岸，SW5调查点不能代替池位。",
         "先取得完整池界、入出水口、石窦位置和年代的同图证据；未具备前保持关系入口。"),
        ("G07", "坊内道路与跨图框接续", "local_plans_not_georegistered",
         "白马寺、宫内道路等已有局部宽度与关系，缺能接入当前母图的共同控制；分期也不统一。",
         "在原始局部图框复核测点、指北针和对照物；满足同一对象控制后才评估接入，禁止按理想方格补齐。")]
    return {"schema": "luoyang-roads-water-r21-gaps-v1", "version": VERSION,
            "goal": "逐步完成道路、河流和水系复原，再用于首页鸟瞰改进",
            "completion_status": "partial_evidence_integration_not_complete_reconstruction",
            "gaps": [{"id": i, "title": t, "status": s, "detail": d, "next_step": n} for i, t, s, d, n in rows],
            "completion_criteria": ["对象身份去重和门内外路段区分", "目标时相及使用状态有依据",
                                    "线路或边界具可追溯原图与控制", "道路—桥梁—渠沟接口逐项验证",
                                    "未知部位在图面与说明中保持可辨"]}


def make_study(scene, hashes):
    features = scene["source_geometry_features"]
    index = {f["id"]: f for f in features}
    roads = read(ROOT / "research/roads-r62/catalog.json")["records"]
    waters = read(ROOT / "research/prosperity-v4/hydro-roads-anchor-p46.json")["water_features"]
    rr = []
    for number, r in enumerate(roads):
        fid = r.get("source_feature_id")
        matched = index.get(fid)
        rr.append({"id": r["id"], "name": r["name"], "record_kind": r.get("record_kind"),
                   "source_group": r.get("source_group"), "source_refs": r.get("source_refs", []),
                   "source_record": {"path": "research/roads-r62/catalog.json", "pointer": f"/records/{number}"},
                   "source_feature_id": fid, "matched_feature_ids": [fid] if matched else [],
                   "geometry_status": "source_frame_trace_already_in_city" if matched else "no_direct_common_frame_line_binding",
                   "renderer_permission": "existing_source_line_only_preserve_breaks" if matched else "evidence_card_only_no_new_line",
                   "native_geometry_refs": [{k: g[k] for k in ["source_path", "json_pointer", "frame_id", "kind", "scope"] if k in g} for g in r.get("geometry_refs", [])],
                   "period": r.get("period"), "target_phase_independently_verified": False,
                   "water_constraint_ids": [q["id"] for q in r.get("water_constraints", [])],
                   "water_constraints": r.get("water_constraints", []),
                   "overlap_ids": r.get("overlap_ids", []), "identity_notes": r.get("identity_notes", []),
                   "missing_evidence": r.get("missing_evidence", ""),
                   "display_note": "按已存源图笔段显示；图示线宽不是实测路宽。" if matched else "记录仍可在原始局部图框或文献表查阅；未取得共同母图直接线绑定，不据名称或距离补线。"})
    wr = []
    for number, w in enumerate(waters):
        entity = w.get("existing_entity_id")
        candidates = [f["id"] for f in features if entity and entity in f.get("entity_ids", []) and f["geometry"]["type"] == "Point"]
        modern = w["kind"] == "modern_reference"
        contextual = {"W26": "composite_landmark_reference", "W27": "associated_temple_reference"}.get(w["id"])
        wr.append({**copy.deepcopy(w),
                   "display_name": "土山、鱼池旧迹" if w["id"] == "W26" else w["name"],
                   "source_record": {"path": "research/prosperity-v4/hydro-roads-anchor-p46.json", "pointer": f"/water_features/{number}"},
                   "source_refs": w.get("source_ids", []), "matched_candidate_point_ids": candidates,
                   "geometry_status": contextual or ("modern_reference_excluded" if modern else "candidate_point_only" if candidates else "no_target_phase_common_frame_water_line"),
                   "renderer_permission": "related_landmark_point_only_no_water_location" if contextual else "exclude_from_historic_water" if modern else "existing_candidate_point_only_no_water_surface" if candidates else "evidence_card_only_no_water_line",
                   "candidate_point_position_unique": False,
                   "display_note": "相关寺域候选点；三池位置未定，寺点不作池中心。" if w["id"] == "W27" else "土山、鱼池复合旧迹参照；池位与水况未定，不是独立鱼池点。" if w["id"] == "W26" else "现代参考线不能用作北魏水面。" if modern else "水名或局部水道的关系候选点，位置不唯一；不能生成岸线、池面或流向。" if candidates else "关系证据保留；本轮没有可新增的古河岸、池界或全程渠线。"})
    return {"schema": "luoyang-roads-water-r21-study-v1", "version": VERSION, "research_version": VERSION,
            "title": "北魏洛阳道路与水系：证据接入鸟瞰", "target_years": [516, 528], "research_date": DATE,
            "baseline_commit": BASELINE, "frame": copy.deepcopy(scene["frame"]), "frame_id": scene["frame_id"],
            "source_inputs_sha256": hashes, "source_geometry_features": copy.deepcopy(features),
            "core_geometry_ids": sorted(set(scene["core_geometry_ids"] + ADDED)),
            "original_core_geometry_ids": scene["core_geometry_ids"], "added_core_geometry_ids": ADDED,
            "highlight_feature_ids": ROADS + ADDED,
            "summary": {"road_evidence_records": len(rr), "water_index_records": len(wr), "inherited_source_features": len(features),
                        "source_road_line_features_highlighted": len(ROADS), "core_features_before": len(scene["core_geometry_ids"]),
                        "core_features_after": len(set(scene["core_geometry_ids"] + ADDED)), "added_core_road_edges": 3,
                        "added_core_ditch_edges": 2, "water_line_styles_restored": 2, "inherited_surface_meshes": len(scene["surface_meshes"]),
                        "formal_camera_views": 4, "new_historical_coordinates": 0, "new_water_polygons": 0, "confidence_upgrades": 0,
                        "road_direct_common_frame_bindings": sum(bool(x["matched_feature_ids"]) for x in rr),
                        "counting_note": "84是证据记录，34是水系索引，均不是已完整复原的独立道路或水体数量。五项接入核心的线已经存在于237项母图中。"},
            "road_records": rr, "water_records": wr,
            "local_plan_line_records": [{"feature_id": fid, "name": index[fid]["label"], "role": index[fid]["geometry_role"],
                                         "source_refs": index[fid]["source_refs"], "source_legend": index[fid].get("source_legend"),
                                         "renderer_permission": "source_trace_only_no_extension_or_surface",
                                         "field_registration_verified": False, "target_phase_independently_verified": False,
                                         "not_identity_merged_with": ["T16", "road_jinyang"] if "JINYANG" in fid else [],
                                         "limits": index[fid]["limits"]} for fid in ADDED],
            "display_changes": ["八项既有源图道路统一专色，保留每一原有笔段。",
                                "三个核心阅读窗各增加五项既有寺外路沟边线，34项成为39项。",
                                "寺东两条水沟线恢复7,3,1,3来源点划线；三条道路边线也按来源点划线表达。",
                                "增加证据图例、局部标注与缺口清单；建筑、相机与共同布局不变。"],
            "invariants": {"source_geometry_unchanged": True, "source_feature_count": 237,
                           "camera_bytes_equal_to_r20": True, "per_object_transforms": False,
                           "surface_meshes_unchanged": True, "materials_unchanged": True,
                           "modern_river_hidden": True, "palace2013_default_hidden": True,
                           "existing_homepage_artwork_preserved": True},
            "limitations": ["这是来源证据层的接入和显示修正，尚未完成全城道路与水面复原。",
                            "坐标沿用已有来源图框及候选绑定，不是新增考古测点。",
                            "缺失段不补直线；水点不长成水面；各类位置假设不因着色升级。",
                            "蓝色仅表示水沟图线的图例颜色；不表示已知水深、流量、坡降或常年通水。",
                            "土色纸面不是古代地形或院地铺装；体量Z继续是显示单位。"],
            "publication_views": [
                {"id": "city", "title": "全城道路与水系证据鸟瞰", "description": "原R20全城布局及核心阅读窗；突出八项源图道路与可显示的局部路沟。", "svg": "city-water-roads.svg", "png": "city-water-roads.png"},
                {"id": "core", "title": "核心区路沟与平面对照", "description": "原相机与原比例；左正射、右鸟瞰均纳入五项永宁寺外道路／水沟图线。", "svg": "core-water-roads.svg", "png": "core-water-roads.png"}],
            "sources": ["source-audit.json", "renderer-audit.json", "road-acquisition-audit.json", "water-acquisition-audit.json"],
            "camera_ref": "camera.json", "gaps_ref": "gaps.json", "review_ref": "review.json"}


def add_source_line(ground, feature, view):
    fid, geom = feature["id"], feature["geometry"]
    fg = r19.el(ground, "g", data_feature_id=fid, data_source_role=feature["geometry_role"],
                data_geometry_sha256=feature["geometry_sha256"], data_default_visible="true",
                data_placement_status=feature["placement_status"], data_added_to_core_in=VERSION)
    r19.el(fg, "title").text = feature["label"] + " · 既有来源图线；候选绑定；未独立分期"
    for i, path in enumerate(r19.paths(geom)):
        xyz = [[x, y, 0] for x, y in path]
        pp = [r19.project(view, p) for p in xyz]
        r19.el(fg, "polyline", points=r19.point_string(pp), fill="none", stroke=WATER if fid in DITCHES else ROAD,
               stroke_width="1.35" if fid in DITCHES else "1.8", stroke_dasharray="7,3,1,3",
               stroke_linejoin="round", stroke_linecap="butt", data_feature_id=fid,
               data_projection_view=view["id"], data_world_vertices=json.dumps(xyz, separators=(",", ":")),
               data_part="source-geometry", data_source_role=feature["geometry_role"], data_path_index=i,
               data_geometry_sha256=feature["geometry_sha256"], data_display_role="source-trace-diagram-ink-not-material")


def plates(scene, camera):
    index = {f["id"]: f for f in scene["source_geometry_features"]}
    views = {v["id"]: v for v in camera["views"]}
    roots = {}
    replacements = {
        "全城淡彩鸟瞰": "全城道路与水系证据鸟瞰",
        "同源布局 / 局部材料 / 低饱和显示": "道路专色 / 水沟图线 / 缺口留白",
        "全城布局与淡彩体量": "全城源图道路与原有体量",
        "全城指取景覆盖；现有上部体量集中在核心区。": "八项源图道路逐段显示；分段原样保留，线宽不表示古代路宽。",
        "核心区同向放大": "核心区路沟接入",
        "与左图同一地面、同一方向，仅统一放大。": "五项既有路沟加入；相机与原地面不变。",
        "材料应用与平面对照见图 02。": "五项局部路沟与原图身份见图 02。",
        "核心区淡彩与平面对照": "核心区道路、水沟与平面对照",
        "同一组原始地面 · 左：正射参考 · 右：同向淡彩体量": "永宁寺外三条路边、两条沟边接入 · 原始坐标、原比例与原相机",
        "15 个对象组 / 34 项核心地面": "15 个对象组 / 39 项核心地面",
        "同向淡彩体量": "同向路沟证据与淡彩体量",
        "沿用 R19 体量与相机；材料逐项承接 R17 的适用范围。": "沿用原体量与四个相机；五项路沟坐标来自既有共同母图。",
        "灰瓦、初层朱色与台壁分项表达": "新增显示五项源图线；不新增定位",
        "布局与视角": "道路与水沟",
        "原 ID、地面与体量逐项保持一致。": "褐色为源图道路；蓝色为水沟图示边线。",
        "四个既有视窗的相机参数原样沿用。": "点划线恢复来源线型；不填沟面、不推流向。",
        "屋面 · 墙身 · 基座": "原布局与原相机",
        "材料表分项绑定；Z 仍为显示单位。": "237 项母图与 230 个体量表面原样保留。",
        "西墙白土与塔座石侧壁分别着色。": "核心阅读集合 34 → 39；没有移动建筑。",
        "颜色、阴影不表示实测古高或历史原色。": "候选绑定和各线分期没有因接入而升级。",
        "R19 布局、体量与相机不变 · 材料分项适用 · 淡彩与明暗为显示参数": "原世界坐标、相机、体量与材料保持不变 · 路沟线是证据图示，不是完整复原"}
    for old, new in [("city-panorama.svg", "city-water-roads.svg"), ("core-panorama.svg", "core-water-roads.svg")]:
        root = ET.parse(PREVIOUS / old).getroot()
        for node in root.iter():
            if node.text:
                node.text = replacements.get(node.text, node.text)
                node.text = node.text.replace("R20  /", "R21 · 图").replace("city-panorama-r20.1", VERSION).replace("2026.11.29", "2026.11.30")
                if node.tag.endswith("desc"):
                    node.text = "R21道路水系证据层；保留R20全部地面坐标、相机、体量与材料。核心增加五项既有路沟线，恢复来源点划线。未复原完整古河岸。"
            fid = node.get("data-feature-id")
            if node.get("data-part") != "source-geometry" or fid not in ROADS + ADDED:
                continue
            node.set("stroke", WATER if fid in DITCHES else ROAD)
            node.set("fill", "none")
            node.set("stroke-width", "1.35" if fid in DITCHES else "2.6" if fid in ROADS else "1.8")
            node.set("data-display-role", "source-trace-diagram-ink-not-material")
            if fid in ADDED:
                node.set("stroke-dasharray", "7,3,1,3")
                node.set("stroke-linecap", "butt")
        for view in camera["views"]:
            if view["svg_file"] != old or view["id"] == "city":
                continue
            group = next(n for n in root.iter() if n.get("id") == view["id"])
            ground = next(n for n in group if n.get("data-layer") == "source-ground")
            for fid in ADDED:
                add_source_line(ground, index[fid], view)
        if old == "core-panorama.svg":
            r19.leader(root, views["core-plan"], index[ADDED[0]], "津阳门大道图示段", "两侧源图线；不等于门外全程御道", (-80, -105), size=23)
            r19.leader(root, views["core-plan"], index[DITCHES[0]], "寺东水沟与坊间路", "两条沟边 + 一条路边；未补另一侧", (425, 160), size=23)
            r19.leader(root, views["core-axon"], index[DITCHES[0]], "寺东水沟 · 点划线", "图示段；未外接城内干渠", (160, 145), size=23)
            r19.el(root, "line", x1=90, y1=1805, x2=175, y2=1805, stroke=ROAD, stroke_width=3)
            r19.el(root, "line", x1=220, y1=1805, x2=305, y2=1805, stroke=WATER, stroke_width=2, stroke_dasharray="7,3,1,3")
        else:
            r19.el(root, "rect", x=85, y=1780, width=2125, height=180, fill=PAPER, data_annotation="r21-road-water-legend")
            r19.el(root, "line", x1=100, y1=1830, x2=175, y2=1830, stroke=ROAD, stroke_width=3)
            r19.text(root, 195, 1838, "源图道路：8 项，原有笔段", 26, MID)
            r19.el(root, "line", x1=950, y1=1830, x2=1030, y2=1830, stroke=WATER, stroke_width=2, stroke_dasharray="7,3,1,3")
            r19.text(root, 1050, 1838, "水沟边线：2 条，恢复点划线", 26, MID)
            r19.text(root, 100, 1900, "蓝线只表示来源图中的水沟；全城河道、池岸与桥头的缺口仍保留。", 27, MID)
            r19.text(root, 100, 1942, "图面间距与笔画粗细均不作为实测沟宽、道路宽度或通水状态。", 24, MID)
        roots[new] = root
    return roots


def wrap(value, max_units):
    result, line, width = [], "", 0
    for char in re.findall(r"[A-Za-z0-9_]+(?:[./-][A-Za-z0-9_]+)*|.", str(value), flags=re.S):
        if char == "\n":
            result.append(line); line, width = "", 0; continue
        unit = sum(1 if unicodedata.east_asian_width(c) in "WF" else .55 for c in char)
        if width + unit > max_units and char not in "，。；：！？、）》」』】":
            result.append(line); line, width = "", 0
        line += char; width += unit
    if line:
        result.append(line)
    return result


def report_page(number, title, subtitle):
    root = ET.Element(f"{{{SVG}}}svg", {"width": "1600", "height": "1050", "viewBox": "0 0 1600 1050"})
    r19.el(root, "rect", width=1600, height=1050, fill=PAPER)
    r19.text(root, 70, 60, "历史研究项目  /  北魏洛阳 516—528", 19, MID)
    r19.text(root, 1530, 60, f"R21 · {number:02d}", 19, MID, text_anchor="end")
    r19.text(root, 70, 125, title, 40, INK)
    r19.text(root, 70, 171, subtitle, 22, MID)
    r19.el(root, "line", x1=70, y1=198, x2=1530, y2=198, stroke="#cfdbcf")
    r19.el(root, "line", x1=70, y1=986, x2=1530, y2=986, stroke="#cfdbcf")
    r19.text(root, 70, 1020, VERSION + "  ·  " + DATE + "  ·  新增考古定位 0 / 新增古水面 0", 17, MID)
    r19.text(root, 1530, 1020, "来源、分期与显示资格分开记录", 17, MID, text_anchor="end")
    return root


def paragraph(root, x, y, value, width=60, size=23, leading=37, fill=INK):
    for line in wrap(value, width):
        r19.text(root, x, y, line, size, fill)
        y += leading
    return y


def block(root, y, heading, body, *, width=60):
    r19.text(root, 70, y, heading, 28, INK)
    return paragraph(root, 70, y + 42, body, width=width, size=23, fill=MID) + 30


def report_pages(study, gaps):
    roots = []
    root = report_page(1, "道路、水系进入鸟瞰：本轮完成了什么", "从已有证据到实际画面；不把未取得的原图计作复原成果")
    y = block(root, 245, "五项旧图线进入核心放大图", "津阳门大道两条边线、寺东水沟两条边线、寺东坊间路一条边线，均已存在于共同母图。本轮将其加入原有三个核心视窗，显示集合由34项成为39项，保持原始坐标与相机。")
    y = block(root, y, "修复水沟线型，统一全城道路识别", "核对实际SVG发现：R18识别中文点划线，R19/R20却只识别英文dash，使水沟成为实线。本轮恢复点划线、采用水沟专色，并统一突出八项源图道路；保留原始多段笔迹，不连补缺口。")
    y = block(root, y, "118条记录逐项核定显示资格", "84条道路证据记录、34条水系索引与共同母图逐项交叉核对。它们包含重复身份、门内外分段、局部图框和现代参照，不能相加成118条已定位线路。完整逐项记录见study.json与专题页。")
    block(root, y, "全城复原仍未完成", "河道古岸、南垣—宣阳门—永桥、东阳渠—鸿池陂及园池连接仍需原始测图和分期。当前成果是可审查的图面改进，不是把这些缺口画成完整水网。")
    roots.append(root)
    root = report_page(4, "五条局部图线的身份与绘制边界", "来源：杭侃2025图二右图／PDF第9页，重刊1996永宁寺报告总平面")
    y = 249
    for i, row in enumerate(study["local_plan_line_records"], 1):
        r19.text(root, 70, y, f"0{i}  {row['name']}", 27, WATER if "DITCH" in row["feature_id"] else ROAD)
        r19.text(root, 70, y + 31, row["feature_id"], 17, MID)
        y += 81
    y = block(root, 676, "统一绑定的限制继续有效", "塔座来源图符只是向共同母图候选绑定；同一物理中心、外部真北和现场控制没有独立验证。津阳门大道的寺西局部图线，不自动合并为T16／road_jinyang所指的门外御道全线。")
    paragraph(root, 70, y, "两条沟边不等于实测净宽；一条坊路边不能镜像出另一边。原页没有证明沟的外部连接、流向与各线在516—528年的逐年同层状态。", size=23, fill=MID)
    roots.append(root)
    root = report_page(5, "道路记录：先区分证据身份，再谈连成路网", "84条为记录数；8项是当前共同母图可直接对应的来源道路折线")
    groups = Counter(r["id"][0] for r in study["road_records"])
    labels = {"R": "内城源图主路", "O": "外郭道路", "X": "发掘补充", "T": "文献路段", "P": "宫内道路", "F": "坊路", "G": "门道", "B": "桥梁"}
    r19.text(root, 70, 245, " / ".join(f"{labels[k]} {groups[k]}" for k in "ROXTPFGB"), 21, MID)
    y = 310
    for row in study["road_records"][:8]:
        r19.text(root, 70, y, row["id"], 21, ROAD)
        r19.text(root, 150, y, row["name"], 22, INK)
        r19.text(root, 680, y, row["source_feature_id"], 19, MID)
        y += 51
    block(root, 774, "其余记录的去向", "其余76条仍在文献表、局部图框或候选节点中查阅。没有source_feature_id的直接线绑定，不等于没有研究过或没有考古证据；它表示当前尚不能直接生成全城图中的新线。")
    roots.append(root)
    for page, subset in [(6, study["water_records"][:17]), (7, study["water_records"][17:])]:
        root = report_page(page, "水系索引与当前显示资格", "候选点仅作关系参照，位置不唯一；永宁寺局部沟线另列于第4页")
        y = 236
        for row in subset:
            status = "相关寺域点；三池位置未定" if row["id"] == "W27" else "复合旧迹参照；池位未定" if row["id"] == "W26" else "现代参照，排除" if row["geometry_status"] == "modern_reference_excluded" else "关系候选点；不得生成池岸" if row["matched_candidate_point_ids"] else "关系／局部证据；无共同水线"
            r19.text(root, 70, y, row["id"], 18, WATER)
            r19.text(root, 148, y, row["display_name"], 20, INK)
            r19.text(root, 900, y, status, 19, MID)
            r19.el(root, "line", x1=70, y1=y+14, x2=1530, y2=y+14, stroke="#e5e9df")
            y += 42
        roots.append(root)
    root = report_page(8, "完成水陆复原所需的七个接口", "优先解决可改变几何与连接的材料，避免重复堆积相同综述")
    y = 244
    for row in gaps["gaps"]:
        r19.text(root, 70, y, row["id"] + "  " + row["title"], 24, INK)
        y = paragraph(root, 70, y + 34, row["next_step"], width=68, size=19, leading=28, fill=MID) + 23
    roots.append(root)
    root = report_page(9, "来源复读、资料追索与结果边界", "本轮新增原始定位材料为0；完成原页复核、官方附件失效核验与显示缺陷核验")
    y = block(root, 245, "永宁寺原页已实际复读", "已查看故宫博物院发布PDF第9页／印页061，核对图二右图的道路、水沟、比例尺及图版出处。沿用项目既有描线；不把复读当作新发现。")
    y = block(root, y, "1973、1993、2020道路资料", "新找到成都武侯祠博物馆的1973报告与平面实测图官方附件入口，两附件均404。1993完整602—608页和2020南部大道统一联测图仍未取得。没有因此增加端点、桥头、岸线或量距。")
    y = block(root, y, "2011东阳渠、鸿池陂资料", "2011简报20—25页的完整原刊仍未取得。新旧文献中心入口、本刊站及研究机构站均没有提供本次可核读的原图。后出引文只能确定查阅目标，不能用于读取新坐标。")
    block(root, y, "保留既有分期与延期安排", "2012宫西渠、2013宫城合作调查和2024地貌研究已是项目旧证据，不列为新增。宫西早期宽渠不直接画入北魏；2022渠系报告继续延期。完整URL、访问结果与原始数据路径见随附审计JSON。")
    roots.append(root)
    root = report_page(10, "主要来源与原件查阅位置", "以下原件与既有资料按来源身份引用；访问失败不表示原图已经取得")
    y = 240
    for row in source_audit()["sources"]:
        r19.text(root, 70, y, row["title"], 21, INK)
        paragraph(root, 70, y + 29, row["locator"], width=88, size=16, leading=23, fill=MID)
        r19.text(root, 70, y + 73, row["url"], 13, WATER)
        y += 103
    roots.append(root)
    return roots


def generate(output):
    import cairosvg
    from pypdf import PdfReader, PdfWriter
    output.mkdir(parents=True, exist_ok=True)
    scene, camera = read(PREVIOUS / "scene.json"), read(PREVIOUS / "camera.json")
    hashes = {p: digest(ROOT / p) for p in SOURCES}
    study, audit, gaps = make_study(scene, hashes), source_audit(), make_gaps()
    roots = plates(scene, camera)
    for name, root in roots.items():
        data = ET.tostring(root, encoding="utf-8", xml_declaration=True)
        (output / name).write_bytes(data)
        cairosvg.svg2png(bytestring=data, write_to=str(output / name.replace(".svg", ".png")))
    shutil.copyfile(PREVIOUS / "camera.json", output / "camera.json")
    for name, value in [("study.json", study), ("source-audit.json", audit), ("gaps.json", gaps)]:
        dump(output / name, value)
    report = report_pages(study, gaps)
    ordered = [report[0], roots["city-water-roads.svg"], roots["core-water-roads.svg"]] + report[1:]
    writer = PdfWriter()
    for page in ordered:
        data = ET.tostring(page, encoding="utf-8")
        pdf = cairosvg.svg2pdf(bytestring=data, output_width=1190.551181 * 96 / 72,
                              output_height=841.889764 * 96 / 72)
        writer.add_page(PdfReader(io.BytesIO(pdf)).pages[0])
    writer.add_metadata({"/Title": "北魏洛阳道路与水系证据接入图册 R21", "/Author": "历史研究项目",
                         "/Subject": "516—528年工作时层；来源路沟接入；完整复原仍有明确缺口"})
    with (output / "luoyang-roads-water-r21-atlas.pdf").open("wb") as stream:
        writer.write(stream)
    review = {"schema": "luoyang-roads-water-r21-review-v1", "version": VERSION,
              "baseline_commit": BASELINE, "source_inputs_sha256": hashes,
              "output_sha256": {name: digest(output / name) for name in OUTPUTS},
              "visual_review": {"status": "pending_actual_png_and_pdf_render_review", "reviewed_outputs": [], "pdf_pages_reviewed": 0},
              "pdf_pages": len(ordered), "historical_coordinates_added": 0, "world_geometry_changed": False,
              "camera_bytes_equal_to_r20": digest(output / "camera.json") == digest(PREVIOUS / "camera.json"),
              "next_stage": "Independent geometry check, visual review, publication and live acceptance."}
    dump(output / "review.json", review)
    print(json.dumps({"output": str(output), "version": VERSION, "summary": study["summary"],
                      "pdf_pages": len(ordered), "visual_review": "pending"}, ensure_ascii=False))


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--output", type=Path, default=OUT)
    generate(parser.parse_args().output)
