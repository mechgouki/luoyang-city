"""Publish the single R27 panorama and preserve functional historical entry pages."""
import json
from pathlib import Path

from roads_water_r23 import encode, sha

ROOT = Path(__file__).resolve().parents[1]
SITE = ROOT / '_site'
SOURCE = ROOT / 'research/homepage-r28'
WEB = ROOT / 'web'
FOLDER = 'homepage-r28/'
KEY = 'homepage_r28'
HOMES = ('index.html', 'v3.0-dual.html')
STUDY = 'luoyang-yongning-v6.html'
ARCHIVE = {
    'index.html': 'homepage-r27-index.html',
    'v3.0-dual.html': 'homepage-r27-dual.html',
    STUDY: 'homepage-r27-yongning.html',
    'build-info.json': FOLDER + 'archive/build-info.json',
    'release.json': FOLDER + 'archive/release.json',
}
STYLE_SOURCE = WEB / 'homepage-r28.css'
STYLE = '_assets/' + sha(STYLE_SOURCE.read_bytes())[:20] + '-homepage-r28.css'
ASSETS = {STYLE: STYLE_SOURCE,
          **{FOLDER + name: SOURCE / name for name in ('roads.webp', 'plan.webp', 'pagoda.webp')}}
CSS = f'<link rel="stylesheet" href="./{STYLE}">\n'.encode()
NEW = (WEB / 'homepage-r28.html').read_bytes()
OLD = (SOURCE / 'r27-intro.html').read_bytes()
MAP = b'<main id="page-map"'
RESEARCH = b'<section id="home-research"'
BREAK = b'</section>\n</div>\n<section id="prosperity-entry"'
MOVED = b'<!-- home-r28: reading index -->\n'
END = b'<!-- end home-r28: reading index -->\n'
LIBRARY = '<nav class="home-library-nav" aria-label="研究专题">'.encode()
OLDER_LINKS = ('<a href="./luoyang-core-r17.html">核心区复原</a>'
               '<a href="./luoyang-city-massing-r19.html">城市体量</a>'
               '<a href="./homepage-r27-index.html">历版首页与图稿</a>').encode()


def once(raw, before, after):
    if raw.count(before) != 1:
        raise ValueError('Expected one occurrence: ' + repr(before[:90]))
    return raw.replace(before, after, 1)


def strip_home(raw):
    from core_r29 import strip_home as strip_r29
    raw = strip_r29(raw)
    if NEW not in raw:
        return raw
    start = raw.index(MOVED)
    finish = raw.index(END, start)
    moved = raw[start + len(MOVED):finish]
    previous = once(moved, b'</section>\n<section id="prosperity-entry"', BREAK)
    raw = once(raw, MOVED + moved + END, b'')
    raw = once(raw, LIBRARY + OLDER_LINKS, LIBRARY)
    return once(once(raw, CSS, b''), NEW, OLD + previous)


def revised(path, raw):
    if path == 'release.json':
        return encode({**json.loads(raw), 'homepage_layout_revision': 'r28-home-1',
                       'current_milestone': '盛时洛阳 · 单幅全景与专题导航'})
    styled = once(raw, b'</head>', CSS + b'</head>')
    if path == STUDY:
        marker = b'    <section id="height"'
        return once(styled, marker, (WEB / 'homepage-r28-yongning.html').read_bytes() + marker)
    start = styled.index(OLD)
    stop = styled.index(MAP, start)
    moved = once(styled[start + len(OLD):stop], BREAK, b'</section>\n<section id="prosperity-entry"')
    page = styled[:start] + NEW + styled[stop:]
    page = once(page, LIBRARY, LIBRARY + OLDER_LINKS)
    return once(page, RESEARCH, MOVED + moved + END + RESEARCH)


def restore(info, read):
    from core_r29 import restore as restore_r28
    info, read = restore_r28(info, read)
    if KEY not in info:
        return info, read
    previous = {path: read(archived) for path, archived in ARCHIVE.items()}
    prior = json.loads(previous['build-info.json'])
    restored = lambda path: previous[path] if path in previous else read(path)
    assert KEY not in prior and 'homepage_r27' in prior
    assert info['source_commit'] == prior['source_commit']
    affected = set(ARCHIVE) - {'build-info.json'}
    for path in affected:
        assert sha(previous[path]) == prior['files_sha256'][path], path
        assert revised(path, previous[path]) == read(path), path
    for path in HOMES:
        assert strip_home(read(path)) == previous[path]
    added = set(ARCHIVE.values()) | set(ASSETS)
    for path, src in ASSETS.items():
        assert read(path) == src.read_bytes(), path
    hashes = {**prior['files_sha256'], **{p: sha(read(p)) for p in added | affected}}
    assert info == {**prior, 'files_sha256': hashes, KEY: metadata()}
    return prior, restored


def metadata():
    return {'layout_revision': 'r28-home-1', 'art_version': 'shengshi-r27.1',
            'research_version': 'roads-water-r26.1', 'former_homepage': ARCHIVE[HOMES[0]],
            'yongning_panorama': STUDY + '#panorama-v16'}


def build():
    def read(p):
        return (SITE / p).read_bytes()

    def write(p, data):
        target = SITE / p
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_bytes(data)

    info = json.loads(read('build-info.json'))
    assert KEY not in info and 'homepage_r27' in info
    for path, archive in ARCHIVE.items():
        write(archive, read(path))
    for path, src in ASSETS.items():
        write(path, src.read_bytes())
    for path in (*HOMES, STUDY, 'release.json'):
        write(path, revised(path, read(path)))
    for path in set(ARCHIVE.values()) | set(ASSETS) | {*HOMES, STUDY, 'release.json'}:
        info['files_sha256'][path] = sha(read(path))
    info[KEY] = metadata()
    write('build-info.json', encode(info))
    restore(info, read)
    print(json.dumps(metadata(), ensure_ascii=False))


if __name__ == '__main__':
    build()
