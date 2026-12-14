#!/usr/bin/env python3
"""R35.6 reversible ground registration. No new geographic controls.
Run from a checkout, or pass the published R35.1 QGIS.zip and R35.3 index353.json.
"""
import argparse
import hashlib
import json
import math
from pathlib import Path
from xml.etree import ElementTree as ET
from xml.sax.saxutils import escape, quoteattr
from zipfile import ZipFile

HERE = Path(__file__).resolve().parent
BASE = 'https://mechgouki.github.io/luoyang-city/'
SCALE, U, V, X0, Y0 = 7.5, 760, 443, 7680, 3570
WIDTH, HEIGHT = 15360, 8640
COLOURS = {'A':'#153f3b', 'B':'#91592a', 'C':'#8b3e25'}
WALL_KEYS = ['geo-inner-wall-aboveground', 'geo-inner-wall-underground',
             'geo-palace-walls', 'geo-jinyong-bing-wall', 'geo-yongning-temple-walls']
EXTRA = {'geo-jinyong-bing-reference':'金墉城丙城图示点', 'geo-xiyang-gate':'西阳门',
         'geo-dongyang-gate':'东阳门', 'geo-jianchun-gate':'建春门', 'geo-daxia-gate':'大夏门',
         'geo-guangmo-gate':'广莫门', 'geo-ximing-gate':'西明门', 'geo-qingyang-gate':'青阳门',
         'geo-qianqiu-gate':'千秋门', 'geo-yunlong-gate':'云龙门', 'market_small':'小市方位签'}
PAPER = '#fffaea'
CARBON = '#233636'
ROAD = '#a85c0b'
WATER = '#14698c'
PURPLE = '#85245f'
WALL = '#085249'
BROWN = '#995125'


def sha(b):
    return hashlib.sha256(b).hexdigest()


def project(cam, point):
    x, y = point[0] - cam['x0'], point[1] - cam['y0']
    d = 1 + cam['q'] * y
    assert d > 0
    return [cam['u0'] + (cam['k']*x + cam['shear']*y) / d, cam['v0'] - cam['t']*y / d]


def canvas(uv):
    return [(uv[0] - U)*SCALE + X0, (uv[1] - V)*SCALE + Y0]


def inverse(cam, pixel):
    u, v = (pixel[0]-X0)/SCALE + U, (pixel[1]-Y0)/SCALE + V
    d = cam['v0'] - v
    y = d/(cam['t'] - d*cam['q'])
    return [cam['x0'] + ((u-cam['u0'])*(1+cam['q']*y) - cam['shear']*y)/cam['k'], cam['y0']+y]


def rounded(point):
    return [round(v, 3) for v in point]


def inside(p):
    return 0 <= p[0] <= WIDTH and 0 <= p[1] <= HEIGHT


def index_data(project_file, index_file):
    ref = json.loads(index_file.read_bytes())
    assert ref['version'] == 'R35.3' and ref['sources']['project_sha256'] == sha(project_file.read_bytes())
    with ZipFile(project_file) as z:
        frame = json.loads(z.read('frame.json'))
        assert sha(z.read('frame.json')) == ref['sources']['frame_sha256']
        p, a, paint, land = [json.loads(z.read('rebuild/inputs/' + k + '.json'))
                             for k in ('plan', 'anchors', 'paint', 'land')]
    cam = frame['camera']
    assert cam == ref['camera'] and ref['ground'] == p['frame']
    assert p['frame']['new_field_coordinates'] == 0
    assert p['catalog']['gate_xuanyang']['label_xy'] is None
    assert p['catalog']['w_dashi']['label_xy'] == a['w_dashi']['world']
    assert a['bridge-N']['world'] == p['segments']['S26-YONG-CROSS']['world'][0]
    assert a['bridge-S']['world'] == p['segments']['S26-YONG-CROSS']['world'][-1]
    coords = lambda pt: rounded(canvas(project(cam, pt)))
    assert len(ref['anchors']) == 17
    checks = {x['key']:x for x in frame['points'] if x['role'] != 'fit'}
    anchors = {}
    for key, info in {**ref['anchors'], **{k:{'name':n, **a[k]} for k, n in EXTRA.items()}}.items():
        world = info['world']
        if key == 'R01-P02/2':
            assert world == p['segments']['R01-P02']['world'][2]
        else:
            assert world == a[key]['world']
        uv = project(cam, world)
        if key in ref['anchors']:
            assert math.dist(uv, info['projected']) < 1e-6
        px = coords(world)
        assert math.dist(inverse(cam, px), world) < .002 and inside(px)
        rec = dict(name=info['name'], grade=info['grade'], world=world,
                   projected=rounded(uv), pixel=px, reason=info['reason'])
        if key in checks:
            obs = checks[key]
            rec.update(home=obs['home'], shift_from_home=obs['delta_home'], role=obs['role'])
        anchors[key] = rec
    framing = [dict(key=t['id'], name=t['name'], world=t['world'], home=t['home'],
                    projected=rounded(t['projected']), pixel=coords(t['world']),
                    residual_home_px=t['error_home']) for t in frame['points'] if t['role']=='fit']
    assert len(framing) == 4
    gaps = [dict(id=g['id'], name=g['label'], source_ids=[g['one'],g['two']],
                 status=g['status'], limit=g['note'], ends=[coords(pt) for pt in g['points']])
            for g in p['gaps']]
    assert len(gaps) == 24 and all(len(g['ends'])==2 and all(map(inside,g['ends'])) for g in gaps)
    roads = paint['roads']
    water = [n for n in paint['water'] if n['kind'] != 'luo_fill']
    walls = {k:len(p['features'][k]['geometry']['coordinates']) for k in WALL_KEYS}
    road_a = [k for k in roads if k.startswith('R0')]
    road_c = [k for k in roads if k not in road_a]
    assert len(roads)==62 and len(road_a)==30 and len(water)==26 and sum(walls.values())==36
    def classify(key):
        points = [coords(pt) for pt in p['segments'][key]['world']]
        if all(map(inside, points)):
            return 'in'
        if all(pt[1] > HEIGHT for pt in points):
            return 'out'
        assert any(map(inside, points))
        return 'partial'
    penkeys = roads + [r['key'] for r in water] + ['S26-YONG-CROSS']
    partial = [k for k in penkeys if classify(k)=='partial']
    outside = [k for k in penkeys if classify(k)=='out']
    corners = [[0,0],[WIDTH,0],[WIDTH,HEIGHT],[0,HEIGHT]]
    sources = dict(project=ref['sources']['project'], project_sha256=ref['sources']['project_sha256'],
                   frame_sha256=ref['sources']['frame_sha256'], plan_sha256=ref['sources']['plan_input_sha256'],
                   index=BASE+'quarters-r353/map/index353.json', index_sha256=sha(index_file.read_bytes()))
    plate = dict(version='R35.6', period=p['period'], coordinate_system=p['frame'], sources=sources,
                 size=[WIDTH,HEIGHT], camera=cam, old_frame=frame['size'],
                 output_transform=dict(prior_reference=[U,V], target=[X0,Y0], scale=SCALE,
                                       frame_in_prior_uv=[U-X0/SCALE,V-Y0/SCALE,U+(WIDTH-X0)/SCALE,V+(HEIGHT-Y0)/SCALE],
                                       bounds_clockwise_from_nw=[rounded(inverse(cam,z)) for z in corners]),
                 notation=dict(world='项目母框坐标。米，东、北。', projected='原幅地面投影，像素。',
                               pixel='新画幅地面投影，像素。左上角为原点，向右、向下为正。',
                               home='旧首页画面足点估读，像素。', shift_from_home='原幅投影减旧图估读，在旧画幅量算。',
                               role='check 为留出复核，scenario 为方案比较。均未用来拟合机位。',
                               precision='小数仅供重绘与数值回验。无实测定位精度含义。'),
                 controls=framing, fit_rms_px=frame['stats']['fit_home'], anchors=anchors,
                 scene_anchors={z['id']:z['focus'] for z in ref['zones']},
                 segments=dict(roads_trace=road_a, roads_candidate=road_c, water=water,
                               walls=walls, crossing='S26-YONG-CROSS', partial=partial, outside=outside),
                 gaps=gaps, changes=dict(new_field_points=0, new_gate_coordinates=0, new_water_links=0,
                                         closed_gaps=0, new_market_boundaries=0))
    return plate,p,land


def poly(points):
    return 'M'+' '.join(f'{x:.2f},{y:.2f}' for x,y in points)


def segment(path, colour, width, dash='', halo=0, fill='none'):
    def draw(c,w,f):
        d = f' stroke-dasharray="{dash}"' if dash else ''
        return f'<path d="{path}" stroke="{c}" stroke-width="{w}" fill="{f}"{d}/>'
    return (draw(PAPER,width+2*halo,'none') if halo else '') + draw(colour,width,fill)


def circle(x,y,r,stroke,fill='none',w=4):
    return f'<circle cx="{x:.2f}" cy="{y:.2f}" r="{r}" fill="{fill}" stroke="{stroke}" stroke-width="{w}"/>'


def feature(k,name,body,att='source',extra=''):
    return f'<g data-{att}={quoteattr(k)}{extra}><title>{escape(name)}</title>{body}</g>'


def layer(k,name,items,attrs=''):
    return (f'<g id="geo-{k}" inkscape:groupmode="layer" inkscape:label={quoteattr(name)}{attrs}>\n'
            + '\n'.join(items) + '\n</g>')


def dot(x,y,grade,focus=False):
    r = (36 if focus else 17) if grade != 'B' else 10
    col = COLOURS[grade]
    w = 9 if focus else 5
    if grade == 'C':
        return segment(poly([(x,y-r),(x+r,y),(x,y+r),(x-r,y)])+'Z', PAPER,w,fill=col)
    return circle(x,y,r,PAPER,col,w)


def label(x,y,text,colour,tip,fs=137):
    sw = round(fs * sum(.61 if ord(c)<128 else 1 for c in text) + 112)
    x0 = x if tip[0]<x else x+sw
    elbow = x0 + (-146 if tip[0] < x else 146)
    a = segment(poly([tip,(elbow,y),(x0,y)]),colour,11,halo=6)
    a += f'<rect x="{x}" y="{y-129}" width="{sw}" height="245" rx="27" fill="{colour}" stroke="{PAPER}" stroke-width="8"/>'
    return a+f'<text x="{x+56}" y="{y+42}" font-size="{fs}" font-weight="600" fill="{PAPER}">{escape(text)}</text>'


def render(d,p,land):
    cam = d['camera']
    def pt(point):
        return canvas(project(cam,point))
    def path(points):
        return poly(map(pt,points))
    head = ('<svg xmlns="http://www.w3.org/2000/svg" xmlns:inkscape="http://www.inkscape.org/namespaces/inkscape" '
            'width="1920" height="1080" viewBox="0 0 15360 8640" role="img" aria-labelledby="ground-title ground-desc" '
            'stroke-linecap="round" stroke-linejoin="round" font-family="Noto Sans CJK SC, PingFang SC, Microsoft YaHei, sans-serif">\n'
            '<title id="ground-title">初秋全景 · 地面核对图</title>\n'
            '<desc id="ground-desc">自南向北。足点与图签分读。内城、宫墙原线留缺。紫色叉仅标断口的两端。候选过河段与岸线分开。</desc>')
    out = [head]
    def road(k,choice):
        s = p['segments'][k]
        w = 18 if k.startswith(('R01','R02','S26')) else (12 if not choice else 10)
        return feature(k,s['name']+' · '+s['role'], segment(path(s['world']),ROAD,w,'60 56' if choice else '',5),
                       'segment',f' data-grade="{"C" if choice else "A"}"')
    a = d['segments']
    out.append(layer('roads','道路 · 原笔与候选分列',[
        layer('road-source','06a 道路图示线',[road(k,False) for k in a['roads_trace']]),
        layer('road-candidate','比较方案 · 道路',[road(k,True) for k in a['roads_candidate']])]))
    def water(rec):
        k = rec['key']
        s = p['segments'][k]
        w = 19 if 'bank' in rec['kind'] else 5 if rec['kind']=='ditch' else 13
        line = segment(path(s['world']),WATER,w,'75 43' if rec['grade']=='C' else '',4 if w>10 else 1)
        return feature(k,s['name']+' · '+rec['grade'],line,'segment',' data-grade="'+rec['grade']+'"')
    out.append(layer('water','河岸、沟渠与城壕',[
        layer('water-source','寺东水沟图示线',[water(n) for n in a['water'] if n['grade']=='A']),
        layer('water-candidate','比较方案 · 水系',[water(n) for n in a['water'] if n['grade']=='C'])]))
    segs = []
    for key in WALL_KEYS:
        f = p['features'][key]
        for n,pts in enumerate(f['geometry']['coordinates']):
            segs.append(feature(key+'/'+str(n),f['label'],segment(path(pts),WALL,21 if 'inner' in key else 15,
                                                   '48 31' if 'underground' in key else '',6), 'wall'))
    out.append(layer('walls','五组墙线 · 地下段虚示',segs))
    detail = []
    for k,v in p['features'].items():
        if not k.startswith(('r11-taiji-','r11-gate','r11-changhe-','r11-jianchun-','r11-yongning-YN11-')):
            continue
        if '-DITCH-' in k or '-ROAD-' in k:
            continue
        typ, pts = v['geometry']['type'],v['geometry']['coordinates']
        if typ=='LineString':
            b = segment(path(pts),WALL,4,'8 7' if 'underground' in k else '',2)
        elif typ=='Polygon':
            b = segment(path(pts[0])+'Z',WALL,4,halo=2,fill='#f2dfb6')
        else:
            assert typ=='Point'
            b = circle(*pt(pts),8,PAPER,WALL,3)
        detail.append(feature(k,v['label']+' · 图示尺度',b))
    for t in land['placements']:
        if t['id'] in ('P-HALL-001','P-HALL-002'):
            detail.append(feature(t['id'],'东西堂试排 · B',segment(path(t['footprint'])+'Z',BROWN,5,'11 6',2)))
    out.append(layer('detail','局部尺度与东西堂试排',detail,' opacity=".88"'))
    b = p['segments'][a['crossing']]
    out.append(layer('bridge','候选过河段 · 不定桥头',[feature(a['crossing'],b['name'],
                 segment(path(b['world']),COLOURS['C'],20,'38 38',6),'segment',' data-grade="C"')]))
    gaps = []
    tags = []
    # Label centres are annotations only. They never enter the ground register.
    tag_centres = [(11000,2850),(10260,2740),(10340,3570),(10230,5150),
                   (6260,2050),(6140,2780),(6120,3560),(6090,5010),
                   (7680,1695),(8750,1410),(470,3560),(800,4870),
                   (7810,3700),(7450,5540),(7450,7040),(7440,7610),
                   (7480,5220),(6470,3690),(9870,3770),(7410,1180),
                   (9000,760),(14710,2810),(10510,2740),(10510,3020)]
    for gap in d['gaps']:
        tx,ty = tag_centres[int(gap['id'][1:])-1]
        tags.append(f'<text x="{tx}" y="{ty+19}" text-anchor="middle" font-size="58" font-weight="700" '
                    f'paint-order="stroke" stroke="{PAPER}" stroke-width="12" fill="{PURPLE}">{gap["id"]}</text>')
        x1,y1 = gap['ends'][0]
        x2,y2 = gap['ends'][1]
        r = min(32, math.dist((x1,y1),(x2,y2))*.39)
        marks = []
        for x,y in gap['ends']:
            c = r*.53
            markers = circle(x,y,r+3,PAPER,PAPER,6)+circle(x,y,r,PURPLE,PAPER,5)
            markers += segment(poly([(x-c,y-c),(x+c,y+c)])+poly([(x-c,y+c),(x+c,y-c)]),PURPLE,5)
            marks.append(markers)
        gaps.append(feature(gap['id'],gap['id']+' · '+gap['name']+' · '+gap['status'],''.join(marks),'gap'))
    anchors = d['anchors']
    labels = [('geo-jinyong-bing-reference','金墉城',4840,1285),
              ('geo-daxia-gate','大夏门',6380,994),
              ('geo-guangmo-gate','广莫门',10010,1190),
              ('geo-taiji-hall-reference','太极殿',8830,2400),
              ('geo-changhe-palace-gate','阊阖门',8710,3180),
              ('geo-yongning-pagoda-reference','永宁寺塔基',5220,4090),
              ('R01-P02/2','铜驼街',8840,4160),
              ('w_dashi','洛阳大市 · 方位',2550,4770),
              ('market_small','小市 · 方位',13530,4240),
              ('xuan-corridor','宣阳门 · 方向',10660,5640),
              ('bridge-N','永桥 · 候选',9780,6480)]
    focus = {k for k,_,_,_ in labels}
    out.append(layer('labels','读图引线与名称',[label(x,y,n,COLOURS[anchors[k]['grade']],anchors[k]['pixel'])
                                        for k,n,x,y in labels]))
    out.append(layer('points','足点 · 三种依据',[
        layer('points-'+grade,grade+' · '+note,
              [feature(k,v['name']+' · '+v['grade']+' · '+v['reason'], dot(*v['pixel'],v['grade'],k in focus),'anchor')
               for k,v in anchors.items() if v['grade']==grade]) for grade,note in
        [('A','来源图地面参照'),('B','相对尺度'),('C','备选方向及端点')]]))
    out.append(layer('gaps','未接续 · 24 组仅标两端',gaps))
    out.append(layer('gap-labels','断口编号 · 引导查阅索引',tags))
    legend=['<rect x="290" y="7930" width="6250" height="495" rx="48" fill="#fffaf0" fill-opacity=".95" stroke="#fffaf0" stroke-width="6"/>']
    for x,c,n,sty in [(550,WALL,'墙线',''),(1360,ROAD,'道路',''),(2170,WATER,'水系','72 48')]:
        legend.append(segment(f'M{x} 8180 h210',c,21,sty))
        legend.append(f'<text x="{x+295}" y="8220" font-size="138" fill="{CARBON}">{n}</text>')
    legend.extend((dot(3060,8180,'A',True),dot(3700,8180,'C',True),
                   f'<text x="3170" y="8220" font-size="138" fill="{CARBON}">参照</text>',
                   f'<text x="3810" y="8220" font-size="138" fill="{CARBON}">候选</text>',
                   circle(4410,8180,42,PURPLE,PAPER,7),
                   segment('M4390 8160 l40 40 M4430 8160 l-40 40',PURPLE,8),
                   f'<text x="4520" y="8220" font-size="138" fill="{CARBON}">断口端点</text>',
                   f'<text x="5380" y="8220" font-size="138" fill="{CARBON}">上北 · 下南</text>'))
    out.append(layer('key','图例',legend,' transform="translate(0 -7680)"'))
    out.append('</svg>')
    raw = '\n'.join(out)+'\n'
    xml = ET.fromstring(raw)
    assert len(xml.findall('.//*[@data-anchor]')) == len(anchors)
    assert len(xml.findall('.//*[@data-gap]')) == 24
    assert len(xml.findall('.//*[@data-wall]')) == 36
    assert len(xml.findall('.//*[@data-segment]')) == 89
    assert len([e.get('id') for e in xml.iter() if e.get('id')]) == len(set(e.get('id') for e in xml.iter() if e.get('id')))
    return raw


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--project',type=Path,default=HERE.parents[1]/'study-r35/data/QGIS.zip')
    parser.add_argument('--index',type=Path,default=HERE.parents[1]/'quarters-r353/map/index353.json')
    parser.add_argument('--check',action='store_true')
    args=parser.parse_args()
    d,p,land = index_data(args.project,args.index)
    svg=render(d,p,land)
    for name,data in [('anchors.json', json.dumps(d,ensure_ascii=False,indent=2)+'\n'),('control.svg',svg)]:
        target = HERE/name
        if args.check:
            assert target.read_bytes()==data.encode('utf-8'), target
        else:
            target.write_text(data,encoding='utf-8')
    print('R35.6 · 17 + 11 anchors / 62 road strokes / 26 water strokes / 1 crossing / 36 wall traces / 24 open pairs')
    print('Partly outside',d['segments']['partial'],'wholly outside',d['segments']['outside'])


if __name__ == '__main__':
    main()
