"""Publish the six R35.3 studies and replay the R35.2 site for older checks."""
import io
import json
import re
from xml.etree import ElementTree as ET
from zipfile import ZipFile, ZipInfo

from r339_data import ROOT, SITE, encode, sha
from plan_r339 import MUTABLE
from study_r35 import NAV as AFTER

KEY = 'quarters_r353'
FOLDER = 'quarters-r353/'
ARCHIVE = FOLDER + 'archive/'
SRC = ROOT / 'research' / 'quarters-r353'
NAV = '<a href="./quarters-r353/index.html">六区鸟瞰</a>'.encode()
# The three max-content columns of the R30 navigation occupy 330px, in
# addition to the two 14px margins. Keep every link reachable on narrow phones.
MOBILE = (b'<style>@media(max-width:357px){#home-hero .r28-image-links'
          b'{grid-template-columns:repeat(2,max-content)}}</style>')
BASE = '4a107777debfb8a09d7c4c3192a7398a19c462d0'
SCENES = {f'{i:02d}': f'art/{i:02d}.jpg' for i in range(1, 7)}
REQUIRED = {'index.html', 'README.md', 'scenes.json', 'atlas.pdf',
            'map/index353.json', 'map/index353.svg', *SCENES.values()}


def metadata():
    return dict(version='quarters-r353.1', research='R35.3 北魏洛阳 · 六区鸟瞰 1.0',
                input_commit=BASE, period=[516, 528], page=FOLDER + 'index.html',
                scenes=FOLDER + 'scenes.json', print=FOLDER + 'atlas.pdf',
                bundle=FOLDER + 'offline.zip', previous='study-r35/index.html',
                homepage_art='shengshi-r30.1', new_field_points=0, new_water_links=0)


def revise(path, raw):
    if path == 'release.json':
        return encode({**json.loads(raw), KEY: metadata(), 'current_milestone': '北魏洛阳 · 六区鸟瞰 R35.3'})
    assert raw.count(AFTER) == raw.count(b'</head>') == 1 and NAV not in raw and MOBILE not in raw, path
    return raw.replace(AFTER, AFTER + NAV, 1).replace(b'</head>', MOBILE + b'</head>', 1)


def manifest(src=SRC, required=REQUIRED):
    """Only publish explicitly listed, portable relative paths."""
    raw = (src / 'manifest.json').read_bytes()
    hashes = json.loads(raw)
    assert required <= hashes.keys(), required - hashes.keys()
    for path, digest in hashes.items():
        assert path.split('/')[0] not in ('archive', 'offline.zip', 'manifest.json'), path
        assert all(re.fullmatch(r'[\w-][\w.-]*', part) for part in path.split('/')), path
        assert re.fullmatch(r'[0-9a-f]{64}', digest), path
    return raw, hashes


def bundle(files):
    # JPEG and PDF are already compressed. Stored, sorted members are byte-stable
    # across zlib versions and let readers extract the pictures independently.
    stream = io.BytesIO()
    with ZipFile(stream, 'w') as z:
        for path in sorted(files):
            entry = ZipInfo(path, (2026, 12, 14, 0, 0, 0))
            entry.create_system = 3
            entry.external_attr = 0o100644 << 16
            z.writestr(entry, files[path])
    return stream.getvalue()


def restore(info, read):
    if 'seasons_r354' in info:
        from seasons_r354 import restore as restore_seasons
        info, read = restore_seasons(info, read)
    if KEY not in info:
        return info, read
    old = {k: read(ARCHIVE + k) for k in (*MUTABLE, 'build-info.json')}
    prior = json.loads(old['build-info.json'])
    assert 'study_r35' in prior and KEY not in prior
    for k in MUTABLE:
        assert sha(old[k]) == prior['files_sha256'][k] and revise(k, old[k]) == read(k), k
    raw, source = manifest()
    assert read(FOLDER + 'manifest.json') == raw
    hashes = prior['files_sha256'].copy()
    for path, digest in source.items():
        assert sha(read(FOLDER + path)) == digest, path
        hashes[FOLDER + path] = digest
    for k in (*MUTABLE, FOLDER + 'manifest.json', FOLDER + 'offline.zip', *(ARCHIVE + k for k in old)):
        hashes[k] = sha(read(k))
    assert info == {**prior, KEY: metadata(), 'files_sha256': hashes}
    return prior, lambda k: old[k] if k in old else read(k)


def verify(info, read):
    from PIL import Image
    from pypdf import PdfReader

    assert info[KEY] == metadata()
    prior, _ = restore(info, read)
    assert prior['source_commit'] == info['source_commit']
    raw = read(FOLDER + 'manifest.json')
    files = {k: read(FOLDER + k) for k in json.loads(raw)}
    files['manifest.json'] = raw
    with ZipFile(io.BytesIO(read(FOLDER + 'offline.zip'))) as z:
        assert z.namelist() == sorted(files)
        for k, data in files.items():
            assert z.read(k) == data, k
    scenes = json.loads(files['scenes.json'])['scenes']
    assert [s['id'] for s in scenes] == list(SCENES)
    dimensions = {}
    for s in scenes:
        name = SCENES[s['id']]
        assert s['title'].strip() and s['image'] == name
        with Image.open(io.BytesIO(files[name])) as image:
            assert image.format == 'JPEG', name
            image.load()
            dimensions[name] = list(image.size)
    assert len({sha(files[name]) for name in dimensions}) == len(SCENES)
    assert json.loads(files['map/index353.json'])
    assert ET.fromstring(files['map/index353.svg']).tag == '{http://www.w3.org/2000/svg}svg'
    pages = len(PdfReader(io.BytesIO(files['atlas.pdf'])).pages)
    assert pages
    return {**metadata(), 'status': 'passed', 'source_commit': info['source_commit'],
            'images': dimensions, 'pages': pages, 'bundle_files': len(files),
            'bundle_sha256': info['files_sha256'][FOLDER + 'offline.zip']}


def build():
    def read(path):
        return (SITE / path).read_bytes()

    info = json.loads(read('build-info.json'))
    assert KEY not in info and 'study_r35' in info
    assert not any(k.startswith(FOLDER) for k in info['files_sha256'])
    raw, hashes = manifest()
    files = {'manifest.json': raw}
    for path, digest in hashes.items():
        src = SRC / path
        assert src.resolve().is_relative_to(SRC.resolve()), path
        files[path] = src.read_bytes()
        assert sha(files[path]) == digest, path
    out = {FOLDER + k: data for k, data in files.items()}
    out[FOLDER + 'offline.zip'] = bundle(files)
    for k in (*MUTABLE, 'build-info.json'):
        out[ARCHIVE + k] = read(k)
    for k in MUTABLE:
        out[k] = revise(k, read(k))
    for k, data in out.items():
        (SITE / k).parent.mkdir(parents=True, exist_ok=True)
        (SITE / k).write_bytes(data)
        info['files_sha256'][k] = sha(data)
    info[KEY] = metadata()
    (SITE / 'build-info.json').write_bytes(encode(info))
    print(json.dumps(verify(info, read), ensure_ascii=False))


if __name__ == '__main__':
    build()
