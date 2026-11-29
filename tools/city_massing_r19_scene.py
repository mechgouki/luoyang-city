#!/usr/bin/env python3
"""R19: untextured city massing on the immutable R18 ground.

This generator reads archived JSON only.  It deliberately does not import or
invoke either the R11 ground builder or the R17 scene builder.  Every map mark
and every conditional surface carries its original world vertices in the SVG;
all view transforms are documented in camera.json for independent checking.
"""
from __future__ import annotations

import argparse
import copy
import hashlib
import io
import json
import math
from pathlib import Path
import xml.etree.ElementTree as ET

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "research/city-massing-r19"
VERSION = "city-massing-r19.1"
BASELINE = "ec84c8e9f2fda56c4fd07d27eca2a461d083482d"
GROUND = "research/homepage-plan-r18/plan.json"
R17_SCENE = "research/core-r17/scene.json"
R17_PARAMS = "research/core-r17/display-parameters.json"
R17_SOURCES = "research/core-r17/sources.json"
SVG = "http://www.w3.org/2000/svg"
ET.register_namespace("", SVG)
FONT = "Noto Sans CJK SC, sans-serif"
CANVAS = [3200, 2100]
CORE_BOUNDS = [-105, -1810, 1035, -175]
AZIMUTH = 15.0
ELEVATION = 35.0
INK = "#252525"
MID = "#666666"
FAINT = "#adadad"
PAPER = "#fcfcfc"
BASE = "#c9c9c9"


def read(rel):
    return json.loads((ROOT / rel).read_text(encoding="utf-8"))


def digest(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def value_digest(value):
    return hashlib.sha256(json.dumps(value, sort_keys=True, separators=(",", ":"),
                                     ensure_ascii=False).encode()).hexdigest()


def dump(path, value):
    Path(path).write_text(json.dumps(value, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")


def el(parent, tag, **attrs):
    return ET.SubElement(parent, f"{{{SVG}}}{tag}",
                         {k.replace("_", "-"): str(v) for k, v in attrs.items() if v is not None})


def text(parent, x, y, value, size=28, fill=INK, **attrs):
    node = el(parent, "text", x=f"{x:.3f}", y=f"{y:.3f}", font_size=size,
              font_family=FONT, fill=fill, **attrs)
    node.text = str(value)
    return node


def lines(parent, x, y, values, size=25, leading=42, fill=MID, **attrs):
    for i, value in enumerate(values):
        text(parent, x, y + i * leading, value, size, fill, **attrs)


def xy_points(geometry):
    coords = geometry["coordinates"]
    if geometry["type"] == "Point":
        return [coords]
    if geometry["type"] == "LineString":
        return coords
    return [p for ring in coords for p in ring]


def paths(geometry):
    if geometry["type"] == "Point":
        return [[geometry["coordinates"]]]
    if geometry["type"] == "LineString":
        return [geometry["coordinates"]]
    return geometry["coordinates"]


def centre(geometry):
    pts = xy_points(geometry)
    if len(pts) > 1 and pts[0] == pts[-1]:
        pts = pts[:-1]
    return [sum(p[k] for p in pts) / len(pts) for k in (0, 1)]


def strip_materials(value):
    """Retain R17 geometry/display assumptions without importing its materials."""
    if isinstance(value, list):
        return [strip_materials(v) for v in value]
    if isinstance(value, dict):
        return {k: strip_materials(v) for k, v in value.items()
                if not any(word in k.lower() for word in ("material", "colour", "color", "palette"))}
    return copy.deepcopy(value)


def raw_matrix(kind):
    if kind == "plan":
        return [[1.0, 0.0, 0.0], [0.0, -1.0, 0.0]]
    az, elev = math.radians(AZIMUTH), math.radians(ELEVATION)
    return [[math.cos(az), math.sin(az), 0.0],
            [math.sin(az) * math.sin(elev), -math.cos(az) * math.sin(elev), -math.cos(elev)]]


def raw_project(matrix, point):
    point = list(point) + [0] * (3 - len(point))
    return [sum(row[k] * point[k] for k in range(3)) for row in matrix]


def project(view, point):
    raw = raw_project(view["raw_projection_matrix"], point)
    return [view["uniform_scale"] * raw[k] + view["translation_px"][k] for k in (0, 1)]


def make_view(identifier, kind, bounds, box, meshes, *, svg_file):
    xmin, ymin, xmax, ymax = bounds
    corners = [[xmin, ymin, 0], [xmax, ymin, 0], [xmax, ymax, 0], [xmin, ymax, 0]]
    samples = corners[:]
    if kind != "plan":
        samples += [p for m in meshes for p in m["world_vertices"]
                    if xmin <= p[0] <= xmax and ymin <= p[1] <= ymax]
    matrix = raw_matrix(kind)
    uv = [raw_project(matrix, p) for p in samples]
    us, vs = zip(*uv)
    raw_bounds = [min(us), min(vs), max(us), max(vs)]
    x, y, width, height = box
    scale = min(width / (max(us) - min(us)), height / (max(vs) - min(vs)))
    translation = [x + (width - scale * (max(us) - min(us))) / 2 - scale * min(us),
                   y + (height - scale * (max(vs) - min(vs))) / 2 - scale * min(vs)]
    return {"id": identifier, "kind": kind, "scope": "city" if identifier == "city" else "core", "svg_file": svg_file, "canvas_px": CANVAS,
            "ground_frame_id": "r11-xian1980-source-local-aeqd", "world_bounds_xy_m": bounds,
            "pixel_viewport": box, "raw_projection_matrix": matrix,
            "raw_projected_bounds": raw_bounds, "uniform_scale": scale,
            "translation_px": translation,
            "world_xyz_to_svg_matrix": [[scale * q for q in matrix[0]] + [translation[0]],
                                        [scale * q for q in matrix[1]] + [translation[1]],
                                        [0, 0, 0, 1]],
            "azimuth_deg": None if kind == "plan" else AZIMUTH,
            "elevation_deg": 90.0 if kind == "plan" else ELEVATION,
            "xy_unit": "source_frame_metre", "z_unit": "display_unit_not_metre",
            "fit_method": "one_uniform_scale_and_translation_from_projected_bounds",
            "per_object_transforms": False, "ground_crop_polygon_xyz": corners,
            "ground_crop_role": "reading_window_not_historic_boundary"}


def scale_ring(ring, ratio):
    mid = [sum(p[k] for p in ring) / len(ring) for k in (0, 1)]
    return [[mid[k] + ratio * (p[k] - mid[k]) for k in (0, 1)] for p in ring]


def xyz(ring, z):
    return [[p[0], p[1], z] for p in ring]


def build_meshes(models, walls, features, params):
    meshes = []
    matrix = raw_matrix("axonometric")

    def add(model, part, vertices, factor=1.0, *, storey=None, primitive="polygon", dash="", opacity=1):
        fid, oid = model["geometry_id"], model["object_id"]
        identifier = f"mesh-{len(meshes):04d}"
        meshes.append({"id": identifier, "geometry_id": fid, "feature_id": fid,
                       "object_id": oid, "part": part, "storey": storey,
                       "world_vertices": vertices, "primitive": primitive,
                       "neutral_base_colour": BASE, "schematic_shading_factor": factor,
                       "stroke_dasharray": dash, "opacity": opacity,
                       "z_unit": "display_unit_not_metre",
                       "status": "conditional_display_not_archaeologically_recovered"})

    def prism(model, ring, z0, z1, prefix, *, storey=None, dash="", opacity=1):
        faces = []
        for i, a in enumerate(ring):
            b = ring[(i + 1) % len(ring)]
            depth = sum(raw_project(matrix, p)[1] for p in [a, b]) / 2
            faces.append((depth, i, [[*a, z0], [*b, z0], [*b, z1], [*a, z1]]))
        for order, (_, index, vertices) in enumerate(sorted(faces)):
            add(model, f"{prefix}-side-{index}", vertices,
                params["surface_shading"]["prism_side_factors_back_to_front"][order % 4],
                storey=storey, dash=dash, opacity=opacity)
        add(model, f"{prefix}-top", xyz(ring, z1), params["surface_shading"]["prism_top_factor"],
            storey=storey, dash=dash, opacity=opacity)

    def roof(model, ring, z, rise, storey):
        west = [(ring[0][k] + ring[3][k]) / 2 for k in (0, 1)]
        east = [(ring[1][k] + ring[2][k]) / 2 for k in (0, 1)]
        a = [west[k] * .76 + east[k] * .24 for k in (0, 1)] + [z + rise]
        b = [west[k] * .24 + east[k] * .76 for k in (0, 1)] + [z + rise]
        p = xyz(ring, z)
        faces = [[p[0], p[1], b, a], [p[1], p[2], b], [p[2], p[3], a, b], [p[3], p[0], a]]
        ranked = sorted(enumerate(faces), key=lambda item: sum(raw_project(matrix, q)[1] for q in item[1]) / len(item[1]))
        for index, vertices in ranked:
            add(model, f"roof-face-{index}", vertices,
                params["surface_shading"]["roof_face_factors_by_ring_edge"][index], storey=storey)
        add(model, "roof-ridge", [a, b], .9, storey=storey, primitive="polyline")

    for model in models:
        ring = copy.deepcopy(model["upper_proxy_quad_xy_m"])
        fid = model["geometry_id"]
        original_ring = features[fid]["geometry"]["coordinates"][0]
        original_ring = original_ring[:-1] if original_ring[-1] == original_ring[0] else original_ring
        if model["kind"] == "scale_box":
            prism(model, scale_ring(ring, model["body_inside_base_ratio"]),
                  model["base_elevation_display_units"], model["body_height_display_units"],
                  "scale-box", storey=1, dash="5 4", opacity=.48)
            continue
        if model.get("plinth"):
            plinth = model["plinth"]
            prism(model, original_ring, plinth["bottom_z_display_units"],
                  plinth["top_z_display_units"], "plinth")
        for level in range(model["storeys"]):
            z0 = level * model["storey_advance_display_units"] + model["base_elevation_display_units"]
            body_z = z0 + model["body_height_display_units"]
            ratio = model["body_inside_base_ratio"] * (1 - model["linear_taper_per_storey"] * level)
            body = scale_ring(ring, ratio)
            prism(model, body, z0, body_z, "body", storey=level + 1)
            roof(model, scale_ring(body, model["eave_overhang_body_ratio"]), body_z,
                 model["roof_rise_display_units"], level + 1)
        if model["object_id"] == "r17-yongning-tower":
            middle = centre(features[fid]["geometry"])
            last = ((model["storeys"] - 1) * model["storey_advance_display_units"]
                    + model["base_elevation_display_units"] + model["body_height_display_units"]
                    + model["roof_rise_display_units"])
            top = last + params["tower_finial"]["extension_display_units"]
            add(model, "finial-axis", [[*middle, last], [*middle, top]], .8, primitive="polyline")
            for j in range(params["tower_finial"]["drawn_disks"]):
                z, radius = last + 2 + j * .7, 2.2 - j * .08
                add(model, f"finial-disc-{j + 1}", [[middle[0] - radius, middle[1], z],
                                                    [middle[0] + radius, middle[1], z]], .8, primitive="polyline")
            last_ring = scale_ring(ring, model["body_inside_base_ratio"] *
                                   (1 - model["linear_taper_per_storey"] * (model["storeys"] - 1)) *
                                   model["eave_overhang_body_ratio"])
            for index, a in enumerate(last_ring, 1):
                add(model, f"finial-chain-{index}", [[*middle, last + 7], [*a, last - 3.8]],
                    .8, primitive="polyline", opacity=.7)
    for wall in walls:
        model = {"object_id": "r17-yongning-walls", "geometry_id": wall["geometry_id"]}
        pts = features[wall["geometry_id"]]["geometry"]["coordinates"]
        z = wall["height_display_units"]
        for index, (a, b) in enumerate(zip(pts, pts[1:])):
            add(model, f"wall-plane-segment-{index}", [[*a, 0], [*b, 0], [*b, z], [*a, z]], 1.0)
            add(model, f"wall-top-segment-{index}", [[*a, z], [*b, z]], .9, primitive="polyline")
    return meshes


def shade(colour, factor):
    rgb = [int(colour[i:i + 2], 16) for i in (1, 3, 5)]
    return "#" + "".join(f"{max(0, min(255, round(channel * factor))):02x}" for channel in rgb)


def point_string(points):
    return " ".join(f"{p[0]:.6f},{p[1]:.6f}" for p in points)


def root_svg(number, title_value, subtitle, right_note):
    root = ET.Element(f"{{{SVG}}}svg", {"width": str(CANVAS[0]), "height": str(CANVAS[1]),
                                     "viewBox": f"0 0 {CANVAS[0]} {CANVAS[1]}",
                                     "role": "img", "aria-labelledby": f"plate-{number}-title"})
    el(root, "title", id=f"plate-{number}-title").text = title_value
    el(root, "desc").text = "R18原始地面与R17条件显示体量；灰白无材质，Z不是米制古高。"
    el(root, "rect", x=0, y=0, width=CANVAS[0], height=CANVAS[1], fill=PAPER)
    text(root, 80, 80, "历史研究项目  /  北魏洛阳", 25, MID, letter_spacing="2")
    text(root, 80, 161, title_value, 62, INK, font_weight="500")
    text(root, 84, 218, subtitle, 27, MID)
    text(root, 3120, 82, f"R19  /  {number}", 28, MID, text_anchor="end", letter_spacing="3")
    text(root, 3120, 218, right_note, 25, MID, text_anchor="end")
    el(root, "line", x1=80, y1=258, x2=3120, y2=258, stroke=INK, stroke_width=2)
    return root


def panel(root, x, y, width, height, number, title_value, subtitle):
    el(root, "rect", x=x, y=y, width=width, height=height, fill="#ffffff", stroke="#dddddd", stroke_width=1.5)
    text(root, x + 28, y + 47, number, 24, MID, letter_spacing="2")
    text(root, x + 96, y + 47, title_value, 31, INK, font_weight="500")
    text(root, x + 28, y + 88, subtitle, 22, MID)
    el(root, "line", x1=x + 28, y1=y + 115, x2=x + width - 28, y2=y + 115, stroke="#e5e5e5")


def add_view(root, view, features, meshes, *, core_only=False):
    defs = root.find(f"{{{SVG}}}defs")
    if defs is None:
        defs = el(root, "defs")
    clip = el(defs, "clipPath", id="clip-" + view["id"])
    el(clip, "polygon", points=point_string([project(view, p) for p in view["ground_crop_polygon_xyz"]]))
    # Ground is cropped in its own plane; conditional surfaces get the enclosing
    # viewport rather than a flattened ground mask, so towers are not cut off.
    upper_clip = el(defs, "clipPath", id="upper-clip-" + view["id"])
    x, y, w, h = view["pixel_viewport"]
    el(upper_clip, "rect", x=x - 3, y=y - 3, width=w + 6, height=h + 6)
    group = el(root, "g", id=view["id"], data_projection_view=view["id"])
    ground = el(group, "g", data_layer="source-ground", clip_path=f"url(#clip-{view['id']})")
    records = []
    visible = [f for f in features if f.get("default_visible", True)]
    if core_only:
        visible = [f for f in visible if f["id"] in view["requested_core_geometry_ids"]]
    visible.sort(key=lambda f: (f["geometry"]["type"] == "Point", f["layer"] == "candidate"))
    for feature in visible:
        fid, geom, role = feature["id"], feature["geometry"], feature["geometry_role"]
        fg = el(ground, "g", data_feature_id=fid, data_source_role=role,
                data_geometry_sha256=feature.get("geometry_sha256", value_digest(geom)),
                data_default_visible="true", data_placement_status=feature.get("placement_status", ""))
        el(fg, "title").text = feature["label"] + " · " + fid
        stroke, width, dash, fill = "#888888", 1.5, "", "none"
        if core_only:
            width, stroke = 1.7, "#777777"
        if "wall" in fid.lower():
            width, stroke = (2.4 if not core_only else 2.0), "#616161"
        if "road" in fid.lower() or "tongtuo" in fid:
            width, stroke = (1.8 if core_only else 1.3), "#999999"
        line_style = feature.get("source_rendering", {}).get("line_style")
        line_style = line_style or feature.get("source_legend", {}).get("outline_line_style")
        if line_style in {"dashed", "dash"} or "scale_template" in role:
            dash = "7 5"
        if "underground" in fid or "FOUNDATION" in fid:
            dash, stroke = "3 5", "#9d9d9d"
        if "partial" in role:
            dash = "7 4 1 4"
        if geom["type"] == "Polygon" and "FOUNDATION" not in fid:
            fill = "#eeeeee" if core_only else "#e5e5e5"
        screen_paths = []
        for index, path in enumerate(paths(geom)):
            world = [[p[0], p[1], 0] for p in path]
            projected = [project(view, p) for p in world]
            screen_paths.append(projected)
            attrs = dict(data_feature_id=fid, data_projection_view=view["id"],
                         data_world_vertices=json.dumps(world, separators=(",", ":")),
                         data_part="source-geometry", data_source_role=role, data_path_index=index,
                         data_geometry_sha256=feature.get("geometry_sha256", value_digest(geom)))
            if geom["type"] == "Point":
                candidate = feature["layer"] == "candidate"
                radius = 3.6 if candidate else 4.5
                el(fg, "circle", cx=f"{projected[0][0]:.6f}", cy=f"{projected[0][1]:.6f}",
                   r=radius, fill="#ffffff", stroke="#999999" if candidate else "#555555",
                   stroke_width=1.2 if candidate else 1.7,
                   data_symbol_radius_unit="screen_px_not_ground_footprint", **attrs)
            else:
                el(fg, "polygon" if geom["type"] == "Polygon" else "polyline",
                   points=point_string(projected), fill=fill, stroke=stroke,
                   stroke_width=width, stroke_dasharray=dash or None,
                   stroke_linejoin="round", stroke_linecap="round", **attrs)
        records.append({"feature_id": fid, "source_geometry_sha256": value_digest(geom),
                        "world_paths_xyz": [[[p[0], p[1], 0] for p in path] for path in paths(geom)],
                        "projected_paths_px": screen_paths, "clipped_to_reading_window": True})
    rendered_mesh_ids = []
    if view["kind"] != "plan":
        upper = el(group, "g", data_layer="conditional-upper-display", clip_path=f"url(#upper-clip-{view['id']})")
        batches = {}
        index = {f["id"]: f for f in features}
        for mesh in meshes:
            batches.setdefault((mesh["object_id"], mesh["geometry_id"]), []).append(mesh)
        ordered = sorted(batches, key=lambda k: project(view, centre(index[k[1]]["geometry"]))[1])
        for oid, fid in ordered:
            obj = el(upper, "g", data_object_id=oid, data_feature_id=fid,
                     data_upper_status="conditional_display_not_archaeologically_recovered")
            for mesh in batches[(oid, fid)]:
                points = [project(view, p) for p in mesh["world_vertices"]]
                fill = shade(BASE, mesh["schematic_shading_factor"]) if mesh["primitive"] == "polygon" else "none"
                # A single neutral base is used for body, roof, plinth and walls.
                # Differences are only the archived nonphysical face shading.
                el(obj, mesh["primitive"], points=point_string(points), fill=fill,
                   stroke="#686868", stroke_width=.85 if core_only else .75,
                   stroke_linejoin="round", stroke_linecap="round",
                   stroke_dasharray=mesh["stroke_dasharray"] or None, opacity=mesh["opacity"],
                   data_mesh_id=mesh["id"], data_object_id=oid, data_feature_id=fid,
                   data_projection_view=view["id"], data_part=mesh["part"], data_storey=mesh["storey"],
                   data_world_vertices=json.dumps(mesh["world_vertices"], separators=(",", ":")),
                   data_surface_role="untextured_display", data_z_unit="display_unit_not_metre",
                   data_neutral_base_colour=BASE,
                   data_schematic_shading_factor=mesh["schematic_shading_factor"])
                rendered_mesh_ids.append(mesh["id"])
    view["drawn_feature_ids"] = sorted(f["id"] for f in visible)
    view["drawn_mesh_ids"] = rendered_mesh_ids
    return {"view_id": view["id"], "features": records, "rendered_mesh_ids": rendered_mesh_ids}


def leader(root, view, feature, title_value, note, offset, *, size=25, z=0):
    p = project(view, centre(feature["geometry"]) + [z])
    x, y = p[0] + offset[0], p[1] + offset[1]
    anchor = "end" if offset[0] < 0 else "start"
    edge = x + 12 if anchor == "end" else x - 12
    group = el(root, "g", data_annotation_for=feature["id"], data_annotation_view=view["id"])
    el(group, "polyline", points=point_string([p, [edge, y - 8]]), stroke="#a0a0a0",
       stroke_width=1.1, fill="none")
    # White text halo leaves thin source lines readable underneath the labels.
    for value, yy, ss, colour in [(title_value, y, size, INK), (note, y + size + 9, size - 5, MID)]:
        if not value:
            continue
        text(group, x, yy, value, ss, PAPER, text_anchor=anchor, stroke=PAPER,
             stroke_width=6, stroke_linejoin="round", paint_order="stroke")
        text(group, x, yy, value, ss, colour, text_anchor=anchor)


def compass(root, view, x, y, length=72):
    g = el(root, "g", data_annotation="direction-glyph")
    matrix = view["raw_projection_matrix"]
    for label_value, vector in [("N", [0, 1, 0]), ("E", [1, 0, 0])]:
        u, v = raw_project(matrix, vector)
        norm = math.hypot(u, v)
        end = [x + u / norm * length, y + v / norm * length]
        el(g, "line", x1=x, y1=y, x2=end[0], y2=end[1], stroke="#555555", stroke_width=1.8)
        text(g, end[0] + (8 if u >= 0 else -8), end[1] - 7, label_value, 22, MID,
             text_anchor="start" if u >= 0 else "end")
    el(g, "circle", cx=x, cy=y, r=3, fill="#555555")


def scale_bar(root, view, x, y, length, label_value):
    delta = raw_project(view["raw_projection_matrix"], [length, 0, 0])
    dx, dy = [q * view["uniform_scale"] for q in delta]
    el(root, "line", x1=x, y1=y, x2=x + dx, y2=y + dy, stroke=INK, stroke_width=3)
    for tx, ty in [(x, y), (x + dx, y + dy)]:
        el(root, "line", x1=tx, y1=ty - 7, x2=tx, y2=ty + 7, stroke=INK, stroke_width=2)
    text(root, x, y + max(0, dy) + 38, label_value, 22, MID)


def footer(root, number):
    el(root, "line", x1=80, y1=1995, x2=3120, y2=1995, stroke="#bdbdbd")
    text(root, 80, 2043, "R18 地面不变  ·  X/Y：来源框米制尺度  ·  Z：显示单位，不能据图量古高", 24, MID)
    text(root, 3120, 2043, f"city-massing-r19.1  /  {number}     2026.11.29", 23, MID, text_anchor="end")


def legend_item(root, x, y, kind, label_value):
    if kind == "point":
        el(root, "circle", cx=x + 20, cy=y - 8, r=5, fill="white", stroke="#888888", stroke_width=1.6)
    elif kind == "mass":
        el(root, "polygon", points=f"{x},{y-18} {x+30},{y-23} {x+42},{y-12} {x+12},{y-6}",
           fill="#d2d2d2", stroke="#686868")
        el(root, "polygon", points=f"{x+12},{y-6} {x+42},{y-12} {x+42},{y+3} {x+12},{y+9}",
           fill="#bbbbbb", stroke="#686868")
    else:
        el(root, "line", x1=x, y1=y - 8, x2=x + 45, y2=y - 8, stroke="#777777", stroke_width=2,
           stroke_dasharray="6 4" if kind == "dash" else None)
    text(root, x + 65, y, label_value, 24, MID)


def city_plate(plan, meshes, features):
    root = root_svg("01", "全城无材质体量图", "北魏洛阳 · 516—528 年工作时层 · 沿用 R18 共同布局",
                    "灰白体块 / 非物理明暗 / 无材质色")
    panel(root, 80, 300, 2130, 1460, "A", "全城同源轴测", "全城指取景覆盖；现有上部体量集中在核心区。")
    panel(root, 2260, 300, 860, 1460, "B", "核心区同向放大", "与左图同一地面、同一方向，仅统一放大。")
    city_bounds = plan["publication_views"][0]["world_bounds_xy_m"]
    city = make_view("city", "axonometric", city_bounds, [130, 480, 2025, 1110], meshes, svg_file="city-massing.svg")
    inset = make_view("city-core-axon", "axonometric", CORE_BOUNDS, [2320, 478, 730, 1060], meshes, svg_file="city-massing.svg")
    inset["requested_core_geometry_ids"] = plan["core_geometry_ids"]
    audit = [add_view(root, city, features, meshes), add_view(root, inset, features, meshes, core_only=True)]
    index = {f["id"]: f for f in features}
    crop = [[CORE_BOUNDS[0], CORE_BOUNDS[1]], [CORE_BOUNDS[2], CORE_BOUNDS[1]],
            [CORE_BOUNDS[2], CORE_BOUNDS[3]], [CORE_BOUNDS[0], CORE_BOUNDS[3]]]
    projected = [project(city, p) for p in crop]
    el(root, "polygon", points=point_string(projected), fill="none", stroke="#3f3f3f", stroke_width=1.8,
       stroke_dasharray="10 7", data_annotation="core-reading-window-not-ancient-boundary")
    pp = project(city, [CORE_BOUNDS[2], CORE_BOUNDS[3]])
    text(root, pp[0] + 20, pp[1] - 10, "B 核心阅读窗", 25, INK)
    el(root, "polyline", points=point_string([[pp[0] + 12, pp[1] + 8], [2198, 570], [2260, 570]]),
       fill="none", stroke="#aaaaaa", stroke_width=1.3, stroke_dasharray="5 7")
    leader(root, city, index["geo-jinyong-bing-reference"], "金墉丙城", "来源标位", (-130, -55), size=27)
    leader(root, city, index["geo-jianchun-gate"], "建春门", "来源标位", (125, -5), size=25)
    leader(root, city, index["geo-ximing-gate"], "西明门", "来源标位", (-105, 28), size=25)
    # Broad region names describe the published layout window, not new boundaries.
    text(root, 430, 1190, "西部候选标位", 30, "#939393", letter_spacing="3")
    text(root, 1655, 1200, "东部候选标位", 30, "#939393", letter_spacing="3")
    text(root, 1030, 1518, "南部候选标位", 30, "#939393", letter_spacing="3")
    compass(root, city, 200, 530)
    scale_bar(root, city, 150, 1645, 1000, "1 km · X 向地面图尺")
    text(root, 2160, 1705, "空白区继续未定", 24, MID, text_anchor="end")
    leader(root, inset, index["r11-taiji-scale"], "太极主殿", "条件占位", (68, -18), size=25, z=20)
    leader(root, inset, index["r11-changhe-gate-main-base"], "阊阖门", "三层条件体量", (70, -20), size=25, z=27)
    leader(root, inset, index["r11-yongning-YN11-TOWER-PLINTH"], "永宁寺塔", "九层条件体量", (72, -80), size=25, z=55)
    text(root, 2310, 1632, "7 个既有条件模型  ·  7 段条件墙面", 25, INK)
    lines(root, 2310, 1677, ["高度、收分与屋顶为显示假定。", "详细正射与体量对照见图 02。"], 23, 36)
    legend_item(root, 100, 1840, "line", "来源轮廓 / 遗存线")
    legend_item(root, 620, 1840, "dash", "尺度片 / 地下范围")
    legend_item(root, 1150, 1840, "point", "候选或来源标点")
    legend_item(root, 1650, 1840, "mass", "条件上部体量")
    lines(root, 100, 1904, ["237 项原地面几何完整保留；默认隐藏的 25 项继续隐藏。候选点不生长为街坊或院落。"], 25, 40)
    text(root, 2305, 1841, "新增定位坐标", 23, MID)
    text(root, 2305, 1913, "0", 62, INK)
    lines(root, 2420, 1877, ["未新增普通街坊", "岸线与古地形继续未定"], 24, 39)
    footer(root, "01")
    return ET.tostring(root, encoding="unicode"), [city, inset], audit


def core_labels(root, view, index, *, plan=False):
    if plan:
        entries = [
            ("r11-taiji-scale", "01 太极主殿尺度片", "约 100 × 60 m；上部未证", (95, 8), 0),
            ("r11-gate3-surviving-scale", "三号宫门残部", "只保留早期南半尺度片", (-125, -20), 0),
            ("r11-gate2-scale", "02 二号宫门尺度片", "约 44.5 × 24 m", (105, -15), 0),
            ("r11-changhe-gate-main-base", "03 阊阖门主门基", "两阙开放边保持原形", (105, 30), 0),
            ("r11-yongning-YN11-BUDDHA-HALL", "04 佛殿图示框", "基址身份保留", (110, -38), 0),
            ("r11-yongning-YN11-TOWER-PLINTH", "05 塔基座 / 地基", "地基不挤出为塔身", (120, 13), 0),
            ("r11-yongning-YN11-GATE-W", "06 西门基址", "仅此门基承接条件上部", (-105, -30), 0),
            ("r11-yongning-YN11-GATE-S", "07 南门基址", "原图示轮廓", (110, 40), 0),
            ("r11-yongning-YN11-GATE-E-MARK", "东门只保留点", "", (345, 55), 0),
        ]
    else:
        entries = [
            ("r11-taiji-scale", "01 太极主殿", "占位体量；层数与屋顶未证", (125, -35), 20),
            ("r11-gate3-surviving-scale", "三号宫门仍为残部", "无上部模型", (-135, -35), 0),
            ("r11-gate2-scale", "02 二号宫门", "透明低框，只表达尺度", (130, -55), 8),
            ("r11-changhe-gate-main-base", "03 阊阖门", "三层；层高与屋顶为条件值", (140, 16), 29),
            ("r11-yongning-YN11-BUDDHA-HALL", "04 佛殿", "单体占位，立面未证", (200, -105), 17),
            ("r11-yongning-YN11-TOWER-PLINTH", "05 永宁寺九层塔", "层数有文献；高度仍用显示值", (220, -15), 70),
            ("r11-yongning-YN11-GATE-W", "06 西门", "二层条件体量", (-80, -20), 19),
            ("r11-yongning-YN11-GATE-S", "07 南门", "三层条件体量", (140, 65), 26),
            ("r11-yongning-YN11-GATE-E-MARK", "东门点未挤出", "", (105, 10), 0),
        ]
    for fid, title_value, note, offset, z in entries:
        leader(root, view, index[fid], title_value, note, offset, size=24, z=z)


def core_plate(plan, meshes, features):
    root = root_svg("02", "核心区放大对照", "同一组原始地面 · 左：正射参考 · 右：与全城相同方向的条件体量",
                    "15 个对象组 / 34 项核心地面")
    panel(root, 80, 300, 1480, 1450, "A", "正射地面", "来源轮廓、尺度片、点与残部，逐项保持原身份。")
    panel(root, 1620, 300, 1500, 1450, "B", "同向无材质体量", "层数与条件显示沿用 R17；视窗只作统一等比取景。")
    plan_view = make_view("core-plan", "plan", CORE_BOUNDS, [185, 470, 1260, 1120], meshes, svg_file="core-comparison.svg")
    axon = make_view("core-axon", "axonometric", CORE_BOUNDS, [1700, 475, 1290, 1100], meshes, svg_file="core-comparison.svg")
    for view in [plan_view, axon]:
        view["requested_core_geometry_ids"] = plan["core_geometry_ids"]
    audit = [add_view(root, plan_view, features, meshes, core_only=True), add_view(root, axon, features, meshes, core_only=True)]
    index = {f["id"]: f for f in features}
    core_labels(root, plan_view, index, plan=True)
    core_labels(root, axon, index)
    compass(root, plan_view, 190, 565, 65)
    compass(root, axon, 1730, 565, 65)
    scale_bar(root, plan_view, 150, 1640, 200, "200 m · 地面图尺")
    scale_bar(root, axon, 1690, 1630, 200, "200 m · X 向地面图尺")
    text(root, 1498, 1695, "上部模型另见右图", 23, MID, text_anchor="end")
    text(root, 3060, 1695, "屋顶与墙身同一中性底色", 23, MID, text_anchor="end")
    el(root, "line", x1=80, y1=1800, x2=3120, y2=1800, stroke="#dddddd")
    text(root, 90, 1854, "同源地面", 28, INK, font_weight="500")
    lines(root, 90, 1900, ["原 ID 与坐标一一对应，未重新摆放。", "底图仅此 34 项；两栏可逐项对照。"], 24, 39)
    text(root, 1050, 1854, "条件上部", 28, INK, font_weight="500")
    lines(root, 1050, 1900, ["7 个模型与 7 段墙面；Z 仍为显示单位。", "九层塔、三层门楼不据示意图读取古高。"], 24, 39)
    text(root, 2100, 1854, "继续留白", 28, INK, font_weight="500")
    lines(root, 2100, 1900, ["太极东西堂、寺北门无占地，不补齐。", "东门是点；三号宫门与两阙开放边保持残部。"], 24, 39)
    footer(root, "02")
    return ET.tostring(root, encoding="unicode"), [plan_view, axon], audit


def verify_svg_geometry(svg_text, views, meshes, feature_index):
    """Read actual emitted coordinates and independently compare the transform."""
    root = ET.fromstring(svg_text)
    index = {v["id"]: v for v in views}
    mesh_index = {m["id"]: m for m in meshes}
    worst = 0.0
    primitive_count = 0
    vertex_count = 0
    feature_ids, mesh_ids = set(), set()
    for node in root.iter():
        if "data-world-vertices" not in node.attrib:
            continue
        world = json.loads(node.attrib["data-world-vertices"])
        view = index[node.attrib["data-projection-view"]]
        expected = [project(view, p) for p in world]
        if node.tag.endswith("circle"):
            actual = [[float(node.attrib["cx"]), float(node.attrib["cy"])]]
        else:
            actual = [[float(v) for v in pair.split(",")] for pair in node.attrib["points"].split()]
        assert len(expected) == len(actual)
        worst = max(worst, *(abs(a[k] - b[k]) for a, b in zip(actual, expected) for k in (0, 1)))
        fid = node.attrib["data-feature-id"]
        feature_ids.add(fid)
        if node.attrib.get("data-mesh-id"):
            mid = node.attrib["data-mesh-id"]
            assert mesh_index[mid]["world_vertices"] == world
            mesh_ids.add(mid)
        else:
            f = feature_index[fid]
            original = paths(f["geometry"])[int(node.attrib["data-path-index"])]
            assert world == [[p[0], p[1], 0] for p in original], fid
        primitive_count += 1
        vertex_count += len(world)
    assert worst < 0.000001
    return {"method": "parse_actual_svg_points_or_circle_centres_and_reproject_embedded_world_vertices",
            "primitive_count": primitive_count, "vertex_count": vertex_count,
            "max_absolute_error_px": worst, "tolerance_px": 0.000001,
            "checked_feature_ids": sorted(feature_ids), "checked_mesh_ids": sorted(mesh_ids),
            "all_source_world_vertices_exactly_match_r18": True,
            "all_mesh_vertices_exactly_match_scene_meshes": True}


def generate(output=OUT):
    import cairosvg
    from pypdf import PdfReader, PdfWriter

    output = Path(output)
    output.mkdir(parents=True, exist_ok=True)
    plan, previous, old_params = read(GROUND), read(R17_SCENE), read(R17_PARAMS)
    source_hashes = {path: digest(ROOT / path) for path in [GROUND, R17_SCENE, R17_PARAMS, R17_SOURCES,
                                                         "tools/city_massing_r19_scene.py"]}
    assert source_hashes[GROUND] == "1b28a29f0220d7d9e6253d79f39209f4c38cef57c2e697aa3130c0aa307a20b7"
    features = copy.deepcopy(plan["features"])
    feature_index = {f["id"]: f for f in features}
    for f in previous["source_geometry_features"]:
        assert f["geometry"] == feature_index[f["id"]]["geometry"], f["id"]
    assert len(previous["source_geometry_features"]) == 34
    assert set(o["id"] for o in previous["objects"]) == set(o["id"] for o in plan["core_objects"])
    objects = strip_materials(previous["objects"])
    models = strip_materials(old_params["models"])
    walls = [copy.deepcopy(w) for obj in objects for w in obj["conditional_wall_planes"]]
    assert len(models) == 7 and len(walls) == 7
    for model in models:
        assert model["ground_source_geometry_unchanged"] == feature_index[model["geometry_id"]]["geometry"]
    # Archive the R17 geometry and display numbers, with material mappings removed.
    params = strip_materials(old_params)
    params.update({"schema": "luoyang-city-massing-r19-display-parameters-v1", "version": VERSION,
                   "models": models, "material_free": True, "surface_base_colour": BASE,
                   "roof_and_body_same_neutral_base": True,
                   "historical_material_or_colour_asserted": False,
                   "xy_unit": "source_frame_metre", "z_unit": "display_unit_not_metre",
                   "source_inputs_sha256": source_hashes,
                   "display_note": "灰白仅为图面中性色；沿用R17非物理面明暗，不表达材料、古代测色或日照。"})
    meshes = build_meshes(models, walls, feature_index, params)
    city_svg, city_views, city_audit = city_plate(plan, meshes, features)
    core_svg, core_views, core_audit = core_plate(plan, meshes, features)
    views = city_views + core_views
    actual_checks = {}
    writer = PdfWriter()
    for stem, svg_text, plate_views in [("city-massing", city_svg, city_views), ("core-comparison", core_svg, core_views)]:
        (output / (stem + ".svg")).write_text(svg_text, encoding="utf-8")
        cairosvg.svg2png(bytestring=svg_text.encode(), write_to=str(output / (stem + ".png")))
        actual_checks[stem + ".svg"] = verify_svg_geometry(svg_text, plate_views, meshes, feature_index)
        # Preserve the viewBox proportions inside A3 landscape, avoiding Cairo
        # clip-path loss caused by post-render PDF merge/scaling operations.
        pw, ph = 1190.551181, 841.889764
        page = PdfReader(io.BytesIO(cairosvg.svg2pdf(bytestring=svg_text.encode(),
                             output_width=pw * 96 / 72, output_height=ph * 96 / 72)))
        writer.add_page(page.pages[0])
    writer.add_metadata({"/Title": "北魏洛阳：全城无材质体量图与核心区放大对照",
                         "/Subject": VERSION + "; ground baseline " + BASELINE,
                         "/Author": "历史研究项目", "/Keywords": "R18 ground; R17 conditional massing; no materials"})
    with (output / "city-massing-r19-atlas.pdf").open("wb") as handle:
        writer.write(handle)
    camera = {"schema": "luoyang-city-massing-r19-camera-v1", "version": VERSION,
              "ground_frame_id": plan["frame"]["id"], "azimuth_deg": AZIMUTH, "elevation_deg": ELEVATION,
              "xy_unit": "source_frame_metre", "z_unit": "display_unit_not_metre",
              "raw_projection_matrix": raw_matrix("axonometric"), "views": views,
              "shared_axonometric_direction": True, "per_object_transforms": False,
              "source_inputs_sha256": source_hashes,
              "fit_note": "正射只作地面参考。全部轴测使用同一2×3原始矩阵，各视窗仅统一等比取景和平移。"}
    mapping = [{"id": obj["id"], "r11_geometry_ids": copy.deepcopy(obj["r11_geometry_ids"]),
                "r18_feature_ids": copy.deepcopy(obj["r11_geometry_ids"])} for obj in objects]
    scene = {"schema": "luoyang-city-massing-r19-scene-v1", "version": VERSION,
             "research_version": "R19", "implementation_version": VERSION,
             "baseline_commit": BASELINE, "source_baseline_commit": BASELINE,
             "frame_id": plan["frame"]["id"], "frame": copy.deepcopy(plan["frame"]),
             "ground_source": {"path": GROUND, "sha256": source_hashes[GROUND],
                               "fields": ["frame", "features"], "sole_ground_authority": True},
             "source_inputs_sha256": source_hashes, "source_geometry_features": features,
             "objects": objects, "models": models, "conditional_wall_planes": walls,
             "core_geometry_ids": copy.deepcopy(plan["core_geometry_ids"]),
             "core_geometry_to_objects": copy.deepcopy(plan["core_geometry_to_objects"]),
             "object_mapping": mapping, "surface_meshes": meshes,
             "camera_ref": "camera.json", "display_parameters_ref": "display-parameters.json",
             "sources_ref": "sources.json", "review_ref": "review.json",
             "coordinate_contract": {"xy_unit": "source_frame_metre", "z_unit": "display_unit_not_metre",
                 "new_historical_coordinates": 0, "new_ground_features": 0,
                 "existing_core_ground_features_exactly_equal": 34,
                 "datum_transformation_performed": False, "field_registration_verified": False,
                 "source_geometry_counts_are_not_building_counts": True},
             "counts": {"ground_features": len(features), "default_visible_ground_features": sum(f.get("default_visible", True) for f in features),
                        "default_hidden_ground_features": sum(not f.get("default_visible", True) for f in features),
                        "core_objects": len(objects), "core_ground_features": 34,
                        "conditional_models": len(models), "conditional_wall_planes": len(walls),
                        "conditional_surface_meshes": len(meshes), "catalog_entities": plan["counts"]["entities"],
                        "new_historical_coordinates": 0, "new_shoreline_geometries": 0},
             "projection_audit": {"views": city_audit + core_audit, "actual_svg_checks": actual_checks,
                                  "mesh_lookup": "surface_meshes[].id -> SVG data-mesh-id",
                                  "ground_lookup": "R18 features[].id -> SVG data-feature-id",
                                  "source_feature_object_sha256": {f["id"]: value_digest(f) for f in features}},
             "unknown_relations": copy.deepcopy(previous["unknown_relations"]),
             "storey_audit": copy.deepcopy(previous["storey_audit"]),
             "outputs": ["city-massing.svg", "city-massing.png", "core-comparison.svg", "core-comparison.png", "city-massing-r19-atlas.pdf"],
             "new_historical_coordinates": 0, "new_shoreline_geometries": 0, "evidence_grade_upgrades": 0,
             "limits": ["全城是取景覆盖，不表示全城建筑已有已证体量。", "灰白无材质；全部上部仍是R17条件显示。",
                        "太极东、西堂与寺北门无占地，不对称补齐；东门标点不挤出。",
                        "三号宫门只保留南半残部；阙基开放边、地下基础与尺度片保持原角色。",
                        "原25项默认隐藏图形继续隐藏；没有新增普通街坊、城墙缺段或河岸线。",
                        "地面源框不是现场共同控制；Z显示单位不得解释为米制古高。"]}
    sources = {"schema": "luoyang-city-massing-r19-sources-v1", "version": VERSION,
               "baseline_commit": BASELINE, "source_inputs_sha256": source_hashes,
               "ground_authority": {"path": GROUND, "fields": ["frame", "features"], "sha256": source_hashes[GROUND]},
               "upper_authorities": [{"path": R17_SCENE, "fields": ["objects", "model_parts"], "sha256": source_hashes[R17_SCENE]},
                                     {"path": R17_PARAMS, "fields": ["models", "wall_planes", "tower_finial", "surface_shading"], "sha256": source_hashes[R17_PARAMS]}],
               "r18_source_index": copy.deepcopy(plan["source_index"]),
               "r17_sources": read(R17_SOURCES),
               "historical_coordinate_additions": 0,
               "note": "只复用既有来源与已声明显示参数；本阶段无新的文献校读结论或证据等级升级。"}
    for name, value in [("scene.json", scene), ("camera.json", camera), ("display-parameters.json", params), ("sources.json", sources)]:
        dump(output / name, value)
    names = ["city-massing.svg", "city-massing.png", "core-comparison.svg", "core-comparison.png",
             "scene.json", "camera.json", "display-parameters.json", "sources.json", "city-massing-r19-atlas.pdf"]
    review = {"schema": "luoyang-city-massing-r19-review-v1", "version": VERSION,
              "baseline_commit": BASELINE, "status": "pending_visual_review",
              "source_inputs_sha256": source_hashes,
              "geometry_review": {"status": "passed_actual_svg_projection_checks",
                  "r18_full_feature_objects_equal": features == plan["features"], "frame_equal": scene["frame"] == plan["frame"],
                  "core_features_exactly_equal": 34, "models_reused": 7, "conditional_wall_planes_reused": 7,
                  "actual_svg_checks": actual_checks, "new_historical_coordinates": 0},
              "visual_review": {"status": "pending", "reviewed_outputs": [], "pdf_pages_reviewed": 0, "notes": []},
              "root_review": {"status": "pending_independent_review"},
              "output_sha256": {name: digest(output / name) for name in names},
              "next_stage": "图稿审查与commit/push检查点；随后接入网站。体量通过后沿相同地面与归档相机继续淡彩鸟瞰。"}
    dump(output / "review.json", review)
    print(json.dumps({"output": str(output), "version": VERSION, "counts": scene["counts"],
                      "visual_review": "pending", "svg_max_error_px": {k: v["max_absolute_error_px"] for k, v in actual_checks.items()}},
                     ensure_ascii=False))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", type=Path, default=OUT)
    args = parser.parse_args()
    generate(args.output)
