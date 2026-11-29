"""Compose the non-metric R21 water/road plate and its explicit coverage ledger.

No layout point from this file is sent to the shared R18 coordinate frame.
Every water path and source-road trace retains its own namespace and input.
"""
import csv
import hashlib
import io
import json
import math
from pathlib import Path
import xml.etree.ElementTree as ET

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / 'research/roads-water-r21'
SVG = 'http://www.w3.org/2000/svg'
ET.register_namespace('', SVG)
FONT = 'Noto Sans CJK SC, sans-serif'
PAPER, CARD, INK, MUTED = '#f7f5ed', '#fffef9', '#28483f', '#75806e'
WATER, ROAD, LIGHT, RED = '#26828a', '#af6b3e', '#dce3d6', '#a54a38'
VERSION = 'roads-water-r21.1'
SIZE = (3600, 2400)


def read(name):
    return json.loads((OUT / name).read_bytes())


def dump(name, value):
    (OUT / name).write_text(json.dumps(value, ensure_ascii=False, indent=2) + '\n')


def sha(raw):
    return hashlib.sha256(raw).hexdigest()


def el(parent, tag, **attrs):
    return ET.SubElement(parent, '{' + SVG + '}' + tag, {k.replace('_', '-'): str(v) for k, v in attrs.items() if v is not None})


def text(parent, x, y, value, size=24, color=INK, anchor='start', weight=None):
    node = el(parent, 'text', x=x, y=y, font_family=FONT, font_size=size, fill=color, text_anchor=anchor, font_weight=weight)
    node.text = str(value)
    return node


def lines(parent, x, y, values, size=24, color=MUTED, leading=None, anchor='start'):
    if isinstance(values, str):
        values = values.split('\n')
    for i, value in enumerate(values):
        text(parent, x, y + i * (leading or size * 1.5), value, size, color, anchor)


def line(parent, points, color, width=4, dash=None, **attrs):
    return el(parent, 'polyline', points=' '.join(f'{x:.3f},{y:.3f}' for x, y in points), fill='none',
              stroke=color, stroke_width=width, stroke_dasharray=dash, stroke_linecap='round', stroke_linejoin='round', **attrs)


def card(parent, box, title, subtitle=None):
    x, y, w, h = box
    group = el(parent, 'g')
    el(group, 'rect', x=x, y=y, width=w, height=h, rx=12, fill=CARD)
    text(group, x+28, y+48, title, 30, INK, weight=600)
    if subtitle:
        text(group, x+28, y+87, subtitle, 21, MUTED)
    return group


def split_display_path(points, interruptions):
    """Leave explicit display gaps without changing the archived layout path."""
    fragments, current = [], [points[0]]
    for a, b in zip(points, points[1:]):
        dx, dy = b[0]-a[0], b[1]-a[1]
        length = math.hypot(dx, dy)
        cuts = []
        for crossing in interruptions:
            px, py = crossing['point']
            t = ((px-a[0])*dx+(py-a[1])*dy)/(length*length)
            distance = abs((px-a[0])*dy-(py-a[1])*dx)/length
            if 0 < t < 1 and distance < 1e-8:
                half = crossing['gap_display_units']/2/length
                cuts.append((max(0,t-half), min(1,t+half)))
        for start, end in sorted(cuts):
            current.append([a[0]+dx*start, a[1]+dy*start])
            fragments.append(current)
            current = [[a[0]+dx*end, a[1]+dy*end]]
        current.append(b)
    fragments.append(current)
    return fragments


def draw_water(root, layout):
    box = [60, 230, 2360, 1510]
    parent = card(root, box, 'A  城内外水流：文献次序与分支', '独立关系排版 · 非比例 · 非古岸线 · 相交无实点，不声明相接')
    transform = {'scale': 1.35, 'translation': [105, 260]}
    group = el(parent, 'g', transform='translate(105 260) scale(1.35)', data_coordinate_space='layout_only', data_register_to_r18='false')
    for b in layout['reference_boxes']:
        el(group, 'rect', x=b['x'], y=b['y'], width=b['width'], height=b['height'], fill='#f1f3ea',
           stroke='#cbd5c1', stroke_width=1.2, stroke_dasharray='5 7', rx=8,
           data_role='orientation_reference_not_historical_boundary')
        text(group, b['x']+20, b['y']+34, b['label'], 19, '#9ca68f')
    defs = el(group, 'defs')
    marker = el(defs, 'marker', id='water-arrow', markerWidth=9, markerHeight=9, refX=8, refY=4.5, orient='auto', markerUnits='userSpaceOnUse')
    el(marker, 'path', d='M 0 0 L 9 4.5 L 0 9 Z', fill=WATER)
    crossings = layout['draw_rules']['non_junction_crossings']
    for edge in layout['edges']:
        points = edge['points']
        edge_group = el(group, 'g', data_path_id=edge['id'], data_delta_id=edge['delta_id'],
                        data_coordinate_space='layout_only', data_original_points=json.dumps(points, separators=(',', ':')),
                        data_node_ids=json.dumps(edge['node_ids']), data_evidence_ids=json.dumps(edge['relation_ids']),
                        data_relation_type=edge['type'], data_no_historic_width='true')
        line(edge_group, points, WATER, display='none', data_role='original-layout-path')
        interruptions = [c for c in crossings if c['interrupt_path'] == edge['id']]
        fragments = split_display_path(points, interruptions)
        for i, fragment in enumerate(fragments):
            line(edge_group, fragment, CARD, 11, data_role='crossing_separation_only')
            line(edge_group, fragment, WATER, 3.6, '8 5',
                 marker_end='url(#water-arrow)' if edge.get('arrow') and i == len(fragments)-1 else None,
                 data_role='water-flow-fragment', data_fragment_index=i)
    for crossing in crossings:
        marker_group = el(group, 'g', data_non_junction_id=crossing['id'],
                          data_point=json.dumps(crossing['point']), data_interrupt_path=crossing['interrupt_path'],
                          data_gap_display_units=crossing['gap_display_units'], data_junction='false')
        el(marker_group, 'title').text = crossing['reason']
    nodes = {n['id']: n for n in layout['nodes']}
    active_junctions = {j['at'] for j in layout['explicit_junctions'] if j.get('at') in nodes}
    # Labels have independent display offsets; the route points never move.
    labels = {
        'gu-upstream-open': (80, 130, '西北来水\n接续未定位', 'start'),
        'jinyong-north': (380, 149, '金墉城北', 'middle'),
        'daxia': (600, 149, '大夏门下', 'end'),
        'hualin-branch': (708, 132, '入华林园支', 'start'),
        'guangmo-north': (1040, 149, '广莫门北', 'middle'),
        'jianchun-bridge': (1220, 332, '建春门石桥下\n527 年颓桥', 'start'),
        'mashi-bridge': (1390, 450, '马市石桥\n后段接续未定', 'middle'),
        'west-changhe': (330, 412, '西城阊阖\n附近高渠', 'end'),
        'xiyang': (330, 583, '西阳门水段', 'end'),
        'ximing': (330, 804, '西明门\n左支分流', 'end'),
        'jinyang-south': (520, 955, '津阳门南', 'middle'),
        'xuanyang-south': (720, 995, '宣阳门南', 'middle'),
        'south-gate-sequence': (925, 1020, '平昌门南 · 明堂北\n开阳门南 · 太学石经北', 'middle'),
        'southeast-branch': (1105, 957, '城东南分支', 'end'),
        'qingyang-east': (1103, 844, '青阳门东', 'end'),
        'dongyang-east': (1102, 695, '东阳门东', 'end'),
        'old-taicang-west': (1100, 550, '故太仓西', 'end'),
        'luoyang-gou-open': (1100, 470, '北入洛阳沟\n接续未定', 'end'),
        'qianqiu': (615, 425, '千秋门附近', 'start'),
        'palace-front': (765, 620, '宫城阊阖门南', 'start'),
        'dongyang-outlet': (1270, 630, '东阳门桥下 → 阳渠\n汇口位置未定', 'start'),
        'qingyang-right-outlet': (1270, 770, '青阳门右 → 阳渠\n汇口位置未定', 'start'),
        'tianyuan': (873, 324, '天渊池', 'middle'),
        'county-south-pool': (1074, 265, '洛阳县南池\n郦注称故翟泉', 'middle'),
        'copper-west-start': (705, 706, '西侧支', 'end'),
        'copper-east-start': (795, 706, '东侧支', 'start'),
        'copper-west-end': (703, 875, '止于已述段', 'end'),
        'copper-east-end': (797, 875, '南渠接续未定', 'start'),
        'left-pool-branch': None,
        'left-pool': (1290, 838, '左侧无名池', 'start'),
        'fanghu-branch': None,
        'fanghu-outer': (1370, 1060, '城外方湖', 'middle'),
        'ruanqu': (1450, 989, '阮曲', 'middle'),
        'hongchi': (1580, 865, '鸿池陂\n出口未定', 'middle'),
    }
    for node in layout['nodes']:
        x, y, kind = node['x'], node['y'], node['kind']
        attrs = {'data_node_id': node['id'], 'data_kind': kind, 'data_coordinate_space': 'layout_only'}
        if any([x,y] == c['point'] for c in crossings):
            el(group, 'g', data_marker_suppressed='non_junction_crossing', **attrs)
        elif node['id'] in active_junctions:
            el(group, 'circle', cx=x, cy=y, r=5, fill=WATER, stroke=CARD, stroke_width=1.5, **attrs)
        elif kind == 'pool':
            el(group, 'rect', x=x-5, y=y-5, width=10, height=10, fill=CARD, stroke=WATER, stroke_width=2, **attrs)
        elif kind == 'bridge':
            el(group, 'rect', x=x-7, y=y-5, width=14, height=10, fill=CARD, stroke=ROAD, stroke_width=2, **attrs)
        else:
            el(group, 'circle', cx=x, cy=y, r=4.5, fill=CARD, stroke=WATER, stroke_width=1.7,
               stroke_dasharray='2 2' if kind == 'open_terminal' else None, **attrs)
        label = labels.get(node['id'])
        if label:
            lx, ly, value, anchor = label
            lines(group, lx, ly, value, 18, INK if kind != 'open_terminal' else MUTED, 25, anchor)
    # A road-name reference only, distinct from a measured road or new water line.
    text(group, 750, 755, '铜驼街', 12, ROAD, 'middle')
    text(group, 750, 780, '夹路两支', 11, MUTED, 'middle')
    text(group, 440, 770, '太社前 → 太庙南', 17, WATER)
    text(group, 405, 330, '高渠支入城', 17, WATER)
    text(group, 385, 610, '西南绕城', 18, WATER)
    text(group, 1285, 568, '四处横线留缺口，均未证相接', 16, MUTED)
    return transform


def draw_palace(root, roads):
    parent = card(root, [2450, 230, 1090, 455], 'B  宫内横道：撤下直贯解释', 'RD01 · 次序示意，转角位置与全程路缘未定')
    plot = next(p for p in roads['relation_plots'] if p['id'] == 'R21-PLOT-YONGXIANG')
    group = el(parent, 'g', transform='translate(2490 335) scale(1.2)', data_coordinate_space='layout_only')
    for e in plot['edges']:
        line(group, e['layout_points'], ROAD, 4, '9 6', data_road_relation_id=e['id'], data_one_way_traffic='false')
    for n in plot['nodes']:
        el(group, 'circle', cx=n['x'], cy=n['y'], r=5, fill=CARD, stroke=ROAD, stroke_width=2)
    text(group, 50, 217, '千秋门', 19, ROAD)
    text(group, 190, 61, '北折', 19, ROAD, 'middle')
    text(group, 405, 61, '沿北排房后墙向东', 19, ROAD, 'middle')
    text(group, 620, 61, '南折', 19, ROAD, 'middle')
    text(group, 770, 217, '再东出宫', 19, ROAD, 'end')
    text(group, 405, 158, '显阳殿宫院在道路南侧', 20, MUTED, 'middle')
    text(group, 405, 255, '道路宽度因已见部位而异，图中线宽不作量测。', 18, MUTED, 'middle')


def draw_outer(root, roads):
    parent = card(root, [2450, 710, 1090, 680], 'C  外郭道路：回到各自来源图框', 'RD02 · 钱氏2018复原图读线，尚未与全城母框配准')
    delta = next(d for d in roads['deltas'] if d['id'] == 'R21-RD02')
    group = el(parent, 'g', transform='translate(2610 825) scale(.67)', data_coordinate_space='frame-qian2018-source-pixels', data_register_to_r18='false')
    for item in delta['source_geometry_items']:
        geom = item['source_geometry']
        if geom['type'] == 'MultiPoint':
            points = geom['coordinates']
            line(group, points, '#beaa8f', 2.5, '6 8', data_source_record=item['id'], data_role='endpoint_relation_not_source_trace')
            for x, y in points:
                el(group, 'circle', cx=x, cy=y, r=5.5, fill=CARD, stroke=ROAD, stroke_width=2)
            x, y = points[-1]
            if x < 430:
                text(group, x-15, y-17, item['id']+' '+item['name'].replace('外郭御道','').replace('（西门）',''), 21, ROAD)
            else:
                text(group, x-4, y-17, item['id']+' '+item['name'].replace('外郭御道',''), 21, ROAD, 'end')
        else:
            for points in geom['coordinates']:
                line(group, points, ROAD, 3.5, data_source_record=item['id'], data_role='source_reconstruction_trace',
                     data_source_points=json.dumps(points, separators=(',', ':')))
            x, y = geom['coordinates'][0][0]
            if item['id'] == 'O04':
                text(group, x-65, y+26, 'O04 承明', 20, ROAD, 'end')
            elif item['id'] in ('O05','O06'):
                text(group, x+(-25 if item['id']=='O05' else 35), 125, item['id']+' '+('大夏' if item['id']=='O05' else '广莫'), 20, ROAD, 'end' if item['id']=='O05' else 'start')
            else:
                text(group, x+(-18 if item['id']=='O11' else 20), 712, item['id']+' '+('平昌' if item['id']=='O11' else '开阳'), 20, ROAD, 'end' if item['id']=='O11' else 'start')
    text(parent, 2480, 1358, '5 路保留原读线；6 组只显示门端关系，不据端点补出实测道路。', 21, MUTED)


def draw_baima(root):
    parent = card(root, [2450, 1415, 1090, 325], 'D  白马坊：中央纵街接南坊门', 'RD03 · 局部关系不复制为全城坊格')
    y = 1565
    labels = [('中央纵街',2500),('南坊门缺口',2855),('西阳门外大道',3200)]
    for (name, x), index in zip(labels, range(3)):
        el(parent, 'rect', x=x, y=y-28, width=270, height=64, rx=6, fill='#f7f0e4', stroke='#cbb18d', stroke_width=1.5)
        text(parent, x+135, y+13, name, 25, ROAD, 'middle')
    line(parent, [[2770,y+4],[2855,y+4]], ROAD, 3, '7 6')
    line(parent, [[3125,y+4],[3200,y+4]], ROAD, 3, '7 6')
    lines(parent, 2480, 1655, ['40 / 86 米为街间距；22 米为已见中央纵街宽。',
                             '坊门至中央横街的距离、完整路缘和共同坐标仍缺。'], 22, MUTED, 34)


def draw_notes(root):
    specs = [
        ('E  洛、伊、瀍、涧与金谷  / WD11',
         ['伊水经圜丘东，东北入洛；瀍水入谷／千金渠。',
          '涧、谷与金谷各按原文关系登记，汇口坐标仍缺。',
          '不以1997／1999现代洛河线代替北魏岸线。']),
        ('F  永桥与城东桥道接口  / RD04',
         ['宣阳门外御道 ┄ 北岸未定 ┄ 永桥 ┄ 南岸未定。',
          '桥南馆里道保留独立路段；“四里”不换算成定位。',
          '建春第一桥、东石桥、七里桥保持不同对象。']),
        ('G  池苑包含与地下联系  / WD08、14',
         ['金墉绿水池、园内方湖和城外方湖分别登记。',
          '濛汜的夏水冬竭保留；池群地下联系不全互连。',
          '位于园内、寺内，不等于已知供水或排水路径。']),
        ('H  城东异读与分洪分期  / WD10、12',
         ['七里涧传本文序与移接解释并列，汇口不强定。',
          '北绕水与西绕水的上游分水点没有自动连线。',
          '张方沟、内城壕、引洛和洪水旁泄各保留时相。']),
        ('I  千秋门与宫西水道  / WD13',
         ['三条魏晋石渠、另见排水券渠、汉及北魏另期遗迹分列。',
          '西南角池渠、北侧探沟与千秋门不是同一发掘窗口。',
          '宫东仓区砖渠走向不能推出其南北水流方向。']),
        ('J  本轮覆盖与下一步',
         ['84 道路记录、34 水系旧项、100 段关系均有去向。',
          '5 项水体身份补充；同框新古岸线仍为 0。',
          '优先补1993、2011、2016原图及白马坊分期总平面。']),
    ]
    for i, (title, values) in enumerate(specs):
        x, y = 60+(i%3)*1170, 1780+(i//3)*250
        parent = card(root, [x,y,1140,225], title)
        lines(parent,x+28,y+95,values,23,MUTED,39)


def catalog(roads, water, audit):
    r_sources = {s['id']:s for s in roads['sources']}
    w_sources = {s['id']:s for s in water['sources']}
    items = []
    for d in roads['deltas']:
        refs = [{'label': r_sources[s]['title'], 'url': r_sources[s]['url']} for s in d.get('evidence_ids',[]) if s in r_sources]
        if not refs:
            refs = [{'label':'既有道路来源与局部记录', 'url':'https://mechgouki.github.io/luoyang-city/luoyang-all-roads.html'}]
        items.append({'id':d['id'],'kind':'road','status':'display_correction' if d['id']=='R21-RD01' else 'relative',
                      'status_label':d['status'],'title':d['name'],'summary':d['change'],
                      'limitation':'；'.join(d.get('unknowns',[])[:3])+'。','sources':refs,
                      'legacy_ids':d['legacy_ids'],'source_record':'roads-evidence.json#/deltas/'+str(roads['deltas'].index(d))})
    labels = {'source_geometry':'局部来源几何','textual_candidate':'文献水路关系','topology_only':'关系或分期记录','excluded_other_period':'其他时期，排除盛时主线'}
    for d in water['map_deltas']:
        refs = [{'label':w_sources[s].get('title',s),'url':w_sources[s]['url']} for s in d.get('source_ids',[]) if s in w_sources and w_sources[s].get('url')]
        items.append({'id':d['id'],'kind':'water','status':d['route_status'],'status_label':labels.get(d['route_status'],d['route_status']),
                      'title':d['title'],'summary':d['reading'],'limitation':'；'.join(d['cannot_infer'][:3]),'sources':refs,
                      'legacy_ids':d['legacy_water_ids']+d['legacy_relation_ids'],
                      'source_record':'water-evidence.json#/map_deltas/'+str(water['map_deltas'].index(d))})
    result = {'schema':'luoyang-roads-water-r21-catalog-v1','version':VERSION,'items':items,
              'coverage':{'roads':audit['road_crosswalk'],'waters':audit['water_crosswalk'],
                          'water_relations':water['relation_coverage_index'],'supplemental_water_records':water['supplemental_water_records']},
              'counts':{'decisions':len(items),'road_records':len(audit['road_crosswalk']),
                        'water_records':len(audit['water_crosswalk']),'water_relations':len(water['relation_coverage_index']),
                        'supplemental_water_records':len(water['supplemental_water_records'])},
              'full_city_reconstruction_complete':False,'new_ancient_coordinates':0}
    dump('catalog.json',result)
    with (OUT/'catalog.csv').open('w',encoding='utf-8-sig',newline='') as stream:
        writer=csv.writer(stream, lineterminator='\n')
        writer.writerow(['group','id','name','status','related_decision','source','limitation'])
        for d in items:
            writer.writerow(['本轮判断',d['id'],d['title'],d['status_label'],d['id'],d['source_record'],d['limitation']])
        for d in audit['road_crosswalk']:
            ids=[x['id'] for x in roads['deltas'] if d['record_id'] in x['legacy_ids']]
            writer.writerow(['旧道路',d['record_id'],d['name'],d['mapping_status'],';'.join(ids),d['source_pointer'],'候选点不是完整路线'])
        for d in audit['water_crosswalk']:
            ids=[x['id'] for x in water['map_deltas'] if d['record_id'] in x['legacy_water_ids']]
            writer.writerow(['旧水系',d['record_id'],d['name'],d['mapping_status'],';'.join(ids),d['source_pointer'],'非古河岸定位完成'])
        for d in water['relation_coverage_index']:
            writer.writerow(['水系分段',d['id'],d['title'],d['route_status'],d['map_delta_id'],d['source_ref']['path']+'#'+d['source_ref']['pointer'],d['limit_inherited']])
        for d in water['supplemental_water_records']:
            writer.writerow(['水体补充',d['id'],d.get('name',d.get('title','')),d['route_status'],d['delta_id'],'water-evidence.json','不新增古代岸线或渠道坐标'])
    return result


def pdf():
    import cairosvg
    from pypdf import PdfReader,PdfWriter,Transformation
    writer = PdfWriter()
    width, height = 1190.551181, 841.889764
    for name in ('city-backbone.svg','network.svg'):
        raw = cairosvg.svg2pdf(bytestring=(OUT/name).read_bytes())
        page = PdfReader(io.BytesIO(raw)).pages[0]
        scale = min(width/float(page.mediabox.width),height/float(page.mediabox.height))
        x=(width-float(page.mediabox.width)*scale)/2
        y=(height-float(page.mediabox.height)*scale)/2
        destination=writer.add_blank_page(width=width,height=height)
        destination.merge_transformed_page(page,Transformation().scale(scale).translate(x,y))
    writer.add_metadata({'/Title':'北魏洛阳 · 道路与水系骨架 R21','/Author':'历史研究项目','/Subject':'同源鸟瞰与非比例关系图；全城古岸线尚未定位完成'})
    with (OUT/'roads-water-r21-atlas.pdf').open('wb') as stream:
        writer.write(stream)


def main():
    import cairosvg
    roads,water,audit,layout=(read(n) for n in ('roads-evidence.json','water-evidence.json','baseline-audit.json','network-water-layout.json'))
    assert len(layout['edges'])==12 and len(water['relation_coverage_index'])==100
    root=ET.Element('{'+SVG+'}svg',{'width':str(SIZE[0]),'height':str(SIZE[1]),'viewBox':f'0 0 {SIZE[0]} {SIZE[1]}','data-coordinate-space':'layout_only','data-geographic-registration':'false'})
    el(root,'title').text='北魏洛阳道路与水系关系总图：非比例、非古岸线'
    el(root,'rect',x=0,y=0,width=SIZE[0],height=SIZE[1],fill=PAPER)
    text(root,70,65,'历史研究项目 / 北魏洛阳 / 道路与水系 R21',27,MUTED)
    text(root,70,140,'道路转折与水流接续，在同一页逐段核对',58,INK,weight=600)
    text(root,70,191,'各图框坐标含义独立；箭头表示水流，褐色路段不表示单向交通。空心断口保留尚未证实的接续。',26,MUTED)
    transform=draw_water(root,layout)
    draw_palace(root,roads);draw_outer(root,roads);draw_baima(root);draw_notes(root)
    line(root,[[70,2310],[3530,2310]],LIGHT,2)
    text(root,70,2358,'本图供研究联读：已有来源标位见同源地面图；图上距离、角度和水线宽度不作古代量测。',25,MUTED)
    text(root,3530,2358,'roads-water-r21.1  /  2026.11.30',25,MUTED,'end')
    raw=ET.tostring(root,encoding='utf-8',xml_declaration=True)
    (OUT/'network.svg').write_bytes(raw)
    cairosvg.svg2png(bytestring=raw,write_to=str(OUT/'network.png'))
    report={'schema':'luoyang-roads-water-r21-network-v1','version':VERSION,'coordinate_space':'layout_only',
            'geographic_registration':False,'transform_to_r18':None,'canvas':list(SIZE),'water_display_transform':transform,
            'water_nodes':layout['nodes'],'water_paths':layout['edges'],'explicit_junctions':layout['explicit_junctions'],
            'non_junction_crossings':layout['draw_rules']['non_junction_crossings'],
            'road_relation_plots':roads['relation_plots'],
            'outer_road_source_frame':next(d for d in roads['deltas'] if d['id']=='R21-RD02'),
            'card_only_water_deltas':[d['id'] for d in layout['cards']],
            'rendered_decision_ids':[d['id'] for d in roads['deltas']]+[d['id'] for d in water['map_deltas']],
            'source_inputs_sha256':{n:sha((OUT/n).read_bytes()) for n in ('roads-evidence.json','water-evidence.json','network-water-layout.json','baseline-audit.json')},
            'display_rules':['跨线白间隔只为避免误认汇合；只有声明节点实点表示分流。','标注偏移不移动路线点。','源图读线与端点关系分开。','同框新古河岸为0。']}
    dump('network.json',report)
    c=catalog(roads,water,audit)
    pdf()
    print(json.dumps({'network_px':SIZE,'water_paths':len(layout['edges']),'catalog':c['counts'],'pdf_pages':2},ensure_ascii=False))


if __name__=='__main__':
    main()
