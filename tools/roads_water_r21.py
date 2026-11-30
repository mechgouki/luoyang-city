"""Publish the reviewed R21 road/water study as a reversible website layer.

The drawing stage owns coordinates; this publisher independently checks actual
SVG vertices against frozen R18 ground and R20 camera matrices. Reviewed files,
readable evidence, downloads and an offline reader follow the R20 publication.
"""
import argparse
from collections import Counter
import copy
from functools import lru_cache
import hashlib
import html
import io
import json
from pathlib import Path
import re
import xml.etree.ElementTree as ET
from zipfile import ZipFile, ZipInfo, ZIP_DEFLATED

ROOT = Path(__file__).resolve().parents[1]
SITE = ROOT / '_site'
RESEARCH = ROOT / 'research/roads-water-r21'
KEY = 'roads_water_r21'
VERSION = 'roads-water-r21.1'
HOMEPAGE_REVISION = 'r21-home-3'
HOMEPAGE_PRIMARY_VIEW = 'shengshi_luoyang_approved_v9'
HOMEPAGE_ARTWORK = {
    'title': '盛时洛阳', 'revision': 'panorama-approved-v9',
    'source': 'web/assets/luoyang-panorama-approved-v9.webp',
    'path': '_assets/6465657667ba740d3fc9-luoyang-panorama-approved-v9.webp',
    'sha256': '6465657667ba740d3fc99cde2495a864d3a8a446e2086c25984c0c547eed5825',
    'width': 1672, 'height': 941,
    'small_source': 'web/assets/luoyang-panorama-approved-v9-small.webp',
    'small_path': '_assets/98459529d0a2d8210aaf-luoyang-panorama-approved-v9-small.webp',
    'small_sha256': '98459529d0a2d8210aaf2728b0c1673ca38b46df2f7b761c9064f1c21fe053b6',
    'selection': 'user_requested_shengshi_luoyang_original_2026-11-30',
    'historical_ground_truth_upgraded': False,
}
PAGE = 'luoyang-roads-water-r21.html'
FOLDER = 'roads-water-r21'
META = FOLDER + '/metadata.json'
MANIFEST = FOLDER + '/manifest.json'
BUNDLE = FOLDER + '/roads-water-r21-offline.zip'
PDF = FOLDER + '/luoyang-roads-water-r21-atlas.pdf'
ARCHIVE = FOLDER + '/archive/'
PAGES = ('index.html', 'v3.0-dual.html')
MUTABLE = {*PAGES, 'release.json'}
PREVIOUS_INFO = ARCHIVE + 'build-info.json'
PREVIOUS_RELEASE = ARCHIVE + 'release.json'
MILESTONE = 'R21 道路与水系：同源道路残线、永宁寺路沟线和开放接口'
REQUIRED_SOURCE = ('city-water-roads.svg', 'city-water-roads.png', 'core-water-roads.svg', 'core-water-roads.png',
                   'study.json', 'camera.json', 'source-audit.json', 'gaps.json', 'review.json')
AUXILIARY_SOURCES = ('renderer-audit.json', 'road-acquisition-audit.json', 'water-acquisition-audit.json')
DOCUMENT_SOURCES = ('roads-water-r21-research.md', 'roads-water-r21-handoff.md', 'roads-water-r21-release-notes.md')
SOURCE_PDF = 'luoyang-roads-water-r21-atlas.pdf'
STYLE_TAG_PATTERN = re.compile(rb'<link rel="stylesheet" href="\./(_assets/[0-9a-f]{20}-roads-water-r21\.css)">\n')
HOME_ENTRY = '''
<section id="home-roads-water-r21" aria-labelledby="home-roads-water-r21-title" data-homepage-revision="r21-home-3">
  <header class="r21-home-arthead">
    <div><p class="r21-home-kicker">北魏 · 公元 516—528 年 · 城市复原</p><h2 id="home-roads-water-r21-title">盛时洛阳</h2></div>
    <p>从一城全景，走进道路、河流与宫寺的历史。</p>
  </header>
  <figure class="r21-home-artfigure">
    <a href="./_assets/6465657667ba740d3fc9-luoyang-panorama-approved-v9.webp" aria-label="查看盛时洛阳全幅艺术全景"><img data-home-primary-image="shengshi-luoyang" src="./_assets/6465657667ba740d3fc9-luoyang-panorama-approved-v9.webp" srcset="./_assets/98459529d0a2d8210aaf-luoyang-panorama-approved-v9-small.webp 960w, ./_assets/6465657667ba740d3fc9-luoyang-panorama-approved-v9.webp 1672w" sizes="(max-width: 640px) calc(100vw - 28px), (max-width: 960px) calc(100vw - 40px), (max-width: 1544px) calc(100vw - 64px), 1480px" width="1672" height="941" alt="盛时洛阳艺术全景：宫城居中、右侧寺塔与长街相望，前景河流和桥梁展开，远山环绕全城" loading="eager" fetchpriority="high" decoding="async"></a>
    <figcaption><span>北魏洛阳艺术全景 · 道路与水系的历史线位，继续由分段证据核实。</span><a href="./_assets/6465657667ba740d3fc9-luoyang-panorama-approved-v9.webp">查看全幅 ↗</a></figcaption>
  </figure>
  <div class="r21-home-grid">
  <div class="r21-home-copy">
    <p class="r21-home-kicker">R21 · 道路与水系研究</p>
    <h3>道路与水系，<br>逐段回查。</h3>
    <p class="r21-home-lead">八组城市道路来源线与永宁寺周边五条路沟线，在同一布局和鸟瞰视角中呈现。放大图面，可逐项回查依据。</p>
    <p class="r21-home-boundary"><span>分段复原</span>古洛水岸线、桥头与部分渠池连接仍待核实。</p>
    <div class="r21-home-links">
      <a id="home-roads-water-r21-open" href="./luoyang-roads-water-r21.html#view=city">打开全城道路水系图 →</a>
      <a href="./luoyang-roads-water-r21.html#view=core">永宁寺路沟对照 →</a>
      <a href="./roads-water-r21/luoyang-roads-water-r21-atlas.pdf" download>下载十页图册 ↓</a>
      <a href="./luoyang-roads-water-r21.html#register">查看完整证据登记 →</a>
    </div>
  </div>
  <a class="r21-home-preview" href="./luoyang-roads-water-r21.html#view=city" aria-label="打开全城道路与水系鸟瞰图"><img data-home-research-image="roads-water-r21" src="./roads-water-r21/city-water-roads.png" width="3200" height="2100" alt="北魏洛阳全城研究鸟瞰：道路来源线以褐色突出，局部水沟以蓝色点划线表示，未定连接保留空缺" loading="lazy" decoding="async"><span>全城道路与水系研究图 · 点击放大并回查来源 ↗</span></a>
  </div>
  <div class="r21-home-next" aria-labelledby="home-r21-next-title">
    <div class="r21-home-next-heading"><div><p class="r21-home-kicker">下一阶段 · 先核连接，再同步平面与研究鸟瞰</p><h3 id="home-r21-next-title">先交付一张可逐段回查的道路—水系连接图。</h3></div><a href="./luoyang-roads-water-r21.html#gaps">查看全部七项待解问题 →</a></div>
    <p class="r21-home-next-intro">逐段交代来源、使用时期、端点与连接状态。优先核实以下三处，再依据核实后的线位深化首页艺术全景。</p>
    <ol class="r21-home-priorities">
      <li><a data-home-priority="G01" href="./luoyang-roads-water-r21.html#gap-G01"><span class="r21-home-step">01 / 城南</span><strong>洛水与城南桥头</strong><span>核对南垣、宣阳门、永桥与古河岸的共同位置，补足探沟总图和分期资料。</span><em>明确古岸、城墙与桥头怎样相接 ↗</em></a></li>
      <li><a data-home-priority="G02" href="./luoyang-roads-water-r21.html#gap-G02"><span class="r21-home-step">02 / 城东</span><strong>东阳渠与鸿池陂</strong><span>追索2011年简报完整原图，核实残存池岸、出水口和北魏使用层位。</span><em>确定可接入全城图的渠段与岸线 ↗</em></a></li>
      <li><a data-home-priority="G03" href="./luoyang-roads-water-r21.html#gap-G03"><span class="r21-home-step">03 / 内外郭</span><strong>御道末端与过水设施</strong><span>核对1993年完整测图，逐门区分道路末测点、门内外路段和重复记录。</span><em>查明道路如何延续、在哪里过水 ↗</em></a></li>
    </ol>
    <a id="home-r21-handoff" class="r21-home-handoff" href="./roads-water-r21/roads-water-r21-handoff.md" download>下载下一阶段研究任务说明 ↓</a>
  </div>
</section>
'''.encode('utf-8')
CITY_ROADS = frozenset({
    'geo-tongtuo-avenue', 'geo-tongtuo-cross-street', 'geo-road-east-west-south',
    'geo-road-east-west-middle', 'geo-road-east-west-north', 'geo-road-north-south-east',
    'geo-road-north-south-mid-east', 'geo-road-north-south-west',
})
CORE_ADDITIONS = frozenset('r11-yongning-' + suffix for suffix in (
    'YN11-ROAD-JINYANG-W', 'YN11-ROAD-JINYANG-E', 'YN11-DITCH-E-W',
    'YN11-DITCH-E-E', 'YN11-ROAD-LANE-E',
))
DITCHES = frozenset(ident for ident in CORE_ADDITIONS if 'DITCH' in ident)
DRAWING_VIEWS = {'city-water-roads.svg': {'city', 'city-core-axon'},
                 'core-water-roads.svg': {'core-plan', 'core-axon'}}
FROZEN = {
    'research/homepage-plan-r18/plan.json': '1b28a29f0220d7d9e6253d79f39209f4c38cef57c2e697aa3130c0aa307a20b7',
    'research/city-panorama-r20/camera.json': '0894dd473df2d989b46b9addab18eb7aca26c48579281932aa27464d9e118f6d',
    'research/city-panorama-r20/scene.json': 'dfaad05a12768cfd376000f39011d077fc6ace6ee4a7334a944ed1e9c2064475',
}
STATUS_LABELS = {
    'retained_previously_verified_source_geometry': '沿用已核对的来源图形',
    'previously_traced_primary_page_reopened_and_visually_checked_in_r21': '原页已复看；沿用既有描线',
    'retained_prior_phase_audit_not_new_discovery': '沿用既有分期审计',
    'retained_independent_source_frame': '保留独立图源框架',
    'retained_prior_regional_geomorphology_evidence': '沿用区域地貌依据',
    'new_official_entry_found_attachments_404_original_not_obtained': '新核到官方入口；原附件失效，原图未取得',
    'original_six_pages_and_complete_figures_not_obtained': '六页原文与完整图件尚未取得',
    'local_lines_ready_global_connection_unverified': '局部来源线可用；全程连接未定',
    'local_plans_not_georegistered': '已有局部图件；共同定位未完成',
    'needs_1993_original_complete_plan': '待核 1993 年报告完整原图',
    'needs_2011_original_figures': '待核 2011 年报告完整原图',
    'needs_joint_survey_and_phase': '待核共同测绘依据与时相',
    'phase_separation_required': '须先区分使用时相',
    'relational_evidence_only': '目前可作关系记录',
}
PERMISSION_LABELS = {
    'existing_source_line_only_preserve_breaks': '沿用既有来源线，保留原图断段',
    'evidence_card_only_no_new_line': '保留证据记录，尚不新增道路连线',
    'evidence_card_only_no_water_line': '保留关系记录，尚不绘古水线',
    'existing_candidate_point_only_no_water_surface': '仅保留既有候选点，尚不绘水面或岸线',
    'related_landmark_point_only_no_water_location': '仅保留相关地物参照，不作水体位置',
    'exclude_from_historic_water': '现代参照，不进入北魏水系',
}


def digest(raw):
    return hashlib.sha256(raw).hexdigest()


def style_asset(raw=None):
    stylesheet = (ROOT / 'web/roads-water-r21.css').read_bytes() if raw is None else raw
    return '_assets/' + digest(stylesheet)[:20] + '-roads-water-r21.css'


def style_tag(asset=None):
    name = style_asset() if asset is None else asset
    assert re.fullmatch(r'_assets/[0-9a-f]{20}-roads-water-r21\.css', name)
    return ('<link rel="stylesheet" href="./' + name + '">\n').encode('utf-8')


def load(path):
    return json.loads(Path(path).read_text(encoding='utf-8'))


def dump(path, value):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(value, ensure_ascii=False, indent=2) + '\n', encoding='utf-8')


def esc(value):
    return html.escape(str(value), quote=True)


def geometry_paths(geometry):
    """Interpret GeoJSON directly, preserving individual source gaps."""
    kind, coordinates = geometry['type'], geometry['coordinates']
    if kind == 'Point':
        return [[coordinates]]
    if kind == 'LineString':
        return [coordinates]
    assert kind in {'Polygon', 'MultiLineString'}, kind
    return coordinates


def audit_actual_svg(tree, allowed_views, study, camera, plan, scene):
    """Audit SVG drawing attributes using frozen data, never the R21 renderer.

    Every source path is accounted for separately. A path cannot acquire an
    extra vertex, join a missing segment, close a ditch or shift under an SVG
    transform while retaining plausible provenance labels.
    """
    views = {view['id']: view for view in camera['views']}
    features = {feature['id']: feature for feature in plan['features']}
    meshes = {mesh['id']: mesh for mesh in scene['surface_meshes']}
    parents = {child: parent for parent in tree.iter() for child in parent}
    actual_ground, actual_mesh = Counter(), Counter()
    shape_tags = {'circle', 'polygon', 'polyline', 'path', 'rect', 'line', 'ellipse', 'image', 'use'}
    for group in tree.iter():
        if group.get('data-layer') not in {'source-ground', 'conditional-upper-display'}:
            continue
        for child in group.iter():
            if child.tag.rsplit('}', 1)[-1] in shape_tags:
                assert child.get('data-world-vertices') is not None, 'Untracked geometry in a spatial layer'
    for node in tree.iter():
        if node.get('data-world-vertices') is None:
            continue
        view_id = node.get('data-projection-view')
        assert view_id in allowed_views, ('Unexpected view', view_id)
        view = views[view_id]
        fid = node.get('data-feature-id')
        assert fid in features, ('Unknown source feature', fid)
        ancestor = node
        while ancestor is not None:
            assert ancestor.get('transform') is None, 'An SVG transform moves the source geometry'
            assert ancestor.get('filter') is None, 'An SVG filter changes controlled geometry'
            assert 'transform' not in ancestor.get('style', '')
            assert ancestor.get('display') != 'none' and ancestor.get('visibility') != 'hidden'
            assert not re.search(r'(display\s*:\s*none|visibility\s*:\s*hidden)', ancestor.get('style', ''))
            assert float(ancestor.get('opacity', '1')) > 0, 'A required source shape is invisible'
            ancestor = parents.get(ancestor)
        mid = node.get('data-mesh-id')
        if mid:
            assert view['kind'] != 'plan' and mid in meshes
            mesh = meshes[mid]
            world = mesh['world_vertices']
            assert fid == mesh['geometry_id'] and node.get('data-object-id') == mesh['object_id']
            assert node.get('data-part') == mesh['part']
            expected_tag = mesh['primitive']
            actual_mesh[(view_id, mid)] += 1
        else:
            assert node.get('data-part') == 'source-geometry'
            feature = features[fid]
            assert feature.get('default_visible', True), 'Hidden source scenario was silently promoted'
            if view_id != 'city':
                assert fid in study['core_geometry_ids'], 'A source feature escaped the agreed core scope'
            paths = geometry_paths(feature['geometry'])
            index = int(node.get('data-path-index', '-1'))
            assert 0 <= index < len(paths), ('Invalid source segment', fid, index)
            world = [[point[0], point[1], 0] for point in paths[index]]
            assert node.get('data-source-role') == feature['geometry_role']
            expected_tag = {'Point': 'circle', 'Polygon': 'polygon'}.get(feature['geometry']['type'], 'polyline')
            actual_ground[(view_id, fid, index)] += 1
            if fid in CITY_ROADS | CORE_ADDITIONS:
                assert node.get('fill', 'none') == 'none', 'Source road/water line was filled into an area'
                assert node.get('stroke') not in {None, 'none', 'transparent'}
                assert float(node.get('stroke-width', '1')) > 0 and float(node.get('stroke-opacity', '1')) > 0
            if fid in DITCHES:
                dash = [float(value) for value in re.split(r'[ ,]+', node.get('stroke-dasharray', '').strip()) if value]
                assert dash == [7, 3, 1, 3], 'The published double-dot-dash ditch legend must remain visible'
                stroke = node.get('stroke', '')
                assert re.fullmatch(r'#[0-9A-Fa-f]{6}', stroke), 'Water line colour must be explicit'
                red, green, blue = [int(stroke[index:index + 2], 16) for index in (1, 3, 5)]
                assert blue > red and blue >= green, 'Ditch source lines must use the blue water key'
        assert node.tag.rsplit('}', 1)[-1] == expected_tag, 'Source primitive changed'
        assert json.loads(node.get('data-world-vertices')) == world, ('World vertices changed', view_id, fid)
        matrix = view['world_xyz_to_svg_matrix']
        projected = [[sum(row[index] * point[index] for index in range(3)) + row[3]
                      for row in matrix[:2]] for point in world]
        if expected_tag == 'circle':
            actual = [[float(node.get('cx')), float(node.get('cy'))]]
        else:
            actual = [[float(value) for value in pair.split(',')] for pair in node.get('points', '').split()]
        assert all(len(point) == 2 for point in actual), 'Malformed SVG coordinate pair'
        assert len(actual) == len(projected), ('Source path length changed', view_id, fid)
        assert all(abs(a - b) <= 1e-5 for point, expected in zip(actual, projected)
                   for a, b in zip(point, expected)), ('Actual SVG reprojection mismatch', view_id, fid)
    expected_ground, expected_mesh = Counter(), Counter()
    for view_id in allowed_views:
        for feature in plan['features']:
            if feature.get('default_visible', True) and (view_id == 'city' or feature['id'] in study['core_geometry_ids']):
                for index, _ in enumerate(geometry_paths(feature['geometry'])):
                    expected_ground[(view_id, feature['id'], index)] += 1
        if views[view_id]['kind'] != 'plan':
            expected_mesh.update((view_id, mid) for mid in meshes)
    assert actual_ground == expected_ground, 'Missing, duplicated or joined source segments in actual SVG'
    assert actual_mesh == expected_mesh, 'Existing conditional volumes changed in actual SVG'
    return {'views': sorted(allowed_views), 'source_paths': sum(actual_ground.values()),
            'conditional_meshes': sum(actual_mesh.values()), 'projection_tolerance_px': 1e-5}


def validate_geometry(reader=None):
    get = reader or (lambda name: (RESEARCH / name).read_bytes())
    for path, expected in FROZEN.items():
        assert digest((ROOT / path).read_bytes()) == expected, (path, 'Frozen ground/camera changed')
    study, camera = json.loads(get('study.json')), json.loads(get('camera.json'))
    plan = load(ROOT / 'research/homepage-plan-r18/plan.json')
    original_camera = load(ROOT / 'research/city-panorama-r20/camera.json')
    scene = load(ROOT / 'research/city-panorama-r20/scene.json')
    assert study['schema'] == 'luoyang-roads-water-r21-study-v1' and study['version'] == VERSION
    assert study['frame'] == plan['frame'] and study['source_geometry_features'] == plan['features']
    assert len(study['core_geometry_ids']) == len(set(study['core_geometry_ids'])) == 39
    assert set(study['core_geometry_ids']) == set(plan['core_geometry_ids']) | CORE_ADDITIONS
    assert len(study['highlight_feature_ids']) == 13
    assert set(study['highlight_feature_ids']) == CITY_ROADS | CORE_ADDITIONS
    assert len(study['road_records']) == 84 and len(study['water_records']) == 34
    assert camera == original_camera, 'R21 must reuse the complete frozen R20 camera record'
    results = {name: audit_actual_svg(ET.fromstring(get(name)), views, study, camera, plan, scene)
               for name, views in DRAWING_VIEWS.items()}
    return {'status': 'passed', 'source_features': 237, 'core_features': 39,
            'highlighted_features': 13, 'drawings': results, 'source_segments_preserved': True,
            'ditches_restore_published_double_dot_dash': True}


def validate_review(reader=None):
    """Require the reviewed drawing bytes, not a stale approval after regeneration."""
    get = reader or (lambda name: (RESEARCH / name).read_bytes())
    review = json.loads(get('review.json'))
    assert review.get('schema') == 'luoyang-roads-water-r21-review-v1'
    assert review.get('version') == VERSION
    visual = review.get('visual_review', {})
    assert visual.get('status') == 'passed_actual_png_and_pdf_render_review', 'R21 actual PNG/PDF visual review is not complete'
    expected = (set(REQUIRED_SOURCE) - {'review.json'}) | {SOURCE_PDF}
    outputs = review.get('output_sha256', {})
    assert set(outputs) == expected, 'R21 review must identify every drawing and data output, excluding review.json itself'
    for name, expected_hash in outputs.items():
        assert re.fullmatch(r'[0-9a-f]{64}', expected_hash), (name, 'Invalid reviewed SHA-256')
        assert digest(get(name)) == expected_hash, (name, 'R21 output changed after visual review')
    inputs = review.get('source_inputs_sha256', {})
    assert set(FROZEN) <= set(inputs), 'Reviewed source inputs omit the preserved ground, scene or camera'
    for path, expected_hash in inputs.items():
        relative = Path(path)
        assert not relative.is_absolute() and '..' not in relative.parts and '\\' not in path
        assert path.startswith(('research/', 'tools/', 'docs/')), (path, 'Reviewed input must identify a repository research source')
        assert re.fullmatch(r'[0-9a-f]{64}', expected_hash), (path, 'Invalid source input SHA-256')
        assert digest((ROOT / path).read_bytes()) == expected_hash, (path, 'Reviewed source input changed')
    for name in AUXILIARY_SOURCES:
        path = 'research/roads-water-r21/' + name
        assert path in inputs, (name, 'Auxiliary audit lacks a reviewed source hash')
        assert digest(get(name)) == inputs[path], (name, 'Auxiliary audit differs from its reviewed input')
    assert {'city-water-roads.png', 'core-water-roads.png', SOURCE_PDF} <= set(visual.get('reviewed_outputs', []))
    assert visual.get('pdf_pages_reviewed') == pdf_metadata(get(SOURCE_PDF))['pages'], 'PDF review does not cover every page'
    return {'status': 'passed', 'reviewed_output_count': len(outputs), 'reviewed_pdf_pages': visual['pdf_pages_reviewed'],
            'reviewed_input_count': len(inputs), 'auxiliary_audits_verified': len(AUXILIARY_SOURCES)}


def add_home(raw):
    assert b'id="home-roads-water-r21"' not in raw, 'R21 homepage entry already exists'
    anchor = b'<section id="home-plan-r18"'
    assert raw.count(anchor) == 1, 'Missing exact existing homepage hero anchor'
    assert raw.count(b'id="home-plan-r18"') == 1, 'The R18 city plan must stay on the homepage'
    assert raw.count(b'id="home-massing-r19"') == 1, 'The R19 comparison must remain available'
    assert raw.count(b'id="home-panorama-r20"') == 1, 'The R20 panorama must remain available'
    assert raw.count(b'</head>') == 1
    return raw.replace(b'</head>', style_tag() + b'</head>', 1).replace(anchor, HOME_ENTRY + anchor, 1)


def strip_home(raw):
    from roads_water_r22 import strip_home as strip_r22
    raw = strip_r22(raw)
    styles = list(STYLE_TAG_PATTERN.finditer(raw))
    if b'id="home-roads-water-r21"' not in raw and not styles:
        return raw
    assert raw.count(HOME_ENTRY) == 1 and len(styles) == 1, 'Incomplete or changed R21 homepage layer'
    return raw.replace(HOME_ENTRY, b'', 1).replace(styles[0].group(0), b'', 1)


def current_release(previous):
    result = copy.deepcopy(previous)
    result['extensions'] = sorted(set(result['extensions']) | {VERSION})
    result['roads_water'] = PAGE
    result['roads_water_version'] = VERSION
    result['roads_water_homepage_revision'] = HOMEPAGE_REVISION
    result['homepage_primary_view'] = HOMEPAGE_PRIMARY_VIEW
    result['roads_water_homepage_artwork'] = copy.deepcopy(HOMEPAGE_ARTWORK)
    result['current_milestone'] = MILESTONE
    return result


def restore_city_panorama_r20_context(info, reader):
    """Validate this layer, then expose exact R20 bytes to older validators."""
    from roads_water_r22 import restore as restore_r21
    info, reader = restore_r21(info, reader)
    if KEY not in info:
        return info, reader
    get = lru_cache(maxsize=None)(reader)
    meta, hashes = info[KEY], info['files_sha256']
    assert meta == json.loads(get(META))
    assert digest(get(META)) == hashes[META]
    assert meta['version'] == VERSION and meta['source_commit'] == info['source_commit']
    assert meta['previous_build_info'] == PREVIOUS_INFO and meta['previous_release'] == PREVIOUS_RELEASE
    previous_raw = get(PREVIOUS_INFO)
    assert digest(previous_raw) == meta['previous_build_info_sha256'] == hashes[PREVIOUS_INFO]
    old = json.loads(previous_raw)
    assert KEY not in old and 'city_panorama_r20' in old and 'city_massing_r19' in old and 'homepage_plan_r18' in old and old['source_commit'] == info['source_commit']
    for path, expected in meta['files_sha256'].items():
        assert path in hashes and digest(get(path)) == hashes[path] == expected, (path, 'R21 public bytes changed')
    additions = set(meta['files_sha256'])
    assert set(hashes) == set(old['files_sha256']) | additions | {META}
    assert additions == set(hashes) - set(old['files_sha256']) - {META}
    stylesheet = meta['homepage_stylesheet']
    assert stylesheet == style_asset(get(FOLDER + '/topic.css'))
    assert get(stylesheet) == get(FOLDER + '/topic.css')
    assert meta['homepage_stylesheet_sha256'] == hashes[stylesheet] == digest(get(stylesheet))
    assert all(path.startswith(FOLDER + '/') or path in {PAGE, stylesheet} for path in additions)
    protected = set(old['files_sha256']) - MUTABLE
    assert len(protected) == meta['protected_public_file_count']
    assert all(hashes[path] == old['files_sha256'][path] for path in protected)
    overrides = {'build-info.json': previous_raw, 'release.json': get(PREVIOUS_RELEASE)}
    for page in PAGES:
        before, after = get(ARCHIVE + page), get(page)
        assert digest(before) == old['files_sha256'][page] == meta['homepage_before_sha256'][page]
        assert digest(after) == hashes[page] == meta['homepage_after_sha256'][page]
        assert after.count(HOME_ENTRY) == 1 and strip_home(after) == before
        assert after.count(style_tag(stylesheet)) == 1, 'Homepage does not use its recorded fingerprinted R21 stylesheet'
        assert after.index(b'id="home-roads-water-r21"') < after.index(b'id="home-plan-r18"') < after.index(b'id="home-panorama-r20"') < after.index(b'id="home-massing-r19"') < after.index(b'id="home-hero"')
        overrides[page] = before
    assert digest(overrides['release.json']) == old['files_sha256']['release.json']
    assert digest(get('release.json')) == hashes['release.json']
    assert json.loads(get('release.json')) == current_release(json.loads(overrides['release.json']))
    expected = copy.deepcopy(old)
    expected[KEY] = meta
    expected['files_sha256'] = hashes
    assert info == expected, 'Unrelated build metadata changed'

    def read(path):
        return overrides[path] if path in overrides else get(path)

    return old, read


def views_from_study(study):
    defaults = [
        {'id': 'city', 'title': '全城道路与水系', 'svg': 'city-water-roads.svg', 'png': 'city-water-roads.png',
         'description': '在既有全城鸟瞰中强调八条道路来源线；保留原图的每一断段，水系未定段继续留白。'},
        {'id': 'core', 'title': '核心区路沟对照', 'svg': 'core-water-roads.svg', 'png': 'core-water-roads.png',
         'description': '在原有核心区图形之外接入永宁寺五条既有路沟来源线；寺东水沟恢复双点划线的来源性质，未向城外延长。'},
    ]
    supplied = {view['id']: view for view in study['publication_views']}
    assert set(supplied) == {'city', 'core'}
    result = []
    for default in defaults:
        view = {**default, **supplied[default['id']]}
        assert view['svg'] == default['svg'] and view['png'] == default['png']
        result.append(view)
    return result


def text_items(value):
    if isinstance(value, list):
        return '<ul>' + ''.join('<li>' + esc(item) + '</li>' for item in value) + '</ul>'
    return '<p>' + esc(value) + '</p>'


def source_cards(audit):
    cards = []
    for source in audit['sources']:
        ident = source['id']
        assert re.fullmatch(r'[A-Za-z0-9_.:-]+', ident), ident
        url = source['url']
        assert url.startswith(('https://', 'http://')), (ident, 'Source URL must be public HTTP(S)')
        cards.append('<article class="source-card" data-source-id="' + esc(ident) + '"><h3><a href="'
                     + esc(url) + '" target="_blank" rel="noopener">' + esc(source['title'])
                     + ' ↗</a></h3><p class="source-locator">' + esc(source['locator'])
                     + '</p><p class="source-status">' + esc(STATUS_LABELS.get(source['status'], '资料状态详见下文')) + '</p>'
                     + text_items(source['findings']) + '<div class="source-limits"><strong>使用范围</strong>'
                     + text_items(source['limits']) + '</div></article>')
    return ''.join(cards)


def gap_cards(gaps):
    cards = []
    for gap in gaps['gaps']:
        ident = gap['id']
        assert re.fullmatch(r'[A-Za-z0-9_.:-]+', ident), ident
        cards.append('<article class="gap-card" id="gap-' + esc(ident) + '" data-gap-id="' + esc(ident) + '"><h3>'
                     + esc(gap['title']) + '</h3><p class="source-status">' + esc(STATUS_LABELS.get(gap['status'], '待核依据详见下文'))
                     + '</p>' + text_items(gap['detail']) + '<div class="gap-next"><strong>下一步依据</strong>'
                     + text_items(gap['next_step']) + '</div></article>')
    return ''.join(cards)


def feature_cards(study):
    features = {feature['id']: feature for feature in study['source_geometry_features']}
    cards = []
    for ident in study['highlight_feature_ids']:
        feature = features[ident]
        links = []
        for source in feature['source_refs']:
            assert source['url'].startswith(('https://', 'http://'))
            links.append('<a href="' + esc(source['url']) + '" target="_blank" rel="noopener">'
                         + esc(source['locator']) + ' ↗</a>')
        kind = '水沟来源线' if 'DITCH' in ident else '道路来源线'
        cards.append('<details data-feature-id="' + esc(ident) + '"><summary>' + esc(feature['label'])
                     + '<span>' + kind + '</span></summary><div class="feature-detail">'
                     + '<p>' + esc(feature['period']) + '</p>' + text_items(feature['limits'])
                     + '<p class="source-links">' + ' '.join(links) + '</p></div></details>')
    return ''.join(cards)


def register_rows(study, family):
    """Readable complete registries, with stable links to the earlier evidence."""
    assert family in {'road', 'water'}
    features = {feature['id']: feature for feature in study['source_geometry_features']}
    rows = []
    for record in study[family + '_records']:
        ident = record['id']
        assert re.fullmatch(r'[A-Za-z0-9_.:-]+', ident), ident
        permission = record['renderer_permission']
        assert permission in PERMISSION_LABELS, (ident, 'Add a readable Chinese rendering permission')
        target = 'luoyang-all-roads.html' if family == 'road' else 'luoyang-water-atlas.html'
        url = 'https://mechgouki.github.io/luoyang-city/' + target + '#' + ident
        bindings = record['matched_feature_ids'] if family == 'road' else record['matched_candidate_point_ids']
        bound = []
        for fid in bindings:
            assert fid in features, (ident, 'Binding absent from preserved ground')
            bound.append('<span class="feature-binding">' + esc(features[fid]['label'])
                         + '<code>' + esc(fid) + '</code></span>')
        if not bound:
            bound = ['<span class="unbound-note">尚无共同图框线形绑定</span>' if family == 'road'
                     else '<span class="unbound-note">不新增古水线或水面</span>']
        gap = record['missing_evidence'] if family == 'road' else record['relative_topology_note']
        rows.append('<tr data-' + family + '-record="' + esc(ident) + '"><th scope="row">' + esc(ident)
                    + '</th><td><a href="' + esc(url) + '">' + esc(record.get('display_name', record['name'])) + ' ↗</a></td><td>'
                    + esc(PERMISSION_LABELS[permission]) + '<p class="register-note">' + esc(record['display_note'])
                    + '</p></td><td>' + ''.join(bound) + '</td><td>' + text_items(gap) + '</td></tr>')
    return ''.join(rows)


def make_page(commit, study, audit, gaps):
    views = views_from_study(study)
    replacements = {
        '{{SOURCE_COMMIT}}': esc(commit), '{{CITY_DESCRIPTION}}': esc(views[0]['description']),
        '{{CORE_DESCRIPTION}}': esc(views[1]['description']), '{{FEATURE_CARDS}}': feature_cards(study),
        '{{SOURCE_CARDS}}': source_cards(audit), '{{GAP_CARDS}}': gap_cards(gaps),
        '{{ROAD_COUNT}}': str(len(study['road_records'])), '{{WATER_COUNT}}': str(len(study['water_records'])),
        '{{ROAD_ROWS}}': register_rows(study, 'road'), '{{WATER_ROWS}}': register_rows(study, 'water'),
        '{{CLIENT_DATA}}': json.dumps({'views': [{key: view[key] for key in ('id', 'svg', 'png')} for view in views]},
                                      ensure_ascii=False).replace('<', '\\u003c'),
    }
    result = (ROOT / 'web/roads-water-r21.html').read_text(encoding='utf-8')
    for key, value in replacements.items():
        assert key in result, key
        result = result.replace(key, value)
    assert not re.search(r'\{\{[A-Z_]+\}\}', result)
    return result.encode('utf-8')


def stamped_pdf(raw, commit):
    """Preserve the reviewed vector pages, updating publication provenance only."""
    from pypdf import PdfReader, PdfWriter
    original = PdfReader(io.BytesIO(raw))
    writer = PdfWriter()
    writer.clone_document_from_reader(original)
    writer.add_metadata({'/Title': '北魏洛阳 · 道路水系与核心区路沟对照 R21',
                         '/Subject': '沿用 R18 地面与 R20 相机；道路残线与永宁寺路沟线同源接入，断段与未定连接保留',
                         '/Keywords': 'R21; roads-water-r21.1; source_commit=' + commit})
    output = io.BytesIO()
    writer.write(output)
    return output.getvalue()


def pdf_metadata(raw):
    from pypdf import PdfReader
    document = PdfReader(io.BytesIO(raw))
    assert len(document.pages) >= 2, 'R21 must deliver at least the city and core plates'
    for page in document.pages:
        assert abs(float(page.mediabox.width) - 420 * 72 / 25.4) < 1
        assert abs(float(page.mediabox.height) - 297 * 72 / 25.4) < 1
    return {'path': PDF, 'pages': len(document.pages), 'format': 'A3-landscape', 'vector_pages': True}


def deterministic_zip(target, entries):
    with ZipFile(target, 'w', compression=ZIP_DEFLATED, compresslevel=9) as archive:
        for name, raw in sorted(entries.items()):
            info = ZipInfo(name, date_time=(2026, 11, 29, 0, 0, 0))
            info.compress_type = ZIP_DEFLATED
            info.external_attr = 0o644 << 16
            archive.writestr(info, raw)


def build():
    missing = [name for name in (*REQUIRED_SOURCE, *AUXILIARY_SOURCES, SOURCE_PDF) if not (RESEARCH / name).is_file()]
    assert not missing, ('Reviewed R21 source outputs are not ready', missing)
    validate_review()
    geometry_audit = validate_geometry()
    study = load(RESEARCH / 'study.json')
    sources = load(RESEARCH / 'source-audit.json')
    gaps = load(RESEARCH / 'gaps.json')
    info_raw = (SITE / 'build-info.json').read_bytes()
    info = json.loads(info_raw)
    if KEY in info:
        old, prior = restore_city_panorama_r20_context(info, lambda path: (SITE / path).read_bytes())
        previous = {path: prior(path) for path in MUTABLE}
        info_raw = prior('build-info.json')
        for path in set(info['files_sha256']) - set(old['files_sha256']):
            (SITE / path).unlink(missing_ok=True)
        for path, raw in previous.items():
            (SITE / path).write_bytes(raw)
        info = old
        (SITE / 'build-info.json').write_bytes(info_raw)
    assert 'city_panorama_r20' in info and 'city_massing_r19' in info and 'homepage_plan_r18' in info, 'R21 must follow the reviewed R20 publication'
    commit = info['source_commit']
    previous_hashes = copy.deepcopy(info['files_sha256'])
    archive = SITE / ARCHIVE
    archive.mkdir(parents=True, exist_ok=True)
    (archive / 'build-info.json').write_bytes(info_raw)
    for path in MUTABLE:
        (archive / path).write_bytes((SITE / path).read_bytes())
    public = SITE / FOLDER
    source_hashes = {}
    for name in (*REQUIRED_SOURCE, *AUXILIARY_SOURCES, SOURCE_PDF):
        raw = (RESEARCH / name).read_bytes()
        source_hashes[name] = digest(raw)
        (public / name).write_bytes(raw)
    (SITE / PDF).write_bytes(stamped_pdf((RESEARCH / SOURCE_PDF).read_bytes(), commit))
    pdf = pdf_metadata((SITE / PDF).read_bytes())
    stylesheet_raw = (ROOT / 'web/roads-water-r21.css').read_bytes()
    (public / 'topic.css').write_bytes(stylesheet_raw)
    (SITE / style_asset(stylesheet_raw)).write_bytes(stylesheet_raw)
    (public / 'topic.js').write_bytes((ROOT / 'web/roads-water-r21.js').read_bytes())
    for name in DOCUMENT_SOURCES:
        path = ROOT / 'docs' / name
        if path.is_file():
            (public / name).write_bytes(path.read_bytes())
    (SITE / PAGE).write_bytes(make_page(commit, study, sources, gaps))
    for page in PAGES:
        (SITE / page).write_bytes(add_home((SITE / page).read_bytes()))
    dump(SITE / 'release.json', current_release(load(SITE / 'release.json')))
    entries = {PAGE: (SITE / PAGE).read_bytes()}
    for path in public.iterdir():
        if path.is_file() and path.name not in {'metadata.json', 'manifest.json', Path(BUNDLE).name}:
            entries[FOLDER + '/' + path.name] = path.read_bytes()
    manifest = {'schema': 'luoyang-roads-water-r21-download-manifest-v1', 'version': VERSION,
                'source_commit': commit, 'page': PAGE,
                'files_sha256': {path: digest(raw) for path, raw in sorted(entries.items())},
                'scope': 'Offline drawings, readable source audit and open gaps; original-source and predecessor links require the network.',
                'source_repository': 'https://github.com/mechgouki/luoyang-city/tree/' + commit}
    dump(SITE / MANIFEST, manifest)
    entries[MANIFEST] = (SITE / MANIFEST).read_bytes()
    deterministic_zip(SITE / BUNDLE, entries)
    hashes = {path.relative_to(SITE).as_posix(): digest(path.read_bytes()) for path in SITE.rglob('*')
              if path.is_file() and path.relative_to(SITE).as_posix() not in {'build-info.json', META}}
    additions = set(hashes) - set(previous_hashes)
    protected = set(previous_hashes) - MUTABLE
    assert all(hashes[path] == previous_hashes[path] for path in protected), 'R21 changed a protected predecessor resource'
    meta = {'schema': 'luoyang-roads-water-r21-publication-v1', 'version': VERSION, 'research_version': 'R21',
            'source_commit': commit, 'page': PAGE, 'metadata': META, 'manifest': MANIFEST, 'bundle': BUNDLE,
            'study': FOLDER + '/study.json', 'camera': FOLDER + '/camera.json',
            'source_audit': FOLDER + '/source-audit.json', 'gaps': FOLDER + '/gaps.json',
            'auxiliary_audits': [FOLDER + '/' + name for name in AUXILIARY_SOURCES],
            'panorama_comparison': 'luoyang-city-panorama-r20.html', 'review': FOLDER + '/review.json',
            'homepage_stylesheet': style_asset(stylesheet_raw), 'homepage_stylesheet_sha256': digest(stylesheet_raw),
            'homepage_revision': HOMEPAGE_REVISION, 'homepage_primary_view': HOMEPAGE_PRIMARY_VIEW,
            'homepage_primary_artwork': copy.deepcopy(HOMEPAGE_ARTWORK),
            'handoff': FOLDER + '/roads-water-r21-handoff.md',
            'homepage_priorities': ['G01', 'G02', 'G03'],
            'view_ids': ['city', 'core'], 'highlight_feature_ids': study['highlight_feature_ids'],
            'core_geometry_count': len(study['core_geometry_ids']), 'pdf': pdf,
            'ground_feature_count': len(study['source_geometry_features']),
            'road_record_count': len(study['road_records']), 'water_record_count': len(study['water_records']),
            'source_count': len(sources['sources']), 'gap_count': len(gaps['gaps']),
            'ground_layout_source': 'homepage-plan-r18/plan.json',
            'camera_source': 'city-panorama-r20/camera.json', 'geometry_audit': geometry_audit,
            'new_ancient_coordinates': 0, 'source_geometry_changed': False,
            'historical_ground_truth_upgraded': False, 'city_wide_metric_registration': False,
            'source_assets_sha256': source_hashes,
            'previous_build_info': PREVIOUS_INFO, 'previous_build_info_sha256': digest(info_raw),
            'previous_release': PREVIOUS_RELEASE, 'protected_public_file_count': len(protected),
            'homepage_before_sha256': {page: previous_hashes[page] for page in PAGES},
            'homepage_after_sha256': {page: hashes[page] for page in PAGES},
            'files_sha256': {path: hashes[path] for path in sorted(additions)}}
    dump(SITE / META, meta)
    info[KEY] = meta
    info['files_sha256'] = {**hashes, META: digest((SITE / META).read_bytes())}
    dump(SITE / 'build-info.json', info)
    report = verify(info, lambda path: (SITE / path).read_bytes())
    print(json.dumps(report, ensure_ascii=False, indent=2))
    return report


def verify(info, reader):
    from roads_water_r22 import restore as restore_r21
    info, reader = restore_r21(info, reader)
    from city_nodes_r7_verify import Document, verify_links
    from pypdf import PdfReader
    get = lru_cache(maxsize=None)(reader)
    source_review = validate_review()
    assert KEY in info, 'R21 missing from the current build'
    old, prior = restore_city_panorama_r20_context(info, get)
    meta, hashes = info[KEY], info['files_sha256']
    assert meta['research_version'] == 'R21'
    assert meta['new_ancient_coordinates'] == 0 and meta['source_geometry_changed'] is False
    assert meta['historical_ground_truth_upgraded'] is False and meta['city_wide_metric_registration'] is False
    assert meta['view_ids'] == ['city', 'core']
    study = json.loads(get(meta['study']))
    sources = json.loads(get(meta['source_audit']))
    gaps = json.loads(get(meta['gaps']))
    geometry_audit = validate_geometry(lambda name: get(FOLDER + '/' + name))
    assert geometry_audit == meta['geometry_audit']
    predecessor_plan = json.loads(prior(old['homepage_plan_r18']['plan']))
    assert study['frame'] == predecessor_plan['frame']
    assert study['source_geometry_features'] == predecessor_plan['features'], 'R21 changed the shared ground layout'
    assert set(study['core_geometry_ids']) == set(predecessor_plan['core_geometry_ids']) | CORE_ADDITIONS
    assert len(study['core_geometry_ids']) == meta['core_geometry_count'] == 39
    assert study['highlight_feature_ids'] == meta['highlight_feature_ids']
    assert meta['panorama_comparison'] == old['city_panorama_r20']['page']
    assert len(study['source_geometry_features']) == meta['ground_feature_count'] == 237
    assert len(study['road_records']) == meta['road_record_count'] == 84
    assert len(study['water_records']) == meta['water_record_count'] == 34
    assert len(sources['sources']) == meta['source_count']
    assert len(gaps['gaps']) == meta['gap_count']
    assert meta['ground_layout_source'] == old['homepage_plan_r18']['plan']
    assert meta['camera_source'] == old['city_panorama_r20']['camera']
    assert get(meta['camera']) == prior(old['city_panorama_r20']['camera'])
    release = json.loads(get('release.json'))
    assert release['homepage_primary_view'] == meta['homepage_primary_view'] == HOMEPAGE_PRIMARY_VIEW
    assert release['roads_water_homepage_artwork'] == meta['homepage_primary_artwork'] == HOMEPAGE_ARTWORK
    for prefix in ('', 'small_'):
        path = HOMEPAGE_ARTWORK[prefix + 'path']
        expected = HOMEPAGE_ARTWORK[prefix + 'sha256']
        assert digest(get(path)) == hashes[path] == expected, 'Selected Shengshi Luoyang original artwork changed'
        assert get(path) == (ROOT / HOMEPAGE_ARTWORK[prefix + 'source']).read_bytes()
    assert meta['handoff'] == FOLDER + '/roads-water-r21-handoff.md'
    assert get(meta['handoff']) == (ROOT / 'docs/roads-water-r21-handoff.md').read_bytes()
    assert release['roads_water_homepage_revision'] == meta['homepage_revision'] == HOMEPAGE_REVISION
    assert release['homepage_plan'] == old['homepage_plan_r18']['page']
    assert meta['homepage_priorities'] == ['G01', 'G02', 'G03']
    for name in (*REQUIRED_SOURCE, *AUXILIARY_SOURCES):
        assert get(FOLDER + '/' + name) == (RESEARCH / name).read_bytes(), (name, 'Reviewed source output changed')
    assert meta['auxiliary_audits'] == [FOLDER + '/' + name for name in AUXILIARY_SOURCES]
    assert set(meta['source_assets_sha256']) == set(REQUIRED_SOURCE) | set(AUXILIARY_SOURCES) | {SOURCE_PDF}
    for name, expected in meta['source_assets_sha256'].items():
        assert digest((RESEARCH / name).read_bytes()) == expected
        if name != SOURCE_PDF:
            assert digest(get(FOLDER + '/' + name)) == expected
    assert get(PDF) == stamped_pdf((RESEARCH / SOURCE_PDF).read_bytes(), info['source_commit'])
    assert pdf_metadata(get(PDF)) == meta['pdf']
    atlas = PdfReader(io.BytesIO(get(PDF)))
    assert info['source_commit'] in str((atlas.metadata or {}).get('/Keywords', ''))
    assert get(PAGE) == make_page(info['source_commit'], study, sources, gaps), 'Page differs from the published study and evidence'
    assert get(FOLDER + '/topic.css') == (ROOT / 'web/roads-water-r21.css').read_bytes()
    assert meta['homepage_stylesheet'] == style_asset()
    assert get(FOLDER + '/topic.js') == (ROOT / 'web/roads-water-r21.js').read_bytes()
    page = verify_links(get(PAGE), hashes, current=PAGE)
    assert len(page.ids) == len(set(page.ids)), 'Duplicate page identifiers'
    for attribute, expected in (
        ('data-feature-id', set(study['highlight_feature_ids'])),
        ('data-source-id', {record['id'] for record in sources['sources']}),
        ('data-gap-id', {record['id'] for record in gaps['gaps']}),
        ('data-road-record', {record['id'] for record in study['road_records']}),
        ('data-water-record', {record['id'] for record in study['water_records']}),
    ):
        identifiers = [attrs[attribute] for _, attrs in page.elements if attribute in attrs]
        assert len(identifiers) == len(expected) and set(identifiers) == expected, (attribute, 'Readable evidence omitted')
    for homepage in PAGES:
        # The inherited homepage uses hash routes such as #map, not ordinary
        # same-document anchors. Its exact predecessor bytes are checked above
        # and by the retained historical validators. Check only our additions
        # here, recognizing the existing #home route and its real scroll target.
        document = Document(get(homepage))
        assert 'home-hero' in document.ids
        assert any(tag == 'a' and attrs.get('href') == '#home' and attrs.get('data-home-nav') == 'home'
                   for tag, attrs in document.elements), 'Existing homepage route is missing'
        entry = verify_links(HOME_ENTRY + style_tag(meta['homepage_stylesheet']), hashes, current=homepage,
                             document_ids=set(document.ids) | {'home'})
        assert any(tag == 'section' and attrs.get('id') == 'home-roads-water-r21'
                   and attrs.get('data-homepage-revision') == HOMEPAGE_REVISION for tag, attrs in entry.elements)
        images = [attrs for tag, attrs in entry.elements if tag == 'img']
        assert len(images) == 2
        art, research = images
        assert art['data-home-primary-image'] == 'shengshi-luoyang'
        assert art['src'] == './' + HOMEPAGE_ARTWORK['path']
        assert art['srcset'] == './' + HOMEPAGE_ARTWORK['small_path'] + ' 960w, ./' + HOMEPAGE_ARTWORK['path'] + ' 1672w'
        assert art['width'] == str(HOMEPAGE_ARTWORK['width']) and art['height'] == str(HOMEPAGE_ARTWORK['height'])
        assert art.get('loading') == 'eager' and art.get('fetchpriority') == 'high'
        assert research['data-home-research-image'] == 'roads-water-r21'
        assert research['src'] == './' + FOLDER + '/city-water-roads.png'
        assert any(tag == 'a' and attrs.get('id') == 'home-r21-handoff' and attrs.get('href') == './' + meta['handoff']
                   for tag, attrs in entry.elements)
        priorities = [attrs for tag, attrs in entry.elements if tag == 'a' and 'data-home-priority' in attrs]
        assert [attrs['data-home-priority'] for attrs in priorities] == meta['homepage_priorities']
        for attrs in priorities:
            anchor = 'gap-' + attrs['data-home-priority']
            assert attrs['href'] == './' + PAGE + '#' + anchor and anchor in page.ids
        for tag, attrs in entry.elements:
            if 'data-home-scroll' in attrs:
                assert attrs.get('href') == '#home' and attrs['data-home-scroll'] in document.ids
    manifest = json.loads(get(MANIFEST))
    assert manifest['source_commit'] == info['source_commit'] and manifest['page'] == PAGE
    expected_downloads = {PAGE} | {path for path in meta['files_sha256']
                                  if path.startswith(FOLDER + '/') and path.count('/') == 1
                                  and path not in {META, MANIFEST, BUNDLE}}
    assert set(manifest['files_sha256']) == expected_downloads, 'Offline manifest omitted a published output'
    required_downloads = {PAGE, PDF, meta['handoff'], FOLDER + '/topic.css', FOLDER + '/topic.js'} | {
        FOLDER + '/' + name for name in (*REQUIRED_SOURCE, *AUXILIARY_SOURCES)}
    assert required_downloads <= expected_downloads
    for path, expected in manifest['files_sha256'].items():
        assert digest(get(path)) == expected == hashes[path]
    with ZipFile(io.BytesIO(get(BUNDLE))) as package:
        expected = set(manifest['files_sha256']) | {MANIFEST}
        assert set(package.namelist()) == expected and len(package.namelist()) == len(expected)
        for path in expected:
            assert not path.startswith('/') and '..' not in Path(path).parts and '\\' not in path
            assert package.read(path) == get(path), (path, 'Offline package differs from the published bytes')
    for path in set(old['files_sha256']) - MUTABLE:
        if path != '.nojekyll':
            assert digest(get(path)) == old['files_sha256'][path], (path, 'Protected predecessor bytes changed')
    return {'status': 'passed', 'source_commit': info['source_commit'], 'version': VERSION, 'page': PAGE,
            'homepage_revision': HOMEPAGE_REVISION, 'homepage_primary_view': meta['homepage_primary_view'],
            'homepage_priorities': meta['homepage_priorities'],
            'views': meta['view_ids'], 'highlighted_features': len(study['highlight_feature_ids']),
            'core_features': meta['core_geometry_count'], 'pdf_pages': meta['pdf']['pages'],
            'new_public_files': len(meta['files_sha256']), 'protected_public_files': meta['protected_public_file_count'],
            'homepage_edits_exactly_reversible': True, 'offline_files_match_publication': True,
            'actual_drawing_review': source_review, 'actual_svg_geometry': geometry_audit,
            'source_geometry_changed': False, 'new_ancient_coordinates': 0,
            'city_wide_metric_registration': False, 'historical_ground_truth_upgraded': False}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--verify', action='store_true')
    args = parser.parse_args()
    if args.verify:
        print(json.dumps(verify(load(SITE / 'build-info.json'), lambda path: (SITE / path).read_bytes()), ensure_ascii=False, indent=2))
    else:
        build()


if __name__ == '__main__':
    main()
