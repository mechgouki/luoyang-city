"""北魏洛阳 R35.5   Recompute a lighting study in the existing R35.1 ground frame.

Python 3.11+, standard library only. --check compares both published files byte-for-byte.
Use --frame PATH to check the frozen camera and test locations against the R35.1 archive.
"""
import argparse
import hashlib
import json
import math
from pathlib import Path
from xml.etree import ElementTree as ET

HERE = Path(__file__).resolve().parent
INPUT = HERE.parents[1] / 'study-r35' / 'data' / 'frame.json'
INPUT_SHA = '0556db8f9e1d2710b8980d36909d3aebdec05626665912b8bece868c56777047'
CAM = dict(x0=872.8009321656664, y0=-914.5087150945852, u0=829.5, v0=451.0,
           k=0.18620666225450416, q=2.9225841742713185e-05,
           shear=-0.0012668421653921503, t=0.1363315335332193)
REFS = (
    ('taiji_base', '太极殿', 'A', 513.8658448991448, -285.22730432814836),
    ('changhe', '阊阖门', 'A', 502.5587749327586, -858.9982457859894),
    ('yongning_base', '永宁寺塔基', 'A', 138.51942677353324, -1595.2901603565604),
    ('yongning_s_gate', '永宁寺南门', 'B', 124.80767825, -1715.2940320000002),
    ('xuanyang', '宣阳门走廊', 'C', 472, -2704),
    ('bridge_n', '永桥北端', 'C', 464.495, -3962.916),
    ('bridge_s', '永桥南端', 'C', 462.55, -4331.725),
)
FRAME = dict(size=[15360, 8640], origin_uv=[760, 443], center_xy=[7680, 3570], scale=7.5)
LAT, DECL, CLOCK, POLE = 34.73, 12, 9, 10
PALETTE = [('瓦', '#444b4e'), ('叶', '#52623b'), ('土', '#b68756')]
AIR = '#c4d0d1'


def confirm_source(path):
    raw = path.read_bytes()
    assert hashlib.sha256(raw).hexdigest() == INPUT_SHA, 'Unexpected upstream R35.1 version'
    old = json.loads(raw)
    assert old['camera'] == CAM
    rows = {r['id']: r for r in old['points']}
    for key, name, grade, x, y in REFS:
        p = rows[key]
        assert (p['name'], p['grade'], p['world']) == (name, grade, [x, y]), key


def sunlight(t, dec=DECL, lat=LAT):
    """Direction from ground towards the sun in east, north, up coordinates."""
    h_deg = 15 * (t - 12)
    p, d, h = map(math.radians, [lat, dec, h_deg])
    sp, cp, sd, cd, sh, ch = (math.sin(p), math.cos(p), math.sin(d), math.cos(d),
                              math.sin(h), math.cos(h))
    e, n, u = -cd * sh, cp * sd - sp * cd * ch, sp * sd + cp * cd * ch
    if not 0 < u < 1:
        raise ValueError('This study requires the sun above the horizon and off the zenith')
    elev = math.degrees(math.asin(u))
    az = math.degrees(math.atan2(e, n)) % 360
    # Independent checks using the meridian-plane component and similar triangles.
    assert abs(e * e + n * n + u * u - 1) < 1e-12
    assert abs(math.cos(math.radians(az)) + (sp * u - sd) /
               (cp * math.sqrt(1 - u * u))) < 1e-12
    dx, dy = -e / u, -n / u
    ratio = math.hypot(dx, dy)
    assert abs(ratio * math.tan(math.radians(elev)) - 1) < 1e-12
    return dict(apparent_solar_hour=t, hour_angle_deg=h_deg, declination_deg=dec,
                altitude_deg=elev, azimuth_deg=az, sun_enu=[e, n, u],
                shadow_bearing_deg=(az + 180) % 360, shadow_length_per_height=ratio,
                shadow_east_north_per_height=[dx, dy])


def px(x, y):
    """Project only ground positions, never roof heights."""
    X, Y = x - CAM['x0'], y - CAM['y0']
    denom = 1 + CAM['q'] * Y
    assert denom > 0
    u = CAM['u0'] + (CAM['k'] * X + CAM['shear'] * Y) / denom
    v = CAM['v0'] - CAM['t'] * Y / denom
    return [(val - origin) * FRAME['scale'] + center for val, origin, center in
            zip((u, v), FRAME['origin_uv'], FRAME['center_xy'])]


def test_poles(sun):
    east, north = sun['shadow_east_north_per_height']
    result = []
    for key, name, grade, x, y in REFS:
        b = px(x, y)
        tip = px(x + POLE * east, y + POLE * north)
        du, dv = [end - start for start, end in zip(b, tip)]
        assert du < 0 and dv < 0
        assert all(0 <= z < lim for pt in (b, tip) for z, lim in zip(pt, FRAME['size']))
        result.append(dict(id=key, name=name, source_grade=grade, ground_m=[x, y],
                           foot_px=b, tip_px=tip, offset_px=[du, dv],
                           deg_above_screen_left=math.degrees(math.atan2(-dv, -du))))
    return result


def mix(rgb, amt):
    # Display-space swatches to demonstrate contrast only. Not a radiometric inversion.
    return '#' + ''.join(f'{round((1 - amt) * int(rgb[i:i+2], 16) + amt * int(AIR[i:i+2], 16)):02x}'
                         for i in (1, 3, 5))


def normalize(v):
    if isinstance(v, float):
        return round(v, 9)
    if isinstance(v, dict):
        return {k: normalize(x) for k, x in v.items()}
    if isinstance(v, list):
        return [normalize(x) for x in v]
    return v


def study():
    sun = sunlight(CLOCK)
    assert 107 < sun['azimuth_deg'] < 108
    times = [sunlight(t) for t in (8.5, CLOCK, 9.5)]
    assert all(a['shadow_length_per_height'] > b['shadow_length_per_height']
               for a, b in zip(times, times[1:]))
    result = normalize(dict(
        version='R35.5', title='初秋九时的光与影', period='516 年至 528 年河阴之变前，旧历七月前后的合成情景',
        status='绘图算例。太阳赤纬、时刻与空气色均为设定，未指定某一天。实际画面会受地形、遮挡与画法影响。',
        latitude_deg=LAT, reference=sun, time_comparison=times,
        declination_comparison=[sunlight(CLOCK, dec) for dec in (8, DECL, 16)],
        conventions='地方真太阳时。方位从正北顺时针量取，地面正东、正北为正，画面向右、向下为正。',
        projection=dict(source='study-r35/data/frame.json', source_sha256=INPUT_SHA, camera=CAM,
                        R35_6=FRAME, pole_height_m=POLE,
                        note='假设在同一水平地面竖十米标杆。等级沿用地面参照，不给建筑定高。',
                        examples=test_poles(sun)),
        display_test=dict(note='图例以 sRGB 编码值线性混色，参数仅用来说明远近层次。',
                          air=AIR, paint=dict(PALETTE),
                          steps=[dict(mix=a, colors={n: mix(c, a) for n, c in PALETTE})
                                 for a in (0, .18, .42, .68)]),
        references=dict(materials=['S02', 'S03', 'S09', 'S10'], season=['W03', 'W05', 'W07', 'W15', 'P02', 'P07'],
                        flora=['F01', 'F04', 'F05', 'F06', 'F07', 'F14', 'F16', 'F17', 'F20', 'F23', 'F24', 'F26']),
    ))
    # Retain the input precision of the two inherited coordinate dictionaries.
    result['projection']['camera'] = CAM
    for row, ref in zip(result['projection']['examples'], REFS, strict=True):
        row['ground_m'] = list(ref[-2:])
    return result


def compare_geometry(d):
    other = HERE.parent / 'geometry' / 'anchors.json'
    if other.exists():
        data = json.loads(other.read_bytes())
        assert data['camera'] == CAM and data['size'] == FRAME['size']
        assert data['sources']['frame_sha256'] == INPUT_SHA
        for sample in d['projection']['examples']:
            matches = [a for a in data['anchors'].values()
                       if a['world'] == sample['ground_m'] and a['grade'] == sample['source_grade']]
            assert any(max(abs(x - y) for x, y in zip(r['pixel'], sample['foot_px'])) < .00051
                       for r in matches), sample['name']


def diagram(d):
    s = d['reference']
    az, bearing = s['azimuth_deg'], s['shadow_bearing_deg']
    elev, ratio = s['altitude_deg'], s['shadow_length_per_height']
    a = math.radians(az)
    cx, cy = 414, 407
    ex, ey = math.sin(a), -math.cos(a)
    sx, sy = cx + 193 * ex, cy + 193 * ey
    hx, hy = cx - 193 * ex, cy - 193 * ey
    bx, by, height = 1258, 572, 218
    left = bx - height * ratio
    slx, sly = bx + 143 * ratio, by - height - 143
    shadow = '#244e50'
    ray = '#b55220'
    svg = [f'''<svg xmlns="http://www.w3.org/2000/svg" width="1680" height="1050" viewBox="0 0 1680 1050" role="img" aria-labelledby="title desc" xml:lang="zh-CN">
<title id="title">洛阳初秋九时的光与影</title>
<desc id="desc">朝北看，阳光从右前方来。地面标杆投向西偏北近十八度。竖杆高十米，水平地面的影长约十点五八米。下方列三种时刻和四种距离示意。</desc>
<style>
text{{fill:#183b3a;font-family:"Noto Sans CJK SC","PingFang SC","Microsoft YaHei",sans-serif}}
.heading{{font-family:"Noto Serif CJK SC","Songti SC",serif;font-weight:700}}
.note{{fill:#52645d}} .rust{{fill:{ray}}} .bold{{font-weight:600}}
.mark{{font-family:Georgia,"DejaVu Serif",serif}}
</style>
<defs>
<marker id="rust" markerWidth="4.5" markerHeight="4.5" refX="4" refY="2.25" orient="auto"><path fill="{ray}" d="M0 0L4.5 2.25 0 4.5Z"/></marker>
<marker id="teal" markerWidth="4.5" markerHeight="4.5" refX="4" refY="2.25" orient="auto"><path fill="{shadow}" d="M0 0L4.5 2.25 0 4.5Z"/></marker>
</defs>
<rect width="1680" height="1050" fill="#f8f5ec"/>
<path stroke="#c7c9bd" stroke-width="2" d="M64 134H1616M64 669H1616M64 973H1616M837 165V639M837 698V947"/>
<path stroke="{ray}" stroke-width="7" d="M68 42V108"/>''']

    def txt(x, y, v, size=22, style='', align='start'):
        svg.append(f'<text x="{x:.2f}" y="{y:.2f}" font-size="{size}" class="{style}" text-anchor="{align}">{v}</text>')

    def line(x1, y1, x2, y2, fill, w=1.6, extra=''):
        svg.append(f'<path d="M{x1:.3f} {y1:.3f}L{x2:.3f} {y2:.3f}" stroke="{fill}" stroke-width="{w}" fill="none" {extra}/>')

    def circle(x, y, r, fill, stroke='none', width=1):
        svg.append(f'<circle cx="{x:.3f}" cy="{y:.3f}" r="{r}" fill="{fill}" stroke="{stroke}" stroke-width="{width}"/>')

    txt(93, 58, '北魏盛时洛阳    ／    R35.5', 21, 'rust bold')
    txt(91, 111, '初秋九时的光与影', 42, 'heading')
    txt(1612, 60, '旧历七月前后    ·    地方真太阳时  09:00', 24, 'bold', 'end')
    txt(1612, 102, '北纬 34.73°    ／    假设太阳赤纬 +12°    ／    无特定年份', 21, 'note', 'end')
    txt(66, 184, '01    平地上，影子向哪里走', 28, 'heading')
    txt(886, 184, '02    沿着光线看标杆', 28, 'heading')
    txt(886, 227, '阳光落在水平地面上，标杆和影子构成直角。', 21, 'note')
    circle(cx, cy, 166, 'none', '#a5b8ae', 1.7)
    circle(cx, cy, 110, 'none', '#e3ddcf')
    for ang in range(0, 360, 5):
        v = math.radians(ang)
        r0 = 149 if ang % 30 == 0 else 159
        line(cx + math.sin(v) * r0, cy + math.cos(v) * r0,
             cx + math.sin(v) * 166, cy + math.cos(v) * 166, '#8f9e91', 1.3)
    for x1, y1, x2, y2 in ((cx, cy-174, cx, cy+174), (cx-174, cy, cx+174, cy)):
        line(x1, y1, x2, y2, '#93a096', 1.5, 'stroke-dasharray="6 5"')
    for x, y, label in ((cx, cy-180,'北'), (cx, cy+206,'南'), (cx-198,cy+9,'西'), (cx+198,cy+9,'东')):
        txt(x,y,label,22,'bold','middle')
    svg.append(f'<path d="M{cx} {cy-87}A87 87 0 0 1 {cx+87*ex:.3f} {cy+87*ey:.3f}" stroke="{ray}" stroke-width="2.5" fill="none"/>')
    line(sx-24*ex,sy-24*ey,cx+17*ex,cy+17*ey,ray,5,'marker-end="url(#rust)"')
    line(cx-11*ex,cy-11*ey,hx,hy,shadow,6,'marker-end="url(#teal)"')
    circle(cx,cy,7,shadow)
    circle(sx,sy,14,'#e9a94d',ray,1.8)
    txt(90,303,'地面影向',22,'bold')
    txt(88,345,f'{bearing:.2f}°',31,'mark')
    txt(624,474,'太阳方位',22,'rust bold')
    txt(623,516,f'{az:.2f}°',31,'mark rust')
    txt(67,640,'从正北顺时针量角。图中光从东偏南来，影落西偏北。',21,'note')
    line(928,by,1550,by,'#859e94',2.2)
    line(left,by,bx,by,shadow,7)
    line(bx,by,bx,by-height,shadow,7)
    line(slx,sly,left,by,ray,2.9,'marker-end="url(#rust)"')
    circle(slx,sly,12,'#e9a94d',ray,1.8)
    line(bx,by-height,bx+121*ratio,by-height-121,ray,2.9)
    svg.append(f'<path d="M{bx-18} {by}v-18h18" stroke="{shadow}" stroke-width="1.5" fill="none"/>')
    ang = math.radians(elev)
    svg.append(f'<path d="M{left+80:.3f} {by}A80 80 0 0 0 {left+80*math.cos(ang):.3f} {by-80*math.sin(ang):.3f}" stroke="{ray}" stroke-width="2.6" fill="none"/>')
    txt(bx+23,by-height/2,'竖杆 10 m',23,'bold')
    txt(bx+120,by-height-27,'阳光',22,'rust')
    txt(left+101,by-27,f'{elev:.2f}°',27,'rust mark')
    txt(left-17,by+39,'影端',20,'note','end')
    txt(bx+16,by+39,'杆脚',20,'note')
    txt((left+bx)/2,by+39,f'影长 {10*ratio:.2f} m',25,'bold','middle')
    txt(67,722,'03    同一根杆，每半小时量一次影长',28,'heading')
    txt(886,722,'04    同一组颜色，从洛水到北邙',28,'heading')
    for i,row in enumerate(d['time_comparison']):
        y = 788 + 61 * i
        t = row['apparent_solar_hour']
        txt(68, y, f'{int(t):02}:{int(t%1*60):02}',24, 'bold' if i==1 else 'note')
        L = 10 * row['shadow_length_per_height']
        line(199,y-8,199+32*L,y-8,shadow if i==1 else '#94aaa0',13)
        txt(646,y,f'{L:.2f} m',23,'bold' if i==1 else 'note')
    for i,(zone,step) in enumerate(zip(['河岸','坊市','宫城','远山'],d['display_test']['steps'])):
        x = 941 + i*170
        txt(x+76,774,zone,20,'note','middle')
        for j,(key,color) in enumerate(step['colors'].items()):
            if not i: txt(889,819+j*42,key,20)
            svg.append(f'<rect x="{x}" y="{795+j*42}" width="154" height="33" rx="2" fill="{color}"/>')
    txt(885,954,'色阶仅示距离对明暗的影响，不指示各区实际用材。',20,'note')
    txt(66,1020,'水平地面假设    ／    未计树冠、墙体与坡地遮挡    ／    画面透视角另算',21,'note')
    txt(1615,1020,'光照算例     35.5',21,'rust bold','end')
    svg.append('</svg>')
    out = '\n'.join(svg) + '\n'
    ET.fromstring(out)
    return out


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--frame', type=Path, help='Optional R35.1 data/frame.json')
    parser.add_argument('--check', action='store_true', help='Verify instead of overwriting')
    opt = parser.parse_args()
    if opt.frame or INPUT.exists():
        confirm_source(opt.frame or INPUT)
    model = study()
    compare_geometry(model)
    files = {'daylight.json': json.dumps(model, ensure_ascii=False, indent=2) + '\n',
             'daylight.svg': diagram(model)}
    for name, text in files.items():
        dst = HERE / name
        if opt.check:
            assert dst.read_bytes() == text.encode('utf-8'), name
        else:
            dst.write_bytes(text.encode('utf-8'))
    print('日照复核完成 · 7 处地面投影算例 · 3 个时刻 · 3 种赤纬')


if __name__ == '__main__':
    main()
