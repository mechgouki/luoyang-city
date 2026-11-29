"""Publish the auditable R17 core scene as a reversible final website layer.

The scene generator owns geometry. This module only renders the evidence UI,
copies reviewed outputs, packages an offline viewer, and preserves the complete
V16 predecessor for existing validators.
"""
import argparse
import copy
import hashlib
import html
import json
import re
from functools import lru_cache
from pathlib import Path
from zipfile import ZipFile, ZipInfo, ZIP_DEFLATED
import xml.etree.ElementTree as ET

ROOT = Path(__file__).resolve().parents[1]
SITE = ROOT / '_site'
RESEARCH = ROOT / 'research/core-r17'
KEY = 'core_r17'
VERSION = 'core-r17.2'
PAGE = 'luoyang-core-r17.html'
FOLDER = 'core-r17'
META = FOLDER + '/metadata.json'
MANIFEST = FOLDER + '/manifest.json'
BUNDLE = FOLDER + '/core-r17-offline.zip'
PDF = FOLDER + '/core-r17-atlas.pdf'
ARCHIVE = FOLDER + '/archive/'
PAGES = ('index.html', 'v3.0-dual.html')
MUTABLE = {*PAGES, 'release.json'}
PREVIOUS_INFO = ARCHIVE + 'build-info.json'
PREVIOUS_RELEASE = ARCHIVE + 'release.json'
MILESTONE = 'R17 核心区可回查复原：共同平面、受控体量与材料淡彩'
HOME_ENTRY = ('\n<section id="home-core-r17" style="margin:28px auto;padding:24px;max-width:1320px;'
              'border:1px solid #cbd5c7;background:#f4f5ed;color:#263c34">'
              '<p style="font-size:12px;letter-spacing:.12em;margin:0 0 8px">核心区复原 · R17</p>'
              '<h2 style="font-size:24px;line-height:1.4;margin:0 0 10px">太极殿组—宫门序列—御道—永宁寺</h2>'
              '<p style="font-size:14px;line-height:1.8;margin:0 0 14px">从共同平面到受控体量与淡彩，逐项回查位置、形制和材料依据。</p>'
              '<a href="./luoyang-core-r17.html" style="font-size:14px;color:inherit">进入核心区复原工作台 →</a>'
              '</section>\n').encode('utf-8')
REQUIRED_SOURCE = ('evidence-contract.json', 'materials.json', 'materials.csv', 'sources.json',
                   'scene.json', 'camera.json', 'display-parameters.json',
                   'plan.svg', 'plan.png', 'massing.svg', 'massing.png', 'tinted.svg', 'tinted.png',
                   'temple-detail.svg', 'temple-detail.png', 'palace-detail.svg', 'palace-detail.png')


def digest(raw):
    return hashlib.sha256(raw).hexdigest()


def dump(path, value):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(value, ensure_ascii=False, indent=2) + '\n', encoding='utf-8')


def load(path):
    return json.loads(Path(path).read_text(encoding='utf-8'))


def esc(value):
    return html.escape(str(value), quote=True)


def text_values(value):
    if value is None:
        return []
    if isinstance(value, str):
        return [value]
    if isinstance(value, list):
        return [item for part in value for item in text_values(part)]
    if isinstance(value, dict):
        # Preserve explanatory strings, not incidental boolean/count metadata.
        return [item for part in value.values() for item in text_values(part)
                if isinstance(part, (str, list, dict))]
    return []


def bullets(value):
    return ''.join('<li>' + esc(item) + '</li>' for item in text_values(value))


def source_rows(sources):
    return sources.get('sources', []) if isinstance(sources, dict) else sources


def material_rows(materials):
    return materials.get('materials', []) if isinstance(materials, dict) else materials


def source_links(ids):
    return ' '.join('<a href="#source-' + esc(i) + '">' + esc(i) + '</a>' for i in ids)


def rendering_notes(obj):
    contract = obj.get('render_contract', {})
    plan, massing = contract.get('plan', {}), contract.get('massing', {})
    notes = []
    if plan.get('mode') == 'source_geometry':
        notes.append('平面引用已登记的来源几何，保留其尺度片、点符、墙段或构件角色。')
    else:
        notes.append('只在关系栏说明，不补入没有共同坐标依据的建筑占地。')
    mode = massing.get('mode')
    meanings = {
        'conditional_placeholder': '上部体量采用明确记录的条件方案，屋顶与高度没有升级为考古事实。',
        'relation_panel_only': '体量图保留非定位关系说明，不从对称或惯例补画建筑。',
        'partial_ground_only': '仅表示有来源的地面残存部分，不补成完整门楼。',
        'transparent_scale_volume_no_roof': '用透明尺度体量表达已知范围，不添加未经支持的屋顶。',
        'source_lines_only': '保留来源线段，不补闭边界或生成完整地上建筑。',
    }
    if mode in meanings:
        notes.append(meanings[mode])
    if massing.get('fixed_storeys') is not None:
        notes.append('本对象采用文献约束的 ' + str(massing['fixed_storeys']) + ' 层；层高和收分仍为方案参数。')
    return notes


def add_home(raw):
    assert b'id="home-core-r17"' not in raw, 'R17 homepage entry already exists'
    anchor = b'  <section id="home-questions"'
    assert raw.count(anchor) == 1, 'Missing exact homepage section anchor'
    return raw.replace(anchor, HOME_ENTRY + anchor, 1)


def strip_home(raw):
    from homepage_plan_r18 import strip_home as strip_r18_home
    raw = strip_r18_home(raw)
    if b'id="home-core-r17"' not in raw:
        return raw
    assert raw.count(HOME_ENTRY) == 1, 'R17 homepage entry differs from its reviewed bytes'
    return raw.replace(HOME_ENTRY, b'', 1)


def current_release(previous):
    result = copy.deepcopy(previous)
    result['extensions'] = sorted(set(result['extensions']) | {VERSION})
    result['core_reconstruction_study'] = PAGE
    result['core_reconstruction_version'] = VERSION
    result['current_milestone'] = MILESTONE
    return result


def restore_v16_context(info, reader):
    from homepage_plan_r18 import restore_core_r17_context
    info, reader = restore_core_r17_context(info, reader)
    if KEY not in info:
        return info, reader
    get = lru_cache(maxsize=None)(reader)
    meta, hashes = info[KEY], info['files_sha256']
    assert meta == json.loads(get(META))
    assert digest(get(META)) == hashes[META]
    assert meta['version'] == VERSION and meta['source_commit'] == info['source_commit']
    assert meta['previous_build_info'] == PREVIOUS_INFO
    assert meta['previous_release'] == PREVIOUS_RELEASE
    previous_raw = get(PREVIOUS_INFO)
    assert digest(previous_raw) == meta['previous_build_info_sha256'] == hashes[PREVIOUS_INFO]
    old = json.loads(previous_raw)
    assert KEY not in old and old['source_commit'] == info['source_commit']
    for path, expected in meta['files_sha256'].items():
        assert digest(get(path)) == hashes[path] == expected, (path, 'R17 public bytes changed')
    assert set(hashes) == set(old['files_sha256']) | set(meta['files_sha256']) | {META}
    assert set(meta['files_sha256']) == set(hashes) - set(old['files_sha256']) - {META}
    assert all(path.startswith(FOLDER + '/') or path == PAGE for path in meta['files_sha256'])
    protected = set(old['files_sha256']) - MUTABLE
    assert len(protected) == meta['protected_public_file_count']
    assert all(hashes[path] == old['files_sha256'][path] for path in protected)
    overrides = {'build-info.json': previous_raw, 'release.json': get(PREVIOUS_RELEASE)}
    for page in PAGES:
        before, after = get(ARCHIVE + page), get(page)
        assert after.count(HOME_ENTRY) == 1, 'R17 homepage entry is missing or duplicated'
        assert digest(before) == old['files_sha256'][page] == meta['homepage_before_sha256'][page]
        assert digest(after) == hashes[page] == meta['homepage_after_sha256'][page]
        assert strip_home(after) == before, 'Homepage changes cannot be exactly removed'
        overrides[page] = before
    assert digest(overrides['release.json']) == old['files_sha256']['release.json']
    assert digest(get('release.json')) == hashes['release.json']
    assert json.loads(get('release.json')) == current_release(json.loads(overrides['release.json']))
    expected_info = copy.deepcopy(old)
    expected_info[KEY] = meta
    expected_info['files_sha256'] = hashes
    assert info == expected_info, 'Unrelated build metadata changed'

    def read(path):
        return overrides[path] if path in overrides else get(path)

    return old, read


def inline_svg(name):
    raw = (RESEARCH / (name + '.svg')).read_text(encoding='utf-8')
    root = ET.fromstring(raw)
    assert root.tag.rsplit('}', 1)[-1] == 'svg'
    assert not root.findall('.//{http://www.w3.org/2000/svg}script')
    raw = re.sub(r'^\s*<\?xml[^>]*>\s*', '', raw)
    raw = re.sub(r'<!DOCTYPE[^>]*>\s*', '', raw)
    # Interactive descendants must stay exposed to assistive technology.
    raw = raw.replace('role="img"', 'role="group"', 1)
    return raw.replace('<svg ', '<svg class="core-map" data-core-view="' + name + '" ', 1)


def make_page(commit, evidence, materials, sources, scene):
    objects = evidence['objects']
    material_by_id = {m['id']: m for m in material_rows(materials)}
    names = {o['id']: o.get('label', o['id']) for o in objects}
    cards, picks = [], []
    for obj in objects:
        ident, label = obj['id'], obj.get('label', obj['id'])
        picks.append(f'<a href="#evidence-{esc(ident)}" data-object-target="{esc(ident)}">{esc(label)}</a>')
        ids = ' / '.join(obj.get('entity_ids', [])) or '构件 / 对象组'
        materials_html = ''.join('<li><a href="#material-' + esc(mid) + '">' + esc(material_by_id[mid]['label']) + '</a></li>'
                                 for mid in obj.get('material_ids', []) if mid in material_by_id)
        refs = []
        for record in obj.get('source_records', []):
            path, pointer = record.get('path', ''), record.get('pointer', '')
            url = 'https://github.com/mechgouki/luoyang-city/blob/' + commit + '/' + path
            refs.append(f'<li><a href="{esc(url)}" target="_blank" rel="noopener">{esc(path)}</a>'
                        + (f'<br><code>{esc(pointer)}</code>' if pointer else '') + '</li>')
        cards.append(f'<article class="evidence-card" id="evidence-{esc(ident)}" data-evidence-object="{esc(ident)}">'
                     f'<h3>{esc(label)}</h3><p class="identity">{esc(ident)} · {esc(ids)}</p>'
                     '<h4>来源支持的内容</h4><ul>' + bullets(obj.get('historical_constraints')) + '</ul>'
                     '<h4>本版怎样表达</h4><ul>' + bullets(rendering_notes(obj)) + '</ul>'
                     '<div class="unknown"><h4>仍然不能确定</h4><ul>' + bullets(obj.get('unknowns')) + '</ul></div>'
                     + ('<h4>关联材料</h4><ul>' + materials_html + '</ul>' if materials_html else '')
                     + '<h4>原始来源</h4><div class="source-chips">' + source_links(obj.get('source_ids', [])) + '</div>'
                     + '<details><summary>图形与项目来源对应</summary><p>来源图形：<code>'
                     + esc(' / '.join(obj.get('r11_geometry_ids', [])) or '无可定位轮廓，保留关系说明')
                     + '</code></p><ul>' + ''.join(refs) + '</ul></details></article>')
    rows = []
    for mat in material_rows(materials):
        display = mat.get('display', {})
        colour = display.get('base_color_hex', '#d4d0c4')
        assert re.fullmatch(r'#[0-9a-fA-F]{6}', colour), colour
        scope = '；'.join(text_values(mat.get('supported_scope')))
        object_names = '、'.join(names.get(i, i) for i in mat.get('object_ids', []))
        rendering = mat['rendering']
        rendering_label = {'rendered': '图中已表达', 'card_only': '仅保留证据卡'}[rendering['status']]
        meaning = '色号仅用于屏幕显示，不是出土材料的历史测色值。'
        rows.append(f'<tr id="material-{esc(mat["id"])}" data-render-status="{esc(rendering["status"])}"><th scope="row"><span class="swatch" style="background:{colour}" aria-hidden="true"></span>'
                    + esc(mat['label']) + '<span class="material-code">' + esc(colour) + ' · 显示参数</span>'
                    + '<span class="material-status">' + rendering_label + '</span></th><td>'
                    + esc(scope) + '<div class="material-ids">对应：' + esc(object_names) + '</div>'
                    + '<p class="material-application">本图：' + esc(rendering['reason']) + '</p></td><td>'
                    + esc(meaning) + '<div class="material-limits">' + esc('；'.join(text_values(mat.get('limits'))))
                    + '</div><div class="material-sources">' + source_links(mat.get('source_ids', [])) + '</div></td></tr>')
    source_items = []
    for source in source_rows(sources):
        title = source.get('title', source['id'])
        url = source.get('url')
        heading = ('<a href="' + esc(url) + '" target="_blank" rel="noopener">' + esc(title) + ' ↗</a>') if url else esc(title)
        locator = '；'.join(text_values(source.get('locator')))
        statuses = {
            'text_opened_this_stage': '本阶段已核读文字',
            'author_institution_republication_opened_this_stage': '本阶段已核读作者机构转载',
            'existing_extracted_data_reused': '复用既有提取记录',
            'existing_registered_trace_reused': '复用既有来源描线与登记',
            'full_text_opened_this_stage': '本阶段已核读全文',
            'pdf_relevant_text_opened_this_stage': '本阶段已核读 PDF 相关文字',
            'pdf_text_opened_this_stage': '本阶段已核读 PDF 文字',
            'prior_collation_reused_not_reopened_this_stage': '复用既有校读，本阶段未重新展开校勘',
        }
        status = statuses.get(source.get('access_status'), '取得范围见来源记录')
        source_items.append('<li id="source-' + esc(source['id']) + '"><span>' + esc(source['id']) + ' · </span>' + heading
                            + '<span class="source-locator">' + esc(locator) + (' · ' + esc(status) if status else '')
                            + '</span><span class="source-locator">' + esc('；'.join(text_values(source.get('limits')))) + '</span></li>')
    details = []
    for stem, title, note in [('temple-detail', '永宁寺 · 层数与院落', '九层塔与三重南门使用同一组体量。上部形制和高度仍为条件方案。'),
                              ('palace-detail', '宫城轴线 · 门、阙与殿组', '对照门阙轮廓与前后关系；未定位殿堂不会补成考古确定的建筑占地。')]:
        details.append(f'<figure><a href="./core-r17/{stem}.svg" target="_blank" rel="noopener"><img src="./core-r17/{stem}.png" loading="lazy" decoding="async" alt="{esc(title)}局部放大图"></a>'
                       f'<figcaption><strong>{esc(title)}</strong>{esc(note)} <a href="./core-r17/{stem}.svg" download>下载矢量图 ↓</a></figcaption></figure>')
    labels = ['上部高度、屋顶与收分是条件方案，未获考古立面验证。',
              '缺少来源几何的门、堂及道路边界，不通过对称或惯例补成实测轮廓。',
              '没有新增经实地核验的古址坐标，也没有据本场景重建全城古地面。']
    scene_limits = scene.get('limits')
    if scene_limits:
        labels = text_values(scene_limits)
    # Keep the explanatory block readable; full limits remain in scene.json.
    if len(labels) > 6:
        labels = labels[:6]
    client = {'objects': [{'id': o['id'], 'label': o.get('label', o['id'])} for o in objects],
              'default_object': next((o['id'] for o in objects if 'pagoda' in o['id'] or '塔' in o.get('label', '')), objects[0]['id'])}
    replacements = {
        '{{SOURCE_COMMIT}}': esc(commit), '{{PLAN_SVG}}': inline_svg('plan'),
        '{{MASSING_SVG}}': inline_svg('massing'), '{{TINTED_SVG}}': inline_svg('tinted'),
        '{{OBJECT_PICKERS}}': ''.join(picks), '{{OBJECT_CARDS}}': ''.join(cards),
        '{{MATERIAL_ROWS}}': ''.join(rows), '{{SOURCE_LIST}}': ''.join(source_items),
        '{{DETAIL_IMAGES}}': ''.join(details), '{{SCENE_LIMITS}}': bullets(labels),
        '{{STATS}}': f'<span><strong>{len(objects)}</strong>对象 / 对象组</span><span><strong>3</strong>共同场景视图</span><span><strong>{len(material_rows(materials))}</strong>材料记录</span><span>有据部分与条件方案分别回查</span>',
        '{{CLIENT_DATA}}': json.dumps(client, ensure_ascii=False).replace('<', '\\u003c'),
    }
    result = (ROOT / 'web/core-r17.html').read_text(encoding='utf-8')
    for key, value in replacements.items():
        assert key in result, key
        result = result.replace(key, value)
    assert not re.search(r'\{\{[A-Z_]+\}\}', result)
    return result.encode('utf-8')


def deterministic_zip(target, entries):
    with ZipFile(target, 'w', compression=ZIP_DEFLATED, compresslevel=9) as archive:
        for name, raw in sorted(entries.items()):
            info = ZipInfo(name, date_time=(2026, 11, 29, 0, 0, 0))
            info.compress_type = ZIP_DEFLATED
            info.external_attr = 0o644 << 16
            archive.writestr(info, raw)


def build_pdf(target, commit):
    """Five vector sheets from the exact reviewed SVGs; no new drawing data."""
    import io
    import cairosvg
    from pypdf import PdfReader, PdfWriter
    writer = PdfWriter()
    plates = [('plan', '共同平面'), ('massing', '受控体量'), ('tinted', '淡彩候选'),
              ('temple-detail', '永宁寺局部'), ('palace-detail', '宫城轴线局部')]
    for index, (stem, title) in enumerate(plates):
        root = ET.fromstring((RESEARCH / (stem + '.svg')).read_bytes())
        root.set('width', '420mm')
        root.set('height', '297mm')
        raw = cairosvg.svg2pdf(bytestring=ET.tostring(root, encoding='utf-8'))
        document = PdfReader(io.BytesIO(raw))
        assert len(document.pages) == 1
        writer.add_page(document.pages[0])
        writer.add_outline_item(title, index)
    writer.add_metadata({'/Title': '北魏洛阳 · 核心区复原工作图册 R17',
                         '/Subject': '共同平面、受控体量、材料淡彩及两局部；上部形制与高度保留条件方案',
                         '/Creator': 'luoyang-city / CairoSVG / pypdf',
                         '/Keywords': 'R17; source_commit=' + commit})
    with Path(target).open('wb') as handle:
        writer.write(handle)
    return {'path': PDF, 'pages': len(plates), 'format': 'A3-landscape', 'vector_pages': True,
            'view_order': [stem for stem, _ in plates]}


def build():
    missing = [name for name in REQUIRED_SOURCE if not (RESEARCH / name).is_file()]
    assert not missing, ('R17 scene/evidence outputs are not ready', missing)
    evidence, materials, sources, scene = (load(RESEARCH / name) for name in
                                         ('evidence-contract.json', 'materials.json', 'sources.json', 'scene.json'))
    info_raw = (SITE / 'build-info.json').read_bytes()
    info = json.loads(info_raw)
    if KEY in info:
        old, read = restore_v16_context(info, lambda path: (SITE / path).read_bytes())
        previous = {path: read(path) for path in MUTABLE}
        info_raw = read('build-info.json')
        for path in set(info['files_sha256']) - set(old['files_sha256']):
            (SITE / path).unlink(missing_ok=True)
        for path, raw in previous.items():
            (SITE / path).write_bytes(raw)
        info = old
        (SITE / 'build-info.json').write_bytes(info_raw)
    assert 'homepage_yongning_v15' in info, 'R17 must follow the current V16 publisher'
    commit = info['source_commit']
    previous_hashes = copy.deepcopy(info['files_sha256'])
    archive = SITE / ARCHIVE
    archive.mkdir(parents=True, exist_ok=True)
    (archive / 'build-info.json').write_bytes(info_raw)
    for path in MUTABLE:
        (archive / path).write_bytes((SITE / path).read_bytes())
    public = SITE / FOLDER
    for path in sorted(RESEARCH.iterdir()):
        if path.is_file() and path.suffix.lower() in {'.json', '.csv', '.md', '.svg', '.png', '.txt'}:
            (public / path.name).write_bytes(path.read_bytes())
    (public / 'topic.css').write_bytes((ROOT / 'web/core-r17.css').read_bytes())
    (public / 'topic.js').write_bytes((ROOT / 'web/core-r17.js').read_bytes())
    for name in ('core-r17-evidence.md', 'core-r17-release-notes.md'):
        path = ROOT / 'docs' / name
        if path.exists():
            (public / name).write_bytes(path.read_bytes())
    pdf = build_pdf(SITE / PDF, commit)
    (SITE / PAGE).write_bytes(make_page(commit, evidence, materials, sources, scene))
    for page in PAGES:
        (SITE / page).write_bytes(add_home((SITE / page).read_bytes()))
    dump(SITE / 'release.json', current_release(load(SITE / 'release.json')))
    download_entries = {PAGE: (SITE / PAGE).read_bytes()}
    for path in public.iterdir():
        if path.is_file() and path.name not in {'metadata.json', 'manifest.json', 'core-r17-offline.zip'}:
            download_entries[FOLDER + '/' + path.name] = path.read_bytes()
    manifest = {'schema': 'luoyang-core-r17-download-manifest-v1', 'version': VERSION, 'source_commit': commit,
                'page': PAGE, 'files_sha256': {path: digest(raw) for path, raw in sorted(download_entries.items())},
                'scope': 'Offline viewer and research outputs; external citations retain their original URLs.',
                'source_repository': 'https://github.com/mechgouki/luoyang-city/tree/' + commit}
    dump(SITE / MANIFEST, manifest)
    download_entries[MANIFEST] = (SITE / MANIFEST).read_bytes()
    deterministic_zip(SITE / BUNDLE, download_entries)
    all_hashes = {path.relative_to(SITE).as_posix(): digest(path.read_bytes()) for path in SITE.rglob('*')
                  if path.is_file() and path.relative_to(SITE).as_posix() not in {'build-info.json', META}}
    additions = set(all_hashes) - set(previous_hashes)
    protected = set(previous_hashes) - MUTABLE
    assert all(all_hashes[path] == previous_hashes[path] for path in protected), 'R17 modified a protected predecessor resource'
    meta = {'schema': 'luoyang-core-r17-publication-v1', 'version': VERSION, 'research_version': 'R17',
            'source_commit': commit, 'page': PAGE, 'metadata': META, 'manifest': MANIFEST, 'bundle': BUNDLE,
            'evidence': FOLDER + '/evidence-contract.json', 'materials': FOLDER + '/materials.json',
            'scene': FOLDER + '/scene.json', 'sources': FOLDER + '/sources.json',
            'object_ids': [obj['id'] for obj in evidence['objects']], 'object_count': len(evidence['objects']),
            'pdf': pdf,
            'material_count': len(material_rows(materials)), 'view_ids': ['plan', 'massing', 'tinted'],
            'new_ancient_coordinates': 0, 'structural_feasibility': 'not_established',
            'historical_ground_truth_upgraded': False, 'previous_build_info': PREVIOUS_INFO,
            'previous_build_info_sha256': digest(info_raw), 'previous_release': PREVIOUS_RELEASE,
            'protected_public_file_count': len(protected),
            'homepage_before_sha256': {page: previous_hashes[page] for page in PAGES},
            'homepage_after_sha256': {page: all_hashes[page] for page in PAGES},
            'files_sha256': {path: all_hashes[path] for path in sorted(additions)}}
    dump(SITE / META, meta)
    info[KEY] = meta
    info['files_sha256'] = {**all_hashes, META: digest((SITE / META).read_bytes())}
    dump(SITE / 'build-info.json', info)
    report = verify(info, lambda path: (SITE / path).read_bytes())
    print(json.dumps(report, ensure_ascii=False, indent=2))
    return report


def verify(info, reader):
    from city_nodes_r7_verify import verify_links
    from homepage_plan_r18 import restore_core_r17_context
    info, reader = restore_core_r17_context(info, reader)
    get = lru_cache(maxsize=None)(reader)
    assert KEY in info, 'R17 missing from current build'
    old, prior = restore_v16_context(info, get)
    meta, hashes = info[KEY], info['files_sha256']
    evidence = json.loads(get(meta['evidence']))
    materials = json.loads(get(meta['materials']))
    scene = json.loads(get(meta['scene']))
    sources = json.loads(get(meta['sources']))
    objects = evidence['objects']
    ids = [obj['id'] for obj in objects]
    assert ids == meta['object_ids'] and len(ids) == len(set(ids)) == meta['object_count']
    assert meta['view_ids'] == ['plan', 'massing', 'tinted']
    assert meta['new_ancient_coordinates'] == 0 and meta['historical_ground_truth_upgraded'] is False
    assert meta['structural_feasibility'] == 'not_established'
    assert len(material_rows(materials)) == meta['material_count']
    from pypdf import PdfReader
    import io
    atlas = PdfReader(io.BytesIO(get(PDF)))
    assert len(atlas.pages) == meta['pdf']['pages'] == 5
    assert meta['pdf']['path'] == PDF
    assert meta['pdf']['view_order'] == ['plan', 'massing', 'tinted', 'temple-detail', 'palace-detail']
    assert info['source_commit'] in str((atlas.metadata or {}).get('/Keywords', ''))
    for plate in atlas.pages:
        assert abs(float(plate.mediabox.width) - 420 * 72 / 25.4) < 1
        assert abs(float(plate.mediabox.height) - 297 * 72 / 25.4) < 1
    assert get(PAGE) == make_page(info['source_commit'], evidence, materials, sources, scene), 'Page is not derived from the released data'
    assert get(FOLDER + '/topic.css') == (ROOT / 'web/core-r17.css').read_bytes()
    assert get(FOLDER + '/topic.js') == (ROOT / 'web/core-r17.js').read_bytes()
    for name in REQUIRED_SOURCE:
        assert get(FOLDER + '/' + name) == (RESEARCH / name).read_bytes(), name
    page = verify_links(get(PAGE), hashes, current=PAGE)
    assert len(page.ids) == len(set(page.ids)), 'Duplicate HTML or inline SVG identifiers'
    manifest = json.loads(get(MANIFEST))
    assert manifest['source_commit'] == info['source_commit'] and manifest['page'] == PAGE
    expected_downloads = {PAGE} | {
        path for path in meta['files_sha256']
        if path.startswith(FOLDER + '/') and path.count('/') == 1
        and path not in {META, MANIFEST, BUNDLE}
    }
    required_downloads = {PAGE, PDF, FOLDER + '/topic.css', FOLDER + '/topic.js'} | {
        FOLDER + '/' + name for name in REQUIRED_SOURCE
    }
    assert required_downloads <= expected_downloads, 'Required deliverable omitted from the publication hashes'
    assert set(manifest['files_sha256']) == expected_downloads, 'Offline manifest omitted a published deliverable'
    for path, expected in manifest['files_sha256'].items():
        assert digest(get(path)) == expected == hashes[path]
    with ZipFile(io.BytesIO(get(BUNDLE))) as package:
        expected_files = set(manifest['files_sha256']) | {MANIFEST}
        assert set(package.namelist()) == expected_files
        assert len(package.namelist()) == len(set(package.namelist()))
        for path in expected_files:
            assert not path.startswith('/') and '..' not in Path(path).parts
            assert package.read(path) == get(path), (path, 'Offline package differs from the website')
    for path in set(old['files_sha256']) - MUTABLE:
        if path != '.nojekyll':
            assert digest(get(path)) == old['files_sha256'][path], (path, 'Protected public bytes changed')
    return {'status': 'passed', 'source_commit': info['source_commit'], 'version': VERSION,
            'page': PAGE, 'objects': len(ids), 'materials': meta['material_count'],
            'views': meta['view_ids'], 'new_public_files': len(meta['files_sha256']),
            'pdf_pages': meta['pdf']['pages'],
            'protected_public_files': meta['protected_public_file_count'],
            'homepage_edits_exactly_reversible': True, 'offline_files_match_publication': True,
            'new_ancient_coordinates': 0, 'historical_ground_truth_upgraded': False}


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
