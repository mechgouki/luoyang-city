"""Publish the R35.4 autumn studies, preserving the complete R35.3 site."""
import io
import json
from xml.etree import ElementTree as ET

from r339_data import ROOT, SITE, encode, sha
from plan_r339 import MUTABLE
import quarters_r353 as previous
import atlas_r354

KEY = 'seasons_r354'
FOLDER = 'seasons-r354/'
ARCHIVE = FOLDER + 'archive/'
SRC = ROOT / 'research' / 'seasons-r354'
BASE = 'd88d57d84276493e029099811411daec95a3df7d'
NAV = '<a href="./seasons-r354/index.html">初秋城事</a>'.encode()
SCENES = {f'{n:02d}': f'art/{n:02d}.jpg' for n in range(1, 7)}
SCENES['field'] = 'art/field.jpg'
REQUIRED = {'map/vegetation.svg', 'study.html', 'sources/weather.json', 'sources/flora.json',
            'index.html', 'reader.js', 'scenes.json', 'atlas.pdf', *SCENES.values(),
            *(f'layers/{k}.svg' for k in SCENES)}


def metadata():
    return dict(version='seasons-r354.1', research='R35.4 北魏洛阳 · 初秋城事 1.0',
                input_commit=BASE, period=[516, 528], page=FOLDER + 'index.html',
                scenes=FOLDER + 'scenes.json', print=FOLDER + 'atlas.pdf',
                bundle=FOLDER + 'offline.zip', previous=previous.FOLDER + 'index.html',
                homepage_art='shengshi-r30.1', new_field_points=0, new_water_links=0)


def revise(path, data):
    if path == 'release.json':
        release = json.loads(data)
        assert release[previous.KEY] == previous.metadata() and KEY not in release
        return encode({**release, KEY: metadata(), 'current_milestone': '北魏洛阳 · 初秋城事 R35.4'})
    assert data.count(previous.NAV) == 1 and NAV not in data, path
    return data.replace(previous.NAV, previous.NAV + NAV, 1)


def manifest():
    return previous.manifest(SRC, REQUIRED)


def assets():
    """Freeze only explicitly inventoried files and validate their source hashes."""
    raw, index = manifest()
    files = {'manifest.json': raw}
    for path, digest in index.items():
        src = SRC / path
        assert src.resolve().is_relative_to(SRC.resolve()), path
        files[path] = atlas_r354.book() if path == 'atlas.pdf' else src.read_bytes()
        assert sha(files[path]) == digest, path
    return files


def publication(prior, old):
    """Derive the complete delta using only the old controls and checked sources."""
    assert prior[previous.KEY] == previous.metadata() and KEY not in prior
    assert not any(k.startswith(FOLDER) for k in prior['files_sha256'])
    files = assets()
    out = {FOLDER + k: data for k, data in files.items()}
    out[FOLDER + 'offline.zip'] = previous.bundle(files)
    out.update({ARCHIVE + k: data for k, data in old.items()})
    for k in MUTABLE:
        assert sha(old[k]) == prior['files_sha256'][k], k
        out[k] = revise(k, old[k])
    hashes = {**prior['files_sha256'], **{k: sha(data) for k, data in out.items()}}
    return {**prior, KEY: metadata(), 'files_sha256': hashes}, out


def restore(info, read):
    if 'light_r356' in info:
        from light_r356 import restore as restore_light
        info, read = restore_light(info, read)
    if KEY not in info:
        return info, read
    old = {k: read(ARCHIVE + k) for k in (*MUTABLE, 'build-info.json')}
    prior = json.loads(old['build-info.json'])
    # Reconstruct the exact ZIP bytes, not just the files inside the ZIP.
    expected, delta = publication(prior, old)
    for k, data in delta.items():
        assert read(k) == data, k
    assert info == expected
    return prior, lambda k: old[k] if k in old else read(k)


def verify(info, read):
    from PIL import Image
    from pypdf import PdfReader

    assert info[KEY] == metadata()
    prior, _ = restore(info, read)
    assert prior['source_commit'] == info['source_commit']
    doc = json.loads(read(FOLDER + 'scenes.json'))
    scenes = [*doc['scenes'], doc['field']]
    assert [s['id'] for s in scenes] == list(SCENES)
    images = {}
    for scene in scenes:
        key = scene['id']
        name = SCENES[key]
        assert scene['image'] == name and scene['title'].strip(), key
        with Image.open(io.BytesIO(read(FOLDER + name))) as image:
            assert image.format == 'JPEG' and image.width >= 1440 and image.width > image.height, name
            image.load()
            images[name] = list(image.size)
        layer = f'layers/{key}.svg'
        assert ET.fromstring(read(FOLDER + layer)).tag == '{http://www.w3.org/2000/svg}svg', layer
    hashes = info['files_sha256']
    assert len({hashes[FOLDER + name] for name in images}) == len(SCENES)
    pages = len(PdfReader(io.BytesIO(read(FOLDER + 'atlas.pdf'))).pages)
    assert pages == 14
    return {**metadata(), 'status': 'passed', 'source_commit': info['source_commit'],
            'images': images, 'pages': pages, 'bundle_files': len(manifest()[1]) + 1,
            'bundle_sha256': hashes[FOLDER + 'offline.zip']}


def build():
    def read(path):
        return (SITE / path).read_bytes()

    old = {k: read(k) for k in (*MUTABLE, 'build-info.json')}
    info, delta = publication(json.loads(old['build-info.json']), old)
    for k, data in delta.items():
        target = SITE / k
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_bytes(data)
    (SITE / 'build-info.json').write_bytes(encode(info))
    print(json.dumps(verify(info, read), ensure_ascii=False))


if __name__ == '__main__':
    build()
