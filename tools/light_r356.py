"""Publish the registered 2D autumn panorama and replay the R35.4 controls."""
import io
import json
from xml.etree import ElementTree as ET

from plan_r339 import MUTABLE
from quarters_r353 import bundle, manifest as read_manifest
from r339_data import ROOT, SITE, encode, sha
import seasons_r354 as previous


KEY = 'light_r356'
FOLDER = 'light-r356/'
ARCHIVE = FOLDER + 'archive/'
SRC = ROOT / 'research' / 'light-r356'
BASE = '2b8419d282ef94b69ef430f39f3961f24709fb96'
NAV = '<a href="./light-r356/index.html">初秋全景</a>'.encode()
TITLE = '北魏洛阳 · 初秋全景 R35.5—R35.6'
LAYERS = ('earth', 'lots', 'water', 'roads', 'groves', 'houses', 'trees', 'buildings', 'guess', 'tower', 'light')
SIZE = (15360, 8640)
PREVIEW = (3840, 2160)
REQUIRED = {'index.html', 'reader.js', 'preview.jpg', 'master.jpg', 'dawn.jpg',
            'geometry/control.svg', 'light/daylight.svg', 'atlas.pdf', 'plates.json',
            *(f'layers/{k}.webp' for k in LAYERS)}


def metadata():
    return dict(version='light-r356.1', research='R35.5—R35.6 北魏洛阳 · 初秋全景 1.0',
                stages=['R35.5', 'R35.6'], input_commit=BASE, period=[516, 528],
                page=FOLDER + 'index.html', previous=previous.FOLDER + 'index.html',
                master=FOLDER + 'master.jpg', preview=FOLDER + 'preview.jpg',
                dawn=FOLDER + 'dawn.jpg', print=FOLDER + 'atlas.pdf',
                plates=FOLDER + 'plates.json', bundle=FOLDER + 'offline.zip',
                dimensions=list(SIZE), layers=list(LAYERS),
                homepage_art='shengshi-r30.1', new_field_points=0, new_water_links=0)


def revise(path, data):
    if path == 'release.json':
        release = json.loads(data)
        assert release[previous.KEY] == previous.metadata() and KEY not in release
        return encode({**release, KEY: metadata(), 'current_milestone': TITLE})
    assert data.count(previous.NAV) == 1 and NAV not in data, path
    return data.replace(previous.NAV, previous.NAV + NAV, 1)


def manifest():
    return read_manifest(SRC, REQUIRED)


def assets():
    """Publish only listed paths, with no implicit traversal of the source tree."""
    import parts356

    raw, index = manifest()
    files = {'manifest.json': raw}
    for path, digest in index.items():
        src = SRC / path
        assert src.resolve().is_relative_to(SRC.resolve()), path
        files[path] = parts356.read(SRC, path)
        assert sha(files[path]) == digest, path
    return files


def offline(files):
    """Keep the full-web edition inventory, without duplicating the master or zoom tiles."""
    return {k: data for k, data in files.items() if k != 'master.jpg' and not k.startswith('zoom/')}


def publication(prior, old, files):
    """Derive the next state from exactly four prior controls and checked assets."""
    assert prior[previous.KEY] == previous.metadata() and KEY not in prior
    assert not any(k.startswith(FOLDER) for k in prior['files_sha256'])
    out = {FOLDER + k: data for k, data in files.items()}
    out[FOLDER + 'offline.zip'] = bundle(offline(files))
    out.update({ARCHIVE + k: data for k, data in old.items()})
    for k in MUTABLE:
        assert sha(old[k]) == prior['files_sha256'][k], k
        out[k] = revise(k, old[k])
    hashes = {**prior['files_sha256'], **{k: sha(data) for k, data in out.items()}}
    return {**prior, KEY: metadata(), 'files_sha256': hashes}, out


def restore(info, read):
    if KEY not in info:
        return info, read
    old = {k: read(ARCHIVE + k) for k in (*MUTABLE, 'build-info.json')}
    prior = json.loads(old['build-info.json'])
    raw, index = manifest()
    files = {'manifest.json': raw}
    for path, digest in index.items():
        files[path] = read(FOLDER + path)
        assert sha(files[path]) == digest, path
    expected, delta = publication(prior, old, files)
    for k in (*MUTABLE, FOLDER + 'manifest.json', FOLDER + 'offline.zip'):
        assert read(k) == delta[k], k
    assert info == expected
    return prior, lambda k: old[k] if k in old else read(k)


def verify(info, read):
    from PIL import Image
    from pypdf import PdfReader

    assert info[KEY] == metadata()
    prior, _ = restore(info, read)
    assert prior['source_commit'] == info['source_commit']
    images = {}
    required_images = {'master.jpg': SIZE, 'preview.jpg': PREVIEW, 'dawn.jpg': None,
                       **{f'layers/{k}.webp': PREVIEW for k in LAYERS}}
    for name, size in required_images.items():
        with Image.open(io.BytesIO(read(FOLDER + name))) as image:
            assert image.format == ('WEBP' if name.endswith('.webp') else 'JPEG'), name
            if size is not None:
                assert image.size == size, name
            else:
                assert image.width >= 1400 and image.width > image.height, name
            image.load()
            images[name] = list(image.size)
    hashes = info['files_sha256']
    assert len({hashes[FOLDER + name] for name in images}) == len(images)
    for name in ('light/daylight.svg', 'geometry/control.svg'):
        assert ET.fromstring(read(FOLDER + name)).tag == '{http://www.w3.org/2000/svg}svg', name
    assert json.loads(read(FOLDER + 'plates.json'))
    pages = len(PdfReader(io.BytesIO(read(FOLDER + 'atlas.pdf'))).pages)
    assert pages >= 4
    _, index = manifest()
    return {**metadata(), 'status': 'passed', 'source_commit': info['source_commit'],
            'images': images, 'pages': pages, 'bundle_files': len(offline(index)) + 1,
            'bundle_sha256': hashes[FOLDER + 'offline.zip'],
            'master_sha256': hashes[FOLDER + 'master.jpg'],
            'zoom_files': sum(k.startswith('zoom/') for k in index)}


def build():
    def read(path):
        return (SITE / path).read_bytes()

    old = {k: read(k) for k in (*MUTABLE, 'build-info.json')}
    info, delta = publication(json.loads(old['build-info.json']), old, assets())
    for k, data in delta.items():
        target = SITE / k
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_bytes(data)
    (SITE / 'build-info.json').write_bytes(encode(info))
    print(json.dumps(verify(info, read), ensure_ascii=False))


if __name__ == '__main__':
    build()
