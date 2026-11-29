#!/usr/bin/env python3
"""Draw an auditable R21 road/water reading of the frozen R18/R20 scene.

No documentary diagram coordinates enter the shared ground.  R04's superseded
straight palace crossing is suppressed only in the new display: its complete
original path stays embedded, and every visible fragment records an exact
linear interpolation on the original source line.  Old research files are read
only.  The four old cameras remain untouched; new viewports use their direction.
"""
from __future__ import annotations

import argparse
import copy
import hashlib
import json
import math
from pathlib import Path
import xml.etree.ElementTree as ET

import city_massing_r19_scene as r19
import city_panorama_r20_scene as r20


ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / 'research/roads-water-r21'
VERSION = 'roads-water-r21.1'
BASELINE = 'de21a7daf7df7eecb625f4c7c7f2ff194368a7c5'
RENDER_DATE = '2026-11-30'
PLAN = 'research/homepage-plan-r18/plan.json'
SCENE = 'research/city-panorama-r20/scene.json'
CAMERA = 'research/city-panorama-r20/camera.json'
MATERIAL = 'research/city-panorama-r20/material-application.json'
SVG = 'http://www.w3.org/2000/svg'
ET.register_namespace('', SVG)
CANVAS = [2880, 1620]
PALETTE = {'paper': '#f7f4ec', 'white': '#fffdf8', 'ink': '#263f38',
           'muted': '#68756b', 'faint': '#b6b9ab', 'road': '#a35e32',
           'road_light': '#c5854a', 'water': '#197d84', 'candidate': '#84968b',
           'line': '#dcded2', 'correction': '#a34e3b'}
ROAD_IDS = ['geo-tongtuo-avenue', 'geo-tongtuo-cross-street',
            'geo-road-east-west-south', 'geo-road-east-west-middle',
            'geo-road-east-west-north', 'geo-road-north-south-east',
            'geo-road-north-south-mid-east', 'geo-road-north-south-west']
LOCAL_ROADS = ['r11-yongning-YN11-ROAD-JINYANG-W',
               'r11-yongning-YN11-ROAD-JINYANG-E',
               'r11-yongning-YN11-ROAD-LANE-E']
PASSAGES = ['r11-changhe-gate-passage-' + side for side in ('west', 'central', 'east')]
DITCHES = ['r11-yongning-YN11-DITCH-E-W', 'r11-yongning-YN11-DITCH-E-E']
BRIDGES = ['r11-candidate-object-' + value for value in
           ('bridge_jianchun', 'bridge_eaststone', 'bridge_qili', 'bridge_yong', 'w_changfenqiao')]
WATER_POINTS = ['r11-candidate-object-' + value for value in
                ('water_yangqu', 'ic_diquan', 'ic_tianyuan', 'ic_xuanwu_pool',
                 'ic_mengfan_pool', 'ic_zhaoyi_pool', 'ic_yonghe_pool_north',
                 'ic_yonghe_pool_south', 'w_tushan_yuchi')]
R04 = 'geo-road-east-west-middle'
R04_ANCHORS = ['geo-qianqiu-gate', 'geo-yunlong-gate']


def load(path):
    return json.loads((ROOT / path).read_bytes())


def digest(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def value_digest(value):
    return hashlib.sha256(json.dumps(value, ensure_ascii=False, sort_keys=True,
                                    separators=(',', ':')).encode()).hexdigest()


def dump(path, value):
    Path(path).write_text(json.dumps(value, ensure_ascii=False, indent=2) + '\n', encoding='utf-8')


def el(parent, tag, **attrs):
    return r19.el(parent, tag, **attrs)


def text(parent, x, y, value, size=25, color=None, **attrs):
    return r19.text(parent, x, y, value, size, color or PALETTE['ink'], **attrs)


def label(parent, view, point, title, note, dx, dy, *, color=None, size=25,
          feature_id=None, record_id=None):
    p = r19.project(view, point)
    x, y = p[0] + dx, p[1] + dy
    anchor = 'end' if dx < 0 else 'start'
    edge = x + 10 if dx < 0 else x - 10
    g = el(parent, 'g', data_annotation_only='true', data_annotation_for=feature_id,
           data_projection_view=view['id'], data_record_id=record_id,
           data_world_anchor=json.dumps(point, separators=(',', ':')))
    el(g, 'polyline', points=r19.point_string([p, [edge, y - 7]]), fill='none',
       stroke=color or PALETTE['muted'], stroke_width=1.25)
    for value, yy, ss, cc in [(title, y, size, color or PALETTE['ink']),
                               (note, y + size + 8, size - 6, PALETTE['muted'])]:
        if not value:
            continue
        text(g, x, yy, value, ss, PALETTE['white'], text_anchor=anchor,
             stroke=PALETTE['white'], stroke_width=7, stroke_linejoin='round', paint_order='stroke')
        text(g, x, yy, value, ss, cc, text_anchor=anchor)
    return g


def nearest_on_paths(paths, anchor):
    candidates = []
    for pi, path in enumerate(paths):
        along = 0.0
        for ei, (a, b) in enumerate(zip(path, path[1:])):
            delta = [b[k] - a[k] for k in (0, 1)]
            length2 = sum(x * x for x in delta)
            t = max(0.0, min(1.0, sum((anchor[k] - a[k]) * delta[k] for k in (0, 1)) / length2))
            q = [a[k] + t * delta[k] for k in (0, 1)]
            distance2 = sum((q[k] - anchor[k]) ** 2 for k in (0, 1))
            candidates.append((distance2, pi, ei, t, q, along + t * math.sqrt(length2)))
            along += math.sqrt(length2)
    distance2, pi, ei, t, q, chainage = min(candidates, key=lambda item: item[0])
    return {'source_path_index': pi, 'source_edge_index': ei, 'edge_interpolation_t': t,
            'display_cut_xy': q, 'distance_from_reference_m_in_source_frame': math.sqrt(distance2),
            'source_path_chainage_m': chainage, 'reference_xy': anchor,
            'is_ancient_road_endpoint': False}


def suppression(index):
    paths = index[R04]['geometry']['coordinates']
    cuts = []
    for fid in R04_ANCHORS:
        cut = nearest_on_paths(paths, index[fid]['geometry']['coordinates'])
        cut['reference_feature_id'] = fid
        cuts.append(cut)
    assert cuts[0]['source_path_index'] == cuts[1]['source_path_index']
    cuts.sort(key=lambda cut: cut['source_path_chainage_m'])
    lo, hi = cuts
    pi = lo['source_path_index']
    path = paths[pi]
    before = path[:lo['source_edge_index'] + 1] + [lo['display_cut_xy']]
    after = [hi['display_cut_xy']] + path[hi['source_edge_index'] + 1:]
    removed = [lo['display_cut_xy']] + path[lo['source_edge_index'] + 1:hi['source_edge_index'] + 1] + [hi['display_cut_xy']]
    return {'id': 'r21-display-r04-palace-crossing', 'record_id': 'R21-RD01',
            'feature_id': R04, 'source_path_index': pi,
            'reason': '2021—2022发掘解释为千秋门入宫后北折、东行、南折、再东出宫；旧06a直贯段不能继续显示为已证同期道路。',
            'source_refs': [{'path': 'research/roads-r62/catalog.json', 'pointer': '/records/55', 'record_id': 'P09'},
                            {'path': 'research/roads-water-r21/roads-evidence.json', 'pointer': '/deltas/0', 'record_id': 'R21-RD01'},
                            {'url': 'https://m.bjnews.com.cn/detail/164258775814137.html',
                             'locator': '2022-01-19郭晓涛采访：千秋门入宫后道路的折向次序'}],
            'cuts': cuts, 'original_path_xy': copy.deepcopy(path),
            'visible_fragments': [{'id': 'r04-before-palace', 'coordinates': before},
                                  {'id': 'r04-after-palace', 'coordinates': after}],
            'suppressed_fragment_xy': removed, 'source_geometry_modified': False,
            'display_cut_method': 'nearest_projection_of_two_existing_source_gate_symbols_on_original_R04_polyline',
            'display_cut_meaning': '来源线在两旧图参照之间的显示区间；不是考古路端点、宫门精测落位或新路线。',
            'replacement_route_geometry': None,
            'hidden_old_palace_band_stays_hidden': 'r11-palace2013-P13-ROAD-CROSS-N',
            'original_source_layer_selector': '[data-source-comparison="r04-original"]'}


def style_scene(group, index, bindings, *, core=False):
    r20.paint_tree(group, bindings, formal=False)
    road_ids = set(ROAD_IDS + LOCAL_ROADS + PASSAGES)
    water_ids = set(DITCHES + WATER_POINTS)
    for node in group.iter():
        if node.get('data-layer') == 'conditional-upper-display':
            node.set('data-topic-layer', 'massing')
        if node.get('data-mesh-id'):
            continue
        fid = node.get('data-feature-id')
        if fid not in index:
            continue
        f = index[fid]
        if node.tag.endswith('g'):
            node.set('data-topic-layer', 'roads' if fid in road_ids else 'water' if fid in water_ids
                     else 'anchors' if fid in BRIDGES else 'ground')
            if fid in BRIDGES:
                node.set('data-evidence-state', 'candidate_bridge_point_not_landing')
            elif fid in WATER_POINTS:
                node.set('data-evidence-state', 'candidate_water_point_not_shoreline')
            elif fid in DITCHES:
                node.set('data-evidence-state', 'published_local_ditch_edge_candidate_attachment')
            continue
        if node.get('data-part') != 'source-geometry':
            continue
        if fid in road_ids:
            node.set('stroke', PALETTE['road'])
            node.set('stroke-width', '3.8' if fid == 'geo-tongtuo-avenue' else '2.8' if core else '2.5')
            node.set('data-line-width-meaning', 'screen_reading_weight_not_road_width')
            if fid in PASSAGES:
                node.set('fill', '#e1bd8a')
            node.set('opacity', '0.95')
        elif fid in DITCHES:
            node.set('stroke', PALETTE['water'])
            node.set('stroke-width', '2.1' if core else '2.0')
            node.set('data-line-width-meaning', 'screen_reading_weight_not_ditch_width')
            node.set('opacity', '1')
        elif node.tag.endswith('circle'):
            if fid in BRIDGES or fid in WATER_POINTS:
                node.set('stroke', PALETTE['water'])
                node.set('fill', PALETTE['white'])
                node.set('stroke-width', '2.2')
                node.set('r', '6.2' if fid in BRIDGES else '4.7')
            elif f['layer'] == 'candidate':
                node.set('stroke', PALETTE['candidate'])
                node.set('r', '2.7')
                node.set('opacity', '0.65')
            else:
                node.set('stroke', PALETTE['ink'])
                node.set('r', '4.2')
        elif fid == 'geo-outer-city-related-remains':
            node.set('stroke', '#98a797')
            node.set('stroke-width', '1.6')
            node.set('stroke-dasharray', '7 7')
            node.set('opacity', '0.78')
        elif 'wall' in fid.lower():
            node.set('stroke', '#798b7b')
            node.set('opacity', '0.8')
        elif node.get('stroke'):
            node.set('opacity', '0.8')


def apply_suppression(group, view, record):
    originals = [node for node in group.iter() if node.get('data-part') == 'source-geometry'
                 and node.get('data-feature-id') == R04
                 and int(node.get('data-path-index', '-1')) == record['source_path_index']]
    if not originals:
        return
    assert len(originals) == 1
    original = originals[0]
    original.set('display', 'none')
    original.set('data-source-comparison', 'r04-original')
    original.set('data-display-suppression-id', record['id'])
    original.set('data-original-source-preserved', 'true')
    original.set('data-source-comparison-label', '旧06a图示直贯线；本轮主图不采纳宫内段')
    original.set('stroke', PALETTE['correction'])
    original.set('stroke-dasharray', '3 7')
    original.set('opacity', '0.75')
    parents = {child: parent for parent in group.iter() for child in parent}
    holder = parents[original]
    for fragment in record['visible_fragments']:
        world = [[p[0], p[1], 0] for p in fragment['coordinates']]
        points = [r19.project(view, p) for p in world]
        el(holder, 'polyline', points=r19.point_string(points), fill='none',
           stroke=PALETTE['road'], stroke_width='2.5', stroke_linecap='round', stroke_linejoin='round',
           data_feature_id=R04, data_projection_view=view['id'], data_part='source-display-fragment',
           data_display_fragment_id=fragment['id'], data_display_suppression_id=record['id'],
           data_source_path_index=record['source_path_index'],
           data_world_vertices=json.dumps(world, separators=(',', ':')),
           data_original_world_vertices=original.get('data-world-vertices'),
           data_geometry_role='display_fragment_of_unchanged_source_not_new_historic_route',
           data_line_width_meaning='screen_reading_weight_not_road_width')
    marker_group = el(group, 'g', data_annotation_only='true', data_topic_layer='corrections',
                      data_correction_id=record['record_id'])
    for cut in record['cuts']:
        p = r19.project(view, cut['display_cut_xy'])
        el(marker_group, 'circle', cx=p[0], cy=p[1], r=4.4, fill=PALETTE['white'],
           stroke=PALETTE['correction'], stroke_width=1.6,
           data_symbol_role='display_cut_not_historical_endpoint',
           data_world_anchor=json.dumps(cut['display_cut_xy']))


def legend(root, x, y, color, title, *, point=False, dash=False):
    if point:
        el(root, 'circle', cx=x + 16, cy=y - 8, r=6, fill=PALETTE['white'], stroke=color, stroke_width=2)
    else:
        el(root, 'line', x1=x, y1=y - 8, x2=x + 39, y2=y - 8,
           stroke=color, stroke_width=3, stroke_dasharray='6 5' if dash else None)
    text(root, x + 54, y, title, 23, PALETTE['muted'])


def make_plate(plan, old_scene, old_camera, bindings, record):
    features = copy.deepcopy(plan['features'])
    index = {f['id']: f for f in features}
    meshes = old_scene['surface_meshes']
    root = ET.Element(f'{{{SVG}}}svg', {'width': str(CANVAS[0]), 'height': str(CANVAS[1]),
                   'viewBox': f'0 0 {CANVAS[0]} {CANVAS[1]}', 'role': 'img',
                   'aria-labelledby': 'r21-scene-title', 'data-version': VERSION})
    el(root, 'title', id='r21-scene-title').text = '道路与水系：沿着同一布局读洛阳'
    el(root, 'desc').text = ('R18共同地面与R20条件体量；高亮原有道路及永宁寺东沟。'
        '宫内旧直贯段按后续发掘关系留缺口；洛水等古岸线尚未定位，另见关系图。')
    el(root, 'rect', x=0, y=0, width=CANVAS[0], height=CANVAS[1], fill=PALETTE['paper'])
    text(root, 66, 64, '历史研究项目  /  北魏洛阳  /  516—528', 23, PALETTE['muted'], letter_spacing='2')
    text(root, 62, 143, '道路与水系，沿同一布局读洛阳', 57, font_weight='600')
    text(root, 66, 192, '已有路迹与东沟进入共同鸟瞰；河渠的流向、分期与未接续处在关系图逐段展开。', 26, PALETTE['muted'])
    text(root, 2810, 65, 'R21  /  共同地面', 25, PALETTE['muted'], text_anchor='end')
    el(root, 'line', x1=65, y1=224, x2=2815, y2=224, stroke=PALETTE['line'], stroke_width=2)
    el(root, 'rect', x=60, y=253, width=1890, height=1050, rx=10, fill=PALETTE['white'])
    el(root, 'rect', x=1980, y=253, width=840, height=1050, rx=10, fill=PALETTE['white'])
    text(root, 90, 300, 'A  全城格局', 30, font_weight='600')
    text(root, 90, 337, '赭线为来源图道路；蓝绿为空间参照点与局部沟线。', 21, PALETTE['muted'])
    text(root, 2015, 300, 'B  宫城—永宁寺', 30, font_weight='600')
    text(root, 2015, 337, '同方向放大 · 核心体量位置与高度参数保持原样', 21, PALETTE['muted'])
    bounds = copy.deepcopy(plan['frame']['bounds_xy_m'])
    bounds = [bounds[0] - 100, bounds[1] - 100, bounds[2] + 100, bounds[3] + 100]
    city = r19.make_view('r21-city', 'axonometric', bounds, [100, 390, 1805, 820], meshes,
                         svg_file='city-backbone.svg')
    city['scope'] = 'city'
    core = r19.make_view('r21-core', 'axonometric', copy.deepcopy(r19.CORE_BOUNDS),
                         [2030, 410, 710, 740], meshes, svg_file='city-backbone.svg')
    core['requested_core_geometry_ids'] = copy.deepcopy(plan['core_geometry_ids']) + LOCAL_ROADS + DITCHES
    core['scope'] = 'core_with_existing_road_and_ditch_edges'
    for view in [city, core]:
        view['canvas_px'] = CANVAS
        view['new_publication_view'] = True
        view['source_camera_path'] = CAMERA
        view['source_direction_unchanged'] = view['raw_projection_matrix'] == old_camera['raw_projection_matrix']
        view['fit_change'] = 'New R21 viewport and one uniform whole-view fit; no per-object transforms.'
    audits = []
    for view, core_only in [(city, False), (core, True)]:
        audits.append(r19.add_view(root, view, features, meshes, core_only=core_only))
        group = root.find(f'.//{{{SVG}}}g[@id="{view["id"]}"]')
        style_scene(group, index, bindings, core=core_only)
        apply_suppression(group, view, record)
    # Do not draw a rectangular core-reading outline across the corrected R04
    # gap: its north edge is too close to the superseded road and can look like
    # a replacement route.  The inset has its own documented viewport instead.
    r19.compass(root, city, 135, 425, 52)
    r19.scale_bar(root, city, 110, 1243, 1000, '1 km · 来源框X向尺度')
    entries = [
        ('geo-jinyong-bing-reference', '金墉丙城', '来源图标位', -180, -125, None),
        ('geo-ximing-gate', '西明门', '来源图标位', -80, 14, None),
        ('r11-candidate-object-bridge_qili', '七里桥', '候选点 · 非桥头', 55, -35, 'B03'),
        ('r11-candidate-object-bridge_eaststone', '东石桥', '候选点 · 非桥头', 105, 60, 'B02'),
        ('r11-candidate-object-bridge_yong', '永桥', '浮桥候选点 · 两岸未定', -85, 25, 'B04'),
    ]
    for fid, title, note, dx, dy, rid in entries:
        label(root, city, r19.centre(index[fid]['geometry']), title, note, dx, dy,
              color=PALETTE['water'] if rid else None, feature_id=fid, record_id=rid)
    midpoint = [sum(c['display_cut_xy'][k] for c in record['cuts']) / 2 for k in (0, 1)]
    label(root, city, midpoint, '宫内旧直贯线留缺口', '入门北折等次序见关系图', -210, -58,
          color=PALETTE['correction'], feature_id=R04, record_id='R21-RD01', size=24)
    core_entries = [
        ('r11-taiji-scale', '太极主殿', '既有条件体量', 45, -32, 20, None),
        ('r11-changhe-gate-main-base', '阊阖门', '既有三层显示', 65, -18, 27, None),
        ('r11-yongning-YN11-TOWER-PLINTH', '永宁寺塔', '既有九层显示', -70, -60, 60, None),
        (DITCHES[1], '寺东沟', '仅图示沟缘 · 接续未定', 102, 36, 0, PALETTE['water']),
    ]
    for fid, title, note, dx, dy, z, color in core_entries:
        label(root, core, r19.centre(index[fid]['geometry']) + [z], title, note, dx, dy,
              color=color, feature_id=fid, size=24)
    label(root, core, index['geo-tongtuo-avenue']['geometry']['coordinates'][1][2],
          '铜驼大道图迹', '源图断笔保持原样', 180, -120,
          color=PALETTE['road'], feature_id='geo-tongtuo-avenue', record_id='R01', size=23)
    text(root, 2015, 1197, '两条沟缘按原比例保留，线宽只为阅读。', 23, PALETTE['water'])
    text(root, 2015, 1235, '高度、屋面与颜色仍为有记录的条件显示。', 21, PALETTE['muted'])
    legend(root, 85, 1363, PALETTE['road'], '来源道路图迹')
    legend(root, 570, 1363, PALETTE['water'], '局部水沟图线')
    legend(root, 1060, 1363, PALETTE['water'], '桥池候选点', point=True)
    legend(root, 1525, 1363, '#798b7b', '来源墙线 / 标位')
    legend(root, 2100, 1363, '#98a797', '来源相关范围', dash=True)
    el(root, 'rect', x=65, y=1404, width=2750, height=115, rx=8, fill='#eaf0e8')
    text(root, 91, 1450, '河道在何处？', 27, font_weight='600')
    text(root, 365, 1450, '洛水、伊水、谷水等仍缺共同定位的古岸线；本图不以现代河道或关系图折线填补。', 25)
    text(root, 365, 1488, '进入道路水系关系总图，可看分流、过桥、园池邻接及尚未证实的连接。', 23, PALETTE['muted'])
    text(root, 65, 1572, '237项地面与230绘制部件沿用；R04单列显示纠错。来源框米制，图上高度不作古高。', 22, PALETTE['muted'])
    text(root, 2815, 1572, VERSION + '  ·  ' + RENDER_DATE.replace('-', '.'), 22, PALETTE['muted'], text_anchor='end')
    return root, [city, core], audits


def comparison_plate(primary):
    """Restore only the inherited R04 source line in a visibly marked copy."""
    result = copy.deepcopy(primary)
    result.set('data-rendering-mode', 'old_source_comparison_not_current_reconstruction')
    purple = '#79528f'
    for node in result.iter():
        if node.get('data-feature-id') == R04 and node.get('data-part') == 'source-geometry':
            node.attrib.pop('display', None)
            node.set('stroke', purple)
            node.set('stroke-width', '4.2')
            node.set('stroke-dasharray', '10 4 2 4')
            node.set('opacity', '1')
            node.set('data-source-comparison-visible', 'true')
        elif node.get('data-part') == 'source-display-fragment':
            node.set('display', 'none')
            node.set('data-comparison-note', '原图完整路径已显示；此主图裁剪片段在对照图隐藏。')
        if node.text == '宫内旧直贯线留缺口':
            node.text = '旧来源直贯线 · 对照用'
            if node.get('fill') != PALETTE['white']:
                node.set('fill', purple)
        elif node.text == '入门北折等次序见关系图':
            node.text = '新解释已撤去其宫内直贯段'
        elif node.tag.endswith('title') and node.get('id') == 'r21-scene-title':
            node.text = '道路与水系：旧来源直贯线对照，不是本轮复原路线'
        elif node.tag.endswith('desc'):
            node.text = ('与本轮主图完全同画幅、同相机、同世界顶点。紫色点划恢复旧06a的R04直贯线，'
                         '只供来源比较，不采纳为本轮宫内复原路线。')
    badge = el(result, 'g', data_annotation_only='true', data_comparison_badge='true')
    el(badge, 'rect', x=2010, y=96, width=805, height=101, rx=9,
       fill='#eee7f2', stroke='#d1bfdc', stroke_width=1.3)
    text(badge, 2034, 137, '旧来源对照', 29, purple, font_weight='600')
    text(badge, 2034, 176, '紫色点划不是本轮复原路线', 25, purple)
    return result


def verify_emitted(root, views, features, meshes, display_record):
    """Check the actual SVG numbers against frozen records and declared cuts."""
    fi, mi, vi = ({f['id']: f for f in features}, {m['id']: m for m in meshes}, {v['id']: v for v in views})
    fragments = {f['id']: f['coordinates'] for f in display_record['visible_fragments']}
    original_keys, rendered_meshes = set(), set()
    max_error = 0.0
    primitive_count = 0
    for node in root.iter():
        if node.get('data-world-vertices') is None:
            continue
        primitive_count += 1
        world = json.loads(node.get('data-world-vertices'))
        view_id = node.get('data-projection-view')
        fid = node.get('data-feature-id')
        mid = node.get('data-mesh-id')
        if mid:
            assert world == mi[mid]['world_vertices'], mid
            rendered_meshes.add((view_id, mid))
        elif node.get('data-part') == 'source-display-fragment':
            expected = [[p[0], p[1], 0] for p in fragments[node.get('data-display-fragment-id')]]
            assert world == expected
            assert json.loads(node.get('data-original-world-vertices')) == [[p[0], p[1], 0] for p in display_record['original_path_xy']]
        else:
            pi = int(node.get('data-path-index'))
            assert world == [[p[0], p[1], 0] for p in r19.paths(fi[fid]['geometry'])[pi]], fid
            original_keys.add((view_id, fid, pi))
        v = vi[view_id]
        m = v['world_xyz_to_svg_matrix']
        expected_px = [[sum(m[row][k] * p[k] for k in range(3)) + m[row][3] for row in (0, 1)] for p in world]
        actual_px = [[float(node.get('cx')), float(node.get('cy'))]] if node.tag.endswith('circle') else [list(map(float, p.split(','))) for p in node.get('points').split()]
        assert len(actual_px) == len(expected_px)
        for a, b in zip(actual_px, expected_px):
            max_error = max(max_error, *(abs(a[k] - b[k]) for k in (0, 1)))
    for v in views:
        for fid in v['drawn_feature_ids']:
            assert all((v['id'], fid, pi) in original_keys for pi, _ in enumerate(r19.paths(fi[fid]['geometry'])))
        assert {mid for vid, mid in rendered_meshes if vid == v['id']} == set(mi)
    assert max_error < 0.000001
    return {'status': 'passed', 'method': 'Actual SVG primitive coordinates compared with frozen source vertices and explicit viewport matrix',
            'max_absolute_projection_error_px': max_error, 'tolerance_px': 0.000001,
            'primitive_count': primitive_count, 'unique_source_mesh_count': len(mi),
            'rendered_mesh_instances': len(rendered_meshes),
            'original_source_path_instances_preserved': len(original_keys),
            'display_fragment_instances': 2, 'new_historical_geometry_count': 0,
            'original_four_cameras_modified': False}


def generate(output=OUT):
    import cairosvg

    output = Path(output)
    output.mkdir(parents=True, exist_ok=True)
    plan, scene, camera, materials = load(PLAN), load(SCENE), load(CAMERA), load(MATERIAL)
    assert digest(ROOT / PLAN) == '1b28a29f0220d7d9e6253d79f39209f4c38cef57c2e697aa3130c0aa307a20b7'
    assert len(plan['features']) == 237 and scene['source_geometry_features'] == plan['features']
    assert len(scene['surface_meshes']) == 230 and len(scene['objects']) == 15
    assert len(camera['views']) == 4 and camera['azimuth_deg'] == 15 and camera['elevation_deg'] == 35
    assert r19.raw_matrix('axonometric') == camera['raw_projection_matrix']
    index = {f['id']: f for f in plan['features']}
    record = suppression(index)
    bindings = {record['mesh_id']: record for record in materials['mesh_materials']}
    root, views, audits = make_plate(plan, scene, camera, bindings, record)
    check = verify_emitted(root, views, plan['features'], scene['surface_meshes'], record)
    comparison = comparison_plate(root)
    comparison_check = verify_emitted(comparison, views, plan['features'], scene['surface_meshes'], record)
    for stem, tree in [('city-backbone', root), ('city-source-comparison', comparison)]:
        svg_bytes = ET.tostring(tree, encoding='utf-8', xml_declaration=True)
        (output / (stem + '.svg')).write_bytes(svg_bytes)
        cairosvg.svg2png(bytestring=svg_bytes, write_to=str(output / (stem + '.png')))
    source_paths = [PLAN, SCENE, CAMERA, MATERIAL, 'research/roads-r62/catalog.json',
                    'tools/roads_water_r21_scene.py',
                    'tools/city_massing_r19_scene.py', 'tools/city_panorama_r20_scene.py']
    roads_evidence = 'research/roads-water-r21/roads-evidence.json'
    if (ROOT / roads_evidence).exists():
        source_paths.append(roads_evidence)
    source_hashes = {p: digest(ROOT / p) for p in source_paths}
    new_camera = {'schema': 'luoyang-roads-water-r21-camera-v1', 'version': VERSION,
                  'ground_frame_id': plan['frame']['id'], 'azimuth_deg': 15.0, 'elevation_deg': 35.0,
                  'raw_projection_matrix': camera['raw_projection_matrix'], 'views': views,
                  'source_inputs_sha256': source_hashes, 'old_four_camera_file': CAMERA,
                  'old_four_cameras_sha256': source_hashes[CAMERA], 'old_four_cameras_modified': False,
                  'new_viewports_only': True, 'per_object_transforms': False,
                  'svg_view_mapping': {'city-backbone.svg': [v['id'] for v in views],
                                       'city-source-comparison.svg': [v['id'] for v in views]},
                  'xy_unit': 'source_frame_metre', 'z_unit': 'display_unit_not_metre'}
    base = {key: copy.deepcopy(scene[key]) for key in ['frame', 'source_geometry_features', 'objects',
            'models', 'conditional_wall_planes', 'core_geometry_ids', 'core_geometry_to_objects',
            'object_mapping', 'surface_meshes', 'unknown_relations', 'storey_audit']}
    base.update({'schema': 'luoyang-roads-water-r21-scene-base-v1', 'version': VERSION,
                 'baseline_commit': BASELINE, 'research_version': 'R21', 'source_inputs_sha256': source_hashes,
                 'implementation_version': VERSION, 'source_baseline_commit': BASELINE,
                 'frame_id': plan['frame']['id'], 'source_geometry_changed': False,
                 'new_historical_coordinates': 0, 'new_shoreline_geometries': 0, 'evidence_grade_upgrades': 0,
                 'render_date_local': RENDER_DATE, 'render_timezone': 'Asia/Shanghai',
                 'ground_authority': {'path': PLAN, 'sha256': source_hashes[PLAN], 'field': 'features'},
                 'upper_authority': {'path': SCENE, 'sha256': source_hashes[SCENE], 'field': 'surface_meshes'},
                 'material_authority': {'path': MATERIAL, 'sha256': source_hashes[MATERIAL]},
                 'camera_ref': 'camera.json', 'outputs': ['city-backbone.svg', 'city-backbone.png',
                                                        'city-source-comparison.svg', 'city-source-comparison.png'],
                 'counts': {'ground_features': 237, 'default_visible_features': 212, 'default_hidden_features': 25,
                            'core_geometry_ids': 34, 'core_objects': 15, 'unique_surface_meshes': 230,
                            'new_viewports': 2, 'source_road_records': 8, 'local_road_edges': 3,
                            'local_gate_passages': 3, 'local_ditch_edges': 2,
                            'display_suppression_records': 1, 'new_historical_coordinates': 0,
                            'new_shoreline_geometries': 0},
                 'highlight_feature_ids': {'roads': ROAD_IDS + LOCAL_ROADS + PASSAGES,
                                           'water_edges': DITCHES, 'water_candidate_points': WATER_POINTS,
                                           'bridge_candidate_points': BRIDGES},
                 'display_suppressions': [record],
                 'source_comparison': {'svg': 'city-source-comparison.svg', 'png': 'city-source-comparison.png',
                    'same_camera_and_world_geometry_as_main': True, 'old_R04_source_line_colour': '#79528f',
                    'old_R04_source_line_pattern': '10 4 2 4',
                    'comparison_is_current_reconstruction': False,
                    'note': '只把旧06a原R04三段线显著恢复；主图裁剪片段在对照图隐藏。'},
                 'projection_audit': {'views': audits, 'actual_svg_check': check,
                                      'source_comparison_actual_svg_check': comparison_check},
                 'geometry_contract': {'source_geometry_features_exactly_equal_r18': True,
                    'surface_meshes_exactly_equal_r20': True, 'source_ground_visibility_wholly_unchanged': False,
                    'visibility_change': 'R04 palace crossing source line suppressed; original full path remains retrievable.',
                    'old_default_hidden_features_stay_hidden': True, 'candidate_points_are_footprints': False,
                    'relationship_diagram_points_enter_ground_geometry': False,
                    'river_channel_polylines_added': False, 'new_historical_coordinates': 0,
                    'field_registration_verified': False, 'z_unit': 'display_unit_not_metre'},
                 'source_point_identity_cautions': ['geo-yunlong-gate is the inherited source-symbol ID; R21 does not settle the eastern palace-gate name.',
                      'Bridge and pool markers are documentary candidate points, not landing sites or shoreline vertices.'],
                 'palette': PALETTE, 'limits': ['道路线宽、水沟线宽和点符大小只为阅读。',
                    '洛水等河流岸线不在共同几何中；其关系在独立非比例图表达。',
                    '原宫城2013道路带继续隐藏，不补回R04被纠正的直贯段。',
                    '两幅新视窗只是统一取景，旧四相机与核心建筑位置保持原样。']})
    dump(output / 'scene-base.json', base)
    dump(output / 'camera.json', new_camera)
    dump(output / 'scene-render-audit.json', {'schema': 'luoyang-r21-scene-render-audit-v1',
         'version': VERSION, 'source_inputs_sha256': source_hashes, 'actual_svg_check': check,
         'render_date_local': RENDER_DATE, 'render_timezone': 'Asia/Shanghai',
         'source_comparison_actual_svg_check': comparison_check,
         'output_sha256': {name: digest(output / name) for name in
                          ['city-backbone.svg', 'city-backbone.png', 'city-source-comparison.svg',
                           'city-source-comparison.png', 'scene-base.json', 'camera.json']},
         'visual_review_status': 'pending_actual_png_review'})
    return {'status': 'generated_and_geometry_checked', 'output': str(output), **check}


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--output', type=Path, default=OUT)
    args = parser.parse_args()
    print(json.dumps(generate(args.output), ensure_ascii=False, indent=2))
