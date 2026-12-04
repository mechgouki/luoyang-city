"""Publish the revised Shengshi illustration as the actual homepage hero."""
import json
import re
from pathlib import Path
from roads_water_r23 import encode, sha

ROOT = Path(__file__).resolve().parents[1]
SITE = ROOT / '_site'
KEY = 'homepage_r27'
FOLDER = 'homepage-r27/'
ARCH = FOLDER + 'archive/'
META = FOLDER + 'metadata.json'
PAGE = 'luoyang-roads-water-r26.html'
MUTABLE = ('index.html', 'v3.0-dual.html', 'release.json')
ART = json.loads((ROOT / 'research/homepage-r27/artwork.json').read_bytes())


def evidence_href(item):
    return './' + PAGE + '#view=plan&amp;' + item['kind'] + '=' + item['id']


def revised(path, raw):
    if path == 'release.json':
        old = json.loads(raw)
        return encode({**old, 'extensions': sorted(set(old['extensions']) | {ART['version']}),
                       'homepage_primary_view': ART['primary_view'],
                       'roads_water_homepage_revision': ART['homepage_revision'],
                       'homepage_primary_metadata': META, 'current_milestone': 'R27 盛时洛阳艺术全景 · R26道路与水系修订'})
    text = raw.decode()
    tag = 'data-homepage-revision="r21-home-3"'
    assert text.count(tag) == 1
    text = text.replace(tag, 'data-homepage-revision="' + ART['homepage_revision'] + '"')
    figure = re.findall(r'<figure class="r21-home-artfigure">.*?</figure>', text, re.S)
    assert len(figure) == 1 and ART['base_artwork']['path'] in figure[0]
    full, small = (ART['assets'][k]['path'] for k in ('full', 'small'))
    # Retain the original sizes declaration, matched to the existing responsive CSS.
    sizes = re.search(r' sizes="[^"]+"', figure[0]).group()
    refs = ''.join(f'<a href="{evidence_href(item)}">{item["label"]}</a>' for item in ART['evidence_links'])
    new = f'''<figure class="r21-home-artfigure">
    <a href="./{full}" aria-label="查看盛时洛阳道路与水系修订全幅"><img data-home-primary-image="shengshi-luoyang" src="./{full}" srcset="./{small} 960w, ./{full} 1672w"{sizes} width="1672" height="941" alt="从洛水南岸向北望洛阳。木面浮桥通往南门，永宁寺塔立在御道以西，宫门前横街与长街相接，城东露出几段窄水。" loading="eager" fetchpriority="high" decoding="async"></a>
    <figcaption style="flex-wrap:wrap;font-size:.875rem;line-height:1.55"><span>据 R26 道路与水系总图修订。桥头位置、河岸形状与街段间距为艺术示意。</span><span style="display:flex;flex-wrap:wrap;column-gap:1em;row-gap:.3em"><a href="./{full}">查看全幅</a><a data-r27-original href="./{ART['base_artwork']['path']}">对照原图</a>{refs}</span></figcaption>
  </figure>'''
    return text.replace(figure[0], new).encode()


def strip_home(raw):
    """Undo just this hero replacement for historical HTML-only readers."""
    from homepage_r28 import strip_home as strip_layout
    raw = strip_layout(raw)
    tag = ('data-homepage-revision="' + ART['homepage_revision'] + '"').encode()
    if tag not in raw:
        return raw
    from roads_water_r21 import HOME_ENTRY
    figure = re.compile(rb'<figure class="r21-home-artfigure">.*?</figure>', re.S)
    original = figure.search(HOME_ENTRY).group()
    current = figure.search(revised('index.html', HOME_ENTRY)).group()
    assert raw.count(current) == 1 and raw.count(tag) == 1
    return raw.replace(current, original, 1).replace(tag, b'data-homepage-revision="r21-home-3"', 1)


def restore(info, read):
    from homepage_r28 import restore as restore_layout
    info, read = restore_layout(info, read)
    if KEY not in info:
        return info, read
    meta = info[KEY]
    original = read(ARCH + 'build-info.json')
    prior = json.loads(original)
    assert KEY not in prior and prior['source_commit'] == info['source_commit'] == meta['source_commit']
    old = {p: read(ARCH + p) for p in MUTABLE}
    for path, raw in old.items():
        assert sha(raw) == prior['files_sha256'][path] and revised(path, raw) == read(path), path
    added = {ARCH + p for p in (*MUTABLE, 'build-info.json')} | {META} | {v['path'] for v in ART['assets'].values()}
    expected = {**prior['files_sha256'], **{p: sha(read(p)) for p in added | set(MUTABLE)}}
    assert info['files_sha256'] == expected
    assert info == {**prior, KEY: meta, 'files_sha256': expected}
    assert meta == json.loads(read(META)) == {**ART, 'source_commit': info['source_commit']}
    for asset in ART['assets'].values():
        assert sha(read(asset['path'])) == asset['sha256'] and len(read(asset['path'])) == asset['bytes']
    assert sha(read(ART['base_artwork']['path'])) == ART['base_artwork']['sha256']
    old['build-info.json'] = original
    return prior, lambda p: old[p] if p in old else read(p)


def verify(info, read):
    assert KEY in info
    restore(info, read)
    study = json.loads(read('roads-water-r26/study.json'))
    assert study['version'] == ART['research_version']
    for item in ART['evidence_links']:
        group = 'junctions' if item['kind'] == 'junction' else 'records'
        assert item['id'] in study[group] and all(r in study['records'] for r in item['records'])
    return dict(status='passed', version=ART['version'], source_commit=info['source_commit'],
                full_sha256=ART['assets']['full']['sha256'], small_sha256=ART['assets']['small']['sha256'])


def build():
    def read(path):
        return (SITE / path).read_bytes()
    def write(path, data):
        target = SITE / path
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_bytes(data)
    info = json.loads(read('build-info.json'))
    assert KEY not in info and 'roads_water_r26' in info
    for path in ('build-info.json', *MUTABLE):
        write(ARCH + path, read(path))
    for asset in ART['assets'].values():
        write(asset['path'], (ROOT / asset['source']).read_bytes())
    for path in MUTABLE:
        write(path, revised(path, read(path)))
    info[KEY] = {**ART, 'source_commit': info['source_commit']}
    write(META, encode(info[KEY]))
    for file in (SITE / FOLDER).rglob('*'):
        if file.is_file():
            info['files_sha256'][str(file.relative_to(SITE))] = sha(file.read_bytes())
    info['files_sha256'].update({path: sha(read(path)) for path in MUTABLE})
    write('build-info.json', encode(info))
    print(json.dumps(verify(info, read)))


if __name__ == '__main__':
    build()
