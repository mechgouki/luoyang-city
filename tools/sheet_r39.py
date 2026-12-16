"""A1 edition. Keep every city panel vector in the R33.9 world transform."""
import xml.etree.ElementTree as ET
from html import escape

INK, RED, JADE, BUFF, TEAL = '#183d37', '#9d4029', '#176567', '#faf7ed', '#245457'
NS = 'http://www.w3.org/2000/svg'
IN = 'http://www.inkscape.org/namespaces/inkscape'
LABELS = {
    'D16':(1228,1592), 'D15':(1234,1470), 'D14':(1216,1240), 'D17':(1024,1220),
    'D13':(1217,866), 'D18':(1018,966), 'D07':(851,885), 'D19':(1355,961),
    'D03':(1565,950), 'D01':(1645,793), 'D02':(1385,706), 'D04':(1485,1226),
    'D22':(2115,731), 'D23':(1620,691), 'D24':(1659,883), 'D05':(832,645),
    'D06':(849,746), 'D08':(946,1229), 'D11':(145,842), 'D12':(198,1188),
    'D09':(1024,548), 'D10':(1357,460), 'D20':(1022,412), 'D21':(1412,352)
}


def xy(p):
    return [round(60+(p[0]+5350)/5.5, 4), round(230+(2860-p[1])/5.5, 4)]


def plate(raw, pairs):
    ET.register_namespace('', NS)
    ET.register_namespace('inkscape', IN)
    root = ET.fromstring(raw)
    root[0].text = '盛时洛阳 · 二十四处路水断口与三组关系图'
    for g in list(root)[2:]:
        name = g.get('id')
        if not name.startswith('layer-') or name == 'layer-gaps':
            root.remove(g)
            continue
        g[:] = [c for c in g if c.get('data-panel') == 'city']
        assert len(g) == 1
    base = ET.tostring(root, encoding='unicode')
    head = base[:base.index('</defs>')+7]
    body = base[len(head):-6]
    out = [head]
    add = out.append

    def box(x,y,w,h,c,extra=''):
        add(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" fill="{c}" {extra}/>')

    def tx(x,y,t,size=28,c=INK,bold=400,align='start'):
        add(f'<text x="{x}" y="{y}" font-size="{size}" font-weight="{bold}" fill="{c}" '
            f'text-anchor="{align}">{escape(t)}</text>')

    def rule(x,y,w,c='#b7b9ab',h=2):
        box(x,y,w,h,c)

    add('<g font-family="Noto Sans CJK SC, PingFang SC, Microsoft YaHei, sans-serif">')
    box(0,0,3364,2376,BUFF)
    box(60,58,99,99,RED)
    tx(109,99,'北 魏',28,BUFF,700,'middle')
    tx(109,138,'洛 阳',28,BUFF,700,'middle')
    tx(200,136,'盛时洛阳   /   路水合图',74,INK,700)
    tx(1060,127,'516 — 528    ·    河阴之变前的合成视图',32,TEAL)
    tx(3304,130,'R39     /     二十四处断口校读',39,INK,600,'end')
    rule(60,193,3244,INK,4)
    add('<g id="city-panel">'+body+'</g>')
    add('<g id="pair-labels">')
    for pair in pairs:
        key = pair['id']
        (x,y),(u,v) = pair['plan']
        a,b = LABELS[key]
        c = JADE if pair['road'] else RED
        add(f'<g data-label="{key}"><title>{escape(key+" · "+pair["name"])}</title>')
        # A leader ends just outside the nearest marker. Never draw an A–B line.
        p,q = min(((x,y),(u,v)),key=lambda t:(t[0]-a)**2+(t[1]-b)**2)
        for col, w in [(BUFF,4),(c,1.8)]:
            add(f'<path d="M{a} {b} L{p} {q}" stroke="{col}" stroke-width="{w}" fill="none"/>')
        box(a-29,b-15,58,30,c,'rx="4" stroke="#fcf9ed" stroke-width="2"')
        tx(a,b+7,key,20,BUFF,700,'middle')
        add('</g>')
    add('</g><g id="pair-points">')
    for r in pairs:
        c = JADE if r['road'] else RED
        add(f'<g data-gap="{r["id"]}">')
        for x,y in r['plan']:
            add(f'<circle cx="{x}" cy="{y}" r="2.15" stroke="{c}" stroke-width="1.5" fill="#fffaf0"/>')
        add('</g>')
    add('</g><g id="margins">')
    tx(2320,270,'三处关系详读',43,INK,700)
    tx(3304,268,'局部示意   /   不按比例',26,TEAL,500,'end')
    rule(2320,298,984)
    tx(2320,363,'01    西阳门外大道与里坊',36,RED,700)
    tx(3304,362,'D18   ·   D07',27,RED,600,'end')
    box(2321,405,980,281,'#eeecdf')
    box(2338,574,946,70,'#dec6a0')
    box(2704,417,80,168,'#dec6a0')
    for x,w in [(2358,307),(2823,441)]:
        box(x,554,w,10,INK)
    rule(2665,534,158,RED,3)
    for x in (2665,2823):
        box(x,524,3,30,RED)
    tx(2584,482,'坊内纵路',27,INK,600,'end')
    tx(2834,466,'北侧缺口约 7.5 米',28,RED,600)
    tx(2834,507,'推测为坊门',26,RED)
    tx(2370,620,'西阳门外大道',29,INK,600)
    tx(3255,620,'向东入城  →',25,INK,500,'end')
    tx(2320,743,'发掘确认两路交会。缺口位于大道北侧，不能用作壕宽或门洞宽。',26)
    tx(2320,791,'据 2025 年白马寺里坊发掘报道。图中不指定壕桥位置。',25,TEAL)
    rule(2320,836,984)
    tx(2320,905,'02    宫前横街与铜驼街',36,RED,700)
    tx(3304,903,'D13   ·   D17',27,RED,600,'end')
    box(2321,946,980,300,'#eeecdf')
    box(2371,1015,460,46,'#dec6a0')
    box(2559,1082,80,140,'#dec6a0')
    tx(2598,992,'阊阖门外',26,INK,600,'middle')
    tx(2400,1047,'西阳门',25)
    tx(2706,1047,'东阳门',25)
    tx(2663,1164,'铜驼街',26)
    box(2943,967,252,254,'#dec6a0')
    box(3023,967,39,254,'#aa5e43')
    for x in (3029,3052):
        box(x,967,3,254,'#68341e')
    tx(3172,1092,'铺石带',24,INK,500,'end')
    tx(3172,1130,'约 2.9 米',24,INK,500,'end')
    tx(2320,1301,'左图只示方向。右图为已知路段偏西的铺石带，车辙间距约 1.5 米。',26)
    tx(2320,1348,'据宿白、钱国祥及铜驼街发掘报道。街面做法不外推至南段。',25,TEAL)
    rule(2320,1390,984)
    tx(2320,1462,'03    东垣水道先后与桥况',36,RED,700)
    tx(3304,1460,'D01 — D03   ·   D23 — D24',25,RED,600,'end')
    for n,row in enumerate([('谷水','广莫门北','东折南行','建春门石桥下'),('太仓南渠','东阳门石桥下','出城','注入阳渠')]):
        y = 1512+n*94
        for j,(x,w) in enumerate([(2321,176),(2541,231),(2816,167),(3027,274)]):
            box(x,y,w,72,TEAL if j == 0 else '#dceae4')
            tx(x+w/2,y+46,row[j],26,BUFF if j == 0 else INK,600,'middle')
            if j:
                tx(x-22,y+45,'→',27,TEAL,500,'middle')
    tx(2320,1741,'据《水经注》卷十六。两条叙述分读，不能据此补绘渠壕接头。',26)
    tx(2320,1801,'527 年    /    孝昌三年',30,RED,700)
    tx(2320,1853,'《洛阳伽蓝记》卷二明悬尼寺条记雨损阳渠石桥。',27)
    tx(2320,1897,'未证与马市东石桥同一，不把同一次雨损标到两座桥上。',27)
    rule(2320,1946,984)
    tx(2320,2011,'怎样读断口',32,INK,700)
    for x,c,lab in [(2322,JADE,'水笔   D01 — D12'),(2760,RED,'路笔   D13 — D24')]:
        box(x,2050,31,31,c)
        tx(x+51,2076,lab,27,c,600)
    tx(2320,2145,'双圈标原笔端点，引线只指编号。图面距离不能代替实测距离。',26)
    rule(60,2211,3244,INK,3)
    tx(60,2286,'全城原图按 A1 原尺寸印刷    /    图面比例 1 ∶ 22 000',29,INK,600)
    tx(3304,2286,'底图   R33.9     ·     分笔   R35     ·     端点   R38     ·     校读   R39',27,TEAL,500,'end')
    tx(60,2335,'城墙、道路和水道综合不同来源与时层。保留全部 48 个路水端点。未将试算弦、道路延长线或局部示意并入城图。',25,TEAL)
    add('</g></g></svg>')
    svg = ''.join(out)
    assert len(ET.fromstring(svg).findall('.//*[@data-gap]')) == 24
    return svg.encode()
