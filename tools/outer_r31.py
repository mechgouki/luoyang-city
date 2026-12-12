"""R31. Compare ink in its own source frame before using the city display."""
import csv
import io
import json
from collections import defaultdict
from pathlib import Path

from roads_water_r23 import encode, sha

ROOT = Path(__file__).resolve().parents[1]
SRC = ROOT / 'research/outer-r31'
SITE = ROOT / '_site'
KEY = 'outer_r31'
FOLDER = 'outer-r31/'
ARCHIVE = FOLDER + 'archive/'
PAGE = FOLDER + 'index.html'
MUTABLE = ('index.html', 'v3.0-dual.html', 'release.json')
STATIC = ('index.html', 'atlas.js', 'style.css', 'plan.html')
FILES = (*STATIC, 'study.json', 'ends.csv', 'crossings.csv', 'places.csv')
NAV = '<a href="./outer-r31/index.html">东西郭与水道</a>'.encode()
AFTER = '<a href="./core-r29/index.html">核心区空间校核</a>'.encode()
ROADS = ['O%02d' % i for i in range(1, 12)]
AREAS = ('R02', 'R04', 'R05', 'R09')
JUNCTIONS = ('JW26-BC', 'JW26-HC', 'JW26-QL', 'S26-J-PAIR', 'S26-J-JIAN',
             'S26-J-MASHI', 'S26-J-QILI', 'S26-J-CHANG', 'J26-BAIMA-SOUTH',
             'S26-J-NINE', 'JW26-WH')
# Each row asks about two visible ends and ONE existing road. No link is created.
PAIRS = [
    ('建春门外 · 阳渠', 'LR07a', 'LW09', 'LW10'),
    ('建春门 · 东壕北端', 'LR07a', 'LW08', 'LW12a'),
    ('东阳门 · 东壕', 'LR08', 'LW12a', 'LW12b'),
    ('青阳门 · 东壕与宅名遮叠', 'LR09', 'LW12b', 'LW12c'),
    ('承明门 · 西壕', 'LR04', 'LW11a', 'LW11b'),
    ('阊阖门 · 西壕', 'LR03', 'LW11b', 'LW11c'),
    ('西阳门 · 西壕', 'LR02', 'LW11c', 'LW11d'),
    ('西明门 · 西壕', 'LR01', 'LW11e', 'LW11f'),
    ('大夏门 · 北侧水道', 'LR05a', 'LW06', 'LW07'),
    ('广莫门 · 北侧水道', 'LR06a', 'LW07', 'LW08'),
    ('西郭中门 · 长分沟', 'LR02', 'LW01', 'LW02'),
    ('西郭南门 · 长分沟', 'LR01', 'LW02', 'LW03'),
]


def pick(obj, fields):
    return {k: obj[k] for k in fields.split() if k in obj}


def offset(point, road):
    """Orthogonal foot on a finite stroke, in the original raster, y down."""
    options = []
    for a, b in zip(road, road[1:]):
        x, y = point[0]-a[0], point[1]-a[1]
        u, v = b[0]-a[0], b[1]-a[1]
        if u or v:
            t = (x*u+y*v)/(u*u+v*v)
            h = min(1, max(0, t))
            options.append(((x-u*h)**2+(y-v*h)**2, u*y-v*x, 0 <= t <= 1))
    distance2, side, inside = min(options, key=lambda opt: opt[0])
    return dict(px=round(distance2**.5, 2), side=(side > 0)-(side < 0), inside=inside)


def intersects(a, b, c, d):
    def orient(p, q, r):
        return (q[0]-p[0])*(r[1]-p[1])-(q[1]-p[1])*(r[0]-p[0])
    return (all(max(min(a[i], b[i]), min(c[i], d[i])) <=
                min(max(a[i], b[i]), max(c[i], d[i])) for i in (0, 1))
            and orient(a, b, c)*orient(a, b, d) <= 0
            and orient(c, d, a)*orient(c, d, b) <= 0)


def audit(segments, ids):
    def edges(key):
        raw = segments[key]['raw']
        return zip(raw, raw[1:])
    tests, rows = [], []
    for road in ids:
        for key, water in segments.items():
            if water['domain'] != 'water' or water['frame'] != segments[road]['frame'] or len(water['raw']) < 2:
                continue
            hit = any(intersects(a, b, c, d) for a, b in edges(road) for c, d in edges(key))
            tests.append(dict(road=road, water=key, frame=water['frame'], touch=hit))
    for label, road, left, right in PAIRS:
        frame = segments[road]['frame']
        assert all(segments[k]['frame'] == frame for k in (left, right))
        a, b = segments[left]['raw'][-1], segments[right]['raw'][0]
        x, y = [offset(p, segments[road]['raw']) for p in (a, b)]
        status = ('投影超出可见路段' if not x['inside'] or not y['inside'] else
                  '分居路笔两侧' if x['side']*y['side'] < 0 else '未能分列两侧')
        rows.append(dict(label=label, road=road, left=left, right=right, frame=frame,
                         ends=[a, b], offsets=[x, y], status=status))
    return tests, rows


def collect_places(plan):
    features = {f['component_id']: f for f in plan['features'] if f['layer'] == 'candidate'}
    labels = {o['id']: o['label'] for o in plan['objects']}
    rows = {}
    for obj in plan['objects']:
        key = obj['id']
        if not set(AREAS).intersection(obj['region_ids']):
            continue
        if obj['kind'] not in ('ward', 'temple', 'market') and not key.startswith('group-market-'):
            continue
        item = pick(obj, 'id label kind entity_ids region_ids phase_states phase_notes limits unplaced_reason member_of')
        f = features.get(key)
        item['point'] = f['geometry']['coordinates'] if f else None
        item['source_refs'] = obj['source_refs']
        item['relations'] = []
        for c in plan['constraints']:
            if key not in (c['from_object_id'], c['to_object_id']):
                continue
            rel = pick(c, 'id type label status uncertainty from_object_id to_object_id source_refs')
            rel['pair'] = [labels.get(c[name+'_object_id'], '关系组') for name in ('from', 'to')]
            item['relations'].append(rel)
        rows[key] = item
    return rows


def study(read):
    data = json.loads(read('roads-water-r26/study.json'))
    plan = json.loads((ROOT/'research/homepage-plan-r18/plan.json').read_bytes())
    roads = {k: data['records'][k]['common_segments'] for k in ROADS}
    ids = [sid for items in roads.values() for sid in items]
    groups = dict(east=[], pond=[], west=[], water=[], context=[], canal=[])
    segments = {}
    nodes = defaultdict(list)
    for k, s in data['segments'].items():
        frame = s['frame']
        if frame in ('HUANG2026-F4', 'R24-HUANG2026-F4'):
            groups['east'].append(k)
        elif frame == 'R24-HUANG-2026-FIG4' and (k.startswith(('R24-O07-', 'R24-O08-')) or k in ('R24-W06-1', 'R24-W06-2')):
            groups['east'].append(k)
        elif k.startswith(('R24-WH24-04-', 'S26-H2-')):
            groups['canal'].append(k)
        elif frame == 'SHIOZAWA2012-F7':
            groups['pond'].append(k)
            for i, xy in enumerate(s['raw']):
                nodes[tuple(xy)].append([k, i])
        elif frame == 'R24-BAIMA-2024-RELATIONS':
            groups['west'].append(k)
        elif s['domain'] == 'water' and s['world']:
            groups['water'].append(k)
        elif k in ('LR12', 'LR13', 'LR16', 'LR17'):
            groups['context'].append(k)
        elif k not in ids:
            continue
        segments[k] = pick(s, 'id name raw world domain frame records source url locator period limits start end role stage')
    readings = json.loads((SRC/'readings.json').read_bytes())
    fig = readings['figure']
    for suffix, name, raw in fig['edges']:
        k = 'H4-R31-' + suffix
        groups['east'].append(k)
        segments[k] = dict(id=k, name='马市纵道 · '+name, raw=raw, world=None, domain='local',
                           frame='HUANG2026-F4', period='今人对汉魏洛阳的图解，未独立断代。',
                           url=fig['url'], locator=fig['locator'], limits=fig['method'])
    shared = [dict(xy=list(xy), vertices=vs) for xy, vs in nodes.items() if len({v[0] for v in vs}) > 1]
    tests, rows = audit(segments, ids)
    records = {k: pick(data['records'][k], 'id name result missing limits source_url locator period')
               for k in ROADS + ['W06', 'W30', 'W31', 'B01', 'B02', 'B03', 'B05']}
    junctions = {k: pick(data['junctions'][k], 'id name status description limits source_url period locator')
                 for k in JUNCTIONS}
    return dict(version='outer-r31.1', source_commit=data['source_commit'], roads=roads, segments=segments,
                groups=groups, shared=shared, tests=tests, gaps=rows, records=records, junctions=junctions,
                places=collect_places(plan), readings=readings, sources=['roads-water-r26/study.json', 'research/homepage-plan-r18/plan.json'],
                limits='同图笔画相交与否只反映描线。地方图不套入全城。候选点不表示实测位置、范围或同期存在。')


def csvfile(rows):
    out = io.StringIO(newline='')
    csv.writer(out).writerows(rows)
    return out.getvalue().encode('utf-8-sig')


def tables(d):
    ends = [['道路', '段号', '端', '名称', '来源图框', '原图X', '原图Y', '图面东', '图面北', '时段', '出处', '链接', '待核']]
    for road, ids in d['roads'].items():
        for sid in ids:
            s = d['segments'][sid]
            for i, label in ((0, 'start'), (-1, 'end')):
                ends.append([road, sid, '起' if i == 0 else '止', s[label], s['frame'], *s['raw'][i],
                             *s['world'][i], s['period'], s['locator'], s['url'], d['records'][road]['missing']])
    gaps = [['同图比较', '路笔', '水笔末端', '水笔起端', '前端距路笔px', '后端距路笔px', '图面结果', '限制', '图框', '图源']]
    for g in d['gaps']:
        gaps.append([g['label'], g['road'], g['left'], g['right'], *(o['px'] for o in g['offsets']),
                     g['status'], '不连线，不据此定桥位', g['frame'], d['segments'][g['road']]['url']])
    places = [['对象', '名称', '类别', '分区', '表达', '年代状态', '关联编号', '未定位原因', '依据']]
    for k, p in d['places'].items():
        places.append([k, p['label'], p['kind'], '/'.join(p['region_ids']),
                       ('组内不排序' if p['kind'] == 'directional_group' else '候选点') if p['point'] else '只记录',
                       '/'.join(p['phase_states']), '/'.join(r['id'] for r in p['relations']),
                       p['unplaced_reason'], ' '.join(ref.get('url') or ref['id'] for ref in p['source_refs'])])
    return {'ends.csv': csvfile(ends), 'crossings.csv': csvfile(gaps), 'places.csv': csvfile(places)}


def metadata():
    return dict(version='outer-r31.1', research='郭道与水系同图校核 1.0', page=PAGE,
                plan=FOLDER+'plan.html', art_version='shengshi-r30.1',
                new_surveyed_points=0, new_bridges=0, new_shorelines=0)


def strip_home(body):
    from landscape_r32 import strip_home as strip_landscape
    return strip_landscape(body).replace(NAV, b'')


def revise(path, body):
    if path == 'release.json':
        return encode({**json.loads(body), KEY: metadata(),
                       'current_milestone': '盛时洛阳 · 东西郭、城东水道与街坊'})
    assert body.count(AFTER) == 1 and NAV not in body
    return body.replace(AFTER, AFTER + NAV)


def restore(info, read):
    from landscape_r32 import restore as restore_landscape
    info, read = restore_landscape(info, read)
    if KEY not in info:
        return info, read
    old = {p: read(ARCHIVE+p) for p in (*MUTABLE, 'build-info.json')}
    previous = json.loads(old['build-info.json'])
    assert 'high_view_r30' in previous and KEY not in previous
    for p in MUTABLE:
        assert sha(old[p]) == previous['files_sha256'][p]
        assert revise(p, old[p]) == read(p)
    paths = [FOLDER+n for n in FILES] + [ARCHIVE+n for n in old] + list(MUTABLE)
    hashes = {**previous['files_sha256'], **{p: sha(read(p)) for p in paths}}
    assert info == {**previous, KEY: metadata(), 'files_sha256': hashes}
    return previous, lambda p: old[p] if p in old else read(p)


def verify(info, read):
    old, _ = restore(info, read)
    d = study(read)
    assert d['source_commit'] == old['source_commit'] == info['source_commit']
    assert d == json.loads(read(FOLDER+'study.json'))
    for k, body in tables(d).items():
        assert body == read(FOLDER+k)
    for name in STATIC:
        assert (SRC/name).read_bytes() == read(FOLDER+name)
    assert sum(map(len, d['roads'].values())) == 33 and len(d['roads']) == 11
    assert len(d['tests']) == 266 and not any(t['touch'] for t in d['tests'])
    assert len(d['gaps']) == 12 and sum(g['status'] == '分居路笔两侧' for g in d['gaps']) == 10
    assert [len(d['groups'][k]) for k in ('east', 'pond', 'west')] == [30, 12, 6]
    assert len(d['shared']) == 7
    assert len(d['places']) == 49 and sum(p['point'] is None for p in d['places'].values()) == 13
    return {**metadata(), 'status': 'passed', 'roads': 11, 'ends': 66, 'pairs': len(d['tests']),
            'gaps': 12, 'places': 49, 'unplaced': 13, 'bank_vertices': 7}


def build():
    def read(p):
        return (SITE/p).read_bytes()
    info = json.loads(read('build-info.json'))
    assert 'high_view_r30' in info and KEY not in info
    d = study(read)
    outputs = {n: (SRC/n).read_bytes() for n in STATIC}
    outputs.update(tables(d))
    outputs['study.json'] = encode(d)
    assert set(outputs) == set(FILES)
    files = {FOLDER+k: v for k, v in outputs.items()}
    for p in (*MUTABLE, 'build-info.json'):
        files[ARCHIVE+p] = read(p)
    for p in MUTABLE:
        files[p] = revise(p, read(p))
    for p, data in files.items():
        (SITE/p).parent.mkdir(exist_ok=True, parents=True)
        (SITE/p).write_bytes(data)
        info['files_sha256'][p] = sha(data)
    info[KEY] = metadata()
    (SITE/'build-info.json').write_bytes(encode(info))
    print(json.dumps(verify(info, read), ensure_ascii=False))


if __name__ == '__main__':
    build()
