"""R39. Verify finite map geometry, publish an annotated sheet and lossless JPEG delta."""
import csv
import io
import json
import math
from zipfile import ZipFile

from PIL import Image, ImageChops

from r339_data import ROOT, SITE, encode, sha
from plan_r339 import MUTABLE
import route_r38 as prev
from sheet_r39 import plate, xy

KEY = 'crossings_r39'
FOLDER = 'crossings-r39/'
SRC = ROOT / 'research' / 'crossings-r39'
TITLE = '北魏洛阳 · 盛时洛阳路水合图 R39'
BASE = '7c84c60b6f2738d277ea23498f6bc7ebe567dbb1'
MASTER = '31ccc42e5d0d068e70be282f8f43a8a9f7dcd6f888851e21a470e6d46af1834d'
ART = 'shengshi-r39.1'
STATIC = ['index.html', 'reader.js', 'style.css', 'full.webp', 'pocket.webp']
NAV = ('<nav class="main39" aria-label="盛时洛阳 R39">'
       '<a href="./crossings-r39/index.html">R39　路水合图</a>'
       '<a href="./crossings-r39/index.html#compare">八处精绘对照</a></nav>')
STYLE = '''<style>
#home-hero .main39{display:flex;gap:7px;margin:12px auto 0;padding:0;width:min(100%,800px)}
#home-hero .main39 a{flex:1;line-height:46px;color:#fffaeb;background:#933e28;font-size:16px;
font-weight:600;text-align:center;border-radius:4px;display:block;text-decoration:none}
#home-hero .main39 a+a{background:#234940}
#home-hero .main39 a:hover,#home-hero .main39 a:focus-visible{background:#583922}
#home-hero .main39+.route38{margin-top:7px}
#home-hero .main39+.route38 a{background:#eee9db;color:#234940}
#home-hero .main39+.route38 a:hover,#home-hero .main39+.route38 a:focus-visible{background:#dad4c5}
</style>'''


def local(file):
    return json.loads((SRC / (file+'.json')).read_bytes())


def metadata():
    return dict(version='crossings-r39.1', research=TITLE, stages=[f'R39.{i}' for i in range(1, 8)],
                period=[516, 528], input_commit=BASE, art_version=ART, art_full=FOLDER+'full.webp',
                art_small=FOLDER+'pocket.webp', page=FOLDER+'index.html', register=FOLDER+'register.json',
                sheet=FOLDER+'sheet.svg', master_sha256=MASTER, dimensions=[15360, 8640],
                retained_controls=28, retained_ends=48, reviewed_pairs=24, direction_only=['xuan-corridor'],
                groups=[5, 4, 6, 5, 4], zone_count=8, edited_tiles=22, reused_whole=68, catalogue=prev.CLASS,
                new_field_points=0, new_gate_coordinates=0, new_crossings=0, new_water_links=0)


def homepage(raw):
    for a, b in (
        ('./route-r38/full.webp', './crossings-r39/full.webp'),
        ('./route-r38/pocket.webp', './crossings-r39/pocket.webp'),
        ('./crossings-r39/pocket.webp 960w, ./crossings-r39/full.webp 1920w',
         './crossings-r39/pocket.webp 1280w, ./crossings-r39/full.webp 3360w'),
        (prev.EDITS[2][1], 'R39 盛时洛阳。由洛水北望，合读街道与水系。街坊、塔身和舟桥含推绘。'),
        (prev.NAV, NAV+prev.NAV), ('</head>', STYLE+'</head>')):
        assert a.encode() in raw, a
        raw = raw.replace(a.encode(), b.encode())
    return raw


def vector(a, b):
    return b[0]-a[0], b[1]-a[1]


def intersection(a, b, p, q):
    """Parameter on finite AB, then on PQ. A test chord is never emitted as a feature."""
    def cross(u, v):
        return u[0]*v[1] - u[1]*v[0]
    u, v, w = vector(a, b), vector(p, q), vector(a, p)
    d = cross(u, v)
    if abs(d) > 1e-10:
        return cross(w, v)/d, cross(w, u)/d


def measure(a, b, road):
    u, v = vector(*a[-2:]), vector(*b[:2])
    c = sum(x*y for x, y in zip(u, v))/(math.hypot(*u)*math.hypot(*v))
    result = dict(span=round(math.dist(a[-1], b[0]), 1),
                  turn=round(math.degrees(math.acos(max(-1, min(1, c)))), 1),
                  intersects=None, extension=None)
    if road:
        result['intersects'] = False
        for i, (p, q) in enumerate(zip(road, road[1:])):
            hit = intersection(a[-1], b[0], p, q)
            if hit and 0 <= hit[0] <= 1:
                if 0 <= hit[1] <= 1:
                    result.update(intersects=True, extension=None)
                    break
                if i == len(road)-2 and hit[1] > 1:
                    result['extension'] = round(math.dist(p, q)*(hit[1]-1), 1)
    return result


def readings(read):
    guide = json.loads(read('route-r38/guide.js').decode().split('=', 1)[1].rstrip('; \n'))
    with ZipFile(io.BytesIO(read('study-r35/data/QGIS.zip'))) as z:
        seg = json.loads(z.read('rebuild/inputs/plan.json'))['segments']
    assert len(seg) == 197 and len(guide['entries']) == 339
    refs, notes = {**guide['refs'], **local('sources')}, []
    for key, title, study, limit, links in local('notes'):
        old = guide['reviews'][key]
        a, b = [seg[s]['world'] for s in old['ids']]
        assert old['ground'] == [a[-1], b[0]] and not old['join']
        m = measure(a, b, seg[old['road']]['world'] if old['road'] else None)
        assert m['intersects'] == (int(key[1:]) <= 10 if old['road'] else None)
        assert (m['extension'] is not None) == (key in ['D11', 'D12'])
        sources = links.split()
        assert all(len(refs[x]) == 3 and refs[x][2].startswith('https://') for x in sources)
        event = {
            'D01': '527 年有阳渠石桥雨损记载。受损桥与图中此处能否对应，仍待考。',
            'D02': '同在建春门外，仍须区分不同水道。未将雨损记到东壕北端。',
            'D22': '东郭远段未见与雨损直接对应的记录。',
            'D23': '石桥北路口的位置与桥名未同定，不能据雨损推断此处封路。',
            'D24': '东石桥与雨损所涉阳渠石桥是否同一，尚无把握。'
        }.get(key)
        notes.append(dict(id=key, title=title, study=study, limit=limit, refs=sources, time=event,
                          group=old['title'], name=old['name'], ids=old['ids'], road=old['road'],
                          ends=old['ends'], ground=old['ground'], plan=list(map(xy, old['ground'])),
                          frames=[guide['lines'][s]['frame'] for s in old['ids']], join=False, **m))
    assert len(notes) == len(set(r['id'] for r in notes)) == 24
    assert [sum(r['group'] == g for r in notes) for g in dict.fromkeys(r['group'] for r in notes)] == [5,4,6,5,4]
    return dict(pairs=notes, refs={k:refs[k] for k in sorted({s for r in notes for s in r['refs']})},
                lines=guide['lines'], source_checks=local('checks'),
                plan_input=sha(read('study-r35/data/QGIS.zip')), plan_svg=sha(read('plan-r339/plan.svg')))


def tabulate(d):
    base = {row['编号']:row for row in csv.DictReader(io.StringIO(d.pop('csv').decode('utf-8-sig')))}
    out = io.StringIO()
    writer = csv.writer(out)
    writer.writerow([*next(iter(base.values())), 'R39 标题', '复核结果', '缺证与制图', '527 年事件限度',
                     '端距（图面米）', '原笔切向夹角（度）', '比对路笔', '假想弦与实绘路段相交',
                     '末段须延伸（图面米，仅试算）', '图框相同', '底图 A', '底图 B', '母图 A', '母图 B',
                     'R39 参读', '参读链接', 'R39 新增接线'])
    for r in d['pairs']:
        writer.writerow([*base[r['id']].values(), r['title'], r['study'], r['limit'], r['time'],
                         r['span'], r['turn'], r['road'], {True:'是', False:'否', None:'不适用'}[r['intersects']],
                         r['extension'], '是' if len(set(r['frames'])) == 1 else '否', *r['ground'], *r['ends'],
                         ' | '.join(' · '.join(d['refs'][k][:2]) for k in r['refs']),
                         ' | '.join(d['refs'][k][2] for k in r['refs']), '无'])
    return out.getvalue().encode('utf-8-sig')


def patches():
    rec = local('painting')
    assert rec['master38'] == prev.MASTER and rec['master']['sha256'] == MASTER
    assert len({r['tile'] for r in rec['updates']}) == len(rec['updates']) == 22
    data = bytearray()
    for file, digest in rec['files']:
        raw = (SRC/file).read_bytes()
        assert sha(raw) == digest
        data.extend(raw)
    files, offset = {}, 0
    for row in rec['updates']:
        end = offset+row['bytes']
        cut = bytes(data[offset:end])
        assert sha(cut) == row['cut']
        files['cuts/%02d.jpg' % row['tile']] = cut
        offset = end
    assert offset == len(data)
    return rec, files


def assets(read):
    art, files = patches()
    files.update({k:(SRC/k).read_bytes() for k in STATIC})
    r38 = json.loads(read('route-r38/register.json'))
    r37 = json.loads(read('panorama-r37/register.json'))
    cuts = {r['tile']:r['rows'] for r in r38['art']}
    assert len(cuts) == 11
    scenes = local('scenes')
    assert set(scenes) == {p['id'] for p in art['zones']} and len(scenes) == 8
    for area in art['zones']:
        area['caption'] = scenes[area['id']]
    d = dict(**metadata(), **art, **readings(read), cuts38=cuts, catalog_count=339,
             controls_and_ends=r38['controls_and_ends'], controls=r37['controls'], eaves=r37['eaves'],
             method=['底图单位为图面米。端距取两端欧氏距离，夹角取上笔末段与下笔首段的有向切线之间的较小角。',
                     '仅对十二组水笔试算两端直弦是否与指定有限路笔相交。试算线不进入图层、路网或水系。',
                     '八处局部采用生成图像辅助精绘。相机与端点不变，宣阳门保留方向，撤去孤立门楼。'])
    files['gaps.csv'] = tabulate(dict(d, csv=read('route-r38/gaps.csv')))
    files['sheet.svg'] = plate(read('plan-r339/plan.svg'), d['pairs'])
    files['register.json'] = encode(d)
    files['data.js'] = b'const Atlas39='+encode({**d, 'sheetVector':files['sheet.svg'].decode()}).rstrip()+b';\n'
    return files


def publication(old, read):
    assert KEY not in old and old[prev.KEY] == prev.metadata()
    hashes = old['files_sha256'].copy()
    assert not any(k.startswith(FOLDER) for k in hashes)
    files = {FOLDER+k:v for k, v in assets(read).items()}
    for k in MUTABLE:
        raw = read(k)
        assert sha(raw) == hashes[k]
        files[FOLDER+'archive/'+k] = raw
        if k == 'release.json':
            r = json.loads(raw)
            assert r['current_milestone'] == prev.TITLE and r['homepage_art_revision'] == prev.ART
            files[k] = encode({**r, KEY:metadata(), 'current_milestone':TITLE, 'homepage_art_revision':ART})
        else:
            files[k] = homepage(raw)
    files[FOLDER+'previous.json'] = encode({'inventory_sha256':sha(encode(old))})
    hashes.update({k:sha(v) for k, v in files.items()})
    return {**old, KEY:metadata(), 'files_sha256':hashes}, files


def restore(info, read):
    assert info[KEY] == metadata()
    old = {k:read(FOLDER+'archive/'+k) for k in MUTABLE}
    prior = {k:v for k, v in info.items() if k != KEY}
    sums = {k:v for k, v in info['files_sha256'].items() if not k.startswith(FOLDER)}
    sums.update({k:sha(v) for k, v in old.items()})
    prior['files_sha256'] = sums
    old['build-info.json'] = encode(prior)
    assert sha(old['build-info.json']) == json.loads(read(FOLDER+'previous.json'))['inventory_sha256']
    return prior, lambda k:old[k] if k in old else read(k)


def splice(body, patch, start, count):
    head, rows = prev.split(body)
    other, strips = prev.split(patch)
    assert 0 <= start and start+count <= 60 and len(strips) == count and len(rows) == 60
    assert prev.pack(head, strips) == patch
    rows[start:start+count] = strips
    return prev.pack(head, rows)


def verify(info, read):
    older, before = restore(info, read)
    rebuilt, files = publication(older, before)
    assert info == rebuilt
    for k, v in files.items():
        assert read(k) == v, k
    d = json.loads(read(FOLDER+'register.json'))
    points = [v['pixel'] for k, v in d['controls'].items() if k != 'xuan-corridor']
    points += [p for r in d['pairs'] for p in r['ends']]
    assert len(points) == 75 and len(d['eaves']) == 9
    tiles = {}
    for i in range(90):
        key = prev.previous.FOLDER+f'map/{i:02}.jpg'
        tile = read(key)
        if str(i) in d['cuts38']:
            tile = splice(tile, read(f'route-r38/cuts/{i:02}.jpg'), *d['cuts38'][str(i)])
        tiles[key] = tile
    assert prev.previous.check_tiles(tiles.__getitem__, prev.MASTER) == json.loads(read('route-r38/register.json'))['master']['bytes']
    for row in d['updates']:
        i = row['tile']
        key = prev.previous.FOLDER+f'map/{i:02}.jpg'
        old = tiles[key]
        assert sha(old) == row['source']
        body = tiles[key] = splice(old, read(FOLDER+f'cuts/{i:02}.jpg'), row['start'], row['rows'])
        assert sha(body) == row['sha256']
        with Image.open(io.BytesIO(old)) as a, Image.open(io.BytesIO(body)) as b:
            assert a.size == b.size == (1536, 960)
            diff = ImageChops.difference(a, b)
            assert diff.getbbox()
            for x, y in points:
                x, y = round(x)-i%10*1536, round(y)-i//10*960
                if 0 <= x < 1536 and 0 <= y < 960:
                    assert not diff.crop((x-4,y-4,x+5,y+5)).getbbox(), (i,x,y)
    size = prev.previous.check_tiles(tiles.__getitem__, MASTER)
    assert size == d['master']['bytes'] == 37831691
    for name, width in [('full',3360), ('pocket',1280)]:
        with Image.open(io.BytesIO(read(FOLDER+name+'.webp'))) as im:
            assert im.size == (width, width*9//16)
    return {**metadata(), 'status':'passed', 'source_commit':info['source_commit'], 'master_bytes':size,
            'new_bytes':sum(len(v) for k, v in files.items() if k.startswith(FOLDER)),
            'intersections':sum(r['intersects'] is True for r in d['pairs']),
            'beyond':{r['id']:r['extension'] for r in d['pairs'] if r['extension']},
            'sheet_sha256':sha(files[FOLDER+'sheet.svg']), 'register_sha256':sha(files[FOLDER+'register.json'])}


if __name__ == '__main__':
    read = lambda k:(SITE/k).read_bytes()
    info, files = publication(json.loads(read('build-info.json')), read)
    for path, data in {**files, 'build-info.json':encode(info)}.items():
        target = SITE/path
        target.parent.mkdir(parents=True, exist_ok=True)
        tmp = target.with_suffix(target.suffix+'.tmp')
        tmp.write_bytes(data)
        tmp.replace(target)
    print(json.dumps(verify(info, read), ensure_ascii=False))
