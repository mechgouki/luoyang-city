"""Publish the final R35.6 painting and replay the R35.4 controls."""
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
BASE = '2e0f1c3fa7396a5e32d4cc29eac24519edda73b6'
V1_MANIFEST_SHA = 'd4f5d7c0b8ba325ee663e9124fee2e0023aeeb36f73dd391c3d50465809012fc'
VERSION = 'light-r356.2'
NAV = '<a href="./light-r356/index.html">初秋全景</a>'.encode()
TITLE = '北魏洛阳 · 初秋全景写实精绘 R35.5—R35.6'
LAYERS = ('earth', 'lots', 'water', 'roads', 'groves', 'houses', 'trees', 'buildings', 'guess', 'tower', 'light')
SIZE = (15360, 8640)
PREVIEW = (3840, 2160)
MOBILE = (1920, 1080)
TILES = tuple(f'zoom/{n:02d}.webp' for n in range(64))
REPAINTED = {'master.jpg', 'preview.jpg', *TILES}
READER = {'index.html', 'reader.css', 'reader.js', 'README.md', 'study.html'}
REQUIRED = {'index.html', 'reader.js', 'preview.jpg', 'master.jpg', 'dawn.jpg',
            'geometry/control.svg', 'light/daylight.svg', 'atlas.pdf', 'plates.json',
            'finish.json', 'finish.pdf', 'mobile.jpg', 'zoom/drawing.svgz', *TILES,
            *(f'layers/{k}.webp' for k in LAYERS)}


def metadata():
    return dict(version=VERSION, research='R35.5—R35.6 北魏洛阳 · 初秋全景写实精绘 1.1',
                stages=['R35.5', 'R35.6'], input_commit=BASE, period=[516, 528],
                page=FOLDER + 'index.html', previous=previous.FOLDER + 'index.html',
                master=FOLDER + 'master.jpg', preview=FOLDER + 'preview.jpg',
                mobile=FOLDER + 'mobile.jpg', finish=FOLDER + 'finish.json',
                finish_print=FOLDER + 'finish.pdf',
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


def check_edition(index):
    """Use the exact manifest from BASE without depending on Git history in CI."""
    raw = (ROOT / 'tools' / 'light_r356_v1.json').read_bytes()
    assert sha(raw) == V1_MANIFEST_SHA
    original = json.loads(raw)
    assert original.keys() <= index.keys()
    for name, digest in original.items():
        if name in REPAINTED:
            assert index[name] != digest, f'old painting still present: {name}'
        elif name not in READER:
            assert index[name] == digest, f'changed research source: {name}'
    assert {k for k in index if k.startswith('zoom/')} == {*TILES, 'zoom/drawing.svgz'}
    assert len({index[n] for n in REPAINTED}) == len(REPAINTED)


def manifest():
    raw, index = read_manifest(SRC, REQUIRED)
    check_edition(index)
    return raw, index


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
    from axis_r36 import restore as restore_axis
    info, read = restore_axis(info, read)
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


def sample_plate(image, x, y, reduction):
    """Read matching 8x8 master-pixel patches, 20 by 12 per tile."""
    pixels = image.load()
    assert image.mode == 'RGB'
    size = 8 // reduction
    values = []
    for offset_y in range(40, 1080, 88):
        row = (y + offset_y) // reduction
        for offset_x in range(48, 1920, 96):
            col = (x + offset_x) // reduction
            patch = (pixels[i, j] for j in range(row, row + size)
                     for i in range(col, col + size))
            values.extend(sum(channel) / (size * size) for channel in zip(*patch))
    return values


def check_renditions(read, master):
    """Catch stale or shifted images even when their own file digests are correct."""
    from PIL import Image

    errors = {'tile': [], 'preview': [], 'mobile': []}
    with (Image.open(io.BytesIO(read(FOLDER + 'preview.jpg'))) as preview,
          Image.open(io.BytesIO(read(FOLDER + 'mobile.jpg'))) as mobile):
        assert preview.size == PREVIEW and mobile.size == MOBILE
        for n, name in enumerate(TILES):
            x, y = n % 8 * 1920, n // 8 * 1080
            expected = sample_plate(master, x, y, 1)
            with Image.open(io.BytesIO(read(FOLDER + name))) as tile:
                assert tile.format == 'WEBP' and tile.size == (1920, 1080), name
                samples = {'tile': sample_plate(tile, 0, 0, 1),
                           'preview': sample_plate(preview, x, y, 4),
                           'mobile': sample_plate(mobile, x, y, 8)}
            for key, values in samples.items():
                mae = sum(abs(a - b) for a, b in zip(expected, values)) / len(expected)
                # Allow independent JPEG/WebP compression and resampling kernels.
                assert mae < 16, (name, key, mae)
                errors[key].append(mae)
    return {key: round(max(values), 3) for key, values in errors.items()}


def verify(info, read):
    from PIL import Image
    from pypdf import PdfReader
    from axis_r36 import restore as restore_axis

    info, read = restore_axis(info, read)
    assert info[KEY] == metadata()
    prior, _ = restore(info, read)
    assert prior['source_commit'] == info['source_commit']
    images = {}
    required_images = {'master.jpg': SIZE, 'preview.jpg': PREVIEW, 'mobile.jpg': MOBILE,
                       'dawn.jpg': None,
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
            if name == 'master.jpg':
                errors = check_renditions(read, image)
    hashes = info['files_sha256']
    assert len({hashes[FOLDER + name] for name in images}) == len(images)
    for name in ('light/daylight.svg', 'geometry/control.svg'):
        assert ET.fromstring(read(FOLDER + name)).tag == '{http://www.w3.org/2000/svg}svg', name
    assert json.loads(read(FOLDER + 'plates.json'))
    finish = json.loads(read(FOLDER + 'finish.json'))
    assert finish['version'] == VERSION and finish['input_commit'] == BASE
    assert finish['dimensions'] == list(SIZE)
    assert finish['master_sha256'] == hashes[FOLDER + 'master.jpg']
    pages = len(PdfReader(io.BytesIO(read(FOLDER + 'atlas.pdf'))).pages)
    assert pages >= 4
    finish_pages = len(PdfReader(io.BytesIO(read(FOLDER + 'finish.pdf'))).pages)
    assert finish_pages >= 4 and hashes[FOLDER + 'finish.pdf'] != hashes[FOLDER + 'atlas.pdf']
    _, index = manifest()
    return {**metadata(), 'status': 'passed', 'source_commit': info['source_commit'],
            'finish_pages': finish_pages, 'tile_count': len(TILES), 'max_tile_rgb_mae': errors,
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
