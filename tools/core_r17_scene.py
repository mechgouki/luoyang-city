#!/usr/bin/env python3
"""R17: traceable core plan and explicitly conditional architectural massing.

All source ground geometry is obtained unchanged from R11 build_geometry().
The new camera is a drawing camera, not a recovered historical camera.  X/Y
retain source-frame metres; Z is an independently named DISPLAY UNIT, not m.
No source point is silently turned into a footprint, and no remnant is closed.
"""
from __future__ import annotations

import argparse
import copy
import hashlib
import html
import json
import math
from pathlib import Path

from city_plan_r11_geometry import build_geometry

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "research/core-r17"
SOURCE_R12 = "research/panorama-r12/projection.json"
VERSION = "core-r17"
CANVAS = [1800, 1320]
PLOT = [54, 164, 1312, 1048]
CORE_BOUNDS = [-105, -1810, 1035, -175]
AZIMUTH = 15.0
ELEVATION = 35.0
OBJECT_IDS = [
    "r17-taiji-main", "r17-taiji-east", "r17-taiji-west", "r17-gate3",
    "r17-gate2", "r17-changhe-main", "r17-changhe-que-pair", "r17-palace-walls",
    "r17-imperial-road", "r17-yongning-tower", "r17-yongning-hall",
    "r17-yongning-gate-s", "r17-yongning-gates-ew", "r17-yongning-gate-n",
    "r17-yongning-walls",
]
LABELS = {
    "r17-taiji-main": "太极主殿", "r17-taiji-east": "太极东堂", "r17-taiji-west": "太极西堂",
    "r17-gate3": "三号宫门", "r17-gate2": "二号宫门", "r17-changhe-main": "阊阖门",
    "r17-changhe-que-pair": "阊阖门两阙", "r17-palace-walls": "宫墙来源线",
    "r17-imperial-road": "御道 / 铜驼街", "r17-yongning-tower": "永宁寺九层塔",
    "r17-yongning-hall": "塔北佛殿", "r17-yongning-gate-s": "永宁寺南门",
    "r17-yongning-gates-ew": "永宁寺东西门", "r17-yongning-gate-n": "永宁寺北门",
    "r17-yongning-walls": "永宁寺院墙",
}
MATERIAL_DEFAULTS = {
    "mat-roof-grey": "#535953", "mat-vermillion": "#974D3B",
    "mat-roof-comparison": "#535953", "mat-unknown-neutral": "#C6C7C2",
    "mat-westwall-white": "#D6CEBB", "mat-earth": "#A39174",
    "mat-gold": "#AE9053", "mat-iron": "#4B4E4A",
    "mat-wood-hypothesis": "#806C55", "mat-upperwall-hypothesis": "#C6B89A",
    "mat-stone-plinth": "#A6A598",
}
SCHEMATIC_SHADING = {
    "mode": "uniform_schematic_shading",
    "prism_side_factors_back_to_front": [.90, 1.03, .94, 1.10],
    "prism_top_factor": 1.12,
    "roof_face_factors_by_ring_edge": [.99, .88, 1.12, .94],
    "physical_sun": False,
    "cast_shadows": False,
    "season_reconstructed": False,
    "weather_reconstructed": False,
    "colour_temperature_filter": False,
    "meaning": "统一非物理示意明暗，仅区分体块；不恢复日时、天气、季节或历史测色。",
}
FONT = "Noto Sans CJK SC, sans-serif"


def dump(path, data):
    path.write_text(json.dumps(data, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def xy_points(geometry):
    def walk(value):
        if value and isinstance(value[0], (int, float)):
            return [value]
        return [p for child in value for p in walk(child)]
    return walk(geometry["coordinates"])


def centre(geometry):
    pts = xy_points(geometry)
    if len(pts) > 1 and pts[0] == pts[-1]:
        pts = pts[:-1]
    return [sum(p[k] for p in pts) / len(pts) for k in (0, 1)]


def open_ring(geometry):
    pts = geometry["coordinates"][0]
    return pts[:-1] if pts[0] == pts[-1] else pts


def shade(colour, factor):
    rgb = [int(colour[i:i+2], 16) for i in (1, 3, 5)]
    return "#" + "".join(f"{min(255,max(0,round(v*factor))):02x}" for v in rgb)


def e(s):
    return html.escape(str(s), quote=True)


def point_string(points):
    return " ".join(f"{x:.3f},{y:.3f}" for x, y in points)


def screen_transform(view, bounds, box):
    """One global transform per view, never a per-object screen adjustment."""
    az, el = math.radians(AZIMUTH), math.radians(ELEVATION)
    co, si = math.cos(az), math.sin(az)
    if view == "plan":
        matrix = [[1.0, 0.0, 0.0], [0.0, -1.0, 0.0]]
    else:
        matrix = [[co, si, 0.0], [si*math.sin(el), -co*math.sin(el), -math.cos(el)]]

    def raw(point, z=0):
        x, y = point
        return [matrix[0][0]*x+matrix[0][1]*y+matrix[0][2]*z,
                matrix[1][0]*x+matrix[1][1]*y+matrix[1][2]*z]
    xmin, ymin, xmax, ymax = bounds
    samples = [raw([x, y]) for x in (xmin, xmax) for y in (ymin, ymax)]
    # Fit a fixed, declared maximum diagrammatic height above the source tower.
    # It changes the shared frame only, never the source ground geometry.
    if view != "plan" and ymin < -1550 < ymax:
        samples.append(raw([138.51942677353324, -1595.2901603565604], 132))
    xs, ys = zip(*samples)
    l, t, w, h = box
    scale = min(w/(max(xs)-min(xs)), h/(max(ys)-min(ys)))
    tx = l + (w - scale*(max(xs)-min(xs)))/2 - scale*min(xs)
    ty = t + (h - scale*(max(ys)-min(ys)))/2 - scale*min(ys)

    def project(point, z=0):
        u, v = raw(point, z)
        return [tx+u*scale, ty+v*scale]
    return project, {"view": view, "world_bounds_xy_m": bounds, "canvas_box_px": box,
                     "raw_matrix_xy_zdisplay_to_uv": matrix, "uniform_display_scale": scale,
                     "translation_px": [tx, ty], "per_object_transforms": False}


def feature_objects(features):
    ids = {f["id"] for f in features}
    selected = {oid: [] for oid in OBJECT_IDS}
    explicit = {
        "r17-taiji-main": ["r11-taiji-scale", "geo-taiji-hall-reference"],
        "r17-gate3": ["r11-gate3-surviving-scale"],
        "r17-gate2": ["r11-gate2-scale"],
        "r17-changhe-main": ["r11-changhe-gate-main-base", "r11-changhe-gate-passage-west",
                               "r11-changhe-gate-passage-central", "r11-changhe-gate-passage-east"],
        "r17-changhe-que-pair": [i for i in ids if i.startswith("r11-changhe-") and any(
            s in i for s in ("-que", "-underground", "-link"))],
        "r17-palace-walls": ["geo-palace-walls"],
        "r17-imperial-road": ["geo-tongtuo-avenue", "geo-tongtuo-cross-street"],
        "r17-yongning-tower": [i for i in ids if i.startswith("r11-yongning-YN11-TOWER-")],
        "r17-yongning-hall": ["r11-yongning-YN11-BUDDHA-HALL"],
        "r17-yongning-gate-s": ["r11-yongning-YN11-GATE-S"],
        "r17-yongning-gates-ew": ["r11-yongning-YN11-GATE-W", "r11-yongning-YN11-GATE-E-MARK"],
        "r17-yongning-walls": [i for i in ids if i.startswith("r11-yongning-YN11-WALL-")],
    }
    for oid, members in explicit.items():
        selected[oid] = sorted(members)
        if not set(members) <= ids:
            raise ValueError("Missing R11 source geometry: " + str(set(members)-ids))
    return selected


def model_specs():
    # X/Y ratios define explicitly illustrative upper footprints inside a source
    # base or scale patch.  They never overwrite that source footprint.
    def stack(oid, fid, n, body, roof, advance, scale, taper, floor_evidence, kind="stack"):
        return {"object_id": oid, "geometry_id": fid, "kind": kind, "storeys": n,
                "body_height_display_units": body, "roof_rise_display_units": roof,
                "storey_advance_display_units": advance, "body_inside_base_ratio": scale,
                "base_elevation_display_units": 0 if kind == "scale_box" else 1.8,
                "linear_taper_per_storey": taper, "eave_overhang_body_ratio": 1.10,
                "storey_count_basis": floor_evidence,
                "upper_geometry_status": "conditional_display_not_archaeologically_recovered",
                "z_unit": "display_unit_not_metre", "historical_height_m": None,
                "upper_footprint_method": "uniform_centred_ratio_of_source_quad_or_minimum_area_bbox"}
    return [
        stack("r17-taiji-main", "r11-taiji-scale", 1, 11, 9, 20, .82, 0,
              "One body is a visual placeholder; number of storeys/roof form is not established."),
        stack("r17-gate2", "r11-gate2-scale", 1, 8, 0, 8, .86, 0,
              "Low transparent box denotes a scale patch, not a recovered gate elevation.", "scale_box"),
        stack("r17-changhe-main", "r11-changhe-gate-main-base", 3, 6, 3.5, 8.7, .86, .035,
              "Qian 2018 text links the base to a three-storey Changhe gate; heights and roof geometry remain conditional."),
        stack("r17-yongning-hall", "r11-yongning-YN11-BUDDHA-HALL", 1, 9, 6, 15, .85, 0,
              "One body is a visual placeholder over a published site box, not a recovered hall elevation."),
        stack("r17-yongning-tower", "r11-yongning-YN11-TOWER-PLINTH", 9, 8.8, 3.8, 12, .82, .055,
              "Luoyang Qielanji records nine storeys. No storey heights or taper are measured."),
        stack("r17-yongning-gate-s", "r11-yongning-YN11-GATE-S", 3, 5.5, 3.4, 8.5, .86, .025,
              "Luoyang Qielanji records south gate three storeys; full elevation remains conditional."),
        stack("r17-yongning-gates-ew", "r11-yongning-YN11-GATE-W", 2, 5.5, 3.2, 8.2, .84, .02,
              "West gate has a published base and the text records two storeys. East point is NOT extruded."),
    ]


def proxy_quad(ring):
    if len(ring) == 4:
        return copy.deepcopy(ring)
    # Irregular west-gate ground trace remains untouched.  This is only a
    # bounded, labelled upper-envelope drawing choice, recorded in each model.
    candidates = []
    for a, b in zip(ring, ring[1:] + ring[:1]):
        angle = math.atan2(b[1]-a[1], b[0]-a[0])
        co, si = math.cos(angle), math.sin(angle)
        uv = [[co*x+si*y, -si*x+co*y] for x, y in ring]
        us, vs = zip(*uv)
        area = (max(us)-min(us))*(max(vs)-min(vs))
        candidates.append((area, angle, [min(us),min(vs),max(us),max(vs)]))
    _, angle, bounds = min(candidates, key=lambda q:q[0])
    co, si = math.cos(angle), math.sin(angle)
    a,b,d,f = bounds
    uv = [[a,b],[d,b],[d,f],[a,f]]
    if d-a < f-b:
        uv = [uv[1],uv[2],uv[3],uv[0]]
    return [[co*u-si*v, si*u+co*v] for u,v in uv]


def scale_ring(ring, ratio):
    mid = [sum(p[k] for p in ring)/len(ring) for k in (0,1)]
    return [[mid[k]+ratio*(p[k]-mid[k]) for k in (0,1)] for p in ring]


class Drawing:
    def __init__(self, view, features, owners, models, colours, bounds=CORE_BOUNDS, detail=False):
        self.view, self.features, self.owners = view, features, owners
        self.models, self.colours, self.detail = models, colours, detail
        self.project, self.camera = screen_transform("plan" if view == "plan" else "axonometric", bounds, PLOT)
        self.parts = []
        self.level_centres = {}
        self.feature_index = {f["id"]: f for f in features}
        self.prefix = view.replace("-", "_")

    def path(self, pts, fill="none", stroke="#57665e", width=1.1, dash="", opacity=1, close=False, attrs=""):
        tag = "polygon" if close else "polyline"
        return f'<{tag} points="{point_string(pts)}" fill="{fill}" stroke="{stroke}" stroke-width="{width}" stroke-linejoin="round" stroke-linecap="round" opacity="{opacity}"'+(f' stroke-dasharray="{dash}"' if dash else "")+f' {attrs}/>'

    def text(self, x, y, txt, size=18, colour="#34483d", anchor="start", **kwargs):
        attrs=" ".join(f'{key.replace("_","-")}="{e(value)}"' for key,value in kwargs.items())
        return f'<text x="{x:.2f}" y="{y:.2f}" font-family="{FONT}" font-size="{size}" fill="{colour}" text-anchor="{anchor}" {attrs}>{e(txt)}</text>'

    def group(self, oid, fid, inner, suffix=""):
        return f'<g id="{self.prefix}-{e(fid)}{suffix}" data-object-id="{e(oid)}" data-geometry-id="{e(fid)}" role="button" tabindex="0" aria-label="{e(LABELS[oid])}"><title>{e(LABELS[oid])} · {e(fid)}</title>{inner}</g>'

    @staticmethod
    def material_attrs(material_id, part):
        return f'data-material-id="{e(material_id)}" data-part="{e(part)}"'

    def ground(self):
        result=[]
        for feature in self.features:
            fid=feature["id"]; oid=self.owners[fid]; role=feature["geometry_role"]
            geom=feature["geometry"]; content=[]
            attrs=f'data-source-role="{e(role)}" data-part="source-geometry" data-display-role="diagram-ink-not-material"'
            dash="5 4" if "scale_template" in role or "foundation_outline" in role else ""
            stroke="#68756d"; width=1.2; fill="none"
            if "ROAD" in fid or "tongtuo" in fid:
                # Screen stroke width is not a metric road surface width.
                stroke="#938b76";width=3.5 if "avenue" in fid else 2.1
            if "underground" in fid or "FOUNDATION" in fid:
                stroke="#a0a69d";width=.9;dash="3 5"
            if "partial" in role:
                dash="7 4 1 4"
            if geom["type"] == "Point":
                u,v=self.project(geom["coordinates"])
                content.append(f'<circle cx="{u:.3f}" cy="{v:.3f}" r="5" fill="#fffdfa" stroke="#59675f" stroke-width="1.6" {attrs}/>')
            else:
                if geom["type"]=="Polygon":
                    paths=geom["coordinates"];closed=True
                elif geom["type"]=="LineString":
                    paths=[geom["coordinates"]];closed=False
                elif geom["type"]=="MultiLineString":
                    paths=geom["coordinates"];closed=False
                else:
                    raise ValueError(geom["type"])
                for path in paths:
                    projected=[self.project(p) for p in path]
                    if closed and "FOUNDATION" not in fid:
                        fill="#f2eee3" if self.view=="plan" else "#e8e2d4"
                    content.append(self.path(projected,fill,stroke,width,dash,close=closed,attrs=attrs))
            result.append(self.group(oid,fid,"".join(content)))
        return "".join(result)

    def prism(self, ring, z0, z1, colour, dash="", opacity=1, *, material_id,
              part="wall", top_material_id=None, top_part="body-top", top_colour=None):
        faces=[]
        for i,a in enumerate(ring):
            b=ring[(i+1)%len(ring)]
            depth=sum(self.project(p,0)[1] for p in (a,b))/2
            face=[self.project(a,z0),self.project(b,z0),self.project(b,z1),self.project(a,z1)]
            faces.append((depth,face,i))
        chunks=[]
        for order,(_,face,index) in enumerate(sorted(faces)):
            attrs=(self.material_attrs(material_id,part)+f' data-face-index="{index}"'
                   +f' data-z-bottom="{z0}" data-z-top="{z1}" data-z-unit="display_unit_not_metre"')
            factor=SCHEMATIC_SHADING["prism_side_factors_back_to_front"][order%4]
            chunks.append(self.path(face,shade(colour,factor),"#657167",.8,dash,opacity,True,attrs=attrs))
        attrs=(self.material_attrs(top_material_id or material_id,top_part)
               +f' data-z-top="{z1}" data-z-unit="display_unit_not_metre"')
        chunks.append(self.path([self.project(p,z1) for p in ring],
                                shade(top_colour or colour,SCHEMATIC_SHADING["prism_top_factor"]),
                                "#657167",.8,dash,opacity,True,attrs=attrs))
        return "".join(chunks)

    def roof(self, ring, z, rise, colour, material_id):
        # Four generic hip planes: explicit display topology, not a recovered roof.
        west=[(ring[0][k]+ring[3][k])/2 for k in (0,1)]
        east=[(ring[1][k]+ring[2][k])/2 for k in (0,1)]
        a=[west[k]*.76+east[k]*.24 for k in (0,1)]
        b=[west[k]*.24+east[k]*.76 for k in (0,1)]
        p=[self.project(q,z) for q in ring];pa,pb=self.project(a,z+rise),self.project(b,z+rise)
        factors=SCHEMATIC_SHADING["roof_face_factors_by_ring_edge"]
        faces=[([p[0],p[1],pb,pa],factors[0]),([p[1],p[2],pb],factors[1]),
               ([p[2],p[3],pa,pb],factors[2]),([p[3],p[0],pa],factors[3])]
        faces.sort(key=lambda f:sum(q[1] for q in f[0])/len(f[0]))
        attrs=self.material_attrs(material_id,"roof")
        parts=[self.path(face,shade(colour,fac),"#4d5b51",.8,close=True,attrs=attrs) for face,fac in faces]
        parts.append(self.path([pa,pb],"none","#4d5b51",1.15,attrs=attrs))
        return "".join(parts)

    def architecture(self):
        chunks=[]
        for model in self.models:
            fid=model["geometry_id"];oid=model["object_id"]
            feature=self.feature_index[fid]
            source_ring=open_ring(feature["geometry"])
            ring=proxy_quad(source_ring);middle=centre(feature["geometry"])
            content=[];level_records=[]
            is_tinted=self.view in {"tinted","temple-detail","palace-detail"}
            plain="#d6dbd3"
            bindings=model["material_bindings"]
            timber=self.colours[bindings["exposed_edge"]] if is_tinted and bindings["exposed_edge"] else plain
            neutral_wall=self.colours[bindings["wall"]] if is_tinted else plain
            roof_colour=self.colours[bindings["roof"]] if is_tinted and bindings["roof"] else "#b2bdb3"
            # A foundation outline is not an upper body; only the specified plinth,
            # published site box or scale patch can carry a conditional model.
            if model["kind"] == "scale_box":
                content.append(self.prism(scale_ring(ring,model["body_inside_base_ratio"]),0,8,neutral_wall,"4 3",.50,
                                          material_id=bindings["wall"],part="scale-box-side",top_part="scale-box-top"))
            else:
                plinth=model.get("plinth")
                if plinth:
                    side=self.colours[plinth["side_material_id"]] if is_tinted else plain
                    cap=self.colours[plinth["top_material_id"]] if is_tinted else plain
                    # The original above-ground plinth ring is raised intact;
                    # the larger subsurface foundation remains a ground outline.
                    content.append('<g data-model-part="plinth">'+self.prism(
                        source_ring,plinth["bottom_z_display_units"],plinth["top_z_display_units"],side,
                        material_id=plinth["side_material_id"],part="plinth-side",
                        top_material_id=plinth["top_material_id"],top_part="plinth-top",top_colour=cap)+'</g>')
                for level in range(model["storeys"]):
                    z0=level*model["storey_advance_display_units"]+model["base_elevation_display_units"]
                    body_z=z0+model["body_height_display_units"]
                    ratio=model["body_inside_base_ratio"]*(1-model["linear_taper_per_storey"]*level)
                    body=scale_ring(ring,ratio)
                    if oid=="r17-yongning-tower" and level==0 and is_tinted:
                        wall=self.colours["mat-vermillion"]
                    else:
                        wall=neutral_wall
                    wall_material=(bindings["painted_first_storey"] if level==0 and bindings["painted_first_storey"]
                                   else bindings["wall"])
                    cap_colour=self.colours[bindings["body_top"]] if is_tinted else plain
                    level_content=self.prism(body,z0,body_z,wall,material_id=wall_material,
                                             top_material_id=bindings["body_top"],top_colour=cap_colour)
                    # Red paint is not propagated to every upper wall.  Exposed
                    # structural edges use a separate conditional wood material.
                    edge_colour=timber
                    for a in body:
                        level_content+=self.path([self.project(a,z0),self.project(a,body_z)],"none",edge_colour,1.4,
                                                 attrs=self.material_attrs(bindings["exposed_edge"],"exposed-edge"))
                    level_content+=self.roof(scale_ring(body,model["eave_overhang_body_ratio"]),body_z,
                                             model["roof_rise_display_units"],roof_colour,bindings["roof"])
                    content.append(f'<g data-storey="{level+1}" data-upper-status="conditional_display_not_measured">{level_content}</g>')
                    level_records.append({"storey":level+1,"centre_xy_m":middle,"centre_z_display_units":(z0+body_z)/2,
                                          "screen_centre_px":self.project(middle,(z0+body_z)/2)})
                if oid=="r17-yongning-tower":
                    last=(model["storeys"]-1)*model["storey_advance_display_units"]+model["base_elevation_display_units"]+model["body_height_display_units"]+model["roof_rise_display_units"]
                    top=last+13
                    gold=self.colours["mat-gold"] if is_tinted else "#8f9c90"
                    iron=self.colours["mat-iron"] if is_tinted else "#8b958c"
                    gold_attrs=self.material_attrs(bindings["finial"],"finial")
                    content.append(self.path([self.project(middle,last),self.project(middle,top)],"none",gold,2.3,attrs=gold_attrs))
                    for j in range(11):
                        z=last+2+j*.7;rad=2.2-j*.08
                        content.append(self.path([self.project([middle[0]-rad,middle[1]],z),self.project([middle[0]+rad,middle[1]],z)],"none",gold,1.05,attrs=f'data-finial-disc="{j+1}" '+gold_attrs))
                    # Slender chains are generic paths, not claimed exact attachment points.
                    last_ring=scale_ring(ring,model["body_inside_base_ratio"]*(1-model["linear_taper_per_storey"]*8)*1.10)
                    for chain_index,a in enumerate(last_ring,1):
                        content.append(self.path([self.project(middle,last+7),self.project(a,last-3.8)],"none",iron,.7,opacity=.70,
                                                 attrs=f'data-chain-index="{chain_index}" '+self.material_attrs(bindings["chains"],"iron-chain")))
                    content.append(f'<circle cx="{self.project(middle,top)[0]:.3f}" cy="{self.project(middle,top)[1]:.3f}" r="1.7" fill="{gold}" {gold_attrs}/>')
            self.level_centres[fid]=level_records
            chunks.append((self.project(middle)[1],self.group(oid,fid,"".join(content),"-upper")))
        # Only source centreline segments are raised.  Missing gaps stay missing.
        for fid,feature in self.feature_index.items():
            if not fid.startswith("r11-yongning-YN11-WALL-"):
                continue
            pts=feature["geometry"]["coordinates"]
            iswest="WALL-W-" in fid
            material="mat-westwall-white" if iswest else "mat-earth"
            col=self.colours[material] if self.view in {"tinted","temple-detail","palace-detail"} else "#d3d9cf"
            # Plane with zero assigned thickness: source is a wall centreline.
            content=[]
            for a,b in zip(pts,pts[1:]):
                face=[self.project(a),self.project(b),self.project(b,4.8),self.project(a,4.8)]
                content.append(self.path(face,col,"#7f887d",.8,close=True,attrs=self.material_attrs(material,"wall-plane")))
                content.append(self.path([self.project(a,4.8),self.project(b,4.8)],"none","#687166",1,
                                         attrs=self.material_attrs(material,"wall-top-edge")))
            chunks.append((sum(self.project(p)[1] for p in pts)/len(pts),self.group("r17-yongning-walls",fid,"".join(content),"-surface")))
        return "".join(content for _,content in sorted(chunks,key=lambda x:x[0]))

    def callout(self, x, y, title, lines, width=322, oid=None):
        height=55+len(lines)*24
        inner=f'<rect x="{x}" y="{y}" width="{width}" height="{height}" rx="8" fill="#f2f1e8" stroke="#d7dace"/>'
        inner+=self.text(x+17,y+29,title,20)
        for i,txt in enumerate(lines):
            inner+=self.text(x+17,y+58+i*24,txt,16,"#626d63")
        return f'<g data-object-id="{oid}" role="button" tabindex="0">{inner}</g>' if oid else inner

    def sidebar(self):
        x=1418; parts=[]
        parts.append(self.text(x,182,"关系与未定项",23))
        parts.append(self.text(x,211,"侧栏为非定位图示，不进入母图。",16,"#697267"))
        parts.append(self.callout(x,238,"太极三殿",["西堂 — 主殿 — 东堂", "东西并列关系有据。", "东堂有尺度，南北错位未定；", "西堂不以对称补出尺寸。"],oid="r17-taiji-east"))
        parts.append(self.callout(x,412,"三号宫门",["仅画早期南半残存尺度片。", "不把 40 × 10 米残片补成整门；", "完整楼层与屋顶留待复核。"],oid="r17-gate3"))
        parts.append(self.callout(x,562,"寺院东门与北门",["东门：来源只给图示点。", "北门：文献记上不施屋；", "图内未定位，不凭中点补门。"],oid="r17-yongning-gate-n"))
        parts.append(self.callout(x,712,"门阙与道路",["两阙开放边按原图保留。", "线位不是连续道路面；", "不以绘图线宽充当古路宽。"],oid="r17-changhe-que-pair"))
        parts.append(self.text(x,893,"画法说明",21))
        parts.append(self.path([[x,919],[x+55,919]],"none","#68756d",1.6))
        parts.append(self.text(x+70,925,"来源轮廓 / 线段",16))
        parts.append(self.path([[x,952],[x+55,952]],"none","#68756d",1.4,"5 4"))
        parts.append(self.text(x+70,958,"尺度片 / 地下范围",16))
        parts.append(self.text(x,997,"上部体量均含条件假设。",17))
        parts.append(self.text(x,1026,"X、Y：来源框的米制尺度",16,"#697267"))
        parts.append(self.text(x,1053,"Z：显示单位，不能据图量高",16,"#697267"))
        parts.append(self.text(x,1095,"颜色用于材料，不表示置信等级。",16,"#697267"))
        if self.view!="plan":
            parts.append(self.text(x,1123,"灰瓦 / 朱色 / 白土 / 木 / 土",16,"#697267"))
        return "".join(parts)

    def label(self, fid, title, note, offset, oid=None):
        feature=self.feature_index[fid]
        p=self.project(centre(feature["geometry"]));x=p[0]+offset[0];y=p[1]+offset[1]
        anchor="end" if offset[0]<0 else "start"
        edge=x+7 if anchor=="end" else x-7
        line=self.path([p,[edge,y-5]],"none","#9ba396",.8)
        text=self.text(x,y,title,18,"#fffdf8",anchor,stroke="#fffdf8",stroke_width="5",stroke_linejoin="round")
        text+=self.text(x,y,title,18,"#34483d",anchor)
        if note:
            text+=self.text(x,y+22,note,14,"#fffdf8",anchor,stroke="#fffdf8",stroke_width="4",stroke_linejoin="round")
            text+=self.text(x,y+22,note,14,"#667266",anchor)
        oid=oid or self.owners[fid]
        return f'<g data-object-id="{oid}">{line}{text}</g>'

    def labels(self):
        if self.view=="temple-detail":
            items=[("r11-yongning-YN11-BUDDHA-HALL","塔北佛殿","刊图基址框；上部条件体量",(70,-140)),
                   ("r11-yongning-YN11-GATE-W","西门两重","东门仅保留来源点",(-40,25)),
                   ("r11-yongning-YN11-GATE-E-MARK","东门图示点","不据点补门基",(28,12)),
                   ("r11-yongning-YN11-TOWER-FOUNDATION","地下地基范围","不能当作塔身宽度",(-215,150))]
        elif self.view=="palace-detail":
            items=[("r11-taiji-scale","太极主殿尺度片","上部体量含假设",(90,-20)),
                   ("r11-gate3-surviving-scale","三号宫门","仅早期南半残存尺度",(70,-22)),
                   ("r11-gate2-scale","二号宫门","尺度片；不补未定门楼",(-70,-8)),
                   ("r11-changhe-gate-main-base","阊阖门三重","层高、屋顶均为显示方案",(90,-22)),
                   ("r11-changhe-gate-west-que","西阙开放边","不补闭合体量",(-50,55)),
                   ("r11-changhe-gate-east-que","东阙开放边","不补闭合体量",(55,70))]
        else:
            items=[("r11-taiji-scale","太极主殿","东西堂见非定位侧栏",(78,-12)),
                   ("r11-gate3-surviving-scale","三号宫门残存片","未补完整门基",(75,-8)),
                   ("r11-gate2-scale","二号宫门尺度片","未补完整立面",(80,15)),
                   ("r11-changhe-gate-main-base","阊阖门与两阙","开放边界保留",(-115,-40)),
                   ("r11-yongning-YN11-TOWER-PLINTH","永宁寺九层塔","地基与塔座分开",(-90,-15)),
                   ("r11-yongning-YN11-BUDDHA-HALL","塔北佛殿","刊图框与上部假设分开",(80,-25)),
                   ("r11-yongning-YN11-GATE-S","南门三重","门基按同一来源尺度",(90,-10 if self.view=="plan" else 40)),
                   ("geo-tongtuo-avenue","御道 / 铜驼街","仅来源线位，不赋予古路宽",(75,90))]
        return "".join(self.label(*v) for v in items)

    def counts(self):
        if self.view!="temple-detail":
            return ""
        parts=[]
        for fid,prefix,xoff in [("r11-yongning-YN11-TOWER-PLINTH","塔",230),
                                 ("r11-yongning-YN11-GATE-S","门",155)]:
            for level in self.level_centres[fid]:
                x,y=level["screen_centre_px"];target=1281 if prefix=="塔" else x+xoff
                start=target-65 if prefix=="塔" else x+30
                parts.append(self.path([[start,y],[target-12,y]],"none","#8c988a",.9))
                parts.append(f'<rect x="{target-4:.2f}" y="{y-13:.2f}" width="42" height="22" rx="3" fill="#fffef9"/>')
                parts.append(self.text(target,y+5,prefix+str(level["storey"]),16))
        return "".join(parts)

    def render(self):
        titles={"plan":"共同平面", "massing":"受控体量", "tinted":"淡彩候选图",
                "temple-detail":"永宁寺计层细图", "palace-detail":"宫门序列与太极殿细图"}
        title=titles[self.view]
        desc="同一 R11 来源几何；局部接入仍含候选绑定。建筑上部为条件体量，X/Y 为来源米制，Z 为显示单位。"
        body=self.ground()
        if self.view!="plan":
            body+=self.architecture()
        labels=self.labels()+self.counts()
        # The same full source geometries are retained in JSON and clipped only
        # for drawing. This visual crop does not close or shorten source records.
        clip=f'<clipPath id="{self.prefix}-plot-clip"><rect x="54" y="164" width="1312" height="1048"/></clipPath>'
        header=self.text(54,53,"北魏洛阳 · 核心区复原工作台",20,"#74816f")
        header+=self.text(54,104,title,36)
        header+=self.text(54,140,"516—528 年综合窗口  /  太极殿组—宫门序列—御道—永宁寺",19,"#687564")
        header+=self.text(1740,64,"R17",30,"#82917a","end")
        footer=self.text(54,1252,"共同平面可回查；来源角色不升级。体量与淡彩共用一台绘图相机，细图仅作统一取景放大。",19)
        footer+=self.text(54,1284,"已核实实地共控点：0  ·  新增实测高度：0  ·  完整历史立面、古地面及精确色值仍未恢复。",16,"#74806f")
        arrow=self.text(91,199,"北",15,"#829079")+self.path([[98,238],[98,208],[93,216],[98,208],[103,216]],"none","#829079",1.5)
        if self.view!="plan":
            # Projected north direction, not a north-up claim for axonometry.
            p0=self.project([250,-1200]);p1=self.project([250,-1100])
            dx,dy=p1[0]-p0[0],p1[1]-p0[1];norm=math.hypot(dx,dy)
            tx,ty=98+dx/norm*36,238+dy/norm*36
            arrow=self.path([[98,238],[tx,ty]],"none","#829079",1.5)+self.text(tx,ty-10,"北",15,"#829079","middle")
        return (f'<svg xmlns="http://www.w3.org/2000/svg" width="1800" height="1320" viewBox="0 0 1800 1320" role="img" aria-labelledby="{self.prefix}-title {self.prefix}-desc">'
                f'<title id="{self.prefix}-title">R17 {e(title)}</title><desc id="{self.prefix}-desc">{e(desc)}</desc><defs>{clip}</defs>'
                '<rect width="1800" height="1320" fill="#faf9f3"/><rect x="54" y="164" width="1312" height="1048" rx="8" fill="#fffef9" stroke="#e3e5db"/>'
                +header+f'<g clip-path="url(#{self.prefix}-plot-clip)">{body}{labels}</g>'+arrow+self.sidebar()+footer+'</svg>')


def build(root=ROOT, render=True):
    root=Path(root);out=root/"research/core-r17";out.mkdir(parents=True,exist_ok=True)
    master=build_geometry(root)
    assignments=feature_objects(master["features"])
    selected_ids={i for ids in assignments.values() for i in ids}
    source_features=[copy.deepcopy(f) for f in master["features"] if f["id"] in selected_ids]
    owners={fid:oid for oid,ids in assignments.items() for fid in ids}
    if len(owners)!=sum(map(len,assignments.values())):
        raise ValueError("A selected geometry cannot silently acquire two owners")
    original_r12=json.loads((root/SOURCE_R12).read_text(encoding="utf-8"))
    baseline={f["id"]:f for f in original_r12["features"]}
    if any(f["geometry"]!=baseline[f["id"]]["geometry"] for f in source_features):
        raise ValueError("R11 source geometry no longer agrees with frozen R12 input")
    colours=copy.deepcopy(MATERIAL_DEFAULTS)
    material_path=out/"materials.json"
    material_data=None
    if material_path.exists():
        material_data=json.loads(material_path.read_text(encoding="utf-8"))
        for item in material_data.get("materials",[]):
            if item.get("id") in colours:
                value=item.get("display",{}).get("base_color_hex")
                if value:
                    colours[item["id"]]=value
    models=model_specs()
    # Canonical model part ground proxies and z coordinates are machine-readable.
    indexed={f["id"]:f for f in source_features}
    for model in models:
        feature=indexed[model["geometry_id"]]
        model["source_geometry_role"]=feature["geometry_role"]
        model["source_placement_status"]=feature["placement_status"]
        model["ground_source_geometry_unchanged"]=copy.deepcopy(feature["geometry"])
        model["upper_proxy_quad_xy_m"]=proxy_quad(open_ring(feature["geometry"]))
        model["material_bindings"]={
            "roof":(None if model["kind"]=="scale_box" else
                    "mat-roof-comparison" if model["object_id"] in {"r17-taiji-main","r17-changhe-main"} else "mat-roof-grey"),
            "wall":"mat-upperwall-hypothesis" if model["object_id"]=="r17-yongning-tower" else "mat-unknown-neutral",
            "body_top":"mat-unknown-neutral",
            "exposed_edge":"mat-wood-hypothesis" if model["kind"]!="scale_box" else None,
            "painted_first_storey":"mat-vermillion" if model["object_id"]=="r17-yongning-tower" else None,
            "finial":"mat-gold" if model["object_id"]=="r17-yongning-tower" else None,
            "chains":"mat-iron" if model["object_id"]=="r17-yongning-tower" else None,
            "scope":"display_material_mapping_does_not_assert_upper_surface_paint_sequence",
        }
        if model["object_id"]=="r17-yongning-tower":
            model["material_bindings"].update(plinth_side="mat-stone-plinth",plinth_top="mat-unknown-neutral")
            model["plinth"]={
                "geometry_id":model["geometry_id"],
                "ground_ring_status":"unaltered_published_plinth_outline",
                "bottom_z_display_units":0,
                "top_z_display_units":model["base_elevation_display_units"],
                "height_display_units":model["base_elevation_display_units"],
                "z_unit":"display_unit_not_metre",
                "historical_height_m":None,
                "source_reported_height_m":2.2,
                "source_id":"SRC-QIAN2017",
                "source_height_used_as_display_height":False,
                "height_note":"1.8为原首层起点的显示值；来源所记2.2米另列，不在本图转换或宣称实测复原。",
                "side_material_id":"mat-stone-plinth",
                "top_material_id":"mat-unknown-neutral",
                "top_material_status":"unknown_surface_display_not_stone_paving",
                "subsurface_foundation_extruded":False,
            }
    contract_path=out/"evidence-contract.json"
    if contract_path.exists():
        contract=json.loads(contract_path.read_text(encoding="utf-8"))
        object_contracts={o["id"]:o for o in contract["objects"]}
        if set(object_contracts)!=set(OBJECT_IDS):
            raise ValueError("Evidence object catalogue and scene object catalogue differ")
        material_contracts={m["id"]:m for m in material_data["materials"]} if material_data else {}
        for oid,ids in assignments.items():
            if set(ids)!=set(object_contracts[oid]["r11_geometry_ids"]):
                raise ValueError("Scene source selection differs from evidence contract: "+oid)
        for model in models:
            oid=model["object_id"];oc=object_contracts[oid]
            fixed=oc["render_contract"]["massing"]["fixed_storeys"]
            if fixed is not None and model["storeys"]!=fixed:
                raise ValueError("Model storeys contradict source constraint: "+oid)
            for value in model["material_bindings"].values():
                if not isinstance(value,str) or not value.startswith("mat-"):
                    continue
                if value not in oc["material_ids"] or oid not in material_contracts[value]["object_ids"]:
                    raise ValueError("Material scope does not allow binding: "+oid+" / "+value)
    objects=[]
    for oid in OBJECT_IDS:
        parts=[copy.deepcopy(m) for m in models if m["object_id"]==oid]
        mode="conditional_upper_massing" if parts else ("ground_source_only" if assignments[oid] else "unlocated_relation_only")
        if oid=="r17-yongning-gates-ew":mode="west_conditional_massing_east_source_point_only"
        if oid=="r17-yongning-walls":mode="conditional_wall_planes"
        if oid=="r17-gate2":mode="transparent_scale_volume_no_roof"
        objects.append({"id":oid,"label":LABELS[oid],"r11_geometry_ids":assignments[oid],
                        "source_roles":{fid:indexed[fid]["geometry_role"] for fid in assignments[oid]},
                        "render_mode":mode,"model_parts":parts,
                        "conditional_wall_planes":([{"geometry_id":fid,"source_geometry_role":indexed[fid]["geometry_role"],
                                                      "height_display_units":4.8,"assigned_thickness_m":None,
                                                      "historical_height_m":None,"z_unit":"display_unit_not_metre",
                                                      "source_line_not_closed":True}
                                                     for fid in assignments[oid] if "WALL-" in fid]
                                                    if oid=="r17-yongning-walls" else []),
                        "material_bindings":([{"source_geometry_ids":[fid for fid in assignments[oid] if "WALL-W-" in fid],
                                               "material_id":"mat-westwall-white","scope":"west_wall_only"},
                                              {"source_geometry_ids":[fid for fid in assignments[oid] if "WALL-W-" not in fid and "WALL-" in fid],
                                               "material_id":"mat-earth","scope":"neutral_display_hypothesis_not_proven_paint"}]
                                             if oid=="r17-yongning-walls" else []),
                        "historical_height_m":None,"field_registration_verified":False})
    source_paths={ref["path"] for f in source_features for ref in f["source_refs"]}
    source_paths.update(ref["path"] for ref in master["sources"])
    source_paths.update([SOURCE_R12,"tools/core_r17_scene.py","tools/city_plan_r11_geometry.py",
                         "tools/prosperity_maps.py","tools/prosperity_gate_geometry.py",
                         "research/city-plan-r11/frame-bindings.json",
                         "research/yongning-structure-colour-v6-20261128/design-parameters.json"])
    if material_path.exists():source_paths.add("research/core-r17/materials.json")
    for path in ["research/core-r17/evidence-contract.json","research/core-r17/sources.json"]:
        if (root/path).exists():source_paths.add(path)
    source_hashes={path:sha(root/path) for path in sorted(source_paths)}
    camera={"schema":"luoyang-core-r17-camera-v1","id":"r17-core-orthographic-drawing-camera-v1",
            "historical_camera_recovered":False,"r12_frozen_h_modified":False,
            "ground_frame_id":master["frame"]["id"],"xy_unit":"source_frame_metre",
            "z_unit":"display_unit_not_metre","azimuth_deg":AZIMUTH,"elevation_deg":ELEVATION,
            "plan_is_orthographic_reading_of_same_ground_geometry":True,
            "massing_and_tinted_share_identical_camera":True,
            "world_crop_xy_m":CORE_BOUNDS,"canvas_px":CANVAS,"views":{},
            "meaning":"一台轴测绘图相机，另有同源地面的正射平面；不是历史摄影相机，也不是独立实地配准。"}
    counts={}; outputs={}
    for view in ("plan","massing","tinted","temple-detail","palace-detail"):
        bounds=([-85,-1795,345,-1360] if view=="temple-detail" else
                [350,-970,650,-180] if view=="palace-detail" else CORE_BOUNDS)
        drawing=Drawing(view,source_features,owners,models,colours,bounds,view.endswith("detail"))
        content=drawing.render()
        path=out/(view+".svg");path.write_text(content,encoding="utf-8")
        if render:
            import cairosvg
            cairosvg.svg2png(bytestring=content.encode("utf-8"),write_to=str(out/(view+".png")),output_width=2700,output_height=1980)
        camera["views"][view]=drawing.camera
        counts[view]=drawing.level_centres
        outputs[view]={"svg":str(path.relative_to(root)),"svg_sha256":sha(path),
                       "png":str((out/(view+".png")).relative_to(root)) if render else None,
                       "canvas_px":CANVAS,"raster_px":[2700,1980] if render else None}
        if render:outputs[view]["png_sha256"]=sha(out/(view+".png"))
    dump(out/"camera.json",camera)
    display={"schema":"luoyang-core-r17-display-parameters-v1","models":models,
             "wall_planes":{"height_display_units":4.8,"assigned_thickness_m":None,
                            "centreline_source_only":True,"missing_segments_closed":False,
                            "west_wall_material":"mat-westwall-white","other_walls_material":"mat-earth",
                            "other_wall_colour_status":"display_hypothesis_not_direct_paint_evidence"},
             "tower_finial":{"extension_display_units":13,"drawn_disks":11,
                              "disk_count_status":"textual_variant_choice_not_unique_confirmed_count",
                              "disk_count_variant_note":"沿用 V6：周校十一重；范正文三十重并列十一异记，本图选择十一而保留异文。",
                              "variant_source_path":"research/yongning-structure-colour-v6-20261128/design-parameters.json",
                              "disk_diameters_and_spacing":"illustrative","iron_chain_paths":"illustrative",
                              "textual_iron_chain_count":4,"drawn_chain_paths":4,
                              "chain_anchors_and_occlusion":"schematic_not_recovered_engineering",
                              "gold_purity_and_technique_known":False},
             "palette_display_parameters":colours,"palette_is_measured_historic_colour":False,
             "surface_shading":copy.deepcopy(SCHEMATIC_SHADING),
             "court_ground":{"new_paving_polygon":False,"white_court_paving_inferred":False,
                             "paper_background_is_not_ground_material":True},
             "road_surface_width_m":None,"roof_topology":"generic_four_hip_planes_display_only",
             "material_confidence_encoded_in_object_colour":False,
             "upper_storey_wall_colour":"tower_upper_only_mat_upperwall_hypothesis; other_unknown_walls_mat_unknown_neutral",
             "northern_gate_footprint_created":False,"eastern_gate_footprint_created":False,
             "taiji_east_west_hall_footprints_created":False,"third_gate_complete_footprint_created":False,
             "source_inputs_sha256":source_hashes}
    dump(out/"display-parameters.json",display)
    scene={"schema":"luoyang-core-r17-scene-v1","version":VERSION,
           "frame_id":master["frame"]["id"],"frame":copy.deepcopy(master["frame"]),
           "source_inputs_sha256":source_hashes,"source_geometry_features":source_features,
           "objects":objects,"camera_ref":"research/core-r17/camera.json",
           "display_parameters_ref":"research/core-r17/display-parameters.json",
           "unknown_relations":[
               {"object_ids":["r17-taiji-west","r17-taiji-main","r17-taiji-east"],"relation":"west_main_east_parallel",
                "mapped":False,"reason":"东堂南北偏移与西堂完整尺度未定；不补对称图形。"},
               {"object_ids":["r17-yongning-gate-n"],"relation":"northern_gate_unroofed",
                "mapped":False,"reason":"文本支持不施屋，但当前刊图无明确门基轮廓与图内定位。"},
           ],"outputs":outputs,"storey_audit":counts,
           "validation":{"source_geometry_exactly_equal_to_r11":True,"matches_frozen_r12_ground_input":True,
                         "source_features_selected":len(source_features),"objects":len(objects),
                         "new_ancient_coordinates":0,"new_verified_heights":0,"new_verified_shared_controls":0,
                         "unknown_points_extruded":False,"remnants_completed":False,
                         "all_new_upper_shapes_are_conditionally_declared":True},
           "limits":["场景复用的是来源框中的候选接入，不是独立现场共同控制。",
                     "地面原图角色全部保留；源图点、尺度片、部分残存片与完整轮廓不互相替代。",
                     "所有上部体量、层高、收分、屋顶和构件细节均是显式显示方案，不提供历史测量高度。",
                     "灰黑瓦、局部朱色、西墙浅色、金与铁按证据部位区分；其余色值保留显示假设。",
                     "本图不补全宫城北墙、寺院北门、太极东西堂、完整三号门，也不恢复古河岸和完整街坊。",
                     "平面正射视图与轴测鸟瞰共用世界几何；放大细图保持轴测方向，仅改变统一取景比例。"]}
    dump(out/"scene.json",scene)
    print(json.dumps({"version":VERSION,"objects":len(objects),"source_features":len(source_features),
                      "views":list(outputs),"new_verified_heights":0,"output_directory":str(out)},ensure_ascii=False))
    return scene


if __name__=="__main__":
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--root",type=Path,default=ROOT)
    parser.add_argument("--no-render",action="store_true")
    args=parser.parse_args()
    build(args.root,render=not args.no_render)
