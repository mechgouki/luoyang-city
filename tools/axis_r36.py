"""Add the R36.1 city audit and R36.2 axis study to the R35.6 site."""
import io
import json

import light_r356 as previous
import parts356
from plan_r339 import MUTABLE
from quarters_r353 import manifest as read_manifest
from r339_data import ROOT, SITE, encode, sha


KEY = 'axis_r36'
FOLDER = 'axis-r36/'
ARCHIVE = FOLDER + 'archive/'
SRC = ROOT / 'research' / 'axis-r36'
BASE = 'cc804e5e5a2a4e4c3d08391ff70b8a0ea23f9656'
PRIOR_MANIFEST = '993c03b076d3bf8f54587e57a8f8dc5e34731ce53a10cd680d3f50b2d1172d85'
VERSION = 'axis-r36.1'
TITLE = '北魏洛阳 · 全城审图与宫城御道精绘 R36.1—R36.2'
NAV = '<a href="./axis-r36/index.html">宫城与御道</a>'.encode()
CROP = (6830, 2440, 1650, 2200)
STREET_CROP = (7260, 4510, 756, 2570)
SIZES = {'axis.jpg': (3960, 5280), 'before.jpg': CROP[2:],
         'street.jpg': STREET_CROP[2:],
         'small.jpg': (1350, 1800), 'audit.jpg': (3840, 2160)}
REQUIRED = {*SIZES, 'index.html', 'viewer.js', 'style.css', 'study.html',
            'audit.json', 'register.json', 'atlas.pdf'}


def metadata():
    return dict(version=VERSION, research='R36.1—R36.2 北魏洛阳 · 宫城与御道 1.0',
                stages=['R36.1', 'R36.2'], period=[516, 528], input_commit=BASE,
                page=FOLDER + 'index.html', previous=previous.FOLDER + 'index.html',
                study=FOLDER + 'study.html', audit=FOLDER + 'audit.jpg',
                findings=FOLDER + 'audit.json', register=FOLDER + 'register.json',
                master=FOLDER + 'axis.jpg', before=FOLDER + 'before.jpg',
                street=FOLDER + 'street.jpg', street_crop=list(STREET_CROP),
                mobile=FOLDER + 'small.jpg', print=FOLDER + 'atlas.pdf',
                crop=list(CROP), dimensions=list(SIZES['axis.jpg']),
                homepage_art='shengshi-r30.1', new_field_points=0, new_water_links=0)


def manifest():
    raw, index = read_manifest(SRC, REQUIRED)
    assert not any(p.startswith('chunks/') for p in index)
    return raw, index


def assets():
    raw, index = manifest()
    files = {'manifest.json': raw}
    for name, digest in index.items():
        # As in R35.6, a large file can travel in numbered chunks in Git.
        # Only the verified, complete file enters the published tree.
        data = parts356.read(SRC, name)
        assert data and sha(data) == digest, name
        files[name] = data
    return files


def revise(name, data):
    if name == 'release.json':
        release = json.loads(data)
        assert release[previous.KEY] == previous.metadata() and KEY not in release
        return encode({**release, KEY: metadata(), 'current_milestone': TITLE})
    assert data.count(previous.NAV) == 1 and NAV not in data, name
    return data.replace(previous.NAV, previous.NAV + NAV, 1)


def publication(prior, old):
    """Calculate the exact new inventory without rebuilding the earlier pages."""
    assert prior[previous.KEY] == previous.metadata() and KEY not in prior
    hashes = prior['files_sha256'].copy()
    assert hashes[previous.FOLDER + 'manifest.json'] == PRIOR_MANIFEST
    assert not any(k.startswith(FOLDER) for k in hashes)
    raw, index = manifest()
    controls = {ARCHIVE + k: data for k, data in old.items()}
    for k in MUTABLE:
        assert sha(old[k]) == hashes[k], k
        controls[k] = revise(k, old[k])
    hashes.update({k: sha(data) for k, data in controls.items()})
    hashes[FOLDER + 'manifest.json'] = sha(raw)
    hashes.update({FOLDER + k: digest for k, digest in index.items()})
    return {**prior, KEY: metadata(), 'files_sha256': hashes}, controls


def restore(info, read):
    from places_r363 import restore as restore_places
    info, read = restore_places(info, read)
    if KEY not in info:
        return info, read
    old = {k: read(ARCHIVE + k) for k in (*MUTABLE, 'build-info.json')}
    prior = json.loads(old['build-info.json'])
    expected, controls = publication(prior, old)
    assert info == expected
    for k in MUTABLE:
        assert read(k) == controls[k], k
    raw, index = manifest()
    assert read(FOLDER + 'manifest.json') == raw
    for k, digest in index.items():
        assert sha(read(FOLDER + k)) == digest, k
    return prior, lambda k: old[k] if k in old else read(k)


def samples(image, box=None):
    """Read area means at a 16 x 20 grid of corresponding positions."""
    x0, y0, w, h = box or (0, 0, *image.size)
    pixels = image.load()
    values = []
    for j in range(20):
        y1 = round(y0 + (j + .35) * h / 20)
        y2 = round(y0 + (j + .65) * h / 20)
        for i in range(16):
            x1 = round(x0 + (i + .35) * w / 16)
            x2 = round(x0 + (i + .65) * w / 16)
            patch = (pixels[x, y] for y in range(y1, y2) for x in range(x1, x2))
            values.extend(sum(c) / len(c) for c in zip(*patch))
    return values


def compare(a, b, name):
    mae = sum(abs(x - y) for x, y in zip(a, b, strict=True)) / len(a)
    assert mae < 5, (name, mae)
    return round(mae, 3)


def verify_pictures(read, prior):
    from PIL import Image

    # Read JPEG at one-quarter resolution to compare the crop without
    # materializing another entire 133 MP master during HTTPS verification.
    source = read(previous.FOLDER + 'master.jpg')
    assert sha(source) == prior['master.jpg']
    with Image.open(io.BytesIO(source)) as master:
        assert master.size == previous.SIZE and master.format == 'JPEG'
        master.draft('RGB', previous.PREVIEW)
        assert master.size == previous.PREVIEW
        old = samples(master, tuple(t / 4 for t in CROP))
    stats, images = {}, {}
    for k, size in SIZES.items():
        with Image.open(io.BytesIO(read(FOLDER + k))) as image:
            assert image.size == size and image.format == 'JPEG' and image.mode == 'RGB', k
            image.load()
            images[k] = list(image.size)
            if k in ('axis.jpg', 'before.jpg', 'small.jpg'):
                stats[k] = samples(image)
    errors = {'before.jpg': compare(stats['before.jpg'], old, 'before.jpg'),
              'small.jpg': compare(stats['small.jpg'], stats['axis.jpg'], 'small.jpg')}
    return images, errors


def check_point(point, size):
    assert len(point) == 2 and all(0 <= p < limit for p, limit in zip(point, size)), point


def verify_records(audit, register, source):
    """Check the two pixel frames separately against the R35.6 master."""
    assert source['version'] == 'R35.6' and source['size'] == list(previous.SIZE)
    assert audit['version'] == 'R36.1' and isinstance(audit['items'], list) and audit['items']
    assert len({row['id'] for row in audit['items']}) == len(audit['items'])
    assert any(row['id'] == '06' and row['view'] is None for row in audit['items'])
    for row in audit['items']:
        check_point(row['pixel'], previous.SIZE)
        assert row['group'] in ('本轮精绘', '保留疑问', '后续处理')
        assert row['view'] in ('hall', 'gate', 'road', 'tower', None)
        for key in ('id', 'title', 'grade', 'finding', 'action'):
            assert isinstance(row[key], str) and row[key].strip(), key

    size = SIZES['axis.jpg']
    assert register['version'] == 'R36.2' and register['input_commit'] == BASE
    assert register['crop'] == list(CROP) and register['dimensions'] == list(size)
    assert isinstance(register['anchors'], list)
    points = {p['id']: p for p in register['anchors']}
    assert len(points) == len(register['anchors'])
    tower = 'geo-yongning-pagoda-reference'
    assert {'geo-taiji-hall-reference', 'geo-changhe-palace-gate', tower} <= points.keys()
    for key, p in points.items():
        assert p['name'] and p['grade'] and key in source['anchors'], key
        original = source['anchors'][key]['pixel']
        check_point(p['source'], previous.SIZE)
        check_point(p['pixel'], size)
        for axis in (0, 1):
            assert abs(p['source'][axis] - original[axis]) <= .01, key
            expected = (original[axis] - CROP[axis]) * size[axis] / CROP[axis + 2]
            assert abs(p['pixel'][axis] - expected) <= .02, key

    # These marks point to the nine roof edges, excluding the finial.
    x, y = points[tower]['pixel']
    eaves = register['eaves']
    assert len(eaves) == 9
    for point in eaves:
        check_point(point, size)
        assert abs(point[0] - x) < size[0] * .05 and point[1] < y, point
    heights = [p[1] for p in eaves]
    assert len(set(heights)) == 9 and heights == sorted(heights, reverse=True)


def verify_atlas(data):
    from pypdf import PdfReader

    pages = PdfReader(io.BytesIO(data)).pages
    assert len(pages) == 9
    links = set()
    for page in pages:
        assert page.mediabox.width > page.mediabox.height and page.annotations
        for ref in page.annotations:
            action = ref.get_object().get('/A')
            if action and action.get('/URI'):
                links.add(action['/URI'])
    base = 'https://mechgouki.github.io/luoyang-city/' + FOLDER
    for suffix in ('#audit', '#hall', '#gate', '#road', '#tower', 'audit.json', 'study.html'):
        assert base + suffix in links, suffix
    return len(pages)


def verify(info, read):
    from places_r363 import restore as restore_places
    info, read = restore_places(info, read)
    prior, _ = restore(info, read)
    assert info[KEY] == metadata() and info['source_commit'] == prior['source_commit']
    hashes = info['files_sha256']
    raw = read(previous.FOLDER + 'manifest.json')
    assert sha(raw) == PRIOR_MANIFEST
    prior_index = json.loads(raw)
    for path, digest in prior_index.items():
        assert hashes[previous.FOLDER + path] == digest, path
    assert len({hashes[FOLDER + k] for k in SIZES}) == len(SIZES)
    images, errors = verify_pictures(read, prior_index)
    audit = json.loads(read(FOLDER + 'audit.json'))
    register = json.loads(read(FOLDER + 'register.json'))
    geometry = read(previous.FOLDER + 'geometry/anchors.json')
    assert sha(geometry) == prior_index['geometry/anchors.json']
    verify_records(audit, register, json.loads(geometry))
    pages = verify_atlas(read(FOLDER + 'atlas.pdf'))
    return {**metadata(), 'source_commit': info['source_commit'], 'status': 'passed',
            'images': images, 'rgb_mae': errors, 'pages': pages,
            'issues': len(audit['items']), 'anchors': len(register['anchors']),
            'eaves': len(register['eaves']),
            'master_sha256': hashes[FOLDER + 'axis.jpg'],
            'prior_master_sha256': hashes[previous.FOLDER + 'master.jpg'],
            'atlas_sha256': hashes[FOLDER + 'atlas.pdf']}


def build():
    def read(path):
        return (SITE / path).read_bytes()

    old = {k: read(k) for k in (*MUTABLE, 'build-info.json')}
    info, delta = publication(json.loads(old['build-info.json']), old)
    delta.update({FOLDER + k: data for k, data in assets().items()})
    for k, data in delta.items():
        target = SITE / k
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_bytes(data)
    (SITE / 'build-info.json').write_bytes(encode(info))
    print(json.dumps(verify(info, read), ensure_ascii=False))


if __name__ == '__main__':
    build()
