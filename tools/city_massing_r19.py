"""Publish the reviewed R19 materialless massing as a reversible website layer.

The scene generator owns every map coordinate and drawing. This publisher copies
those reviewed files, stamps the PDF with the actual publication commit, and
adds a homepage entry and an offline-capable reader. The R18 plan stays primary.
"""
import argparse
import copy
from functools import lru_cache
import hashlib
import html
import io
import json
from pathlib import Path
import re
from zipfile import ZipFile, ZipInfo, ZIP_DEFLATED

ROOT = Path(__file__).resolve().parents[1]
SITE = ROOT / '_site'
RESEARCH = ROOT / 'research/city-massing-r19'
KEY = 'city_massing_r19'
VERSION = 'city-massing-r19.1'
PAGE = 'luoyang-city-massing-r19.html'
FOLDER = 'city-massing-r19'
META = FOLDER + '/metadata.json'
MANIFEST = FOLDER + '/manifest.json'
BUNDLE = FOLDER + '/city-massing-r19-offline.zip'
PDF = FOLDER + '/city-massing-r19-atlas.pdf'
ARCHIVE = FOLDER + '/archive/'
PAGES = ('index.html', 'v3.0-dual.html')
MUTABLE = {*PAGES, 'release.json'}
PREVIOUS_INFO = ARCHIVE + 'build-info.json'
PREVIOUS_RELEASE = ARCHIVE + 'release.json'
MILESTONE = 'R19 全城无材质体量与核心区放大对照：沿用 R18 共同布局'
REQUIRED_SOURCE = ('city-massing.svg', 'city-massing.png', 'core-comparison.svg', 'core-comparison.png',
                   'scene.json', 'camera.json', 'display-parameters.json', 'sources.json', 'review.json')
SOURCE_PDF = 'city-massing-r19-atlas.pdf'
STYLE_TAG_PATTERN = re.compile(rb'<link rel="stylesheet" href="\./(_assets/[0-9a-f]{20}-city-massing-r19\.css)">\n')
HOME_ENTRY = '''
<section id="home-massing-r19" aria-labelledby="home-massing-r19-title">
  <div class="r19-home-copy"><p class="r19-home-kicker">沿用这张布局 · R19</p><h2 id="home-massing-r19-title">全城无材质体量，核心区放大对照。</h2><p>从相同地面布局读出轴线与体量关系。灰阶只表达形体；未知位置和古高继续保留。</p></div>
  <div class="r19-home-links"><a id="home-massing-r19-open" href="./luoyang-city-massing-r19.html#view=city">查看全城体量 →</a><a href="./luoyang-city-massing-r19.html#view=core">核心区平面／体量对照 →</a><a href="./city-massing-r19/city-massing-r19-atlas.pdf" download>下载两页图稿 PDF ↓</a></div>
</section>
'''.encode('utf-8')


def digest(raw):
    return hashlib.sha256(raw).hexdigest()


def style_asset(raw=None):
    stylesheet = (ROOT / 'web/city-massing-r19.css').read_bytes() if raw is None else raw
    return '_assets/' + digest(stylesheet)[:20] + '-city-massing-r19.css'


def style_tag(asset=None):
    name = style_asset() if asset is None else asset
    assert re.fullmatch(r'_assets/[0-9a-f]{20}-city-massing-r19\.css', name)
    return ('<link rel="stylesheet" href="./' + name + '">\n').encode('utf-8')


def load(path):
    return json.loads(Path(path).read_text(encoding='utf-8'))


def dump(path, value):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(value, ensure_ascii=False, indent=2) + '\n', encoding='utf-8')


def esc(value):
    return html.escape(str(value), quote=True)


def validate_review(reader=None):
    """Require the reviewed drawing bytes, not a stale approval after regeneration."""
    get = reader or (lambda name: (RESEARCH / name).read_bytes())
    review = json.loads(get('review.json'))
    assert review.get('schema') == 'luoyang-city-massing-r19-review-v1'
    assert review.get('version') == VERSION
    visual = review.get('visual_review', {})
    assert visual.get('status') == 'passed_actual_png_and_pdf_render_review', 'R19 actual PNG/PDF visual review is not complete'
    expected = (set(REQUIRED_SOURCE) - {'review.json'}) | {SOURCE_PDF}
    outputs = review.get('output_sha256', {})
    assert set(outputs) == expected, 'R19 review must identify every drawing and data output, excluding review.json itself'
    for name, expected_hash in outputs.items():
        assert re.fullmatch(r'[0-9a-f]{64}', expected_hash), (name, 'Invalid reviewed SHA-256')
        assert digest(get(name)) == expected_hash, (name, 'R19 output changed after visual review')
    assert {'city-massing.png', 'core-comparison.png', SOURCE_PDF} <= set(visual.get('reviewed_outputs', []))
    assert visual.get('pdf_pages_reviewed') == pdf_metadata(get(SOURCE_PDF))['pages'], 'PDF review does not cover every page'
    return {'status': 'passed', 'reviewed_output_count': len(outputs), 'reviewed_pdf_pages': visual['pdf_pages_reviewed']}


def add_home(raw):
    assert b'id="home-massing-r19"' not in raw, 'R19 homepage entry already exists'
    anchor = b'  <section id="home-hero"'
    assert raw.count(anchor) == 1, 'Missing exact existing homepage hero anchor'
    assert raw.count(b'id="home-plan-r18"') == 1, 'The R18 city plan must stay on the homepage'
    assert raw.count(b'</head>') == 1
    return raw.replace(b'</head>', style_tag() + b'</head>', 1).replace(anchor, HOME_ENTRY + anchor, 1)


def strip_home(raw):
    from city_panorama_r20 import strip_home as strip_r20_home
    raw = strip_r20_home(raw)
    styles = list(STYLE_TAG_PATTERN.finditer(raw))
    if b'id="home-massing-r19"' not in raw and not styles:
        return raw
    assert raw.count(HOME_ENTRY) == 1 and len(styles) == 1, 'Incomplete or changed R19 homepage layer'
    return raw.replace(HOME_ENTRY, b'', 1).replace(styles[0].group(0), b'', 1)


def current_release(previous):
    result = copy.deepcopy(previous)
    result['extensions'] = sorted(set(result['extensions']) | {VERSION})
    result['city_massing'] = PAGE
    result['city_massing_version'] = VERSION
    result['current_milestone'] = MILESTONE
    return result


def restore_homepage_plan_r18_context(info, reader):
    """Validate this layer, then expose exact R18 bytes to older validators."""
    from city_panorama_r20 import restore_city_massing_r19_context
    info, reader = restore_city_massing_r19_context(info, reader)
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
    assert KEY not in old and 'homepage_plan_r18' in old and old['source_commit'] == info['source_commit']
    for path, expected in meta['files_sha256'].items():
        assert path in hashes and digest(get(path)) == hashes[path] == expected, (path, 'R19 public bytes changed')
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
        assert after.count(style_tag(stylesheet)) == 1, 'Homepage does not use its recorded fingerprinted R19 stylesheet'
        assert after.index(b'id="home-plan-r18"') < after.index(b'id="home-massing-r19"') < after.index(b'id="home-hero"')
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


def views_from_scene(scene):
    defaults = [
        {'id': 'city', 'title': '全城无材质体量', 'svg': 'city-massing.svg', 'png': 'city-massing.png',
         'description': '沿用 R18 全城地面布局，以同一投影阅读核心体量与全城范围；来源位置、候选性质和隐藏图层不变。'},
        {'id': 'core', 'title': '核心区放大对照', 'svg': 'core-comparison.svg', 'png': 'core-comparison.png',
         'description': '左侧俯视、右侧体量共用同一组地面图形；从太极殿、宫门和御道读到永宁寺，未定对象继续留白。'},
    ]
    supplied = {view['id']: view for view in scene.get('publication_views', [])}
    result = []
    for default in defaults:
        view = {**default, **supplied.get(default['id'], {})}
        assert view['svg'] == default['svg'] and view['png'] == default['png']
        result.append(view)
    return result


def object_label(obj):
    return obj.get('title', obj.get('label', obj.get('name', obj['id'])))


def make_page(commit, scene):
    views = views_from_scene(scene)
    links = []
    for obj in scene['objects']:
        ident = obj['id']
        assert re.fullmatch(r'r17-[a-z0-9-]+', ident), ident
        status = str(obj.get('position_status', ''))
        geometry = obj.get('source_geometry_ids', obj.get('r11_geometry_ids', obj.get('geometry_ids', [])))
        note = '来源图形与候选位置回查' if geometry else '关系记录 / 位置未定'
        if 'unlocated' in status or 'relation_only' in status:
            note = '关系记录 / 位置未定'
        target = 'https://mechgouki.github.io/luoyang-city/luoyang-core-r17.html#view=plan&object=' + ident
        links.append('<a data-core-object="' + esc(ident) + '" href="' + esc(target) + '"><strong>'
                     + esc(object_label(obj)) + ' ↗</strong><span>' + esc(note) + '</span></a>')
    replacements = {
        '{{SOURCE_COMMIT}}': esc(commit), '{{CITY_DESCRIPTION}}': esc(views[0]['description']),
        '{{CORE_DESCRIPTION}}': esc(views[1]['description']), '{{CORE_LINKS}}': ''.join(links),
        '{{CLIENT_DATA}}': json.dumps({'views': [{key: view[key] for key in ('id', 'svg', 'png')} for view in views]},
                                      ensure_ascii=False).replace('<', '\\u003c'),
    }
    result = (ROOT / 'web/city-massing-r19.html').read_text(encoding='utf-8')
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
    writer.add_metadata({'/Title': '北魏洛阳 · 全城无材质体量与核心区放大对照 R19',
                         '/Subject': '沿用 R18 共同地面布局与 R17 受控体量；灰阶仅表达形体，显示高度不作古高',
                         '/Keywords': 'R19; city-massing-r19.1; source_commit=' + commit})
    output = io.BytesIO()
    writer.write(output)
    return output.getvalue()


def pdf_metadata(raw):
    from pypdf import PdfReader
    document = PdfReader(io.BytesIO(raw))
    assert len(document.pages) == 2, 'R19 must deliver exactly two reviewed plates'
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
    missing = [name for name in (*REQUIRED_SOURCE, SOURCE_PDF) if not (RESEARCH / name).is_file()]
    assert not missing, ('Reviewed R19 source outputs are not ready', missing)
    validate_review()
    scene = load(RESEARCH / 'scene.json')
    info_raw = (SITE / 'build-info.json').read_bytes()
    info = json.loads(info_raw)
    if KEY in info:
        old, prior = restore_homepage_plan_r18_context(info, lambda path: (SITE / path).read_bytes())
        previous = {path: prior(path) for path in MUTABLE}
        info_raw = prior('build-info.json')
        for path in set(info['files_sha256']) - set(old['files_sha256']):
            (SITE / path).unlink(missing_ok=True)
        for path, raw in previous.items():
            (SITE / path).write_bytes(raw)
        info = old
        (SITE / 'build-info.json').write_bytes(info_raw)
    assert 'homepage_plan_r18' in info, 'R19 must follow the reviewed R18 publication'
    commit = info['source_commit']
    previous_hashes = copy.deepcopy(info['files_sha256'])
    archive = SITE / ARCHIVE
    archive.mkdir(parents=True, exist_ok=True)
    (archive / 'build-info.json').write_bytes(info_raw)
    for path in MUTABLE:
        (archive / path).write_bytes((SITE / path).read_bytes())
    public = SITE / FOLDER
    source_hashes = {}
    for name in (*REQUIRED_SOURCE, SOURCE_PDF):
        raw = (RESEARCH / name).read_bytes()
        source_hashes[name] = digest(raw)
        (public / name).write_bytes(raw)
    (SITE / PDF).write_bytes(stamped_pdf((RESEARCH / SOURCE_PDF).read_bytes(), commit))
    pdf = pdf_metadata((SITE / PDF).read_bytes())
    stylesheet_raw = (ROOT / 'web/city-massing-r19.css').read_bytes()
    (public / 'topic.css').write_bytes(stylesheet_raw)
    (SITE / style_asset(stylesheet_raw)).write_bytes(stylesheet_raw)
    (public / 'topic.js').write_bytes((ROOT / 'web/city-massing-r19.js').read_bytes())
    for name in ('city-massing-r19-handoff.md', 'city-massing-r19-release-notes.md'):
        path = ROOT / 'docs' / name
        if path.is_file():
            (public / name).write_bytes(path.read_bytes())
    (SITE / PAGE).write_bytes(make_page(commit, scene))
    for page in PAGES:
        (SITE / page).write_bytes(add_home((SITE / page).read_bytes()))
    dump(SITE / 'release.json', current_release(load(SITE / 'release.json')))
    entries = {PAGE: (SITE / PAGE).read_bytes()}
    for path in public.iterdir():
        if path.is_file() and path.name not in {'metadata.json', 'manifest.json', Path(BUNDLE).name}:
            entries[FOLDER + '/' + path.name] = path.read_bytes()
    manifest = {'schema': 'luoyang-city-massing-r19-download-manifest-v1', 'version': VERSION,
                'source_commit': commit, 'page': PAGE,
                'files_sha256': {path: digest(raw) for path, raw in sorted(entries.items())},
                'scope': 'Offline scene viewer and all drawing outputs; source and prior-study links require the network.',
                'source_repository': 'https://github.com/mechgouki/luoyang-city/tree/' + commit}
    dump(SITE / MANIFEST, manifest)
    entries[MANIFEST] = (SITE / MANIFEST).read_bytes()
    deterministic_zip(SITE / BUNDLE, entries)
    hashes = {path.relative_to(SITE).as_posix(): digest(path.read_bytes()) for path in SITE.rglob('*')
              if path.is_file() and path.relative_to(SITE).as_posix() not in {'build-info.json', META}}
    additions = set(hashes) - set(previous_hashes)
    protected = set(previous_hashes) - MUTABLE
    assert all(hashes[path] == previous_hashes[path] for path in protected), 'R19 changed a protected predecessor resource'
    objects = scene['objects']
    meta = {'schema': 'luoyang-city-massing-r19-publication-v1', 'version': VERSION, 'research_version': 'R19',
            'source_commit': commit, 'page': PAGE, 'metadata': META, 'manifest': MANIFEST, 'bundle': BUNDLE,
            'scene': FOLDER + '/scene.json', 'camera': FOLDER + '/camera.json',
            'display_parameters': FOLDER + '/display-parameters.json',
            'sources': FOLDER + '/sources.json', 'review': FOLDER + '/review.json',
            'homepage_stylesheet': style_asset(stylesheet_raw), 'homepage_stylesheet_sha256': digest(stylesheet_raw),
            'view_ids': ['city', 'core'], 'object_ids': [obj['id'] for obj in objects],
            'core_object_count': len(objects), 'pdf': pdf,
            'ground_feature_count': len(scene['source_geometry_features']),
            'ground_layout_source': 'homepage-plan-r18/plan.json',
            'material_mode': 'neutral_materialless', 'height_unit': 'display_unit_not_metre',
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
    from city_nodes_r7_verify import Document, verify_links
    from pypdf import PdfReader
    from city_panorama_r20 import restore_city_massing_r19_context
    info, reader = restore_city_massing_r19_context(info, reader)
    get = lru_cache(maxsize=None)(reader)
    source_review = validate_review()
    assert KEY in info, 'R19 missing from the current build'
    old, prior = restore_homepage_plan_r18_context(info, get)
    meta, hashes = info[KEY], info['files_sha256']
    assert meta['research_version'] == 'R19'
    assert meta['new_ancient_coordinates'] == 0 and meta['source_geometry_changed'] is False
    assert meta['historical_ground_truth_upgraded'] is False and meta['city_wide_metric_registration'] is False
    assert meta['view_ids'] == ['city', 'core']
    scene = json.loads(get(meta['scene']))
    objects = scene['objects']
    ids = [obj['id'] for obj in objects]
    assert ids == meta['object_ids'] and len(ids) == len(set(ids)) == meta['core_object_count'] == 15
    assert ids == old['homepage_plan_r18']['object_ids'], 'R19 omitted or renamed a core object'
    predecessor_plan = json.loads(prior(old['homepage_plan_r18']['plan']))
    assert scene['frame'] == predecessor_plan['frame']
    assert scene['source_geometry_features'] == predecessor_plan['features'], 'R19 changed the shared ground layout'
    assert scene['core_geometry_ids'] == predecessor_plan['core_geometry_ids']
    assert len(scene['source_geometry_features']) == meta['ground_feature_count'] == 237
    assert meta['ground_layout_source'] == old['homepage_plan_r18']['plan']
    assert meta['material_mode'] == 'neutral_materialless' and meta['height_unit'] == 'display_unit_not_metre'
    release = json.loads(get('release.json'))
    assert release['homepage_primary_view'] == 'shared_city_plan' and release['homepage_plan'] == old['homepage_plan_r18']['page']
    for name in REQUIRED_SOURCE:
        assert get(FOLDER + '/' + name) == (RESEARCH / name).read_bytes(), (name, 'Reviewed source output changed')
    for name, expected in meta['source_assets_sha256'].items():
        assert digest((RESEARCH / name).read_bytes()) == expected
        if name != SOURCE_PDF:
            assert digest(get(FOLDER + '/' + name)) == expected
    assert get(PDF) == stamped_pdf((RESEARCH / SOURCE_PDF).read_bytes(), info['source_commit'])
    assert pdf_metadata(get(PDF)) == meta['pdf']
    atlas = PdfReader(io.BytesIO(get(PDF)))
    assert info['source_commit'] in str((atlas.metadata or {}).get('/Keywords', ''))
    assert get(PAGE) == make_page(info['source_commit'], scene), 'Page is not derived from the published scene'
    assert get(FOLDER + '/topic.css') == (ROOT / 'web/city-massing-r19.css').read_bytes()
    assert meta['homepage_stylesheet'] == style_asset()
    assert get(FOLDER + '/topic.js') == (ROOT / 'web/city-massing-r19.js').read_bytes()
    page = verify_links(get(PAGE), hashes, current=PAGE)
    assert len(page.ids) == len(set(page.ids)), 'Duplicate page identifiers'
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
        for tag, attrs in entry.elements:
            if 'data-home-scroll' in attrs:
                assert attrs.get('href') == '#home' and attrs['data-home-scroll'] in document.ids
    manifest = json.loads(get(MANIFEST))
    assert manifest['source_commit'] == info['source_commit'] and manifest['page'] == PAGE
    expected_downloads = {PAGE} | {path for path in meta['files_sha256']
                                  if path.startswith(FOLDER + '/') and path.count('/') == 1
                                  and path not in {META, MANIFEST, BUNDLE}}
    assert set(manifest['files_sha256']) == expected_downloads, 'Offline manifest omitted a published output'
    required_downloads = {PAGE, PDF, FOLDER + '/topic.css', FOLDER + '/topic.js'} | {
        FOLDER + '/' + name for name in REQUIRED_SOURCE}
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
            'views': meta['view_ids'], 'core_objects': len(ids), 'pdf_pages': meta['pdf']['pages'],
            'new_public_files': len(meta['files_sha256']), 'protected_public_files': meta['protected_public_file_count'],
            'homepage_edits_exactly_reversible': True, 'offline_files_match_publication': True,
            'actual_drawing_review': source_review,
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
