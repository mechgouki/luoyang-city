"""Printable north-up views of the common plan and the original drawing strokes."""
import math
from html import escape


def plate(data, angle):
    sine, cosine = math.sin(math.radians(angle)), math.cos(math.radians(angle))
    scale = min(1870/28100, 870/(11000*sine))

    def project(point):
        east, north, *z = point
        up = z[0] if z else 0
        return 1000 + (east-3550)*scale, 585 - ((north+2500)*sine + up*cosine)*scale

    def line(points, color, width, fill='none', extra=''):
        vertices = ' '.join('%.3f,%.3f' % project(p) for p in points)
        return (f'<polyline points="{vertices}" fill="{fill}" stroke="{color}" '
                f'stroke-width="{width}" stroke-linejoin="round" {extra}/>')

    def label(x,y,value,size=20):
        return (f'<text x="{x}" y="{y}" font-size="{size}" fill="#1f4036" '
                f'stroke="#faf8ef" stroke-width="5" paint-order="stroke">{escape(value)}</text>')

    title = '全域平面' if angle==90 else '高视角鸟瞰'
    elements = ['<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 2000 1130" width="2000" height="1130" '
                'font-family="Noto Sans CJK SC,sans-serif"><rect width="100%" height="100%" fill="#faf8ef"/>',
                label(55,64, '北魏洛阳 · ' + title, 38),
                label(56,108, f'516—528 年　｜　俯角 {angle}°　｜　赭色为道路，蓝色为水系，墨绿为墙址与基址。圆点为图符。'),
                label(1850,94,'北 ↑',30)]
    for f in data['features']:
        geom = f['geometry']
        if geom['type']=='Point':
            continue
        paths = [geom['coordinates']] if geom['type']=='LineString' else geom['coordinates']
        dashed = any(tag in f['id'] for tag in ('outer-city','underground'))
        for path in paths:
            elements.append(line(path,'#365b48',2,extra='stroke-dasharray="6 5"' if dashed else ''))
    for key, segment in data['segments'].items():
        color = '#237795' if segment['domain']=='water' else '#ac6538'
        points = segment['world']
        elements.append(f'<g data-id="{escape(key)}"><title>{escape(segment["name"])}</title>')
        if len(points)==1:
            x,y = project(points[0])
            elements.append(f'<circle cx="{x}" cy="{y}" r="3.2" fill="{color}"/>')
        else:
            elements.append(line(points,color,2.2 if segment['domain']=='water' else 1.6,
                                 extra='stroke-dasharray="6 4"' if key=='SLW01' else ''))
        elements.append('</g>')
    if angle<90:
        def depth(m):
            vertices = m['world_vertices']
            return sum(n*cosine-z*sine for e,n,z in vertices)/len(vertices)
        for m in sorted(data['meshes'], key=depth, reverse=True):
            color = '#44534e' if m['part'].startswith('roof') else '#ad694f'
            elements.append(line(m['world_vertices'],color,0.45,color if m['primitive']=='polygon' else 'none'))
    for key, name, dx, dy in [('geo-taiji-hall-reference','太极殿',22,-12),
                              ('geo-yongning-pagoda-reference','永宁寺',-91,6),
                              ('geo-jianchun-gate','建春门',14,3)]:
        p = next(f for f in data['features'] if f['id']==key)
        x,y = project(p['geometry']['coordinates'])
        elements.append(label(x+dx, y+dy, name))
    x,y = project(data['segments']['S26-YONG-CROSS']['world'][1])
    elements.extend([label(x+22,y+10,'洛水'),label(55,1050,'全图含 188 条线迹及 9 个点符。各图分期和套合条件不同，交叉处仅表示图面叠合。建筑上部为示意体量。'),
                     label(55,1092,'来源　盛时洛阳全城平面、研究鸟瞰与道路水系总图。逐段出处见 mechgouki.github.io/luoyang-city/high-view-r30/ 。',18),'</svg>'])
    return ''.join(elements).encode()
