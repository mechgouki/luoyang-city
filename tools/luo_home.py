"""Apply the approved riverside view to both entry points after R39's checks."""
import io
import json
from html import escape

from PIL import Image, ImageChops

import crossings_r39 as r39
from high_view_r30 import SCRIPT as OLD_SCRIPT
from plan_r339 import MUTABLE
from r339_data import ROOT, SITE, encode, sha

KEY = 'luo_home'
DIR = 'luo-home/'
ART = 'luo-south-1'
SOURCE = ROOT / 'research' / 'luo-home'
FULL = DIR + 'Luoyang-Study.png'
QUICK = DIR + 'Luoyang-Study.jpg'
SMALL = DIR + 'mobile.webp'
MEDIUM = DIR + 'tablet.webp'
SOURCES = f'./{SMALL} 960w, ./{MEDIUM} 1280w, ./{FULL} 1672w'
PNG = '7baeede873fdcb4e9b62486d2ae3385729d9814a494ff5e091ca4d6c0c3cc4b5'
JPG = '7aa0f749490b25edf375bb36aebbe3f0add6afa9b39d80a3feacf33811cf0775'
BASE = '175d71189038d6594d0427048d5b93b5496551ed6132bce2367028c3e3d12b3f'
# The two shared entry points also host the v2.x map. Every dependency
# on those pages must keep its content-addressed URL across updates.
JS = (ROOT / 'web' / 'luo-home.js').read_bytes()
CSS = (ROOT / 'web' / 'luo-home.css').read_bytes()
SCRIPT = f'_assets/{sha(JS)[:20]}-luo-home.js'
STYLE = f'_assets/{sha(CSS)[:20]}-luo-home.css'
ASSETS = {SCRIPT: JS, STYLE: CSS}
META = dict(version='luo-home-1', art_version=ART, art_full=FULL, art_small=SMALL, art_medium=MEDIUM,
            download=QUICK, primary_view='luo_south', dimensions=[1672, 941],
            approved_png_sha256=PNG, download_sha256=JPG, approved_date='2026-12-17',
            source_art='core-r29/shengshi.webp', source_sha256=BASE, research=r39.TITLE,
            scope='以 R29 为底，分区补绘两侧里坊。保留原有城门、御道、永宁寺和河岸。'
                  '街景、宅院和人物为艺术推绘，不增加定址或路水连接。')
VIEWS = (
    ('luo', '洛水北望', FULL, SMALL, 1672, 941, 960,
     '从洛水南岸北望，浮桥从右下通向城门，御道西侧是永宁寺塔，远处为宫城。',
     '自洛水南岸北望。南城门位置、浮桥两端的上岸处及里坊细节均为推绘。'),
    ('city', '全城鸟瞰', 'crossings-r39/full.webp', 'crossings-r39/pocket.webp',
     3360, 1890, 1280, '高处俯瞰盛时洛阳的里坊、道路与水系。',
     'R39 全城鸟瞰。街坊、塔身和舟桥含推绘。'),
    ('prior', '原版近景', META['source_art'], 'core-r29/shengshi-small.webp', 1672, 941, 960,
     'R29 原画，洛水浮桥、宫门前双阙和永宁寺塔。', 'R29 宫前近景。可对照两侧里坊，南城门及桥头位置为示意。'),
)


def media():
    files = {name: (SOURCE / name.split('/')[-1]).read_bytes() for name in (FULL, QUICK)}
    assert sha(files[FULL]) == PNG and sha(files[QUICK]) == JPG
    with Image.open(io.BytesIO(files[FULL])) as image:
        assert image.size == (1672, 941)
        for key, width in [(SMALL, 960), (MEDIUM, 1280)]:
            stream = io.BytesIO()
            size = width, round(image.height * width / image.width)
            image.resize(size, Image.Resampling.LANCZOS).save(stream, 'WEBP', quality=91, method=6)
            files[key] = stream.getvalue()
    files.update(ASSETS)
    files[DIR + 'art.json'] = encode(META)
    return files


def toolbar():
    buttons = []
    for key, label, full, small, w, h, sw, alt, caption in VIEWS:
        sources = SOURCES if key == 'luo' else f'./{small} {sw}w, ./{full} {w}w'
        download = QUICK if key == 'luo' else full
        active = 'true' if key == 'luo' else 'false'
        buttons.append(
            f'<button type="button" data-luo-view="{key}" aria-pressed="{active}" '
            f'data-full="./{full}" data-sources="{sources}" '
            f'data-width="{w}" data-height="{h}" data-download="./{download}" '
            f'data-alt="{escape(alt)}" data-caption="{escape(caption)}">{label}</button>')
    return ('<div class="luo-tools"><div class="luo-views" hidden role="group" aria-label="鸟瞰视角">'
            + ''.join(buttons) + '</div><div class="luo-files">'
            f'<a id="luo-open" href="./{FULL}">查看全幅</a>'
            f'<a id="luo-save" href="./{QUICK}" download="Luoyang-Study.jpg">下载 JPG</a>'
            '</div></div>')


def homepage(raw):
    # Only the hero uses the old script. Never rewrite historical maps or their artwork.
    html = raw.decode()
    script = f'<script src="./{OLD_SCRIPT}" defer></script>'
    assert html.count(script) == 1
    html = html.replace(script, f'<link rel="stylesheet" href="./{STYLE}">'
                         f'<script src="./{SCRIPT}" defer></script>')
    start = html.index('<section id="home-hero"')
    end = html.index('</figure>', start)
    hero = html[start:end]
    assert hero.count('data-home-primary-image=') == hero.count('id="swap-view"') == 1
    first = hero.index('<a href="./crossings-r39/full.webp"')
    nav = hero.index(r39.NAV)
    main = (f'<a href="./{FULL}" aria-label="打开盛时洛阳全幅图">'
            f'<img data-home-primary-image="shengshi-luoyang" src="./{FULL}" '
            f'srcset="{SOURCES}" sizes="(max-width: 1439px) 96vw, 1380px" '
            f'width="1672" height="941" alt="{VIEWS[0][-2]}" loading="eager" '
            'fetchpriority="high" decoding="async"></a>')
    hero = (hero[:first].replace('北魏洛阳全城鸟瞰', '北魏都城') + main + toolbar() + hero[nav:])
    i = hero.index('>', hero.index('<span id="view-caption"')) + 1
    hero = hero[:i] + VIEWS[0][-1] + hero[hero.index('</span>', i):]
    hero = hero.replace('<a href="./crossings-r39/full.webp">查看全幅</a>', '')
    hero = hero[:hero.index('<button type="button" id="swap-view"')] + hero.split('id="swap-view"', 1)[1].split('</button>', 1)[1]
    assert hero.count('查看全幅') == 1 and hero.count('data-luo-view=') == 3
    return (html[:start] + hero + html[end:]).encode()


def publication(prior, read):
    assert KEY not in prior and prior[r39.KEY] == r39.metadata()
    hashes = prior['files_sha256'].copy()
    assert not any(k.startswith(DIR) or k in ASSETS for k in hashes)
    assert sha(read(META['source_art'])) == BASE
    files = media()
    for k in MUTABLE:
        raw = read(k)
        assert sha(raw) == hashes[k]
        files[DIR + 'archive/' + k] = raw
        if k == 'release.json':
            record = json.loads(raw)
            assert record['homepage_art_revision'] == r39.ART and record['current_milestone'] == r39.TITLE
            record.update(homepage_primary_view=META['primary_view'], homepage_art_revision=ART,
                          homepage_primary_metadata=DIR + 'art.json', **{KEY: META})
            files[k] = encode(record)
        else:
            files[k] = homepage(raw)
    files[DIR + 'previous.json'] = encode({'inventory_sha256': sha(encode(prior))})
    hashes.update({k: sha(v) for k, v in files.items()})
    return {**prior, KEY: META, 'files_sha256': hashes}, files


def restore(info, read):
    assert info[KEY] == META
    raw = {k: read(DIR + 'archive/' + k) for k in MUTABLE}
    prior = {k: v for k, v in info.items() if k != KEY}
    sums = {k: v for k, v in info['files_sha256'].items() if not k.startswith(DIR) and k not in ASSETS}
    sums.update({k: sha(v) for k, v in raw.items()})
    prior['files_sha256'] = sums
    raw['build-info.json'] = encode(prior)
    assert sha(raw['build-info.json']) == json.loads(read(DIR + 'previous.json'))['inventory_sha256']
    return prior, lambda k: raw[k] if k in raw else read(k)


def verify(info, read):
    prior, before = restore(info, read)
    rebuilt, files = publication(prior, before)
    assert rebuilt == info
    for k, v in files.items():
        assert read(k) == v, k
    with Image.open(io.BytesIO(read(FULL))) as revised, Image.open(io.BytesIO(read(META['source_art']))) as base:
        change = ImageChops.difference(revised.convert('RGB'), base.convert('RGB'))
        for box in ((416, 176, 862, 635), (760, 477, 980, 622), (909, 565, 1154, 700),
                    (0, 709, 1672, 941), (0, 0, 1672, 180)):
            assert change.crop(box).getbbox() is None, box
        for box in ((0, 270, 335, 640), (1250, 295, 1672, 575)):
            assert change.crop(box).getbbox(), box
    return dict(version=META['version'], art=ART, png_sha256=PNG, jpg_sha256=JPG,
                prior_sha256=BASE, original_inventory_sha256=sha(encode(prior)))


if __name__ == '__main__':
    read_file = lambda k: (SITE / k).read_bytes()
    current, output = publication(json.loads(read_file('build-info.json')), read_file)
    for path, body in {**output, 'build-info.json': encode(current)}.items():
        dest = SITE / path
        dest.parent.mkdir(parents=True, exist_ok=True)
        tmp = dest.with_suffix(dest.suffix + '.tmp')
        tmp.write_bytes(body)
        tmp.replace(dest)
    print(json.dumps(verify(current, read_file), ensure_ascii=False))
