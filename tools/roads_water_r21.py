"""Publish R21's road correction, hydrological relations and shared-ground view.

The evidence and drawing stage is separate. This layer archives the exact R20
homepage, changes only the two homepage entries and release metadata, and can
be peeled off for every retained historical validator.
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
RESEARCH = ROOT / 'research/roads-water-r21'
KEY = 'roads_water_r21'
VERSION = 'roads-water-r21.1'
FOLDER = 'roads-water-r21'
PAGE = 'luoyang-roads-water-r21.html'
META = FOLDER + '/metadata.json'
MANIFEST = FOLDER + '/manifest.json'
BUNDLE = FOLDER + '/roads-water-r21-offline.zip'
PDF = FOLDER + '/roads-water-r21-atlas.pdf'
ARCHIVE = FOLDER + '/archive/'
PREVIOUS_INFO = ARCHIVE + 'build-info.json'
PREVIOUS_RELEASE = ARCHIVE + 'release.json'
PAGES = ('index.html', 'v3.0-dual.html')
MUTABLE = {*PAGES, 'release.json'}
SOURCE_FILES = ('baseline-audit.json', 'baseline-audit.md', 'roads-evidence.json', 'roads-research.md',
                'water-evidence.json', 'water-research.md', 'network-water-layout.json',
                'scene-base.json', 'camera.json', 'scene-render-audit.json',
                'city-backbone.svg', 'city-backbone.png', 'city-source-comparison.svg', 'city-source-comparison.png',
                'network.svg', 'network.png',
                'network.json', 'catalog.json', 'catalog.csv', 'review.json', 'roads-water-r21-atlas.pdf')
MILESTONE = 'R21 道路与水系骨架：宫内道路纠错、河渠分流关系与全城同源鸟瞰'
HOME_ENTRY = '''
<section id="home-roads-water-r21" aria-labelledby="home-roads-water-r21-title">
  <div class="r21-home-heading"><div><p class="r21-kicker">道路与水系 · R21</p><h2 id="home-roads-water-r21-title">先看道路与水流，读懂整座洛阳。</h2></div><a id="home-roads-water-r21-open" href="./luoyang-roads-water-r21.html#view=city">打开全城骨架研究 →</a></div>
  <div class="r21-home-views"><a href="./luoyang-roads-water-r21.html#view=city"><img src="./roads-water-r21/city-backbone.svg" alt="R21同源全城骨架鸟瞰：突出已有道路与永宁寺东沟，宫内旧直贯路段按新发掘依据留缺口" loading="lazy"><span>全城同源鸟瞰 · 已有位置与道路纠错</span></a><a href="./luoyang-roads-water-r21.html#view=network"><img src="./roads-water-r21/network.svg" alt="R21道路与河渠关系总图：非比例排版，分别标出文献连接、学术解释与未定接口" loading="lazy"><span>道路与河渠总图 · 流向、分叉和未定接口</span></a></div>
  <p class="r21-home-note">宫内直贯道路已标出修正范围。河流岸线与尚未定位的连接留在独立关系图中，可逐项回查依据。</p>
</section>
'''.encode('utf-8')
STYLE_PATTERN = re.compile(rb'<link rel="stylesheet" href="\./(_assets/[0-9a-f]{20}-roads-water-r21\.css)">\n')


def digest(raw):
    return hashlib.sha256(raw).hexdigest()


def load(path):
    return json.loads(Path(path).read_bytes())


def dump(path, value):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(value, ensure_ascii=False, indent=2) + '\n', encoding='utf-8')


def style_asset(raw=None):
    raw = (ROOT / 'web/roads-water-r21.css').read_bytes() if raw is None else raw
    return '_assets/' + digest(raw)[:20] + '-roads-water-r21.css'


def style_tag(name=None):
    return ('<link rel="stylesheet" href="./' + (name or style_asset()) + '">\n').encode()


def add_home(raw):
    anchor = b'<section id="home-plan-r18"'
    assert raw.count(anchor) == 1 and b'id="home-roads-water-r21"' not in raw
    assert raw.count(b'</head>') == 1
    return raw.replace(anchor, HOME_ENTRY + anchor, 1).replace(b'</head>', style_tag() + b'</head>', 1)


def strip_home(raw):
    styles = list(STYLE_PATTERN.finditer(raw))
    if b'id="home-roads-water-r21"' not in raw and not styles:
        return raw
    assert raw.count(HOME_ENTRY) == 1 and len(styles) == 1, 'Changed or incomplete R21 homepage layer'
    return raw.replace(HOME_ENTRY, b'', 1).replace(styles[0].group(), b'', 1)


def current_release(previous):
    result = copy.deepcopy(previous)
    result['extensions'] = sorted(set(result['extensions']) | {VERSION})
    result['roads_water_research'] = PAGE
    result['roads_water_version'] = VERSION
    result['current_milestone'] = MILESTONE
    return result


def restore_city_panorama_r20_context(info, reader):
    if KEY not in info:
        return info, reader
    get = lru_cache(maxsize=None)(reader)
    meta, hashes = info[KEY], info['files_sha256']
    assert digest(get(META)) == hashes[META]
    assert meta == json.loads(get(META))
    assert meta['version'] == VERSION and meta['source_commit'] == info['source_commit']
    previous_raw = get(PREVIOUS_INFO)
    assert digest(previous_raw) == meta['previous_build_info_sha256'] == hashes[PREVIOUS_INFO]
    old = json.loads(previous_raw)
    assert KEY not in old and 'city_panorama_r20' in old
    assert old['source_commit'] == info['source_commit']
    additions = set(meta['files_sha256'])
    assert set(hashes) == set(old['files_sha256']) | additions | {META}
    assert additions == set(hashes) - set(old['files_sha256']) - {META}
    for path, expected in meta['files_sha256'].items():
        assert digest(get(path)) == hashes[path] == expected, (path, 'R21 public bytes changed')
    stylesheet = meta['homepage_stylesheet']
    assert stylesheet == style_asset(get(FOLDER + '/topic.css'))
    assert get(stylesheet) == get(FOLDER + '/topic.css')
    assert all(p.startswith(FOLDER + '/') or p in {PAGE, stylesheet} for p in additions)
    protected = set(old['files_sha256']) - MUTABLE
    assert len(protected) == meta['protected_public_file_count']
    assert all(hashes[p] == old['files_sha256'][p] for p in protected)
    overrides = {'build-info.json': previous_raw, 'release.json': get(PREVIOUS_RELEASE)}
    for page in PAGES:
        before, after = get(ARCHIVE + page), get(page)
        assert digest(before) == old['files_sha256'][page] == meta['homepage_before_sha256'][page]
        assert digest(after) == hashes[page] == meta['homepage_after_sha256'][page]
        assert strip_home(after) == before and after.count(style_tag(stylesheet)) == 1
        assert after.index(b'id="home-roads-water-r21"') < after.index(b'id="home-plan-r18"')
        overrides[page] = before
    assert digest(overrides['release.json']) == old['files_sha256']['release.json']
    assert digest(get('release.json')) == hashes['release.json']
    assert json.loads(get('release.json')) == current_release(json.loads(overrides['release.json']))
    expected = copy.deepcopy(old)
    expected[KEY], expected['files_sha256'] = meta, hashes
    assert info == expected

    def read(path):
        return overrides[path] if path in overrides else get(path)
    return old, read


def validate_review(reader=None):
    from pypdf import PdfReader
    get = reader or (lambda name: (RESEARCH / name).read_bytes())
    review = json.loads(get('review.json'))
    assert review['version'] == VERSION
    assert review['visual_review']['status'] == 'passed_actual_png_and_pdf_render_review'
    required_views = {'city-backbone.png', 'city-source-comparison.png', 'network.png',
                      'roads-water-r21-atlas.pdf:page1', 'roads-water-r21-atlas.pdf:page2'}
    assert required_views <= set(review['visual_review']['actual_files_viewed'])
    page_count = len(PdfReader(io.BytesIO(get('roads-water-r21-atlas.pdf'))).pages)
    assert page_count == 2 and review['visual_review']['pdf_pages_reviewed'] == list(range(1, page_count+1))
    expected = set(SOURCE_FILES) - {'review.json'}
    assert set(review['outputs_sha256']) == expected
    for name, checksum in review['outputs_sha256'].items():
        assert digest(get(name)) == checksum, (name, 'Source changed after R21 review')
    return review


def make_page(commit):
    catalog = load(RESEARCH / 'catalog.json')
    rows = []
    esc = lambda value: html.escape(str(value), quote=True)
    for row in catalog['items']:
        sources = ''.join('<a href="' + esc(s['url']) + '" target="_blank" rel="noopener">' + esc(s['label']) + ' ↗</a> '
                          for s in row.get('sources', []))
        rows.append('<article class="evidence-card" id="evidence-' + esc(row['id']) + '" data-kind="' + esc(row['kind']) + '" data-status="' + esc(row['status']) + '">' +
                    '<div class="evidence-meta"><span>' + esc(row['id']) + '</span><span>' + esc(row['status_label']) + '</span></div>' +
                    '<h3>' + esc(row['title']) + '</h3><p>' + esc(row['summary']) + '</p>' +
                    '<p class="evidence-limit">' + esc(row['limitation']) + '</p><div class="evidence-sources">' + sources + '</div></article>')
    page = (ROOT / 'web/roads-water-r21.html').read_text()
    data = {'version': VERSION, 'views': [
        {'id': 'city', 'svg': 'city-backbone.svg', 'png': 'city-backbone.png',
         'source_svg': 'city-source-comparison.svg', 'source_png': 'city-source-comparison.png'},
        {'id': 'network', 'svg': 'network.svg', 'png': 'network.png'}], 'catalog_count': len(rows)}
    for key, value in {'SOURCE_COMMIT': commit, 'EVIDENCE_CARDS': '\n'.join(rows),
                       'CATALOG_COUNT': str(len(rows)),
                       'CLIENT_DATA': json.dumps(data, ensure_ascii=False).replace('<', '\\u003c')}.items():
        page = page.replace('{{' + key + '}}', value)
    assert '{{' not in page
    return page.encode()


def stamped_pdf(raw, commit):
    from pypdf import PdfReader, PdfWriter
    writer = PdfWriter()
    writer.append(PdfReader(io.BytesIO(raw)))
    writer.add_metadata({'/Title': '北魏洛阳 · 道路与水系骨架 R21',
                         '/Author': '历史研究项目', '/Keywords': VERSION + '; source_commit=' + commit})
    out = io.BytesIO()
    writer.write(out)
    return out.getvalue()


def deterministic_zip(path, entries):
    with ZipFile(path, 'w', ZIP_DEFLATED, compresslevel=9) as package:
        for name, raw in sorted(entries.items()):
            info = ZipInfo(name, date_time=(2026, 11, 29, 0, 0, 0))
            info.compress_type = ZIP_DEFLATED
            info.external_attr = 0o644 << 16
            package.writestr(info, raw)


def build():
    validate_review()
    info_raw = (SITE / 'build-info.json').read_bytes()
    info = json.loads(info_raw)
    if KEY in info:
        old, prior = restore_city_panorama_r20_context(info, lambda path: (SITE / path).read_bytes())
        restored = {p: prior(p) for p in MUTABLE}
        info_raw = prior('build-info.json')
        for p in set(info['files_sha256']) - set(old['files_sha256']):
            (SITE / p).unlink(missing_ok=True)
        for p, raw in restored.items():
            (SITE / p).write_bytes(raw)
        info = old
        (SITE / 'build-info.json').write_bytes(info_raw)
    assert 'city_panorama_r20' in info, 'R21 must follow the preserved R20 publication'
    commit = info['source_commit']
    previous_hashes = copy.deepcopy(info['files_sha256'])
    archive, public = SITE / ARCHIVE, SITE / FOLDER
    archive.mkdir(parents=True, exist_ok=True)
    (archive / 'build-info.json').write_bytes(info_raw)
    for p in MUTABLE:
        (archive / p).write_bytes((SITE / p).read_bytes())
    source_hashes = {}
    for name in SOURCE_FILES:
        raw = (RESEARCH / name).read_bytes()
        source_hashes[name] = digest(raw)
        (public / name).write_bytes(raw)
    (SITE / PDF).write_bytes(stamped_pdf((RESEARCH / Path(PDF).name).read_bytes(), commit))
    for name in ('roads-water-r21-handoff.md', 'roads-water-r21-release-notes.md'):
        (public / name).write_bytes((ROOT / 'docs' / name).read_bytes())
    css = (ROOT / 'web/roads-water-r21.css').read_bytes()
    (public / 'topic.css').write_bytes(css)
    (SITE / style_asset(css)).write_bytes(css)
    (public / 'topic.js').write_bytes((ROOT / 'web/roads-water-r21.js').read_bytes())
    (SITE / PAGE).write_bytes(make_page(commit))
    for p in PAGES:
        (SITE / p).write_bytes(add_home((SITE / p).read_bytes()))
    dump(SITE / 'release.json', current_release(load(SITE / 'release.json')))
    entries = {PAGE: (SITE / PAGE).read_bytes()}
    for p in public.iterdir():
        if p.is_file() and p.name not in {'metadata.json', 'manifest.json', Path(BUNDLE).name}:
            entries[FOLDER + '/' + p.name] = p.read_bytes()
    manifest = {'schema': 'luoyang-roads-water-r21-manifest-v1', 'version': VERSION,
                'source_commit': commit, 'page': PAGE,
                'files_sha256': {p: digest(raw) for p, raw in sorted(entries.items())},
                'scope': '离线可查看两幅图、检索证据卡和下载资料；原始文献与旧研究入口需要联网。'}
    dump(SITE / MANIFEST, manifest)
    entries[MANIFEST] = (SITE / MANIFEST).read_bytes()
    deterministic_zip(SITE / BUNDLE, entries)
    hashes = {p.relative_to(SITE).as_posix(): digest(p.read_bytes()) for p in SITE.rglob('*')
              if p.is_file() and p.relative_to(SITE).as_posix() not in {'build-info.json', META}}
    additions = set(hashes) - set(previous_hashes)
    protected = set(previous_hashes) - MUTABLE
    assert all(hashes[p] == previous_hashes[p] for p in protected)
    meta = {'schema': 'luoyang-roads-water-r21-publication-v1', 'version': VERSION, 'research_version': 'R21',
            'source_commit': commit, 'page': PAGE, 'metadata': META, 'manifest': MANIFEST, 'bundle': BUNDLE,
            'pdf': PDF, 'view_ids': ['city', 'network'], 'catalog_count': len(load(RESEARCH / 'catalog.json')['items']),
            'homepage_stylesheet': style_asset(css), 'source_assets_sha256': source_hashes,
            'new_ancient_coordinates': 0, 'city_wide_metric_registration': False,
            'full_city_roads_and_waters_reconstructed': False,
            'source_geometry_changed': False, 'displayed_road_interpretation_corrected': True,
            'previous_build_info': PREVIOUS_INFO, 'previous_build_info_sha256': digest(info_raw),
            'previous_release': PREVIOUS_RELEASE, 'protected_public_file_count': len(protected),
            'homepage_before_sha256': {p: previous_hashes[p] for p in PAGES},
            'homepage_after_sha256': {p: hashes[p] for p in PAGES},
            'files_sha256': {p: hashes[p] for p in sorted(additions)}}
    dump(SITE / META, meta)
    info[KEY], info['files_sha256'] = meta, {**hashes, META: digest((SITE / META).read_bytes())}
    dump(SITE / 'build-info.json', info)
    report = verify(info, lambda path: (SITE / path).read_bytes())
    print(json.dumps(report, ensure_ascii=False, indent=2))
    return report


def verify(info, reader):
    from city_nodes_r7_verify import Document, verify_links
    from pypdf import PdfReader
    get = lru_cache(maxsize=None)(reader)
    review = validate_review()
    assert KEY in info
    old, prior = restore_city_panorama_r20_context(info, get)
    meta, hashes = info[KEY], info['files_sha256']
    assert meta['view_ids'] == ['city', 'network']
    assert not meta['city_wide_metric_registration'] and not meta['full_city_roads_and_waters_reconstructed']
    assert not meta['source_geometry_changed'] and meta['new_ancient_coordinates'] == 0
    for name in SOURCE_FILES:
        source = (RESEARCH / name).read_bytes()
        assert digest(source) == meta['source_assets_sha256'][name]
        if name != Path(PDF).name:
            assert get(FOLDER + '/' + name) == source
    assert get(PDF) == stamped_pdf((RESEARCH / Path(PDF).name).read_bytes(), info['source_commit'])
    pdf = PdfReader(io.BytesIO(get(PDF)))
    assert len(pdf.pages) == 2 and info['source_commit'] in pdf.metadata['/Keywords']
    assert get(PAGE) == make_page(info['source_commit'])
    assert get(FOLDER + '/topic.css') == (ROOT / 'web/roads-water-r21.css').read_bytes()
    assert get(FOLDER + '/topic.js') == (ROOT / 'web/roads-water-r21.js').read_bytes()
    page = verify_links(get(PAGE), hashes, current=PAGE)
    assert len(page.ids) == len(set(page.ids))
    for p in PAGES:
        doc = Document(get(p))
        verify_links(HOME_ENTRY + style_tag(meta['homepage_stylesheet']), hashes, current=p,
                     document_ids=set(doc.ids) | {'home'})
    manifest = json.loads(get(MANIFEST))
    assert manifest['source_commit'] == info['source_commit'] and manifest['page'] == PAGE
    expected = {PAGE} | {p for p in meta['files_sha256'] if p.startswith(FOLDER + '/')
                          and p.count('/') == 1 and p not in {META, MANIFEST, BUNDLE}}
    assert set(manifest['files_sha256']) == expected
    for path, checksum in manifest['files_sha256'].items():
        assert digest(get(path)) == checksum == hashes[path]
    with ZipFile(io.BytesIO(get(BUNDLE))) as package:
        assert set(package.namelist()) == expected | {MANIFEST}
        assert len(package.namelist()) == len(expected) + 1
        for path in package.namelist():
            assert not path.startswith('/') and '..' not in Path(path).parts and '\\' not in path
            assert package.read(path) == get(path)
    for p in set(old['files_sha256']) - MUTABLE:
        if p != '.nojekyll':
            assert digest(get(p)) == old['files_sha256'][p]
    return {'status': 'passed', 'version': VERSION, 'source_commit': info['source_commit'],
            'page': PAGE, 'catalog_count': meta['catalog_count'], 'pdf_pages': len(pdf.pages),
            'new_public_files': len(meta['files_sha256']), 'protected_public_files': meta['protected_public_file_count'],
            'homepage_exactly_reversible': True, 'offline_members_match': True,
            'source_geometry_changed': False, 'displayed_road_interpretation_corrected': True,
            'new_ancient_coordinates': 0, 'full_city_roads_and_waters_reconstructed': False,
            'reviewed_outputs': len(review['outputs_sha256'])}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--verify', action='store_true')
    args = parser.parse_args()
    if args.verify:
        print(json.dumps(verify(load(SITE / 'build-info.json'), lambda p: (SITE / p).read_bytes()), ensure_ascii=False, indent=2))
    else:
        build()


if __name__ == '__main__':
    main()
