"""R22 source-segment plates. Both views consume the same 2-D world vertices."""
import json
import math
from html import escape
from pathlib import Path


PAPER = '#faf7ef'
INK = '#26362f'
SECONDARY = '#536158'
WALL = '#9eaa97'
ROAD = '#96512b'
DITCH = '#1d6670'
INNER_WALLS = ('geo-inner-wall-aboveground', 'geo-inner-wall-underground', 'geo-palace-walls')
LOCAL_KEYS = {
    'YN11-ROAD-JINYANG-W': ('A', '津阳门大道西边'), 'YN11-ROAD-JINYANG-E': ('B', '津阳门大道东边'),
    'YN11-DITCH-E-W': ('C', '寺东沟西边'), 'YN11-DITCH-E-E': ('D', '寺东沟东边'),
    'YN11-ROAD-LANE-E': ('E', '坊间路东边'),
}


def label(x, y, value, size=14, ink=INK, extra=''):
    return f'<text x="{x:.2f}" y="{y:.2f}" font-size="{size}" fill="{ink}" {extra}>{escape(str(value))}</text>'


def point_string(points):
    return ' '.join(f'{x:.5f},{y:.5f}' for x, y in points)


def source_lines(feature):
    geometry = feature['geometry']
    if geometry['type'] == 'LineString':
        return [geometry['coordinates']]
    if geometry['type'] in ('Polygon', 'MultiLineString'):
        return geometry['coordinates']
    raise ValueError(f"Unexpected reference geometry {feature['id']}: {geometry['type']}")


def bounds(points):
    x, y = zip(*points)
    return min(x), min(y), max(x), max(y)


def frame_corners(box):
    a, b, c, d = box
    return [(a, b), (c, b), (c, d), (a, d), (a, b)]


def padded(box, metres):
    a, b, c, d = box
    return a-metres, b-metres, c+metres, d+metres


class Viewport:
    """Fit a projected source frame uniformly, keeping camera orientation intact."""

    def __init__(self, matrix, world_box, screen_box):
        self.matrix = matrix
        self.world_box = world_box
        self.screen_box = screen_box
        a, b, c, d = bounds(self.raw(*p) for p in frame_corners(world_box))
        x, y, w, h = screen_box
        self.scale = min(w/(c-a), h/(d-b))
        self.translation = (x+w/2-(a+c)*self.scale/2, y+h/2-(b+d)*self.scale/2)

    def raw(self, x, y, z=0):
        return tuple(row[0]*x + row[1]*y + row[2]*z for row in self.matrix)

    def project(self, point):
        return tuple(s*v+t for s, v, t in zip((self.scale, self.scale), self.raw(*point), self.translation))

    def attributes(self):
        return (f'data-ground-projection="{escape(json.dumps(self.matrix))}" '
                f'data-uniform-scale="{self.scale}" data-translation="{escape(json.dumps(self.translation))}"')


def context_paths(features, viewport, ids):
    result = []
    for fid in ids:
        feature = features[fid]
        dashed = feature.get('source_rendering', {}).get('line_style') == 'dashed' or fid.startswith('r11-yongning')
        for line in source_lines(feature):
            pts = point_string(viewport.project(p) for p in line)
            dash = 'stroke-dasharray="3 2"' if dashed else ''
            result.append(f'<polyline data-reference="{fid}" points="{pts}" fill="none" stroke="{WALL}" stroke-width="1.55" {dash}/>')
    return ''.join(result)


def mass_reference(meshes, order, viewport, local=False):
    result = ['<g data-context="r20-conditional-massing" opacity=".76" aria-label="R20 条件体量，高度为展示单位">']
    for mesh_id in order:
        mesh = meshes[mesh_id]
        if local and not mesh['object_id'].startswith('r17-yongning-'):
            continue
        points = point_string(viewport.project(p) for p in mesh['world_vertices'])
        primitive = mesh['primitive']
        # R20 orders surfaces back to front; color is a neutral reference wash.
        light = min(236, round(65 + 165*mesh['schematic_shading_factor']))
        fill = f'rgb({light},{light},{light-7})' if primitive == 'polygon' else 'none'
        dashed = f' stroke-dasharray="{mesh["stroke_dasharray"]}"' if mesh['stroke_dasharray'] else ''
        result.append(f'<{primitive} data-mesh="{mesh_id}" points="{points}" fill="{fill}" stroke="#9eaa97" stroke-width=".52" opacity="{mesh["opacity"]}"{dashed}/>')
    result.append('</g>')
    return ''.join(result)


def length_anchor(points, fraction=.5):
    lengths = [math.dist(a, b) for a, b in zip(points, points[1:])]
    target = sum(lengths)*fraction
    for a, b, length in zip(points, points[1:], lengths):
        if length and target <= length:
            return a[0]+(b[0]-a[0])*target/length, a[1]+(b[1]-a[1])*target/length
        target -= length
    return points[-1]


def text_positions(projected, screen_box, short_names):
    """Place marginal annotations near the ink without altering any source geometry."""
    x0, y0, width, height = screen_box
    point_cloud = [p for pts in projected.values() for p in pts]
    occupied = []
    result = {}
    for sid, points in projected.items():
        short = short_names[sid]
        w = max(16, len(short)*6.25+5)
        h = 13
        best = None
        for fraction in (.5, .3, .7):
            px, py = length_anchor(points, fraction)
            for offset in (10, 18, 28, 40, 58, 74):
                for dx, dy in ((0,-1), (1,0), (-1,0), (0,1), (1,-1), (-1,-1), (1,1), (-1,1)):
                    cx, cy = px+dx*(w/2+offset), py+dy*(h/2+offset)
                    a, b, c, d = cx-w/2, cy-h/2, cx+w/2, cy+h/2
                    if a < x0 or b < y0 or c > x0+width or d > y0+height:
                        continue
                    intersections = sum(a-2 < e and l < c+2 and b-2 < f and t < d+2 for l,t,e,f in occupied)
                    occluded = sum(a-1 < x < c+1 and b-1 < y < d+1 for x,y in point_cloud)
                    score = intersections*2000 + occluded*12 + math.dist((cx,cy),(px,py)) + abs(fraction-.5)*9
                    if best is None or score < best[0]:
                        best = score, (a,b,c,d), (px,py,cx,cy)
        if best is None:
            raise ValueError(f'No space for annotation {sid}')
        occupied.append(best[1]); result[sid] = best[2]
    return result


def segment_links(rows, viewport, annotate, local=False):
    projected = {row['id']: [viewport.project(p) for p in row['points']] for row in rows}
    aliases = {row['id']: LOCAL_KEYS[row['feature_id'].removeprefix('r11-yongning-')][0] if local else row['id'] for row in rows}
    labels = text_positions(projected, viewport.screen_box, aliases) if annotate else {}
    result = []
    for row in rows:
        sid = escape(row['id'], quote=True)
        name = escape(row['name'])
        points = projected[row['id']]
        pts = point_string(points)
        ditch = 'DITCH' in row['feature_id']
        colour = DITCH if ditch else ROAD
        dash = 'stroke-dasharray="6 2 1 2 1 2"' if ditch else 'stroke-dasharray="7 2 1 2"' if local else ''
        result.append(f'<a href="#{sid}" data-segment="{sid}" tabindex="0" aria-label="{sid} {name}"><title>{sid}　{name}</title>')
        result.append(f'<polyline class="r22-hit" points="{pts}" fill="none" stroke="transparent" stroke-width="10"/>')
        result.append(f'<polyline class="r22-stroke" data-path-segment="{sid}" points="{pts}" fill="none" stroke="{colour}" stroke-width="{1.4 if local else 2.15}" {dash}/>')
        for endpoint in (points[0], points[-1]):
            result.append(f'<circle class="r22-end" cx="{endpoint[0]:.5f}" cy="{endpoint[1]:.5f}" r="{2.1 if local else 2.5}" stroke="{colour}" stroke-width="1.15" fill="{PAPER}"/>')
        if annotate:
            ax, ay, tx, ty = labels[row['id']]
            # A fine dotted annotation leader ends at the label, not another segment.
            result.append(f'<path d="M{ax:.2f},{ay:.2f} L{tx:.2f},{ty:.2f}" stroke="#817c70" stroke-width=".75" stroke-dasharray="1.1 1.6" fill="none"/>')
            width = max(16, len(aliases[row['id']])*6.6+4)
            result.append(f'<rect x="{tx-width/2:.2f}" y="{ty-7:.2f}" width="{width:.2f}" height="13" rx="1.5" fill="{PAPER}"/>')
            result.append(label(tx, ty+3.5, aliases[row['id']], 11, colour, 'class="r22-label" text-anchor="middle" font-family="monospace" font-weight="bold"'))
        result.append('</a>')
    return ''.join(result)


def north(viewport, x, y):
    a, b = viewport.raw(0, 1)
    length = math.hypot(a,b)
    dx, dy = a/length, b/length
    end_x, end_y = x+20*dx, y+20*dy
    bx, by = x+10*dx, y+10*dy
    triangle = [(end_x,end_y), (bx-3*dy,by+3*dx), (bx+3*dy,by-3*dx)]
    return (f'<path d="M{x},{y} L{end_x:.2f},{end_y:.2f}" stroke="{INK}"/>'
            f'<polygon points="{point_string(triangle)}" fill="{INK}"/>' + label(x+19,y-7,'框北',12))


def panel(x,y,w,h,title,desc):
    return (f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="4" fill="{PAPER}" stroke="#c9c9ba"/>'
            + label(x+16,y+27,title,18,INK,'font-weight="bold"') + label(x+16,y+48,desc,13,SECONDARY))


def make_map(root: Path, segments: list, view: str) -> str:
    if view not in ('plan','axon'):
        raise ValueError('view must be plan or axon')
    root = Path(root)
    plan = json.loads((root/'research/homepage-plan-r18/plan.json').read_bytes())
    camera = json.loads((root/'research/city-panorama-r20/camera.json').read_bytes())
    feats = {f['id']:f for f in plan['features']}
    matrix = [[1,0,0],[0,-1,0]] if view == 'plan' else camera['raw_projection_matrix']
    title = '道路与水系连接图' if view == 'plan' else '道路与水系研究鸟瞰'
    city = [row for row in segments if row.get('points') and not row['feature_id'].startswith('r11-yongning-')]
    local = [row for row in segments if row.get('points') and row['feature_id'].startswith('r11-yongning-')]
    all_city_pts = [p for row in city for p in row['points']] + [p for fid in INNER_WALLS for line in source_lines(feats[fid]) for p in line]
    inner_bounds = padded(bounds(all_city_pts), 120)
    inner_view = Viewport(matrix,inner_bounds,(44,170,650,420))
    local_bounds = padded(bounds(p for row in local for p in row['points']), 35)
    local_view = Viewport(matrix,local_bounds,(748,379,263,208))
    whole_view = Viewport(matrix,plan['frame']['source_bounds_xy_m'],(742,157,261,135))
    meshes, order = {}, []
    if view == 'axon':
        scene = json.loads((root/'research/city-panorama-r20/scene.json').read_bytes())
        meshes = {m['id']:m for m in scene['surface_meshes']}
        order = next(v['drawn_mesh_ids'] for v in camera['views'] if v['id']=='city')
    prefix = 'r22-'+view
    result = [f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1260 745" width="1260" height="745" role="group" aria-labelledby="{prefix}-title {prefix}-desc" font-family="Noto Sans CJK SC, Microsoft YaHei, sans-serif" data-map-view="{view}">',
              f'<title id="{prefix}-title">{title} · 北魏洛阳</title><desc id="{prefix}-desc">全域位置、内城与永宁寺图窗。点选段号或来源线可查证据。空心圆表示图线端点，古代接续另核。</desc>',
              '<style>.r22-label{stroke:none}a[data-segment]:focus .r22-stroke,a[data-segment]:hover .r22-stroke{stroke:#942642;stroke-width:4px}a[data-segment]:focus .r22-label,a[data-segment]:hover .r22-label{fill:#942642}</style>',
              '<rect width="1260" height="745" fill="#eeeade"/>',
              label(28,32,'北魏洛阳　／　道路与水系',14,SECONDARY),label(28,74,title,34,INK,'font-family="Noto Serif CJK SC, serif" font-weight="bold"'),
              label(1230,34,'公元 516—528 年　·　目标时层',14,SECONDARY,'text-anchor="end"'),
              label(1230,69,'共同母框平面' if view=='plan' else 'R20 轴测投影　方位 15° ／ 仰角 35°',15,INK,'text-anchor="end"'),
              panel(24,100,690,535,'内城道路','06a 图中各笔段独立编号。选择段号，可查原图位置及两端的接续依据。'),
              panel(728,100,508,208,'全城位置','灰线为来源图的城垣及外郭相关遗存。'),
              panel(728,321,508,314,'永宁寺道路与东沟','图二右图的五条边线；在共同母框中为候选绑定。')]
    result.append(f'<g data-window="whole" {whole_view.attributes()}>')
    result.append(context_paths(feats,whole_view,('geo-outer-city-related-remains',*INNER_WALLS)))
    result.append(f'<polyline points="{point_string(whole_view.project(p) for p in frame_corners(inner_bounds))}" fill="none" stroke="#72705e" stroke-dasharray="5 3"/></g>')
    result.extend([label(1014,197,'虚框取景',16,INK,'font-weight="bold"'), label(1014,223,'左图放大内城道路。',13,SECONDARY),label(1014,246,'图外水陆接口见依据表。',13,SECONDARY)])
    result.append(f'<g data-window="inner" {inner_view.attributes()}>')
    result.append(context_paths(feats,inner_view,INNER_WALLS))
    result.append(f'<polyline points="{point_string(inner_view.project(p) for p in frame_corners(local_bounds))}" fill="none" stroke="#686e62" stroke-dasharray="5 3"/>')
    if meshes:
        result.append(mass_reference(meshes,order,inner_view))
    result.append(segment_links(city,inner_view,True));result.append('</g>')
    result.append(north(inner_view,66,190))
    result.append(label(42,619,('灰线为城墙参照　／　小虚框为永宁寺图窗' + ('　／　建筑为 R20 条件体量' if meshes else '')),13,SECONDARY))
    result.append(f'<g data-window="yongning" {local_view.attributes()}>')
    context = [fid for fid in feats if fid.startswith('r11-yongning-YN11-WALL-')] + ['r11-yongning-YN11-TOWER-FOUNDATION']
    result.append(context_paths(feats,local_view,context))
    if meshes:
        result.append(mass_reference(meshes,order,local_view,local=True))
    result.append(segment_links(local,local_view,True,local=True));result.append('</g>')
    result.append(label(1021,391,'边线索引',14,SECONDARY,'font-weight="bold"'))
    for i,row in enumerate(local):
        alias, name = LOCAL_KEYS[row['feature_id'].removeprefix('r11-yongning-')]
        sid = escape(row['id'],quote=True)
        colour = DITCH if 'DITCH' in sid else ROAD
        result.extend([f'<a href="#{sid}" data-segment="{sid}" aria-label="{sid} {name}" tabindex="0"><title>{sid}</title>',label(1022,419+i*34,alias,14,colour,'font-family="monospace" font-weight="bold"'),label(1046,419+i*34,name,15,INK),'</a>'])
    result.append(label(747,618,'东沟两侧分别绘出。沟宽、流向和干渠接口待核。',13,SECONDARY))
    result.extend([f'<path d="M30,669h34" stroke="{ROAD}" stroke-width="2.5"/>',label(74,674,'道路图线',15),f'<path d="M220,669h34" stroke="{DITCH}" stroke-width="2" stroke-dasharray="6 2 1 2 1 2"/>',label(265,674,'沟侧图线',15),f'<circle cx="446" cy="669" r="4" fill="{PAPER}" stroke="{ROAD}" stroke-width="1.4"/>',label(459,674,'原图线端 · 接续待核',15),f'<path d="M731,669h32" stroke="{WALL}" stroke-width="2"/>',label(774,674,'定位参照',15),label(1040,674,'G01—G07　见逐段表',15,SECONDARY),'<path d="M26,692H1234" stroke="#bcc1b3"/>',label(28,720,'来源　遗产申报附图 06a（PDF 第 3457 页）　·　永宁寺总平面（杭侃 2025，印页 061，图二右）',14,SECONDARY),label(1230,720,'空缺处保留未知',14,SECONDARY,'text-anchor="end"'),'</svg>'])
    return ''.join(result)
