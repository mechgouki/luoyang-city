"""Compose the raised panorama and the independently projected research view."""
import csv
import io
import json
from pathlib import Path
from xml.etree import ElementTree

from PIL import Image

import core_r29 as prior
from roads_water_r23 import encode, sha

ROOT = Path(__file__).resolve().parents[1]
SRC = ROOT / 'research/high-view-r30'
SITE = ROOT / '_site'
KEY = 'high_view_r30'
FOLDER = 'high-view-r30/'
ARCHIVE = FOLDER + 'archive/'
PAGE = FOLDER + 'index.html'
FULL = FOLDER + 'shengshi.webp'
SMALL = FOLDER + 'shengshi-small.webp'
MUTABLE = (*prior.HOMES, 'release.json')
HERO = (SRC/'hero.js').read_bytes()
SCRIPT = '_assets/' + sha(HERO)[:20] + '-high-view-r30.js'
FILES = ('index.html', 'view.js', 'view.css', 'study.json', 'sections.csv',
         'shengshi.webp', 'shengshi-small.webp', 'plan.svg', 'aerial.svg')
VERSION = 'high-view-r30.1'
SOUTH = ('S26-XUAN-APP', 'S26-YONG-CROSS', 'S26-SIYI-APP')
SOUTH_LINKS = (
    ('内城纵道与宣阳门外', 'R01-P03', 'S26-XUAN-APP', '规划图与复原图分别描线。门洞及门外同期路面待核。'),
    ('洛水北岸', 'S26-XUAN-APP', 'S26-YONG-CROSS', '北岸附近有粗线遮挡。桥头与路面怎样相接仍待核。'),
    ('洛水南岸', 'S26-YONG-CROSS', 'S26-SIYI-APP', '桥南至馆里之间留空。图中分段不能确定实际登陆点。'),
)
CAPTION = ('<span id="view-caption" aria-live="polite">全城高视角。街坊密度、城墙补段与洛水两岸为艺术示意。</span>')
NAV = ('<button type="button" id="swap-view" style="cursor:pointer;font:inherit;color:#1c5748;'
       'text-decoration:underline;background:none;border:0;padding:0">看宫前近景</button>'
       '<a href="./high-view-r30/index.html">调节研究图俯角</a>')
SWAP = [
    (prior.FULL, FULL), (prior.SMALL, SMALL),
    (prior.NEW_ALT, '自南向北俯看洛水两岸与浮桥。御道穿过内城通往宫城，永宁寺居道西，城外分布街坊与农田。'),
    ('<span>' + prior.NEW_CAPTION + '</span>', CAPTION),
    (prior.EVIDENCE_LINK, NAV + prior.EVIDENCE_LINK),
    ('</head>', '<style>@media(max-width:540px){#home-hero .r28-image-links{display:grid;'
                 'grid-template-columns:repeat(3,max-content);gap:5px 18px}}</style><script src="./' + SCRIPT + '" defer></script></head>')
]


def change_home(body, reverse=False):
    for old, new in SWAP:
        a, b = (new, old) if reverse else (old, new)
        if a.encode() not in body:
            raise ValueError(a)
        body = body.replace(a.encode(), b.encode())
    return body


def strip_home(body):
    from outer_r31 import strip_home as strip_outer
    body = strip_outer(body)
    return change_home(body, True) if NAV.encode() in body else body


def revise(path, body):
    if path != 'release.json':
        return change_home(body)
    return encode({**json.loads(body), 'homepage_primary_view': 'shengshi_high_view',
                   'homepage_primary_metadata': FOLDER + 'study.json',
                   'homepage_art_revision': 'shengshi-r30.1', 'high_view_study': PAGE,
                   'current_milestone': '盛时洛阳 · 全城高视角与洛南御道校核'})


def metadata():
    return {'version': VERSION, 'art_version': 'shengshi-r30.1', 'page': PAGE,
            'art_full': FULL, 'art_small': SMALL, 'previous_art': prior.FULL,
            'new_surveyed_points': 0, 'new_inferred_links': 0}


def south_checks(segments):
    rows = []
    for title, start, end, note in SOUTH_LINKS:
        a, b = segments[start], segments[end]
        rows.append(dict(title=title, start=start, end=end,
                         first=a['world'][-1], second=b['world'][0],
                         same_frame=a['frame'] == b['frame'], note=note))
    return rows


def river_reading(segments, models):
    """Compare the independently drawn river centre with a north/south slice of Fig. 3.6."""
    cross = segments['S26-YONG-CROSS']['world']
    line = segments['SLW01']['world']
    east = (cross[0][0] + cross[-1][0]) / 2
    hits = [y1 + (east-x1) * (y2-y1) / (x2-x1)
            for (x1,y1), (x2,y2) in zip(line,line[1:]) if x1 <= east < x2]
    assert len(hits) == 1
    north, south = cross[0][1], cross[-1][1]
    fraction = (north - hits[0]) / (north - south)
    model = next(m for m in models if m['frame']['id'] == segments['S26-YONG-CROSS']['frame'])
    return dict(sample_east=east, model_north=hits[0], fraction=fraction,
                north_offset_drawing_m=north-hits[0], comparison_fit=model['fit'],
                frames=[segments[k]['frame'] for k in ('S26-YONG-CROSS','SLW01')],
                method='取图3.6渡河候选段两端横坐标均值，在该横坐标对2025年水带中线分段线性插值。'
                       '以候选段北、南端的纵坐标为0和1。只比较两图画法，受跨图套合与笔宽影响。')


def study(read):
    source = json.loads(read('roads-water-r26/study.json'))
    scene = json.loads((ROOT/'research/city-panorama-r20/scene.json').read_bytes())
    plan = json.loads((ROOT/'research/homepage-plan-r18/plan.json').read_bytes())
    assert scene['source_geometry_features'] == plan['features']
    features = [dict(id=f['id'], label=f['label'], geometry=f['geometry'])
                for f in plan['features'] if f.get('default_visible') and
                not f['id'].startswith(('geo-road-', 'geo-tongtuo-'))]
    segments = {k: v for k,v in source['segments'].items() if v['world']}
    return dict(version=VERSION, period=source['target_years'], frame=scene['frame_id'],
                source_commit=source['source_commit'], sources=[source['version'],scene['version'],plan['implementation_version']],
                features=features, meshes=scene['surface_meshes'], segments=segments,
                records={k:dict(name=v['name'], disposition=v['disposition'], missing=v['missing'])
                         for k,v in source['records'].items()},
                labels=source['labels'], checks=south_checks(segments), river=river_reading(segments, source['models']),
                junction=source['junctions']['S26-J-FLOAT'], art=metadata(),
                limits='只显示已有共同绘图坐标的笔画与点符。其他资料留在分图和原记录。示意高度使用独立绘图单位。')


def table(data):
    out = io.StringIO(newline='')
    writer = csv.writer(out)
    writer.writerow(['接口', '方向', '段号', '来源图框', '图面东坐标', '图面北坐标', '时段', '出处', '链接', '待核'])
    for pair in data['checks']:
        for key, pos, label in [('start',-1,'前段末端'),('end',0,'后段起端')]:
            item = data['segments'][pair[key]]
            writer.writerow([pair['title'], label, item['id'], item['frame'], *item['world'][pos],
                             item['period'], item['locator'], item['url'], pair['note']])
    return out.getvalue().encode('utf-8-sig')


def restore(info, read):
    from outer_r31 import restore as restore_outer
    info, read = restore_outer(info, read)
    if KEY not in info:
        return info, read
    old = {p: read(ARCHIVE+p) for p in (*MUTABLE,'build-info.json')}
    previous = json.loads(old['build-info.json'])
    assert prior.KEY in previous and KEY not in previous
    for p in MUTABLE:
        assert sha(old[p]) == previous['files_sha256'][p]
        assert revise(p,old[p]) == read(p)
    paths = [SCRIPT] + [FOLDER+n for n in FILES] + [ARCHIVE+n for n in old] + list(MUTABLE)
    hashes = {**previous['files_sha256'], **{p:sha(read(p)) for p in paths}}
    assert info == {**previous, KEY:metadata(), 'files_sha256':hashes}
    return previous, lambda p:old[p] if p in old else read(p)


def verify(info,read):
    old, _ = restore(info,read)
    assert old['source_commit'] == info['source_commit']
    data = study(read)
    assert json.loads(read(FOLDER+'study.json')) == data
    assert table(data) == read(FOLDER+'sections.csv')
    assert data['source_commit'] == info['source_commit']
    assert [pair['same_frame'] for pair in data['checks']] == [False,True,True]
    assert all(pair['first'] != pair['second'] for pair in data['checks'])
    assert len(data['segments']) == 197 and len(data['records']) == 115
    assert 0 < data['river']['fraction'] < .5
    for path in ('plan.svg','aerial.svg'):
        root = ElementTree.fromstring(read(FOLDER+path))
        assert {n.get('data-id') for n in root.iter() if n.get('data-id')} == set(data['segments'])
    assert read(SCRIPT) == HERO
    assert read(FULL) == (SRC/'shengshi.webp').read_bytes()
    for path, dimensions in [(FULL,(1672,941)), (SMALL,(960,540))]:
        with Image.open(io.BytesIO(read(path))) as im:
            im.load()
            assert im.size == dimensions
    return {**metadata(), 'status':'passed', 'segments':len(data['segments']),
            'meshes':len(data['meshes']), 'checks':len(data['checks'])}


def build():
    from high_view_r30_maps import plate
    def read(path):
        return (SITE/path).read_bytes()
    info = json.loads(read('build-info.json'))
    assert prior.KEY in info and KEY not in info
    data = study(read)
    files = {FOLDER+n:(SRC/n).read_bytes() for n in ('index.html','view.css','view.js','shengshi.webp')}
    with Image.open(SRC/'shengshi.webp') as full:
        out = io.BytesIO()
        full.resize((960,540),Image.Resampling.LANCZOS).save(out,'WEBP',quality=89)
    files[SMALL] = out.getvalue()
    files[FOLDER+'study.json'] = encode(data)
    files[FOLDER+'sections.csv'] = table(data)
    files[FOLDER+'plan.svg'] = plate(data,90)
    files[FOLDER+'aerial.svg'] = plate(data,60)
    assert set(files) == {FOLDER+n for n in FILES}
    files[SCRIPT] = HERO
    for p in (*MUTABLE,'build-info.json'):
        files[ARCHIVE+p] = read(p)
    for p in MUTABLE:
        files[p] = revise(p,read(p))
    for p,body in files.items():
        (SITE/p).parent.mkdir(exist_ok=True,parents=True)
        (SITE/p).write_bytes(body)
        info['files_sha256'][p] = sha(body)
    info[KEY] = metadata()
    (SITE/'build-info.json').write_bytes(encode(info))
    print(json.dumps(verify(info,read),ensure_ascii=False))


if __name__ == '__main__':
    build()
