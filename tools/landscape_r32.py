"""Build and replay the landscape review without changing a single inherited vertex."""
import csv
import io
import json
import math
import random
from pathlib import Path
from xml.etree import ElementTree as ET

from roads_water_r23 import encode, sha

ROOT = Path(__file__).resolve().parents[1]
SRC = ROOT / 'research/landscape-r32'
SITE = ROOT / '_site'
KEY = 'landscape_r32'
FOLDER = 'landscape-r32/'
ARCHIVE = FOLDER + 'archive/'
PAGE = FOLDER + 'index.html'
MUTABLE = ('index.html', 'v3.0-dual.html', 'release.json')
STATIC = ('index.html', 'review.js', 'review.css', 'palace.webp', 'temple.webp', 'blender-prompt.txt')
NAV = '<a href="./landscape-r32/index.html">景观评审</a>'.encode()
AFTER = '<a href="./outer-r31/index.html">东西郭与水道</a>'.encode()
VIEWS = ('city', 'palace', 'gate', 'temple')
PLATES = ['city', 'districts'] + [k+s for k in VIEWS[1:] for s in ('', '-plan')]
FILES = (*STATIC, 'study.json', 'register.csv', 'placements.csv', *(n+'.svg' for n in PLATES))
YN = 'r11-yongning-YN11-'
CH = 'r11-changhe-gate-'


def rect(x, y, w, h, a=0):
    u, v = math.cos(a), math.sin(a)
    return [[round(x+i*w*u-j*h*v, 4), round(y+i*w*v+j*h*u, 4)]
            for i, j in [(-.5, -.5), (.5, -.5), (.5, .5), (-.5, .5)]]


def temple(x, y):
    return [round(138.4+.9934*x+.114*y, 4), round(-1595.3-.114*x+.9934*y, 4)]


def bounds(points, r=0):
    x, y = zip(*points)
    return min(x)-r, min(y)-r, max(x)+r, max(y)+r


def overlap(b, c):
    return b[2] >= c[0] and b[3] >= c[1] and c[2] >= b[0] and c[3] >= b[1]


def pointdist(p, a, b):
    u, v = b[0]-a[0], b[1]-a[1]
    t = max(0, min(1, ((p[0]-a[0])*u+(p[1]-a[1])*v)/(u*u+v*v or 1)))
    return math.hypot(p[0]-a[0]-u*t, p[1]-a[1]-v*t)


def inside(p, ring):
    x, y = p
    return sum((a[1]>y) != (b[1]>y) and x < a[0]+(b[0]-a[0])*(y-a[1])/(b[1]-a[1])
               for a, b in zip(ring, ring[1:])) % 2 == 1


def hit(poly, path, buffer, closed):
    def side(a, b, c):
        return (b[1]-a[1])*(c[0]-a[0])-(b[0]-a[0])*(c[1]-a[1])
    ring = poly+[poly[0]]
    if inside(path[0], ring) or closed and inside(poly[0], path):
        return True
    for a, b in zip(ring, ring[1:]):
        for c, d in zip(path, path[1:] or path):
            if (side(a, b, c)*side(a, b, d) < 0 and side(c, d, a)*side(c, d, b) < 0 or
                    min(pointdist(a, c, d), pointdist(b, c, d),
                        pointdist(c, a, b), pointdist(d, a, b)) <= buffer):
                return True
    return False


def protection(scene):
    rows = []

    def add(k, name, pts, r, kind, closed=False, stage=''):
        rows.append(dict(id=k, label=name, path=pts, clearance=r, kind=kind, closed=closed, stage=stage))

    for k, s in scene['segments'].items():
        r = 33 if k.startswith('R01-') else 18 if k.startswith('R02-') else 6
        add(k, s['name'], s['world'], r, s['domain'], stage=s['stage'])
    for f in scene['features']:
        k, g = f['id'], f['geometry']
        pts = g['coordinates']
        if g['type'] == 'Point':
            pts = [pts]
        parts = pts if g['type'] in ('Polygon', 'MultiLineString') else [pts]
        for i, path in enumerate(parts):
            code = k if len(parts) == 1 else k+'-'+str(i+1)
            add(code, f['label'], path, 3 if k.startswith(YN) else 5,
                'scale' if 'scale' in k else 'site', g['type'] == 'Polygon')
    for name, label, xy in [
            ('axis', '宫内门殿之间', rect(510, -548, 88, 635, -.02)),
            ('apron', '阊阖门前断口与两阙', rect(500, -898, 159, 152)),
            ('street', '御道两侧留空', rect(494, -1375, 105, 900, -.02)),
            ('path', '寺院南北通道', [temple(*p) for p in rect(0, -10, 26, 228)]),
            ('west-east', '寺内东西向避让', [temple(*p) for p in rect(-4, -4, 220, 34)]),
            ('temple-yard', '佛殿前后', [temple(*p) for p in rect(0, 85, 72, 68)])]:
        add('keep-'+name, label, xy+[xy[0]], 0, 'reserve', True)
    return rows


def collision(poly, index):
    bbox = bounds(poly)
    return next((name for zone, path, r, closed, name in index
                 if overlap(bbox, zone) and hit(poly, path, r, closed)), None)


def make_index(rows):
    return [(bounds(s['path'], s['clearance']), s['path'], s['clearance'], s['closed'], s['id'])
            for s in rows]


def samples(guards):
    index = make_index(guards)
    shapes = []
    rng = random.Random(516528)

    def place(group, kind, x, y, w, h, angle=0, z=0):
        if group.startswith('T'):
            x, y = temple(x, y)
            angle -= .1143
        poly = rect(x, y, w, h, angle)
        if collision(poly, index):
            return False
        code = group+'-%03d' % (len(shapes)+1)
        layer = 'mass' if group=='P-HALL' else {'roof':'annex', 'herb':'low', 'bamboo':'low'}.get(kind, 'tree')
        grade = 'B' if group == 'P-HALL' else 'D'
        shapes.append(dict(id=code, group=group, kind=kind, layer=layer, grade=grade,
                           x=round(x, 4), y=round(y, 4), w=round(w, 3), h=round(h, 3),
                           angle=round(angle, 5), z=round(z, 2), footprint=poly))
        index.append((bounds(poly, .5), poly+[poly[0]], .5, True, code))
        return True

    layouts = {
        'P-HALL': [(412,-287,57,33),(615,-293,56,34)],
        'P-W': [(400,-419,56,15),(377,-454,13,39),(426,-450,13,33),(391,-573,55,17),
                (410,-609,15,33),(403,-714,51,14),(382,-741,14,29)],
        'P-E': [(607,-408,64,18),(637,-449,16,52),(581,-437,14,35),
                (601,-555,67,16),(627,-587,15,42),(575,-587,13,33),
                (777,-344,55,18),(753,-369,13,22),(854,-368,45,14),
                (786,-599,71,18),(757,-641,15,46),(812,-632,16,28),
                (881,-605,16,48),(835,-728,62,15),(757,-814,54,17),(841,-822,47,15)],
        'G-W': [(326,-971,51,13),(305,-1004,13,39),(351,-996,12,26),(400,-995,32,13),
                (402,-1074,47,12),(333,-1061,40,14),(301,-814,37,13),(289,-785,12,32)],
        'G-E': [(614,-976,54,14),(593,-1011,14,39),(636,-1003,12,28),
                (744,-1000,49,14),(762,-1035,14,38),(686,-1090,34,12),(810,-951,42,15)],
        'T-W': [(-78,138,44,10),(-96,110,9,38),(-57,123,9,16),(-82,59,33,10),
                (-94,38,9,25),(-80,-59,38,10),(-94,-84,10,25),(-55,-92,22,9)],
        'T-E': [(67,144,37,10),(83,114,9,34),(72,54,32,10),(83,34,9,20),
                (77,-60,29,9),(85,-88,9,26),(49,-96,23,10)]
    }
    for group, items in layouts.items():
        for x, y, w, h in items:
            ok = place(group, 'roof', x, y, w, h, 0 if group.startswith('T') else -.02,
                       13 if group=='P-HALL' else min(8, min(w, h)*.54))
            if not ok:
                raise ValueError(f'blocked {group} {x} {y}')
    # Draw within an explicitly selected set of study patches. Only safe footprints survive.
    patches = {
        'P-GROVE':[(409,-355,109,58),(375,-494,74,76),(417,-650,72,49),
                   (598,-356,117,43),(605,-503,102,63),(799,-467,176,130),
                   (875,-268,126,93),(815,-543,174,69),(899,-687,91,119),(639,-718,74,65),
                   (430,-814,70,48),(592,-814,78,53),(718,-815,43,58),(864,-816,130,58)],
        'G-YARD':[(301,-864,45,39),(371,-962,133,34),(336,-1021,107,70),(412,-1021,53,57),
                  (619,-954,114,33),(678,-1029,113,79),(782,-958,120,62)],
        'T-EAVES':[(-66,102,54,45),(61,100,43,63),(-58,148,48,26),(22,142,70,28),
                   (-78,42,39,38),(72,40,29,37),(-77,-43,39,26),(73,-41,37,25),
                   (-57,-75,49,33),(49,-78,43,21),(-81,-102,37,17),(60,-106,37,18)],
        'T-STEP': [(-40,99,18,48),(40,97,17,46),(-27,64,34,23),(31,65,29,22),
                   (-58,12,22,90),(59,5,21,107),(-31,-74,21,48),(26,-74,22,39),
                   (-68,75,30,14),(67,69,41,13),(-69,-104,49,16),(63,-108,43,15)]
    }
    for group, boxes in patches.items():
        for x, y, w, h in boxes:
            for i in range(55):
                if group=='T-STEP':
                    kind = 'bamboo' if i%3==0 else 'herb'
                    r = rng.uniform(1.5, 3.7)
                else:
                    kind = 'pine' if rng.random() < (.53 if group=='T-EAVES' else .18) else 'broad'
                    r = rng.uniform(3.1, 6.6) * (1.55 if group=='P-GROVE' else 1)
                height = r*dict(bamboo=1.5, herb=.22, pine=2.5, broad=1.65)[kind]
                place(group, kind, x+rng.uniform(-w/2,w/2), y+rng.uniform(-h/2,h/2), r*2, r*2, 0, height)
    return shapes


def study(read):
    scene = json.loads(read('high-view-r30/study.json'))
    prev = json.loads(read('outer-r31/study.json'))
    assert scene['source_commit'] == prev['source_commit']
    src = json.loads(read('core-r29/audit.json'))
    sources = src['sources']
    sources.update(R31=['R31 东西郭与水道，候选地点与缺口', '../outer-r31/index.html'],
                   R26=['R26 道路、水系与连接记录', '../luoyang-roads-water-r26.html'])
    design = json.loads((SRC/'design.json').read_bytes())
    guards = protection(scene)
    return {**design, 'source_commit':scene['source_commit'], 'frame':scene['frame'],
            'sources':sources, 'guards':guards, 'placements':samples(guards),
            'limits':'所有新增配置都用绘图单位。避让值仅约束本版美术试排，不换算古代道路宽度或建筑尺度。',
            'heights':{k:round(max(v[2] for m in scene['meshes'] if m['geometry_id']==k
                               for v in m['world_vertices']), 2)
                       for k in sorted({m['geometry_id'] for m in scene['meshes']})},
            'missing':[p['label'] for p in prev['places'].values() if not p['point']]}



def csv_bytes(rows):
    out = io.StringIO(newline='')
    csv.writer(out).writerows(rows)
    return out.getvalue().encode('utf-8-sig')


def tables(data):
    ledger = [['编号', '分区', '校核项', '依据等级', '范围与待核', '评审问题', '来源']]
    for key, area, label, grade, limit, check, *refs in data['ledger']:
        ledger.append([key, data['areas'][area][0], label, grade, limit, check,
                       ' | '.join(' '.join(data['sources'][ref]) for ref in refs)])
    work = [['试排编号', '组别', '类别', '图层', '依据', '图面东', '图面北', '宽', '深', '示意高度',
             '朝向弧度', '外接框', '解释']]
    for p in data['placements']:
        work.append([p[c] for c in ('id','group','kind','layer','grade','x','y','w','h','z','angle')] +
                    [json.dumps(p['footprint']), '美术试排，非古址或实测株位'])
    return {'register.csv':csv_bytes(ledger), 'placements.csv':csv_bytes(work)}


def metadata():
    return dict(version='landscape-r32.2', research='核心区景观底稿 1.0', page=PAGE,
                phase='review', homepage_art='shengshi-r30.1', new_historical_points=0,
                new_verified_streets=0, new_shorelines=0)


def strip_home(body):
    from plan_r33 import strip_home as strip_plan
    return strip_plan(body).replace(NAV, b'')


def revise(path, body):
    if path == 'release.json':
        return encode({**json.loads(body), KEY:metadata(),
                       'current_milestone':'盛时洛阳 · 保护底图、宫城与永宁寺景观评审'})
    assert body.count(AFTER)==1 and NAV not in body
    return body.replace(AFTER,AFTER+NAV)


def restore(info, read):
    from plan_r33 import restore as restore_plan
    info, read = restore_plan(info, read)
    if KEY not in info:
        return info, read
    old = {p:read(ARCHIVE+p) for p in (*MUTABLE, 'build-info.json')}
    previous = json.loads(old['build-info.json'])
    assert 'outer_r31' in previous and KEY not in previous
    for p in MUTABLE:
        assert sha(old[p]) == previous['files_sha256'][p]
        assert revise(p,old[p]) == read(p)
    paths = [FOLDER+n for n in FILES]+[ARCHIVE+n for n in old]+list(MUTABLE)
    hashes = {**previous['files_sha256'], **{p:sha(read(p)) for p in paths}}
    assert info == {**previous, KEY:metadata(), 'files_sha256':hashes}
    return previous, lambda p:old[p] if p in old else read(p)


def verify(info, read):
    from PIL import Image
    from landscape_r32_draw import plate
    from plan_r33 import restore as restore_plan
    info, read = restore_plan(info, read)
    old, _ = restore(info,read)
    data = study(read)
    assert data == json.loads(read(FOLDER+'study.json'))
    assert data['source_commit'] == info['source_commit'] == old['source_commit']
    assert len(data['missing'])==13 and len(data['ledger'])==12
    index = make_index(data['guards'])
    for p in data['placements']:
        assert not collision(p['footprint'], index), p['id']
        assert p['grade']=='D' or p['group']=='P-HALL'
    for filename, body in tables(data).items():
        assert read(FOLDER+filename)==body
    for filename in STATIC:
        assert read(FOLDER+filename)==(SRC/filename).read_bytes()
    for area in ('palace','temple'):
        with Image.open(io.BytesIO(read(FOLDER+area+'.webp'))) as im:
            im.load()
            assert im.width>=1300 and im.height>=1000
    for view in PLATES:
        body=read(FOLDER+view+'.svg')
        assert body==plate(data,view)
        el=ET.fromstring(body)
        if view=='city':
            keys={e.get('data-key') for e in el.iter()}
            assert set(json.loads(read('high-view-r30/study.json'))['segments'])<=keys
        if view=='temple':
            tower = next(e for e in el.iter() if e.get('data-key')==YN+'TOWER-PLINTH' and e.get('data-layer')=='mass')
            assert [e.get('data-storey') for e in tower if e.get('data-storey')]==list('123456789')
            assert not any(e.get('data-key')==YN+'GATE-E-MARK' and e.get('data-layer')=='mass' for e in el.iter())
    return {**metadata(), 'status':'passed', 'protected_features':len(data['guards']),
            'placements':len(data['placements']), 'plates':len(PLATES), 'blocked_overlaps':0}


def build():
    from landscape_r32_draw import plate

    def read(k):
        return (SITE/k).read_bytes()
    info = json.loads(read('build-info.json'))
    assert 'outer_r31' in info and KEY not in info
    data=study(read)
    outputs={n:(SRC/n).read_bytes() for n in STATIC}
    outputs.update(tables(data))
    outputs['study.json']=encode(data)
    for view in PLATES:
        outputs[view+'.svg']=plate(data,view)
    assert set(outputs)==set(FILES)
    files={FOLDER+n:body for n,body in outputs.items()}
    for p in (*MUTABLE,'build-info.json'):
        files[ARCHIVE+p]=read(p)
    for p in MUTABLE:
        files[p]=revise(p,read(p))
    for p,body in files.items():
        (SITE/p).parent.mkdir(exist_ok=True,parents=True)
        (SITE/p).write_bytes(body)
        info['files_sha256'][p]=sha(body)
    info[KEY]=metadata()
    (SITE/'build-info.json').write_bytes(encode(info))
    print(json.dumps(verify(info,read),ensure_ascii=False))


if __name__=='__main__':
    build()
