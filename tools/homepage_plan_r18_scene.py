#!/usr/bin/env python3
"""R18 homepage plates, derived from the unchanged R11 ground plane.

Colours, line weights, labels and viewports are publication choices. Every
feature is drawn in original world coordinates, inside one uniform viewport
transform. The R17 connection is by source ID, with an identity XY matrix.
"""
from __future__ import annotations

import argparse
import copy
import hashlib
import io
import json
import math
from pathlib import Path
from xml.etree import ElementTree as ET

from city_plan_r11 import build_data
from city_plan_r11_maps import bounds, frame_box, geom_hash, path_data

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "research/homepage-plan-r18"
BASELINE = "664f3423b592389af73f697978bd3a8d39368928"
VERSION = "homepage-plan-r18.1"
NS = "http://www.w3.org/2000/svg"
ET.register_namespace("", NS)
FONT = "Noto Sans CJK SC, sans-serif"
C = {"paper": "#f7f5ee", "ink": "#233f3a", "green": "#42685d",
     "muted": "#768078", "line": "#d9ded4", "core": "#a25e43",
     "candidate": "#9b8258", "scale": "#b27c43", "pale": "#eee7d8"}
CORE_BOUNDS = [-105, -1810, 1035, -175]
IDENTITY = [[1, 0, 0], [0, 1, 0], [0, 0, 1]]
LINK_R11 = "https://mechgouki.github.io/luoyang-city/luoyang-city-plan.html#feature-"
LINK_R17 = "https://mechgouki.github.io/luoyang-city/luoyang-core-r17.html#view=plan&object="


def dump(path, value):
    Path(path).write_text(json.dumps(value, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")


def digest(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def el(parent, tag, **attrs):
    return ET.SubElement(parent, "{" + NS + "}" + tag,
                         {k.replace("_", "-"): str(v) for k, v in attrs.items() if v is not None})


def text(parent, x, y, value, size=24, fill=None, **attrs):
    node = el(parent, "text", x=x, y=y, font_size=size, fill=fill or C["ink"], **attrs)
    node.text = value
    return node


def multiline(parent, x, y, lines, size=22, leading=36, fill=None):
    for i, line in enumerate(lines):
        text(parent, x, y + i * leading, line, size, fill)


def root_svg(width, height, title, subtitle, number):
    r = ET.Element("{" + NS + "}svg", {"width": str(width), "height": str(height),
                   "viewBox": f"0 0 {width} {height}", "font-family": FONT,
                   "role": "img", "aria-label": title,
                   "data-coordinate-frame": "r11-xian1980-source-local-aeqd"})
    el(r, "title").text = title
    el(r, "desc").text = ("全城与核心区共用R11来源框地面坐标。局部轮廓含候选接入，"
                           "文献候选仅以点号表达；未定建筑和水岸不补形。")
    el(r, "rect", x=0, y=0, width=width, height=height, fill=C["paper"])
    text(r, 80, 62, "北魏洛阳  /  516—528  /  盛时复原", 22, C["muted"], letter_spacing=3)
    text(r, 78, 130, title, 54, font_weight=600)
    text(r, 80, 177, subtitle, 24, C["muted"])
    text(r, width-80, 64, f"R18.1  ·  图稿 {number}", 20, C["muted"], text_anchor="end")
    el(r, "path", d=f"M80 211H{width-80}", stroke=C["line"], stroke_width=2)
    return r


def viewport_record(identifier, wanted, rect):
    x, y, w, h = rect
    box = frame_box(wanted, w, h, pad=0)
    x0, y0, x1, y1 = box
    scale = w / (x1-x0)
    tx, ty = x-scale*x0, y+scale*y1
    return {"id": identifier, "world_bounds_xy_m": box, "screen_box_px": rect,
            "world_xy_to_svg_matrix": [[scale, 0, tx], [0, -scale, ty], [0, 0, 1]],
            "path_y_is_negated": True, "path_group_transform": f"translate({tx:.12f} {ty:.12f}) scale({scale:.12f})",
            "uniform_scale": scale, "per_object_transforms": False}


def project(v, x, y):
    m = v["world_xy_to_svg_matrix"]
    return m[0][0]*x+m[0][2], m[1][1]*y+m[1][2]


def feature_centre(f):
    b = bounds([f])
    return [(b[0]+b[2])/2, (b[1]+b[3])/2]


def render_view(root, data, v, core_only=False):
    x, y, w, h = v["screen_box_px"]
    s = v["uniform_scale"]
    defs = el(root, "defs")
    clip = el(defs, "clipPath", id="clip-"+v["id"])
    el(clip, "rect", x=x, y=y, width=w, height=h)
    clip_group = el(root, "g", clip_path="url(#clip-"+v["id"]+")")
    group = el(clip_group, "g", data_viewport_id=v["id"], data_coordinate_frame=data["frame"]["id"],
               data_world_bounds=json.dumps(v["world_bounds_xy_m"]),
               data_world_to_screen_matrix=json.dumps(v["world_xy_to_svg_matrix"]),
               transform=v["path_group_transform"])
    el(group, "metadata").text = json.dumps(v, ensure_ascii=False)
    core_ids = set(data["core_geometry_ids"])
    by_geom = data["core_geometry_to_objects"]
    drawn = []
    # The overall frame is a source-related extent, not a newly recovered wall.
    features = sorted(data["features"], key=lambda f: (
        0 if f["id"] == "geo-outer-city-related-remains" else
        1 if f["layer"] == "candidate" else 2 if f["layer"] == "source" else 3, f["id"]))
    for f in features:
        fid, g, layer = f["id"], f["geometry"], f["layer"]
        if f.get("default_visible") is False or (core_only and fid not in core_ids):
            continue
        core = fid in core_ids
        color = C["core"] if core and layer != "source" else C["green"]
        if layer == "candidate": color = C["candidate"]
        if layer == "scale": color = C["scale"]
        a = el(group, "a", href=(LINK_R17+by_geom[fid][0]) if core else LINK_R11+fid,
               data_feature_id=fid, data_geometry_sha256=geom_hash(f), data_layer=layer,
               data_geometry_role=f.get("geometry_role"), data_placement_status=f.get("placement_status"),
               aria_label=f.get("label", fid))
        el(a, "title").text = f.get("label", fid)
        if g["type"] == "Point":
            px, py = g["coordinates"]
            # Screen-size dots mark reference/candidate points, never building area.
            radius = (3.1 if layer == "candidate" else 5.2) / s
            el(a, "circle", cx=f"{px:.9f}", cy=f"{-py:.9f}", r=radius,
               fill=C["paper"], stroke=color, stroke_width=(1.3 if layer == "candidate" else 2.2)/s,
               opacity=.65 if layer == "candidate" else 1,
               data_source_shape="true",
               data_screen_symbol="true", data_symbol_meaning="candidate_point_not_footprint" if layer == "candidate" else "source_reference_point")
            if layer != "candidate":
                el(a, "circle", cx=f"{px:.9f}", cy=f"{-py:.9f}", r=1.7/s, fill=color,
                   data_screen_symbol="true")
        else:
            closed = g["type"] in {"Polygon", "MultiPolygon"}
            extent = f.get("geometry_role") == "source_related_range"
            road = any(k in fid for k in ("road-", "avenue", "cross-street"))
            dashed = extent or layer == "scale" or "underground" in fid
            style = (f.get("source_rendering") or {}).get("line_style")
            oldstyle = (f.get("source_legend") or {}).get("outline_line_style", "") if isinstance(f.get("source_legend"), dict) else ""
            dashed = dashed or style in {"dashed", "dotted"} or "虚线" in oldstyle or "点划线" in oldstyle
            weight = 1.7 if extent else 2.1 if road else 2.8 if layer == "source" else 2.1
            pattern = [5, 6] if extent else [7, 4] if dashed else None
            if style == "dotted": pattern = [1, 4]
            if "点划线" in oldstyle: pattern = [7, 3, 1, 3]
            elif "虚线" in oldstyle: pattern = [5, 3]
            if f.get("geometry_role") == "local_plan_direction_trace":
                pattern, weight = [3, 3], 1.1
            el(a, "path", d=path_data(g), fill=color if closed else "none",
               data_source_shape="true",
               fill_opacity=.035 if extent else .13, stroke=color, stroke_width=weight/s,
               stroke_dasharray=" ".join(str(length/s) for length in pattern) if pattern else None,
               stroke_linecap="round", stroke_linejoin="round", opacity=.68 if road else 1)
        drawn.append(fid)
    v["drawn_feature_ids"] = drawn
    v["core_only"] = core_only
    return group


def north(root, x, y):
    text(root, x, y, "北", 23, C["green"], text_anchor="middle")
    el(root, "path", d=f"M{x} {y+14}V{y+70}M{x-8} {y+28}L{x} {y+14}L{x+8} {y+28}",
       fill="none", stroke=C["green"], stroke_width=2)


def scale_bar(root, v, x, y, length):
    width = v["uniform_scale"] * length
    el(root, "path", d=f"M{x} {y-7}V{y}H{x+width}V{y-7}", fill="none", stroke=C["green"], stroke_width=2)
    text(root, x, y+30, "0", 19, C["muted"])
    text(root, x+width, y+30, f"{length:g} m", 19, C["muted"], text_anchor="end")
    text(root, x, y+59, "来源框尺度", 18, C["muted"])


def label(root, v, feature, title, dx, dy, *, size=25, candidate=False):
    px, py = project(v, *feature_centre(feature))
    x, y = px+dx, py+dy
    color = C["candidate"] if candidate else C["ink"]
    width = sum(size if ord(c)>127 else size*.57 for c in title)
    left = x if dx >= 0 else x-width
    right = left+width
    leader_x = min(max(px, left), right)
    g = el(root, "g", data_annotation_layer="labels", data_label_for=feature["id"],
           data_label_anchor_world=json.dumps(feature_centre(feature)), data_label_offset_px=json.dumps([dx,dy]))
    el(g, "path", d=f"M{px} {py}L{leader_x} {y-size*.35}", fill="none", stroke=color,
       stroke_width=1, opacity=.65)
    el(g, "rect", x=left-5, y=y-size-5, width=width+10, height=size+12, rx=2,
       fill=C["paper"], fill_opacity=.96)
    text(g, left, y, title, size, color)
    return [left-5, y-size-5, right+5, y+7]


ALL_LABELS = [
    ("geo-jinyong-bing-reference", "金墉城", -48, -25),
    ("geo-guangmo-gate", "广莫门", 25, -20),
    ("geo-taiji-hall-reference", "太极殿", -55, -15),
    ("geo-changhe-palace-gate", "阊阖门", 38, -12),
    ("geo-yongning-pagoda-reference", "永宁寺", -50, 7),
    ("geo-jianchun-gate", "建春门", 38, 7),
    ("geo-dongyang-gate", "东阳门", 38, 8),
    ("geo-ximing-gate", "西明门", -44, 5),
    ("geo-qingyang-gate", "青阳门", 45, 8),
    ("r11-candidate-object-w_baima_xiyang", "白马寺〔西阳门外〕", -36, -4),
    ("r11-candidate-object-w_dashi", "洛阳大市", -40, 36),
    ("r11-candidate-object-ic_hualin", "华林园", 20, -10),
    ("r11-candidate-object-li_suimin", "绥民里", 28, -15),
    ("r11-candidate-object-v2_longhua", "龙华寺", 35, -6),
    ("r11-candidate-object-v2_jingning", "景宁寺", 55, 45),
    ("r11-candidate-object-v3_jingming", "景明寺", 30, 15),
    ("r11-candidate-object-bridge_yong", "永桥〔浮桥，候选点〕", 38, -20),
]
CORE_LABELS = [
    ("r11-taiji-scale", "太极主殿 · 尺度片", 68, 7),
    ("r11-gate3-surviving-scale", "三号宫门 · 残部", 70, 4),
    ("r11-gate2-scale", "二号宫门 · 尺度片", 72, 5),
    ("r11-changhe-gate-main-base", "阊阖门", 80, 8),
    ("geo-tongtuo-avenue", "御道来源残段", 72, 13),
    ("r11-yongning-YN11-BUDDHA-HALL", "塔北佛殿", -34, -24),
    ("r11-yongning-YN11-TOWER-PLINTH", "永宁寺塔座", -42, 14),
    ("r11-yongning-YN11-GATE-S", "寺南门", -30, 35),
]


def legend(root, x, y):
    entries = [(C["green"], "来源遗存线 / 位置参考", False),
               (C["core"], "局部原图轮廓 · 候选接入", False),
               (C["scale"], "有据尺度片 · 位置含假定", True),
               (C["candidate"], "文献候选点 · 非建筑占地", True)]
    for i, (color, title, dash) in enumerate(entries):
        px = x+i*600
        if i == 3:
            el(root, "circle", cx=px+22, cy=y-8, r=6, fill=C["paper"], stroke=color, stroke_width=2)
        else:
            el(root, "path", d=f"M{px} {y-8}H{px+44}", stroke=color, stroke_width=3,
               stroke_dasharray="6 4" if dash else None)
        text(root, px+58, y, title, 21, color)


def all_plate(data):
    W, H = 2600, 1780
    root = root_svg(W, H, "洛阳全城平面", "共同母图上的全城格局与核心区放大  ·  首页展示图稿", "01")
    text(root, 80, 261, "01  全城格局", 26, font_weight=600)
    text(root, 1835, 261, "02  太极殿—宫门—永宁寺", 26, font_weight=600)
    visible = [f for f in data["features"] if f.get("default_visible") is not False]
    wanted = bounds(visible, 270)
    whole = viewport_record("all-city", wanted, [80, 290, 1660, 1260])
    core = viewport_record("all-core", CORE_BOUNDS, [1825, 300, 680, 1000])
    render_view(root, data, whole)
    render_view(root, data, core, core_only=True)
    el(root, "path", d="M1790 250V1538", stroke=C["line"], stroke_width=2)
    by_id = {f["id"]: f for f in data["features"]}
    for fid, title, dx, dy in ALL_LABELS:
        label(root, whole, by_id[fid], title, dx, dy, size=23, candidate=by_id[fid]["layer"]=="candidate")
    for fid, title, dx, dy in CORE_LABELS:
        if fid in by_id:
            label(root, core, by_id[fid], title, dx*.67, dy, size=22)
    # A callout frame has no historical boundary semantics.
    x0,y0,x1,y1 = CORE_BOUNDS
    sx0,sy1 = project(whole,x0,y1);sx1,sy0=project(whole,x1,y0)
    el(root, "rect", x=sx0-9, y=sy1-9, width=sx1-sx0+18, height=sy0-sy1+18,
       fill="none", stroke=C["core"], stroke_width=1.6, stroke_dasharray="10 7",
       data_annotation_layer="core-view-callout", data_not_historical_boundary="true")
    text(root, sx0-12, sy0+38, "核心区见右图 →", 21, C["core"])
    north(root, 1640, 352)
    north(root, 1880, 345)
    scale_bar(root, whole, 125, 1460, 1000)
    scale_bar(root, core, 1860, 1325, 200)
    text(root, 1835, 1443, "同一地面 · 放大取景", 24, font_weight=600)
    multiline(root, 1835, 1481, ["建筑、道路原位保留；标签另行排版。", "太极东西堂与寺北门尚未落位。"], 21, 35, C["muted"])
    text(root, 126, 1376, "外郭相关遗存范围按来源图保留", 21, C["muted"])
    text(root, 126, 1410, "虚线为图示范围，不是完整实测城墙。", 20, C["muted"])
    el(root,"path",d="M80 1585H2520",stroke=C["line"],stroke_width=2)
    legend(root,80,1637)
    text(root,80,1691,"淡彩区分阅读层次。未绘部分表示资料未定，不代表历史上空地；古水岸与未证院墙不补形。",23,C["muted"])
    text(root,80,1735,"R11 共同平面 × R17 核心区  /  来源框局部米制；候选接入尚无实地共同控制。",20,C["muted"])
    text(root,2520,1735,"mechgouki.github.io/luoyang-city",19,C["muted"],text_anchor="end")
    return ET.tostring(root,encoding="unicode"), [whole,core]


def core_plate(data):
    W,H=1800,1660
    root=root_svg(W,H,"宫城中轴与永宁寺","首页全城图的同源放大  ·  地面轮廓、残部与未定项逐一保留","02")
    v=viewport_record("core-detail",CORE_BOUNDS,[75,260,1200,1175])
    render_view(root,data,v,core_only=True)
    by_id={f["id"]:f for f in data["features"]}
    for fid,title,dx,dy in CORE_LABELS:
        if fid in by_id:label(root,v,by_id[fid],title,dx,dy,size=25)
    north(root,1210,300)
    scale_bar(root,v,110,1410,200)
    el(root,"path",d="M1320 265V1470",stroke=C["line"],stroke_width=2)
    text(root,1370,300,"如何阅读这张图",27,font_weight=600)
    notes=[("地面原位",["沿用全城母图的34项来源几何。","不逐栋移动、不独立拉伸。"]),
           ("宫门序列",["太极主殿与二号门为尺度片；","三号门只保留早期残部。","阊阖门台基、通道与阙基分画。"]),
           ("永宁寺",["塔基、塔座、佛殿、门墙分画。","东门只有原图标位；","北门不补到北墙中点。"]),
           ("仍待定位",["太极东堂、太极西堂、寺北门","保留关系说明，不生成占地。"]),
           ("后续鸟瞰",["读取本批同一地面布局；","古高与形制另列依据和假定。"])]
    yy=365
    for heading,lines in notes:
        text(root,1370,yy,heading,24,C["core"],font_weight=600)
        multiline(root,1370,yy+41,lines,20,33,C["muted"])
        yy+=60+len(lines)*33+37
    el(root,"path",d="M80 1515H1720",stroke=C["line"],stroke_width=2)
    text(root,80,1562,"配色是阅读分层；本图不把R17立面材料用色转换成真实历史地面颜色。",23,C["muted"])
    text(root,80,1606,"来源框尺度不等于全城实测配准。缺失墙段、完整殿身与水岸保持未定。",22,C["muted"])
    return ET.tostring(root,encoding="unicode"),[v]


def generate(output=OUT):
    import cairosvg
    from pypdf import PdfReader,PdfWriter
    output=Path(output);output.mkdir(parents=True,exist_ok=True)
    data=build_data(BASELINE)
    contract=json.loads((ROOT/'research/core-r17/evidence-contract.json').read_text())
    scene=json.loads((ROOT/'research/core-r17/scene.json').read_text())
    original={f['id']:f for f in data['features']}
    for f in scene['source_geometry_features']:
        assert original[f['id']]['geometry']==f['geometry'],f['id']
    data['schema']='luoyang-homepage-plan-r18-v1'
    data['research_version']='R18'
    data['implementation_version']=VERSION
    data['source_baseline_commit']=BASELINE
    data['predecessor_research']='R11.1 + core-r17.2'
    data['r11_views']=data.pop('views')
    data['r11_counts']=copy.deepcopy(data['counts'])
    data.pop('homepage_revision',None)
    data.pop('homepage_replacement_approved',None)
    data['homepage_primary_view']='shared_city_plan'
    data['retained_art_panorama']='panorama-yongning-v16'
    data['core_geometry_ids']=sorted(f['id'] for f in scene['source_geometry_features'])
    data['core_geometry_to_objects']={}
    data['core_objects']=[]
    for o in contract['objects']:
        ids=o['r11_geometry_ids']
        data['core_objects'].append({'id':o['id'],'title':o['label'],'label':o['label'],
           'source_geometry_ids':ids,'r11_geometry_ids':ids,
           'position_status':o['render_contract']['plan']['mode'],
           'topic_url':LINK_R17+o['id'],'historical_constraints':o['historical_constraints'],
           'unknowns':o['unknowns'],'source_records':o['source_records']})
        for fid in ids:data['core_geometry_to_objects'].setdefault(fid,[]).append(o['id'])
    data['publication_views']=[]
    writer=PdfWriter()
    for vid,title,stem,renderer in [('all','全城格局与核心区','homepage-plan',all_plate),
                                  ('core','核心区同源放大','core-plan',core_plate)]:
        svg,views=renderer(data)
        (output/(stem+'.svg')).write_text(svg,encoding='utf-8')
        cairosvg.svg2png(bytestring=svg.encode(),write_to=str(output/(stem+'.png')))
        # Both plates use A3 landscape, with unchanged aspect ratio and margins.
        pw,ph=(1190.551181,841.889764)
        # Let SVG's preserveAspectRatio fit the original viewBox. Post-render
        # scaling/merging can retain Cairo clip bounds and crop vector content.
        page=PdfReader(io.BytesIO(cairosvg.svg2pdf(bytestring=svg.encode(),
                            output_width=pw*96/72,output_height=ph*96/72)))
        writer.add_page(page.pages[0])
        data['publication_views'].append({'id':vid,'title':title,'svg':stem+'.svg','png':stem+'.png',
          'description':'来源几何不变；独立排版标签，统一等比取景。',
          'world_bounds':views[0]['world_bounds_xy_m'],'world_bounds_xy_m':views[0]['world_bounds_xy_m'],
          'viewport_matrices':views})
    writer.add_metadata({'/Title':'北魏洛阳：首页全城平面与核心区同源放大',
                         '/Subject':'R18.1 source_baseline_commit='+BASELINE,
                         '/Author':'历史研究项目','/Keywords':VERSION+'; shared ground geometry; candidate placements'})
    with (output/'homepage-plan-r18-atlas.pdf').open('wb') as f:writer.write(f)
    inputs=copy.deepcopy(data['source_inputs_sha256'])
    for rel in ['research/core-r17/evidence-contract.json','research/core-r17/scene.json',
                'research/core-r17/camera.json','research/core-r17/sources.json',
                'research/core-r17/materials.json']:
        inputs[rel]=digest(ROOT/rel)
    data['source_inputs_sha256']=inputs
    data['counts']['views']=len(data['publication_views'])
    data['counts']['pdf_pages']=2
    data['counts']['core_objects']=len(data['core_objects'])
    data['counts']['core_ground_features']=len(data['core_geometry_ids'])
    data['presentation_contract']={
        'ground_geometry_changed':False,'new_geographic_coordinates':0,
        'r17_ground_transform':IDENTITY,'source_frame_is_survey_registration':False,
        'unplaced_objects_have_new_footprints':False,'colours_are_historical_measurements':False,
        'modern_river_used_as_historical_shoreline':False,'missing_walls_completed':False,
        'r17_elevations_used_as_metric_heights':False,
        'future_panorama_ground_file':'plan.json','future_panorama_height_contract':'independent_evidence_or_explicit_display_assumption',
        'unmapped_area_meaning':'资料未定，不代表历史空地。',
        'hidden_features_preserved':[f['id'] for f in data['features'] if f.get('default_visible') is False],
        'rendered_colour_meaning':'阅读层次，不是历史屋顶、地面、立面测色。',
        'old_and_new_temple_wall_sources_merged':False}
    data['display_labels']={'all':ALL_LABELS,'core':CORE_LABELS}
    data['artifact_files']=['homepage-plan.svg','homepage-plan.png','core-plan.svg','core-plan.png',
                            'homepage-plan-r18-atlas.pdf','plan.json','view-contract.json','sources.json','review.json']
    dump(output/'plan.json',data)
    dump(output/'view-contract.json',{'schema':'luoyang-homepage-plan-r18-view-contract-v1',
         'frame':data['frame'],'source_baseline_commit':BASELINE,
         'r17_to_r11_ground_transform':IDENTITY,'publication_views':data['publication_views'],
         'presentation_contract':data['presentation_contract'],
         'palette':C,'display_labels':data['display_labels']})
    dump(output/'sources.json',{'schema':'luoyang-homepage-plan-r18-sources-v1',
         'source_baseline_commit':BASELINE,'source_inputs_sha256':inputs,
         'r11_source_summary':data['source_summary'],'r11_source_index':data['source_index'],
         'core_source_records':{o['id']:o['source_records'] for o in data['core_objects']},
         'primary_source_links_preserved':True,'new_historical_claims':0})
    # Human review is appended only after viewing the actual generated outputs.
    dump(output/'review.json',{'schema':'luoyang-homepage-plan-r18-review-v1',
         'version':VERSION,'source_baseline_commit':BASELINE,'stage':'stage-1-draft',
         'geometry_checks':{'r11_features':len(data['features']),'r17_unchanged_ground_features':len(data['core_geometry_ids']),
            'catalogue_entities':len(data['coverage']),'unplaced_entities':sum(e['placement_group']=='unplaced' for e in data['coverage']),
            'identity_r17_integration':True,'source_geometry_mutations':0},
         'visual_review':{'status':'pending_actual_render_review'},
         'output_sha256':{p.name:digest(p) for p in output.iterdir() if p.is_file() and p.name!='review.json'},
         'next_stage':'接入首页与R18阅读页，完成桌面手机、下载与正式发布验收。'})
    print(json.dumps({'output':str(output),'features':len(data['features']),'core_geometry':len(data['core_geometry_ids']),
                      'pages':2,'views':[v['id'] for v in data['publication_views']]},ensure_ascii=False))
    return data


if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--output',type=Path,default=OUT)
    args=p.parse_args()
    generate(args.output)
