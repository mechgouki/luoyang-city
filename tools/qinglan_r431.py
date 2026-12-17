"""Publish the approved Qinglan painting without changing the R41 temple atlas."""
import io
import json

from PIL import Image

import temples_r41 as prior
from r339_data import ROOT, SITE, encode, sha

KEY = 'qinglan_r431'
DIR = 'qinglan-r431/'
SRC = ROOT / 'research' / 'qinglan-r431'
BASE = 'be4252597399acc03d2549b21995e142f7e7623d'
TITLE = '北魏洛阳 · 洛水北望 · 晴岚 R43.1'
PNG = 'Luoyang-R43.1-Qinglan.png'
FULL = DIR + PNG
WIDTHS = (960, 1440, 1672)
SIZES = [DIR + f'view-{w}.webp' for w in WIDTHS]
SETS = ', '.join(f'./{name} {w}w' for name, w in zip(SIZES, WIDTHS))
MEDIA = {
    FULL: ('a496dcac08a79eeda3b098a69f89c8ae868c0ee7725d7fafc822fe6347ae139a', (1672, 941)),
    SIZES[0]: ('bebce2758a5545c8128ca7a65cd465b94b5d2d353cebb4dc1d169290241840e9', (960, 540)),
    SIZES[1]: ('addc4f01c9bef94e1846176f5b61a13f764ba0f9a08ab3343dcd3ce6023852e6', (1440, 810)),
    SIZES[2]: ('3d79db69486f7f17cae36824bb6a101492c5fdf9bd4d46caae771c72fd1810ff', (1672, 941)),
}
ALT = '从洛水南岸北望，浮桥通向城南里坊。永宁寺塔高出御道西侧的屋顶，远处为宫城与群山。'
CAPTION = '《洛水北望 · 晴岚》　过浮桥，穿城南里坊，入宣阳门，沿铜驼街北望宫城。街坊、舟帆与远山为艺术推绘。'


def metadata():
    return dict(version='river-home-43.1', title=TITLE, art_version='luo-south-43.1',
                research_version=prior.metadata()['version'], primary_view='luo_south',
                art_full=FULL, art_small=SIZES[0], art_medium=SIZES[1], art_large=SIZES[2],
                download=FULL, download_sha256=MEDIA[FULL][0], dimensions=list(MEDIA[FULL][1]),
                source_commit=BASE, previous_art=prior.FULL, caption=CAPTION,
                approved=True, field_registration=False, new_field_points=0,
                new_water_links=0, new_road_links=0)


def landing(raw):
    """Keep the initial image and the switch-back button in sync on both entry pages."""
    page = raw.decode()
    start = page.index('<figure class="r28-panorama">')
    end = page.index('</figure>', start)
    fig = page[start:end]
    for old, new, count in [
        (prior.SETS, SETS, 2), (prior.FULL, FULL, 6),
        ('download="Luoyang-R41.jpg"', f'download="{PNG}"', 1),
        ('下载 JPG', '下载原图', 1),
        ('width="3344" height="1882"', 'width="1672" height="941"', 1),
        ('data-width="3344" data-height="1882"', 'data-width="1672" data-height="941"', 1),
        (prior.ALT, ALT, 2), (prior.CAPTION, CAPTION, 2),
    ]:
        assert fig.count(old) == count, (old, fig.count(old))
        fig = fig.replace(old, new)
    return (page[:start] + fig + page[end:]).encode()


def publication(info, read):
    assert info[prior.KEY] == prior.metadata() and KEY not in info
    assert not any(name.startswith(DIR) for name in info['files_sha256'])
    art = metadata()
    files = {DIR + 'art.json': encode(art), DIR + 'previous.json': encode(dict(sha256=sha(encode(info))))}
    for name, (digest, size) in MEDIA.items():
        data = (SRC / name.removeprefix(DIR)).read_bytes()
        assert sha(data) == digest, name
        with Image.open(io.BytesIO(data)) as image:
            assert image.size == size and image.format == ('PNG' if name == FULL else 'WEBP'), name
            image.load()
        files[name] = data
    for name in prior.MUTABLE:
        raw = read(name)
        assert sha(raw) == info['files_sha256'][name], name
        files[DIR + 'archive/' + name] = raw
        if name == 'release.json':
            release = json.loads(raw)
            assert release['current_milestone'] == prior.TITLE
            assert release['homepage_primary_view'] == art['primary_view']
            release.update(current_milestone=TITLE, homepage_art_revision=art['art_version'],
                           homepage_primary_metadata=DIR + 'art.json', **{KEY: art})
            files[name] = encode(release)
        else:
            files[name] = landing(raw)
    hashes = {**info['files_sha256'], **{k: sha(v) for k, v in files.items()}}
    return {**info, KEY: art, 'files_sha256': hashes}, files


def restore(info, read):
    assert info[KEY] == metadata()
    old = {k: read(DIR + 'archive/' + k) for k in prior.MUTABLE}
    before = {k: v for k, v in info.items() if k != KEY}
    hashes = {k: v for k, v in info['files_sha256'].items() if not k.startswith(DIR)}
    hashes.update({k: sha(v) for k, v in old.items()})
    before['files_sha256'] = hashes
    old['build-info.json'] = encode(before)
    assert sha(old['build-info.json']) == json.loads(read(DIR + 'previous.json'))['sha256']
    return before, lambda k: old[k] if k in old else read(k)


def verify(info, read):
    before, reader = restore(info, read)
    rebuilt, files = publication(before, reader)
    assert rebuilt == info
    for name, data in files.items():
        assert read(name) == data and sha(data) == info['files_sha256'][name], name
    return dict(status='passed', version=metadata()['version'], source_commit=info['source_commit'],
                png_sha256=sha(files[FULL]), original_inventory_sha256=sha(encode(before)))


def build():
    def current(name):
        return (SITE / name).read_bytes()

    info, files = publication(json.loads(current('build-info.json')), current)
    for name, data in {**files, 'build-info.json': encode(info)}.items():
        dest = SITE / name
        dest.parent.mkdir(parents=True, exist_ok=True)
        temp = dest.with_suffix(dest.suffix + '.r431')
        temp.write_bytes(data)
        temp.replace(dest)
    print(json.dumps(verify(info, current)))


if __name__ == '__main__':
    build()
