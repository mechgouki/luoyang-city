"""Draw the audit from the published source paths; artwork pixels use their own frame."""
import base64
import io
import math
from html import escape
from textwrap import wrap

from PIL import Image

CREAM = '#faf7ef'
INK = '#203c36'
GREEN = '#176551'
RED = '#a14731'
GOLD = '#926723'
FONT = 'Noto Sans CJK SC, sans-serif'


def text(x, y, label, size=16, color=INK, **attrs):
    extra = ' '.join(f'{k.replace("_", "-")}="{v}"' for k, v in attrs.items())
    return f'<text x="{x}" y="{y}" font-family="{FONT}" font-size="{size}" fill="{color}" {extra}>{escape(str(label))}</text>'


def svg(w, h, body):
    return (f'<svg xmlns="http://www.w3.org/2000/svg" xmlns:xlink="http://www.w3.org/1999/xlink" '
            f'viewBox="0 0 {w} {h}" width="{w}" height="{h}">{body}</svg>')


def background(w, h):
    return f'<rect width="{w}" height="{h}" fill="{CREAM}"/>'


def path(points, project, stroke, width, fill='none', close=False):
    coords = ' '.join(f'{x:.2f},{y:.2f}' for x, y in map(project, points))
    tag = 'polygon' if close else 'polyline'
    return f'<{tag} points="{coords}" stroke="{stroke}" stroke-width="{width}" fill="{fill}" stroke-linejoin="round"/>'


def badge(at, offset, key):
    x,y = at
    bx,by = x+offset[0],y+offset[1]
    return (f'<path d="M{x:.2f} {y:.2f} L{bx:.2f} {by:.2f}" stroke="white" stroke-width="3.5"/>'
            f'<path d="M{x:.2f} {y:.2f} L{bx:.2f} {by:.2f}" stroke="{INK}" stroke-width="1.5"/>'
            f'<circle cx="{x:.2f}" cy="{y:.2f}" r="2.7" fill="white" stroke="{INK}"/>'
            f'<circle cx="{bx:.2f}" cy="{by:.2f}" r="12" fill="{INK}" stroke="white" stroke-width="1.5"/>'
            + text(round(bx,2),round(by+4,2),key,11,'white',text_anchor='middle'))


def plan_panel(scene, segments, items):
    def project(p):
        return (30+(p[0]+75)*.51, 34+(-694-p[1])*.51)
    elements=[background(450,620),'<defs><clipPath id="corefield"><rect x="10" y="15" width="430" height="565"/></clipPath></defs><g clip-path="url(#corefield)">']
    for feature in scene['source_geometry_features']:
        name=feature['id']
        if name in ('geo-tongtuo-avenue','geo-tongtuo-cross-street') or 'underground' in name or name.endswith('-FOUNDATION'): continue
        if name!='geo-palace-walls' and 'changhe-gate' not in name and 'r11-yongning-' not in name: continue
        geom=feature['geometry']
        color = GREEN if 'yongning' in name else '#697769'
        if geom['type']=='Point':
            x,y=project(geom['coordinates'])
            elements.append(f'<circle cx="{x:.2f}" cy="{y:.2f}" r="2.5" fill="{color}"/>')
            continue
        polys=geom['coordinates'] if geom['type'] in ('MultiLineString','Polygon') else [geom['coordinates']]
        for poly in polys:
            elements.append(path(poly,project,color,1.9,'#d4dfca' if geom['type']=='Polygon' else 'none',geom['type']=='Polygon'))
    for s in segments:
        elements.append(path(s['world'],project,RED if s['id'].startswith('R01') else GOLD,2.3))
    elements.append('</g>')
    shifts=[(31,-28),(-8,28),(34,5),(-24,19),(-34,-22)]
    elements.extend(badge(project(row['plan']),ofs,row['id']) for row,ofs in zip(items,shifts))
    elements.extend([text(23,44,'北 ↑',16),text(26,599,'母图绘图尺度',13),'<path d="M132 591v5h51v-5" stroke="#233d34" fill="none"/>',text(191,598,'100 m',13),
                     text(290,598,'局部轮廓单点套合',12)])
    return ''.join(elements)


def art_panel(im,items,prior=False):
    crop=im.crop((300,210,1160,695)).convert('RGB')
    stream=io.BytesIO()
    crop.save(stream,'JPEG',quality=92,subsampling=0)
    data=base64.b64encode(stream.getvalue()).decode()
    elements=[f'<image width="860" height="485" xlink:href="data:image/jpeg;base64,{data}"/>']
    for row,ofs in zip(items,[(9,-54),(35,-19),(48,-9),(-25,37),(-55,-16)]):
        pos=(290,395) if prior and row['id']=='04' else row['art']
        elements.append(badge(pos,ofs,row['id']))
    return ''.join(elements)


def road_detail(segments):
    def project(p):
        return (198+(p[0]-314)*30,72+(p[1]-327)*30)
    out=[background(365,142),'<defs><clipPath id="roadcrop"><rect x="4" y="3" width="357" height="135"/></clipPath></defs><g clip-path="url(#roadcrop)">']
    for s in segments:
        color=RED if s['id'].startswith('R01') else GOLD
        out.append(path(s['raw'],project,color,2.8))
        for endpoint in (s['raw'][0],s['raw'][-1]):
            x,y=project(endpoint)
            out.append(f'<circle cx="{x:.1f}" cy="{y:.1f}" r="3" stroke="{color}" fill="{CREAM}"/>')
    out+=['</g>',text(10,22,'06a 原图断笔放大',14),text(218,37,'纵三 · 北笔',12,RED),text(14,92,'横二',12,GOLD),text(219,121,'纵三 · 南笔',12,RED)]
    return ''.join(out)


def nested(body,x,y,w,h,view):
    return f'<svg x="{x}" y="{y}" width="{w}" height="{h}" viewBox="0 0 {view}">{body}</svg>'


def plate(plan, art, road, items):
    out=[background(1400,920),text(40,54,'盛时洛阳 · 宫城南门与永宁寺空间校核',34),text(42,86,'516—528 年　｜　两图同号对应；平面取研究母图，鸟瞰保留原画透视。',18),
         text(42,135,'研究平面',23),text(526,135,'修订后的《盛时洛阳》局部',23),
         nested(plan,38,151,456,628,'450 620'),nested(art,525,151,838,473,'860 485'),
         nested(road,525,643,358,140,'365 142'),text(904,677,'宫前路口',21),
         text(904,715,'报告记丁字交会。横街经过纵道断笔区，',17),text(904,746,'保留两个纵道笔端，不落精确交点。',17)]
    out.append('<path d="M40 795H1360" stroke="#bcc8bb"/>')
    for i,row in enumerate(items):
        out.append(text(43+i*265,835,row['id']+'　'+row['name'],19))
    out.extend([text(42,875,'门基、寺院总平面按原图等比缩放，跨图共用实测控制点为零。距离与方位的误差未获独立测定。',16),
                text(42,901,'来源　申遗附录37与图06a、《洛阳伽蓝记》卷一、永宁寺遗址总平面（重刊图二右）。',14)])
    return svg(1400,920,''.join(out))


def table_plate(items):
    out=[background(1400,920),text(42,56,'核心区逐项校核表',34),text(43,89,'编号与对照图一致。原图、定位和分期限制逐项列出，完整出处及逐笔端点见专题网页。',18)]
    for x,label in [(43,'对象与出处'),(205,'依据与原画'),(700,'修订决定'),(1077,'未定事项')]:
        out.append(text(x,140,label,20))
    for i,row in enumerate(items):
        y=168+i*145
        out.append(f'<path d="M40 {y-8}H1360" stroke="#bdc7b6"/>')
        out.extend([text(43,y+20,row['id']+' '+row['name'],17),text(43,y+54,row['decision'],14,RED)])
        out.append(text(43,y+81,' · '.join(row['sources']),13))
        period = ('曹魏至北魏','魏晋至北魏综合图','北魏文献、跨期路迹','516年立寺','北魏寺址')[i]
        out.append(text(43,y+108,period,13))
        for x,msg,n in [(205,row['basis']+' 原画：'+row['before'],28),(700,row['action'],21),(1077,row['gap'],16)]:
            lines=wrap(msg,n)
            for k,line in enumerate(lines): out.append(text(x,y+19+k*22,line,15))
    out.append(text(42,908,'研究平面和首页画面各有独立坐标。画面读点仅用来定位画中对象。',14))
    return svg(1400,920,''.join(out))
