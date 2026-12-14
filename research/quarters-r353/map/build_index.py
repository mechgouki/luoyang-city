#!/usr/bin/env python3
"""R35.3 六区方位索引。只读 R35.1 的 QGIS.zip，在脚本所在目录写 SVG、JSON。
仓库内执行 python3 build_index.py --check 可复核。单独解压时用 --source 路径/QGIS.zip。
"""
import argparse
import hashlib
import json
import math
from pathlib import Path
from xml.etree import ElementTree as ET
from xml.sax.saxutils import escape
from zipfile import ZipFile

HERE = Path(__file__).resolve().parent
SHA = lambda b: hashlib.sha256(b).hexdigest()
PLAN_KEYS = 'frame features catalog segments gaps relations'.split()
URL = 'https://mechgouki.github.io/luoyang-city/'
T, G, Y, R = 'geo-taiji-hall-reference', 'geo-changhe-palace-gate', 'geo-yongning-pagoda-reference', 'R01-P02'
B, S, W = ['r11-yongning-YN11-' + k for k in ['BUDDHA-HALL', 'GATE-S', 'GATE-W']]
M, X, N, F = 'w_dashi', 'xuan-corridor', 'bridge-N', 'bridge-S'
ROAD = R + '/2'
CROSS = 'S26-YONG-CROSS'
PALACE = ['P-HALL-001', 'P-HALL-002', 'r11-gate3-surviving-scale', 'r11-gate2-scale']
QUE = ['r11-changhe-gate-west-que', 'r11-changhe-gate-east-que']
NAMES = {
    T: '太极殿台基', G: '阊阖门中门', Y: '永宁寺塔基', ROAD: '铜驼街中段', M: '洛阳大市方位签',
    X: '宣阳门方向', N: '永桥北端', F: '永桥南端', B: '塔北佛殿', S: '永宁寺南门', W: '永宁寺西门',
    **dict(zip(PALACE + QUE, ['西堂试排', '东堂试排', '三号宫门残存尺度片', '二号宫门尺度片', '西阙', '东阙']))
}
# The fourth reference is an existing vertex of the 06a stroke, not a new point.
# No new coordinate is assigned to an estate, a stall, a bank marker or a wall gap.
ZONES = [
    ('01', '太极殿与宫城', T, [T, *PALACE], T, ['A01','A02','A03'], [],
     '两堂分列主殿两侧，向南依次过三号、二号宫门。',
     '两堂用 R32 占位，西堂与后院细节仍有推定。图面殿门距离不能用于确定遗址间的实际里程。'),
    ('02', '阊阖门、双阙与横街', G, [G, *QUE], 'ic_changhe_palace', ['A04','A05'], ['D13','D18','D19'],
     '双阙前出，门楼后退。横街在宫墙以南。',
     '宫城正南门与内城西垣同名门须分读。丁字口只作关系解释，保留纵道断笔。'),
    ('03', '永宁寺与九层木塔', Y, [Y,S,B,W], 'ic_yongning', ['A07'], [],
     '寺在御道西，南门、塔与佛殿自南向北。',
     '塔基与塔顶不可混读。南门据图取门槛，院墙开口另计。僧房配置和塔身高度仍属方案。'),
    ('04', '铜驼街与两侧园宅', ROAD, [ROAD], R, ['A06'], ['D13','D17'],
     '原图纵道取第二笔。两侧园宅均为匿名示例。',
     '采用 06a 原笔第 3 个顶点作为图签指向，未增加交点。道路宽度、住宅边界、户数与业主均未据此确定。'),
    ('05', '洛阳大市与西郭', M, [M], M, [], [],
     '市在西阳门外、御道以南。图签只表方位。',
     '西郭市肆、货栈与摊棚均按匿名类型示意。市界、铺位、行业分布与里内次序未定位。'),
    ('06', '宣阳门、永桥与洛水', N, [X,N,F], CROSS, ['A08','A09','A10'], ['D14','D15','D16'],
     '门外留长路。过河段南端投影落在原幅以外。',
     '宣阳门仅作候选走廊参照，R33.9 已撤回旧签。过河段只取图 3.6 笔端，桥长、古岸与门址未实测。')
]

def project(c, z):
    x, y = z[0] - c['x0'], z[1] - c['y0']
    den = 1 + c['q'] * y
    return [c['u0'] + (c['k'] * x + c['shear'] * y) / den, c['v0'] - c['t'] * y / den]

def get_inputs(source):
    with ZipFile(source) as z:
        frame, basis, a, plan, paint = [json.loads(z.read(k + '.json')) for k in
            ['frame', 'basis', 'rebuild/inputs/anchors', 'rebuild/inputs/plan', 'rebuild/inputs/paint']]
        frozen = SHA(z.read('rebuild/inputs/gis.zip'))
        frame_sha = SHA(z.read('frame.json'))
    raw = json.dumps({k: plan[k] for k in PLAN_KEYS}, ensure_ascii=False, sort_keys=True, separators=(',',':')) + '\n'
    assert SHA(raw.encode()) == basis['input_sha256']
    assert frame['size'] == [1672,941] and plan['frame'] == basis['frame']
    assert len(plan['gaps']) == 24 and plan['frame']['new_field_coordinates'] == 0
    assert a[N]['world'] == plan['segments'][CROSS]['world'][0]
    assert a[F]['world'] == plan['segments'][CROSS]['world'][-1]
    assert a[M]['world'] == plan['catalog'][M]['label_xy']
    assert plan['catalog']['gate_xuanyang']['label_xy'] is None
    for k in [T,G,Y]:
        assert a[k]['world'] == plan['features'][k]['geometry']['coordinates']
    for parent in HERE.parents:
        if (parent/'research/plan-r339/gis.zip').exists():
            assert SHA((parent/'research/plan-r339/gis.zip').read_bytes()) == frozen
            assert SHA((parent/'research/study-r35/data/frame.json').read_bytes()) == frame_sha
            break
    sources = dict(project=URL+'study-r35/data/QGIS.zip', project_sha256=SHA(source.read_bytes()),
                   frame=URL+'study-r35/data/frame.json', frame_sha256=frame_sha,
                   plan=URL+'plan-r339/gis.zip', plan_sha256=frozen, plan_input_sha256=basis['input_sha256'],
                   view=URL+'study-r35/ref/view.png')
    return frame, a, plan, paint, sources

def build_data(frame, a, p, sources):
    c = frame['camera']
    observed = {v['key']:v for v in frame['points'] if v['role'] != 'fit'}
    records = {}
    for k, name in NAMES.items():
        obs = observed.get(k)
        if k == ROAD:
            xy = p['segments'][R]['world'][2]
            grade, origin = 'A', 'rebuild/inputs/plan.json#/segments/R01-P02/world/2'
            reason = 'R35.3 按图源参照归 A，仅指 06a 纵道原笔顶点。非路口或宅址。'
        else:
            xy, grade, reason = (a[k][key] for key in ('world','grade','reason'))
            origin = 'rebuild/inputs/anchors.json#/' + k
        uv = project(c, xy)
        if obs:
            assert obs['world'] == xy and obs['grade'] == grade
            assert math.dist(obs['projected'], uv) < 1e-7
        records[k] = dict(name=name, world=xy, grade=grade, reason=reason, source=origin,
                          projected=uv, in_frame=0 <= uv[0] < 1672 and 0 <= uv[1] < 941,
                          observed=obs['observed'] if obs else None,
                          reading_id=obs['id'] if obs else None,
                          delta_observed=obs['delta_observed'] if obs else None)
    assert len(observed) == 7 and set(observed) <= set(records)
    assert [k for k,v in records.items() if not v['in_frame']] == [F]
    assert records[ROAD]['observed'] is None and records[M]['observed'] is None
    zones = []
    gaps = {g['id']:g for g in p['gaps']}
    axis = {t['id']:t for t in p['axis']}
    for i,title,focus,keys,target,seq,breaks,note,limit in ZONES:
        assert target in (p['features'] | p['catalog'] | p['segments'])
        zones.append(dict(id=i, title=title, focus=focus, keys=keys, axis=seq, gaps=breaks, note=note,
                          limit=limit, link='../index.html#'+i, plan_url=URL+'plan-r339/index.html#id='+target))
    assert set(records) == {k for z in zones for k in z['keys']}
    def span(field):
        return round(abs(records[T][field][1] - records[G][field][1]), 2)
    return dict(version='R35.3', window=[516,528], sources=sources, ground=p['frame'], frame=frame['size'],
        camera=c, reading='地面坐标沿用项目母框，东、北为正，单位为图面米。画幅为左上原点，右、下为正，单位为像素。所有像素均指 R35.1 对照画幅，不是六幅新画的像素。',
        method='projected 由 R35.1 主案地面投影计算。observed 仅录写实第三稿的已有读点，null 表示未读。delta_observed 等于投影减读点。未经二次对齐。',
        grades={'A':'来源图参照','B':'图形中心或试排','C':'候选方位或方案','D':'匿名补景，不新增位置'},
        vertical_separation_px={'from':T, 'to':G, 'observed':span('observed'), 'projected':span('projected')},
        anchors=records, zones=zones, axis={i:axis[i] for i in sorted({k for z in zones for k in z['axis']})},
        gaps={i:gaps[i] for i in sorted({k for z in zones for k in z['gaps']})},
        unchanged=dict(original_gaps=len(p['gaps']), new_field_points=0, new_water_links=0, new_estate_locations=0))

PAPER='#f7f5ec'
INK='#204344'
MUTED='#526963'
TEAL='#175c58'
RED='#9f4129'
CINNAMON='#8e5531'
RIVER='#397c8c'
PALE='#d3d5c6'

def line(points, color, width, dash='', attr=''):
    d='M'+' '.join('%.3f,%.3f'%tuple(z) for z in points)
    style=f' stroke-dasharray="{dash}"' if dash else ''
    return f'<path d="{d}" fill="none" stroke="{color}" stroke-width="{width}"{style}{attr}/>'

def circle(z,r,col,stroke='none',width=0,style=''):
    return '<circle cx="%.3f" cy="%.3f" r="%s" fill="%s" stroke="%s" stroke-width="%s"%s/>'%(*z,r,col,stroke,width,style)

def txt(x,y,text,size,col=INK,attr=''):
    return f'<text x="{x}" y="{y}" fill="{col}" font-size="{size}" {attr}>{escape(text)}</text>'

def layer(key,name,items,attr=''):
    return (f'<g id="{key}" inkscape:groupmode="layer" inkscape:label="{name}" {attr}>\n'
            +'\n'.join(items)+'\n</g>')

def link(zone, body):
    return f'<a href="{zone["link"]}" aria-label="打开{zone["title"]}"><title>{zone["id"]}　{zone["title"]}</title>{body}</a>'

def mark(q, grade):
    x,y=q
    if grade == 'C':
        return (f'<path transform="translate({x:.3f} {y:.3f})" d="M0 -9 L9 0L0 9L-9 0Z" '
                f'fill="{PAPER}" stroke="{CINNAMON}" stroke-width="3"/>')
    return circle(q,8,TEAL,'white',2.5) if grade=='A' else circle(q,4.7,PAPER,TEAL,2.5)

def mapped(z):
    return '（%d，%d）'%tuple(round(i) for i in z)

def build_svg(data, p, paint):
    a=data['anchors']
    cam=data['camera']
    shift='translate(48 166) scale(.68)'
    v=lambda z:project(cam,z)
    out=[f'''<svg xmlns="http://www.w3.org/2000/svg" xmlns:inkscape="http://www.inkscape.org/namespaces/inkscape" width="1760" height="1062" viewBox="0 0 1760 1062" role="group" aria-labelledby="title353 desc353" stroke-linejoin="round">
<title id="title353">北魏洛阳六区方位索引</title>
<desc id="desc353">左图以共同投影显示道路、墙段、岸线和各区参照，朱圈标出写实第三稿的已有读点。右栏六个链接通往局部鸟瞰图。</desc>
<style>
@media screen{{svg:root{{width:100%;height:auto}}}}
text{{font-family:"Noto Sans CJK SC","PingFang SC","Microsoft YaHei",sans-serif}}
.book{{font-family:"Noto Serif CJK SC",STSong,SimSun,serif;font-weight:600}}
.note{{paint-order:stroke;stroke:{PAPER};stroke-width:8;stroke-linejoin:round}}
.num{{font-family:Georgia,"DejaVu Serif",serif;font-weight:600;text-anchor:middle}}
a{{cursor:pointer;text-decoration:none}}
a:hover .title,a:focus .title{{fill:{RED}}}
a:hover .plate,a:focus .plate{{fill:{RED}}}
</style>
<defs><clipPath id="extent"><rect width="1672" height="1076"/></clipPath></defs>
<rect width="1760" height="1062" fill="#fffcf5"/>
<rect x="48" y="37" width="5" height="73" fill="{RED}"/>''']
    out += [txt(73,55,'北 魏 盛 时 洛 阳　 /　 R35.3',19,RED),
            txt(70,111,'六区方位与第三稿对读',43,INK,'class="book"'),
            txt(1185,67,'公元 516 至 528 年　·　合成时层',20,MUTED,'text-anchor="end"'),
            txt(1185,108,'由南望北，左西右东。地面投影沿用 R35.1 主案。',21,INK,'text-anchor="end"'),
            line([(48,138),(1712,138)],INK,1.6),
            txt(1226,64,'六幅局部鸟瞰图',26,INK,'class="book"'),
            txt(1226,108,'第三稿读点　→　共同投影　　　单位为原图像素',19,MUTED)]
    out.append(f'<g transform="{shift}" clip-path="url(#extent)">')
    out += [f'<rect width="1672" height="1076" fill="{PAPER}"/>',
            '<rect y="941" width="1672" height="135" fill="#e9ece3"/>']
    grid=[]
    for x in range(-4500, 6500, 500):
        grid.append(line([v([x,-6000]),v([x,3500])],'#dedfd3',1.2 if x%1000==0 else .65))
    for y in range(-5000, 3500, 500):
        grid.append(line([v([-4800,y]),v([6600,y])],'#dedfd3',1.2 if y%1000==0 else .65))
    out.append(layer('grid','项目母框 · 图面米网格',grid))
    def stroke(k, pts, col, w, dash=''):
        return f'<g data-source="{k}"><title>{k}</title>'+line(list(map(v,pts)),col,w,dash)+'</g>'
    road=[]; water=[]; walls=[]; focus=[]; candidates=[]
    for k in paint['roads']:
        pts=p['segments'][k]['world']
        if k.startswith('S26-'):
            candidates.append(stroke(k,pts,CINNAMON,3.6,'8 5'))
        elif k.startswith(('R01-','R02-')):
            focus.append(stroke(k,pts,'#9a5a36',4.1))
        else:
            road.append(stroke(k,pts,'#ae916d',2.7 if k.startswith('R0') else 2.1,'' if k.startswith('R0') else '12 5'))
    for row in paint['water']:
        if row['kind']=='luo_fill': continue
        k=row['key']
        water.append(stroke(k,p['segments'][k]['world'],RIVER,3.7 if 'bank' in row['kind'] else 2.8,'11 4' if row['grade']=='C' else ''))
    for k in ['geo-inner-wall-aboveground','geo-inner-wall-underground','geo-palace-walls','geo-jinyong-bing-wall','geo-yongning-temple-walls']:
        for i,pts in enumerate(p['features'][k]['geometry']['coordinates']):
            walls.append(stroke(k+'/'+str(i),pts,'#4b6862',5 if 'inner' in k else 3.7,'7 4' if 'underground' in k else ''))
    candidates.append(stroke(CROSS,p['segments'][CROSS]['world'],CINNAMON,4.7,'7 5'))
    for k,name,items in [('roads','道路 · 各笔分读',road),('axis','横街与纵道 · 06a',focus),('water','水道与候选岸线',water),('walls','城寺墙段 · 地下段虚示',walls),('south','C · 过河方案与两端道路',candidates)]:
        out.append(layer(k,name,items))
    out.append(line([(0,941),(1672,941)],'#83918a',1.7,'13 7'))
    out.append(layer('orientation','方向与图面说明',[
        txt(38,59,'原幅　1672 × 941',25,MUTED,'class="note"'),
        txt(38,1021,'原幅以外',26,MUTED,'letter-spacing="4"'),
        txt(140,405,'西　郭',31,MUTED,'class="note"'),
        txt(1490,548,'东　郭',31,MUTED,'class="note"'),
        txt(757,307,'宫城',26,MUTED,'class="note"'),
        txt(325,922,'洛 水',32,RIVER,'class="note"'),
        txt(1572,70,'北',26,INK,'text-anchor="middle"'),
        f'<path d="M1572 87L1585 127L1572 119L1559 127Z" fill="{INK}"/>',
        txt(340,429,'西阳门外御道',22,MUTED,'class="note"'),
        txt(1210,612,'青阳门外方向',22,MUTED,'class="note"')
    ]))
    # Leader endpoints follow the original ground references. No road is extended.
    labels=[
        (353,276,[(510,276),(595,276)],'太极殿'),
        (1187,288,[(1150,288),(1054,288),(904,419)],'阊阖门'),
        (282,533,[(439,533),(547,533)],'永宁寺'),
        (1187,543,[(1150,543),(1060,543)],'铜驼街'),
        (108,730,[(294,730),(314,711)],'洛阳大市'),
        (1187,803,[(1150,803),(1040,803)],'永桥与洛水')]
    captions=[]
    for z,(x,y,elbow,short) in zip(data['zones'],labels):
        col=TEAL if z['id']<'05' else CINNAMON
        target=a[z['focus']]['projected']
        body=line(elbow+[target],PAPER,5.6)+line(elbow+[target],col,1.8)
        body+=circle([x,y],29,col,PAPER,3,' class="plate"')
        body+=txt(x,y+9,z['id'],25,'white','class="num"')
        body+=txt(x+42,y+11,short,33,INK,'class="book note title"')
        captions.append(link(z,body))
    captions+=[line([(635,747),(671,747),a[X]['projected']],CINNAMON,1.8), txt(620,757,'宣阳门方向',26,CINNAMON,'class="note" text-anchor="end"'),
               line([(892,1017),(865,1017),a[F]['projected']],CINNAMON,1.8),
               txt(1013,1027,'永桥南端投影超出原幅约 28 像素',26,CINNAMON)]
    out.append(layer('zone-labels','分区索引 · 引线非道路',captions))
    comparisons=[]
    for k,rec in a.items():
        if not rec['observed']:continue
        q=rec['observed']
        comparisons.append(f'<g data-observed="{k}"><title>{rec["name"]} · 第三稿</title>'+
                           line([q,rec['projected']],RED,2,'4 5')+circle(q,8,PAPER,RED,3.1)+'</g>')
    out.append(layer('readings','第三稿读点与偏移 · 仅作画面对照',comparisons))
    for grade,title in [('B','相对关系与试排'),('A','图源参照'),('C','方位候选')]:
        points=[]
        for k,rec in a.items():
            if rec['grade']!=grade:continue
            points.append(f'<g data-anchor="{k}"><title>{rec["name"]} · {grade}</title>'+mark(rec['projected'],grade)+'</g>')
        out.append(layer('points-'+grade,grade+' · '+title,points))
    out.append('</g>')
    out.append('<rect x="48" y="166" width="1136.96" height="731.68" fill="none" stroke="#c2c6b9" stroke-width="1.4"/>')
    for j,z in enumerate(data['zones']):
        y=166+122*j
        q=a[z['focus']]
        if j:out.append(line([(1226,y),(1712,y)],PALE,1.3))
        body=f'<rect x="1226" y="{y}" width="486" height="121" fill="#fffcf5" fill-opacity="0" pointer-events="all"/>'
        body+=txt(1244,y+34,z['id'],23,RED,'class="num"')
        body+=txt(1281,y+34,z['title'],25,INK,'class="book title"')
        body+=txt(1682,y+34,'↗',22,RED)
        body+=txt(1226,y+70,z['note'],18,INK)
        val=(mapped(q['observed']) if q['observed'] else ' 未单独判读')+'  →  '+mapped(q['projected'])
        body+=txt(1226,y+103,q['name']+'　'+val,17.8,MUTED)
        out.append(link(z,body))
    for x,grade,text in [(58,'A','A　图源参照'),(259,'B','B　相对关系或试排'),(536,'C','C　方位候选'),(760,'','第三稿读点')]:
        out += [mark((x,939),grade) if grade else circle((x,939),7,'white',RED,2.8),txt(x+20,946,text,19,INK)]
    for x,col,name in [(968,'#4b6862','城垣与寺墙'),(1174,'#ae916d','道路'),(1324,RIVER,'水道与岸线'),(1539,RED,'画面偏移')]:
        out += [line([(x,939),(x+43,939)],col,3.3,'4 4' if col==RED else ''),txt(x+54,946,name,19,INK)]
    sep=data['vertical_separation_px']
    out += [line([(48,973),(1712,973)],INK,1.4),
        txt(48,1016,f'太极殿至阊阖门的画面纵距，第三稿为 {sep["observed"]} 像素，共同投影约为 {round(sep["projected"])} 像素。',20,INK),
        txt(1712,1016,'保留原图断口。投影不用于量取古址距离或新画位置。',20,MUTED,'text-anchor="end"'),
        '</svg>']
    result='\n'.join(out)+'\n'
    svg=ET.fromstring(result)
    assert len(svg.findall('.//{*}a'))==12
    assert len(svg.findall('.//*[@data-observed]'))==7
    assert len(svg.findall('.//*[@data-anchor]'))==len(a)
    return result

def main():
    default=next((d/'research/study-r35/data/QGIS.zip' for d in HERE.parents if (d/'research/study-r35/data/QGIS.zip').exists()),None)
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument('--source',type=Path,default=default,help='R35.1 QGIS.zip')
    ap.add_argument('--check',action='store_true',help='复算并比较文件，不写入')
    args=ap.parse_args()
    if args.source is None: ap.error('请用 --source 指定 R35.1 的 QGIS.zip')
    frame,a,plan,paint,sources=get_inputs(args.source)
    data=build_data(frame,a,plan,sources)
    svg=build_svg(data,plan,paint)
    for ext,s in [('json',json.dumps(data,ensure_ascii=False,indent=2)+'\n'),('svg',svg)]:
        target=HERE/('index353.'+ext)
        if args.check:
            assert target.read_bytes()==s.encode(),target
        else:
            target.write_bytes(s.encode())
    print('R35.3｜6 个区域，%d 个图面参照，7 个第三稿读点，1 处投影出框，24 处原有断口。'%len(data['anchors']))

if __name__=='__main__':main()
