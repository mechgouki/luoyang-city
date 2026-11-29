#!/usr/bin/env python3
"""R20 pale-colour panorama: frozen R19 geometry, scoped R17 materials.

The formal plates are restyled from the actual reviewed R19 SVGs.  No source
coordinates, meshes, clipping paths, or camera transforms are regenerated.
Only diagram ink, material appearance, and explanatory text change.  A clean
reference uses the same projection and a single documented whole-view fit.
"""
from __future__ import annotations
import argparse
import copy
import hashlib
import io
import json
from collections import Counter
from pathlib import Path
import xml.etree.ElementTree as ET

import city_massing_r19_scene as r19

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "research/city-panorama-r20"
R19 = ROOT / "research/city-massing-r19"
VERSION = "city-panorama-r20.1"
BASELINE = "db18dec6f8b9f8b04c3f9a0f1fec321cc84b60a0"
SVG = "http://www.w3.org/2000/svg"
ET.register_namespace("", SVG)
PAPER = "#fffdf8"
PAPER_MIX = .18
INK = "#2b3b34"
MID = "#657168"
FILENAMES = {"city-massing.svg": "city-panorama.svg", "core-comparison.svg": "core-panorama.svg"}
SOURCES = ["research/homepage-plan-r18/plan.json", "research/city-massing-r19/scene.json",
           "research/city-massing-r19/camera.json", "research/city-massing-r19/display-parameters.json",
           "research/city-massing-r19/city-massing.svg", "research/city-massing-r19/core-comparison.svg",
           "research/core-r17/materials.json", "research/core-r17/display-parameters.json",
           "research/core-r17/sources.json", "tools/city_panorama_r20_scene.py"]
REQUIRED_OUTPUTS = ["city-panorama.svg", "city-panorama.png", "core-panorama.svg", "core-panorama.png",
                    "city-panorama-r20-atlas.pdf", "scene.json", "camera.json", "display-parameters.json",
                    "material-application.json", "composition-review.json", "sources.json"]


def read(path):
    return json.loads(Path(path).read_text(encoding="utf-8"))


def dump(path, value):
    Path(path).write_text(json.dumps(value, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")


def digest(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def pale(colour):
    rgb = [int(colour[i:i + 2], 16) for i in (1, 3, 5)]
    paper = [int(PAPER[i:i + 2], 16) for i in (1, 3, 5)]
    return "#" + "".join(f"{round(a * (1-PAPER_MIX) + b * PAPER_MIX):02x}" for a,b in zip(rgb,paper))


def shade(colour, factor):
    return "#" + "".join(f"{max(0,min(255,round(int(colour[i:i+2],16)*factor))):02x}" for i in (1,3,5))


def map_material(mesh, model_index, materials):
    """Bind to the existing R17 part names without inventing paint geometry."""
    part, oid, fid = mesh["part"], mesh["object_id"], mesh["geometry_id"]
    bindings = model_index.get(oid, {}).get("material_bindings", {})
    stroke_id = None
    if part.startswith("wall-plane-") or part.startswith("wall-top-"):
        mid = "mat-westwall-white" if fid in materials["mat-westwall-white"]["geometry_ids"] else "mat-earth"
        material_part = "wall-plane" if part.startswith("wall-plane-") else "wall-top-edge"
    elif part.startswith("scale-box-side-"):
        mid, material_part = bindings["wall"], "scale-box-side"
    elif part == "scale-box-top":
        mid, material_part = bindings["body_top"], "scale-box-top"
    elif part.startswith("plinth-side-"):
        mid, material_part = bindings["plinth_side"], "plinth-side"
    elif part == "plinth-top":
        mid, material_part = bindings["plinth_top"], "plinth-top"
    elif part.startswith("body-side-"):
        mid = bindings["painted_first_storey"] if mesh["storey"] == 1 and bindings["painted_first_storey"] else bindings["wall"]
        material_part, stroke_id = "wall", bindings["exposed_edge"]
    elif part == "body-top":
        mid, material_part = bindings["body_top"], "body-top"
    elif part.startswith("roof-"):
        mid, material_part = bindings["roof"], "roof"
    elif part.startswith("finial-chain-"):
        mid, material_part = bindings["chains"], "iron-chain"
    elif part.startswith("finial-"):
        mid, material_part = bindings["finial"], "finial"
    else:
        raise ValueError("Unknown R19 mesh part: " + part)
    contract = materials[mid]
    assert contract["rendering"]["status"] == "rendered"
    assert material_part in contract["rendering"]["parts"]
    assert oid in contract["object_ids"]
    if contract.get("geometry_ids"):
        assert fid in contract["geometry_ids"]
    base = contract["display"]["base_color_hex"]
    record = {"mesh_id": mesh["id"], "object_id": oid, "geometry_id": fid,
              "mesh_part": part, "storey": mesh["storey"], "primitive": mesh["primitive"],
              "material_id": mid, "material_part": material_part,
              "base_color_hex": base, "paper_mix": PAPER_MIX,
              "display_color_hex": pale(base), "shading_factor": mesh["schematic_shading_factor"],
              "shaded_color_hex": shade(pale(base), mesh["schematic_shading_factor"]),
              "stroke_material_id": stroke_id,
              "stroke_material_part": "exposed-edge" if stroke_id else None,
              "source_ids": copy.deepcopy(contract["source_ids"]),
              "evidence_level": contract["evidence_level"],
              "historical_colour_measured": False}
    if stroke_id:
        s = materials[stroke_id]
        assert oid in s["object_ids"] and "exposed-edge" in s["rendering"]["parts"]
        record.update(stroke_base_color_hex=s["display"]["base_color_hex"],
                      stroke_display_color_hex=pale(s["display"]["base_color_hex"]),
                      shaded_stroke_color_hex=shade(pale(s["display"]["base_color_hex"]), mesh["schematic_shading_factor"]))
    return record


TEXT_REPLACEMENTS = {
    "全城无材质体量图": "全城淡彩鸟瞰",
    "灰白体块 / 非物理明暗 / 无材质色": "同源布局 / 局部材料 / 低饱和显示",
    "全城同源轴测": "全城布局与淡彩体量",
    "核心区同向放大": "核心区同向放大",
    "详细正射与体量对照见图 02。": "材料应用与平面对照见图 02。",
    "条件上部体量": "按材料表着色的条件体量",
    "核心区放大对照": "核心区淡彩与平面对照",
    "同一组原始地面 · 左：正射参考 · 右：与全城相同方向的条件体量": "同一组原始地面 · 左：正射参考 · 右：同向淡彩体量",
    "同向无材质体量": "同向淡彩体量",
    "层数与条件显示沿用 R17；视窗只作统一等比取景。": "沿用 R19 体量与相机；材料逐项承接 R17 的适用范围。",
    "占位体量；层数与屋顶未证": "宫城屋面比较显示；墙身未定",
    "单体占位，立面未证": "灰瓦分配为复原判断；立面未证",
    "层数有文献；高度仍用显示值": "初层朱色；上层表面仍未定",
    "屋顶与墙身同一中性底色": "灰瓦、初层朱色与台壁分项表达",
    "同源地面": "布局与视角",
    "原 ID 与坐标一一对应，未重新摆放。": "原 ID、地面与体量逐项保持一致。",
    "底图仅此 34 项；两栏可逐项对照。": "四个既有视窗的相机参数原样沿用。",
    "条件上部": "屋面 · 墙身 · 基座",
    "7 个模型与 7 段墙面；Z 仍为显示单位。": "材料表分项绑定；Z 仍为显示单位。",
    "九层塔、三层门楼不据示意图读取古高。": "西墙白土与塔座石侧壁分别着色。",
    "继续留白": "未定范围",
    "东门是点；三号宫门与两阙开放边保持残部。": "颜色、阴影不表示实测古高或历史原色。",
    "R18 地面不变  ·  X/Y：来源框米制尺度  ·  Z：显示单位，不能据图量古高": "R19 布局、体量与相机不变 · 材料分项适用 · 淡彩与明暗为显示参数",
}


def paint_tree(root, bindings, *, formal=True):
    for node in root.iter():
        if node.text:
            if formal:
                node.text = TEXT_REPLACEMENTS.get(node.text,node.text)
                node.text = node.text.replace("R19  /", "R20  /").replace("city-massing-r19.1", VERSION)
            if node.tag.endswith("desc"):
                node.text = "R18原始地面、R19条件体量与相机；材料逐项承接R17。低饱和色及非物理明暗不表示历史测色或古高。"
        mid = node.get("data-mesh-id")
        if mid:
            b = bindings[mid]
            node.set("data-material-id", b["material_id"])
            node.set("data-material-part", b["material_part"])
            node.set("data-material-source-ids", ",".join(b["source_ids"]))
            node.set("data-material-evidence-level", b["evidence_level"])
            node.set("data-display-base-color", b["display_color_hex"])
            node.set("data-surface-role", "scoped_material_display_not_measured_historic_colour")
            node.attrib.pop("data-neutral-base-colour",None)
            if b["primitive"] == "polygon":
                node.set("fill", b["shaded_color_hex"])
                node.set("stroke", "#6e746b")
                if b["stroke_material_id"]:
                    node.set("stroke", b["shaded_stroke_color_hex"])
                    node.set("data-stroke-material-id", b["stroke_material_id"])
                    node.set("data-stroke-material-part", "exposed-edge")
                    node.set("stroke-width", "1.1")
            else:
                node.set("stroke", b["shaded_color_hex"])
                node.set("fill", "none")
                if b["material_part"] == "finial":
                    node.set("stroke-width", "1.2")
            continue
        if node.get("data-part") == "source-geometry":
            fid = node.get("data-feature-id", "")
            node.set("data-display-role", "diagram-ink-not-material")
            if "tongtuo" in fid:
                node.set("stroke", "#9b8b70")
                node.set("stroke-width", "2.5" if "avenue" in fid else "1.9")
                node.set("data-visual-hierarchy", "core-axis-diagram-line-not-road-width")
            elif node.tag.endswith("circle"):
                node.set("fill", PAPER)
                if node.get("data-source-role") == "candidate_point":
                    node.set("stroke", "#b8bdb5")
                else:
                    node.set("stroke", "#87958a")
            elif node.get("fill") not in (None,"none"):
                node.set("fill", "#f0eee5")
            if "FOUNDATION" in fid:
                node.set("fill", "none")
            continue
        # Paper and typesetting ink are diagram styling, not scene materials.
        if node.get("fill") == "#fcfcfc":
            node.set("fill", PAPER)
        elif node.get("fill") == "#252525":
            node.set("fill", INK)
        elif node.get("fill") == "#666666":
            node.set("fill", MID)
        if node.get("stroke") == "#fcfcfc":
            node.set("stroke", PAPER)
    return root


def formal_plate(path, bindings):
    root = ET.parse(path).getroot()
    return paint_tree(root,bindings)


def clean_reference(features, meshes, core_ids, bindings):
    view = r19.make_view("core-render", "axonometric", copy.deepcopy(r19.CORE_BOUNDS),
                         [140,140,2280,1640], meshes, svg_file="core-render.svg")
    view["canvas_px"] = [2560,1920]
    view["requested_core_geometry_ids"] = copy.deepcopy(core_ids)
    view["derived_from_view"] = "core-axon"
    view["purpose"] = "clean_style_reference_not_additional_historical_geometry"
    root = ET.Element(f"{{{SVG}}}svg", {"width":"2560","height":"1920","viewBox":"0 0 2560 1920"})
    r19.el(root,"title").text = "北魏洛阳核心区：同场景淡彩参考"
    r19.el(root,"rect",x=0,y=0,width=2560,height=1920,fill=PAPER)
    r19.add_view(root,view,features,meshes,core_only=True)
    paint_tree(root,bindings,formal=False)
    return root,view


def bbox(points):
    x,y=zip(*points)
    return [min(x),min(y),max(x),max(y)]


def composition_report(roots, camera, meshes, features):
    from PIL import Image,ImageDraw
    import numpy as np
    mesh_index={m["id"]:m for m in meshes}
    features_index={f["id"]:f for f in features}
    result=[]
    for view in camera["views"]:
        root=roots[view["svg_file"]]
        group=next(n for n in root.iter() if n.get("id")==view["id"])
        by_object={}; draw_order=[]
        for node in group.iter():
            if not node.get("data-mesh-id"):continue
            mesh=mesh_index[node.get("data-mesh-id")]
            by_object.setdefault(mesh["object_id"],[]).append(mesh)
            draw_order.append(mesh)
        masks=[]; rows=[]
        for oid,items in by_object.items():
            im=Image.new("1",tuple(view["canvas_px"]),0);d=ImageDraw.Draw(im)
            projected=[]
            for mesh in items:
                pp=[r19.project(view,p) for p in mesh["world_vertices"]];projected.extend(pp)
                if mesh["primitive"]=="polygon":d.polygon([tuple(p) for p in pp],fill=1)
                else:d.line([tuple(p) for p in pp],fill=1,width=1)
            masks.append(np.asarray(im,dtype=bool)); bb=bbox(projected)
            vx,vy,vw,vh=view["pixel_viewport"]
            rows.append({"object_id":oid,"mesh_count":len(items),"projected_bbox_px":bb,
                         "entire_bbox_inside_viewport":bb[0]>=vx-3 and bb[1]>=vy-3 and bb[2]<=vx+vw+3 and bb[3]<=vy+vh+3})
        # A wall object's several geometries may occur on both sides of another
        # building in the painter order.  Do not collapse those groups to one
        # layer: draw every primitive in its actual SVG order, then count the
        # final owning object at each pixel.
        labels={oid:i+1 for i,oid in enumerate(by_object)}
        ownership=Image.new("I",tuple(view["canvas_px"]),0); owner_draw=ImageDraw.Draw(ownership)
        for mesh in draw_order:
            pp=[tuple(r19.project(view,p)) for p in mesh["world_vertices"]]
            label=labels[mesh["object_id"]]
            if mesh["primitive"]=="polygon":owner_draw.polygon(pp,fill=label)
            else:owner_draw.line(pp,fill=label,width=1)
        owners=np.asarray(ownership)
        for row,mask in zip(rows,masks):
            total=int(mask.sum());visible=int(((owners==labels[row["object_id"]])&mask).sum());hidden=total-visible
            row.update(projected_mask_pixels=total,overdrawn_by_later_objects_pixels=hidden,
                       visible_fraction_after_other_objects=round((total-hidden)/total,6) if total else None)
        axis=[]
        for fid in ["geo-tongtuo-avenue","geo-tongtuo-cross-street"]:
            geom=features_index[fid]["geometry"]
            world_paths=r19.paths(geom)
            projected_paths=[[r19.project(view,p) for p in path] for path in world_paths]
            axis.append({"feature_id":fid,"source_world_vertices":geom["coordinates"],
                         "source_world_paths_xy":world_paths,"projected_paths_px":projected_paths,
                         "role":"source_axis_line_not_new_road_surface","screen_line_width_px":2.5 if "avenue" in fid else 1.9})
        result.append({"view_id":view["id"],"kind":view["kind"],"objects":rows,"axes":axis,
                       "per_object_transforms":False,"camera_equal_to_r19":True})
    return {"schema":"luoyang-city-panorama-r20-composition-review-v1","version":VERSION,
            "status":"computed_from_actual_svg_draw_order_and_frozen_world_geometry",
            "views":result,"method":"pixel masks at each original canvas resolution; later object overdraw follows actual SVG order",
            "interpretation":"screen readability diagnostic only; wall opacity and individual surfaces are not physical visibility calculations",
            "camera_adjustment":"none for the four formal views","object_repositioning":False,
            "new_geometry_for_composition":False,
            "hierarchy_changes":["existing imperial-road and cross-street lines use warmer diagram ink","existing roofs, walls and plinth sides receive scoped pale material colour","annotation anchors and all world vertices remain unchanged"],
            "visual_review":{"status":"pending_actual_png_and_pdf_review"}}


def generate(output=OUT):
    import cairosvg
    from pypdf import PdfReader,PdfWriter
    output=Path(output);output.mkdir(parents=True,exist_ok=True)
    frozen=read(R19/"scene.json"); old_camera=read(R19/"camera.json")
    material_data=read(ROOT/"research/core-r17/materials.json")
    materials={m["id"]:m for m in material_data["materials"]}
    models={m["object_id"]:m for m in read(ROOT/"research/core-r17/display-parameters.json")["models"]}
    meshes=frozen["surface_meshes"];features=frozen["source_geometry_features"]
    records=[map_material(m,models,materials) for m in meshes];bindings={m["mesh_id"]:m for m in records}
    used={r["material_id"] for r in records}|{r["stroke_material_id"] for r in records if r["stroke_material_id"]}
    rendered={m["id"] for m in materials.values() if m["rendering"]["status"]=="rendered"}
    assert used==rendered and len(rendered)==11
    source_hashes={p:digest(ROOT/p) for p in SOURCES}
    camera=copy.deepcopy(old_camera)
    camera.update(schema="luoyang-city-panorama-r20-camera-v1",version=VERSION,source_inputs_sha256=source_hashes)
    for view in camera["views"]:view["svg_file"]=FILENAMES[view["svg_file"]]
    roots={new:formal_plate(R19/old,bindings) for old,new in FILENAMES.items()}
    clean,clean_view=clean_reference(features,meshes,frozen["core_geometry_ids"],bindings)
    camera["reference_views"]=[clean_view]
    camera["formal_transforms_unchanged_from_r19"]=True
    writer=PdfWriter();checks={}
    for name,root in roots.items():
        svg=ET.tostring(root,encoding="unicode")
        (output/name).write_text(svg,encoding="utf-8")
        cairosvg.svg2png(bytestring=svg.encode(),write_to=str(output/name.replace(".svg",".png")))
        views=[v for v in camera["views"] if v["svg_file"]==name]
        checks[name]=r19.verify_svg_geometry(svg,views,meshes,{f["id"]:f for f in features})
        pdf=cairosvg.svg2pdf(bytestring=svg.encode(),output_width=1190.551181*96/72,output_height=841.889764*96/72)
        writer.add_page(PdfReader(io.BytesIO(pdf)).pages[0])
    writer.add_metadata({"/Title":"北魏洛阳：全城淡彩鸟瞰与核心区对照","/Subject":VERSION+"; frozen R19 geometry; scoped R17 materials","/Author":"历史研究项目"})
    with (output/"city-panorama-r20-atlas.pdf").open("wb") as f:writer.write(f)
    clean_svg=ET.tostring(clean,encoding="unicode")
    (output/"core-render.svg").write_text(clean_svg,encoding="utf-8")
    cairosvg.svg2png(bytestring=clean_svg.encode(),write_to=str(output/"core-render.png"))
    scene=copy.deepcopy(frozen)
    scene.update(schema="luoyang-city-panorama-r20-scene-v1",version=VERSION,research_version="R20",implementation_version=VERSION,
                 baseline_commit=BASELINE,source_baseline_commit=BASELINE,source_inputs_sha256=source_hashes,
                 material_application_ref="material-application.json",composition_review_ref="composition-review.json",
                 outputs=REQUIRED_OUTPUTS,geometry_frozen_from="research/city-massing-r19/scene.json")
    scene["projection_audit"]["actual_svg_checks"]=checks
    scene["limits"]=["全城是取景覆盖；现有条件上部集中于核心区。","材料应用仅限R17登记范围；色号、淡彩混合与阴影不是历史测色。",
                     "R19地面、网格、原相机全部保留；上部形制、高度和缺失部位不因配色成为定论。",
                     "候选点、残部、地下基础、未定位东西堂及北门保持既有身份。",
                     "不新增普通街坊、植被、水面、古岸线或地形；纸色不是院地铺装。"]
    params=copy.deepcopy(read(R19/"display-parameters.json"))
    params.update(schema="luoyang-city-panorama-r20-display-parameters-v1",version=VERSION,material_free=False,
                  roof_and_body_same_neutral_base=False,source_inputs_sha256=source_hashes,
                  material_palette_source="research/core-r17/materials.json",paper_colour=PAPER,paper_mix=PAPER_MIX,
                  colour_pipeline="round(base_rgb*0.82 + paper_rgb*0.18), then round(mixed_rgb*R19_shading_factor), clamp 0..255",
                  diagram_ink_is_not_material=True,geometry_parameters_unchanged_from_r19=True,
                  display_note="淡彩与非物理面明暗为显示条件，不声称历史原色、日照、未定材质或古高。")
    application={"schema":"luoyang-city-panorama-r20-material-application-v1","version":VERSION,
                 "source_materials_path":"research/core-r17/materials.json","source_materials_sha256":digest(ROOT/"research/core-r17/materials.json"),
                 "materials":copy.deepcopy(material_data["materials"]),"mesh_materials":records,
                 "rendered_material_ids":sorted(used),"card_only_material_ids":sorted(set(materials)-used),
                 "paper_colour":PAPER,"paper_mix":PAPER_MIX,
                 "colour_pipeline":params["colour_pipeline"],"all_materials_are_display_not_measured_historic_colour":True,
                 "source_ground_material_bindings":[],"new_material_geometries":0,
                 "edge_scope":"body-side polygon outlines only; existing contour strokes use conditional exposed-edge colour without adding posts or beams",
                 "surface_count_by_material":dict(sorted(Counter(r["material_id"] for r in records).items())),
                 "limits":material_data["global_limits"]}
    composition=composition_report(roots,camera,meshes,features)
    sources={"schema":"luoyang-city-panorama-r20-sources-v1","version":VERSION,"baseline_commit":BASELINE,
             "source_inputs_sha256":source_hashes,"ground_authority":copy.deepcopy(frozen["ground_source"]),
             "geometry_authority":{"path":"research/city-massing-r19/scene.json","fields":["surface_meshes","models","conditional_wall_planes"]},
             "camera_authority":{"path":"research/city-massing-r19/camera.json","formal_view_transforms_unchanged":True},
             "material_authority":{"path":"research/core-r17/materials.json","binding_source":"research/core-r17/display-parameters.json"},
             "r17_sources":read(ROOT/"research/core-r17/sources.json"),"historical_coordinate_additions":0,
             "note":"Current-source continuation only; no new historical-source claim or evidence-grade upgrade."}
    for n,d in [("scene.json",scene),("camera.json",camera),("display-parameters.json",params),
                ("material-application.json",application),("composition-review.json",composition),("sources.json",sources)]:dump(output/n,d)
    review={"schema":"luoyang-city-panorama-r20-review-v1","version":VERSION,"baseline_commit":BASELINE,
            "actual_svg_checks":checks,"source_geometry_unchanged":True,"surface_meshes_unchanged":True,
            "four_formal_camera_transforms_unchanged":True,"rendered_material_count":11,"card_only_material_count":3,
            "source_inputs_sha256":source_hashes,
            "visual_review":{"status":"pending_actual_png_and_pdf_render_review","reviewed_outputs":[],"pdf_pages_reviewed":0},
            "output_sha256":{n:digest(output/n) for n in REQUIRED_OUTPUTS},
            "reference_output_sha256":{n:digest(output/n) for n in ["core-render.svg","core-render.png"]},
            "next_stage":"Visual/material/geometry review, stage commit/push, then website and live acceptance."}
    dump(output/"review.json",review)
    print(json.dumps({"version":VERSION,"output":str(output),"formal_outputs":REQUIRED_OUTPUTS,"material_count":len(used),"views":len(camera["views"]),"status":"generated_pending_visual_review"},ensure_ascii=False))


if __name__=="__main__":
    parser=argparse.ArgumentParser();parser.add_argument("--output",type=Path,default=OUT)
    args=parser.parse_args();generate(args.output)
