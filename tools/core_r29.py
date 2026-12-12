"""Publish the evidence-linked core audit and a locally retouched single homepage."""
import csv
import io
import json
import math
from html import escape
from pathlib import Path

from PIL import Image
from roads_water_r23 import encode, sha

ROOT = Path(__file__).resolve().parents[1]
SITE = ROOT / '_site'
SRC = ROOT / 'research/core-r29'
KEY = 'core_spatial_r29'
FOLDER = 'core-r29/'
PAGE = FOLDER + 'index.html'
FULL = FOLDER + 'shengshi.webp'
SMALL = FOLDER + 'shengshi-small.webp'
PRIOR_FULL = 'homepage-r27/shengshi-luoyang.webp'
PRIOR_SMALL = 'homepage-r27/shengshi-luoyang-small.webp'
HOMES = ('index.html', 'v3.0-dual.html')
OLD_CAPTION = '依据道路与水系总图修订。桥头位置、河岸形状与街段间距为艺术示意。'
NEW_CAPTION = '据道路水系与宫南遗址平面修订。阙上建筑、桥岸与街段间距为艺术示意。'
OLD_ALT = '由洛水南岸向北望，浮桥通向南门，九层永宁寺塔立在御道以西。'
NEW_ALT = '从洛水南岸望向宫城。阊阖门前分立双阙，御道西的永宁寺自南门经塔至佛殿。'
EVIDENCE_LINK = '<a href="./core-r29/index.html">核心区空间校核</a>'
SUBS = [(PRIOR_SMALL, SMALL),(PRIOR_FULL,FULL),(OLD_CAPTION,NEW_CAPTION),
        (OLD_ALT,NEW_ALT),('对照原图</a></span>','对照原图</a>'+EVIDENCE_LINK+'</span>')]
PRODUCTS = ('index.html','plan.svg','revised.svg','prior.svg','junction.svg','comparison.svg',
            'atlas.pdf','audit.json','audit.csv','shengshi.webp','shengshi-small.webp')
ARCH = FOLDER+'archive/'


def home_page(raw, reverse=False):
    for older, newer in SUBS:
        a,b = (newer,older) if reverse else (older,newer)
        a,b = a.encode(),b.encode()
        if a not in raw:
            raise ValueError('Missing homepage change: '+a.decode())
        raw=raw.replace(a,b)
    return raw


def strip_home(raw):
    from high_view_r30 import strip_home as strip_high_view
    raw = strip_high_view(raw)
    return home_page(raw,reverse=True) if EVIDENCE_LINK.encode() in raw else raw


def release_page(raw):
    return encode({**json.loads(raw),'core_spatial_audit':PAGE,'homepage_art_revision':'shengshi-r29.1',
                   'current_milestone':'盛时洛阳 · 宫城南门与永宁寺空间校核'})


def restore(info, read):
    from high_view_r30 import restore as restore_previous
    info, read = restore_previous(info, read)
    if KEY not in info:
        return info,read
    old_build = read(ARCH+'build-info.json')
    prior=json.loads(old_build)
    assert prior['source_commit']==info['source_commit'] and KEY not in prior
    old={p:strip_home(read(p)) for p in HOMES}
    old.update({'build-info.json':old_build,'release.json':read(ARCH+'release.json')})
    for p in (*HOMES,'release.json'):
        assert sha(old[p])==prior['files_sha256'][p],p
        assert (release_page(old[p]) if p=='release.json' else home_page(old[p]))==read(p),p
    added={FOLDER+p for p in PRODUCTS}|{ARCH+'build-info.json',ARCH+'release.json'}
    hashes={**prior['files_sha256'],**{p:sha(read(p)) for p in added|set(HOMES)|{'release.json'}}}
    assert info=={**prior,KEY:metadata(),'files_sha256':hashes}
    return prior,lambda p:old[p] if p in old else read(p)


def metadata():
    return {'version':'core-r29.1','homepage_art_revision':'shengshi-r29.1','page':PAGE,
            'art_full':FULL,'art_small':SMALL,'atlas':FOLDER+'atlas.pdf','new_surveyed_points':0}


def distance_to_axis(p,a,b):
    return abs((b[0]-a[0])*(a[1]-p[1])-(a[0]-p[0])*(b[1]-a[1]))/math.dist(a,b)


def study(scene,roads):
    data=json.loads((SRC/'audit.json').read_bytes())
    native=json.loads((ROOT/'research/city-plan-r11/yongning-published-plan.json').read_bytes())
    centers={}
    for c in native['components']:
        if c['id'] in ('YN11-TOWER-PLINTH','YN11-GATE-S','YN11-BUDDHA-HALL'):
            poly=c['coordinates_px'][:-1]
            centers[c['id']]=[sum(v)/len(v) for v in zip(*poly)]
    residual=distance_to_axis(centers['YN11-TOWER-PLINTH'],centers['YN11-GATE-S'],centers['YN11-BUDDHA-HALL'])
    readings={'prior':[[290,398],[206,365],[310,338]],'revised':[[230,398],[206,365],[151,316]]}
    segment_ids=[f'{rid}-P0{i}' for rid in ('R01','R02') for i in (1,2,3)]
    seg=[roads['segments'][k] for k in segment_ids]
    for road,name in [('R01','geo-tongtuo-avenue'),('R02','geo-tongtuo-cross-street')]:
        source=next(f for f in scene['source_geometry_features'] if f['id']==name)
        assert [s['world'] for s in seg if s['id'].startswith(road)]==source['geometry']['coordinates']
    j=roads['junctions']['INNER-J-Lh-2-Lz-3']
    assert not j['local'] and '断笔' in j['status']
    data.update(frame=scene['frame']['id'],verified_shared_controls=0,segments=seg,junction=j,
                temple_source_pixel_centers=centers,temple_axis_offset_px=round(residual,2),
                art_crop_px=[300,210,1160,695],art_ground_readings=readings,
                art_reading_order=['south_gate','tower_plinth','hall'],
                art_axis_offset_px={k:round(distance_to_axis(t,g,h),1) for k,(g,t,h) in readings.items()},
                art_reading_limit='画面人工近似落点；佛殿部分被遮，像素偏距只作构图比较。')
    return data


def html_page(data):
    rows=[]
    for row in data['items']:
        refs=' · '.join(f'<a href="#src-{k}">{k}</a>' for k in row['sources'])
        paragraphs=''.join(f'<p><b>{label}</b>　{escape(row[key])}</p>' for label,key in (
            ('依据','basis'),('修订前','before'),('本次处理','action'),('分期','period'),('暂缓','gap')))
        rows.append(f'<article id="object-{row["id"]}"><h3>{row["id"]}　{row["name"]} · {row["decision"]}</h3>{paragraphs}<p>依据　{refs}</p></article>')
    keys=''.join(f'<a href="#object-{r["id"]}">{r["id"]} {r["name"]}</a>' for r in data['items'])
    sources=''.join(f'<li id="src-{k}"><b>{k}</b>　{escape(label)} <a href="{escape(url,quote=True)}">打开出处</a></li>' for k,(label,url) in data['sources'].items())
    strokes=''.join(f'<tr><th scope="row">{s["id"]}</th><td>{s["raw"][0]}</td><td>{s["raw"][-1]}</td><td>{escape(s["start"].split(chr(12288))[1])} → {escape(s["end"].split(chr(12288))[1])}</td></tr>' for s in data['segments'])
    metric=(f'刊图上以南门和佛殿轮廓四角的均值连线，塔基座中心偏离约 {data["temple_axis_offset_px"]} 个原图像素。'
            '两幅画各自以南门、殿身近似落点连线，塔基落点到该线的画面偏距'
            f'由约 {data["art_axis_offset_px"]["prior"]} 像素降至 {data["art_axis_offset_px"]["revised"]} 像素。遮挡会影响读点。')
    s=(SRC/'reader.html').read_text()
    for k,v in [('KEY',keys),('ROWS',''.join(rows)),('SOURCES',sources),('SEGMENTS',strokes),('METRIC',metric)]:
        s=s.replace('@@'+k+'@@',v)
    return s.encode()


def make_assets(read):
    import cairosvg
    from pypdf import PdfReader,PdfWriter
    from core_r29_plates import plan_panel,art_panel,road_detail,plate,table_plate,svg
    scene=json.loads((ROOT/'research/core-r17/scene.json').read_bytes())
    data=study(scene,json.loads(read('roads-water-r26/study.json')))
    original=Image.open(io.BytesIO(read(PRIOR_FULL))).convert('RGB')
    revised=original.copy()
    patch=Image.open(SRC/'retouch.webp').convert('RGBA')
    revised.paste(patch,(395,403),patch)
    plan=plan_panel(scene,data['segments'],data['items'])
    prior=art_panel(original,data['items'],prior=True)
    current=art_panel(revised,data['items'])
    junction=road_detail(data['segments'])
    drawing=plate(plan,current,junction,data['items'])
    assets={'index.html':html_page(data),'audit.json':encode(data),'comparison.svg':drawing.encode(),
            'plan.svg':svg(450,620,plan).encode(),'prior.svg':svg(860,485,prior).encode(),
            'revised.svg':svg(860,485,current).encode(),'junction.svg':svg(365,142,junction).encode()}
    for path,im,opts in [('shengshi.webp',revised,{'lossless':True}),
                         ('shengshi-small.webp',revised.resize((960,540),Image.Resampling.LANCZOS),{'quality':90})]:
        out=io.BytesIO()
        im.save(out,'WEBP',**opts)
        assets[path]=out.getvalue()
    out=io.StringIO(newline='')
    writer=csv.writer(out)
    fields=['id','name','decision','basis','before','action','period','gap','sources']
    writer.writerow(['编号','对象','结论','依据','画面原状','处理','时期','缺口','来源编号'])
    for row in data['items']:
        writer.writerow([row[k] if k!='sources' else ' / '.join(row[k]) for k in fields])
    assets['audit.csv']=out.getvalue().encode('utf-8-sig')
    pdf=PdfWriter()
    for page in (drawing,table_plate(data['items'])):
        doc=cairosvg.svg2pdf(bytestring=page.encode())
        pdf.add_page(PdfReader(io.BytesIO(doc)).pages[0])
    out=io.BytesIO()
    pdf.write(out)
    assets['atlas.pdf']=out.getvalue()
    assert set(assets)==set(PRODUCTS)
    return assets


def verify(info,read):
    restore(info,read)
    data=json.loads(read(FOLDER+'audit.json'))
    assert data['items']==json.loads((SRC/'audit.json').read_bytes())['items']
    assert len(data['segments'])==6 and len(data['items'])==5 and not data['verified_shared_controls']
    # Compare the same three pictorial landmarks within each view. The readings
    # measure composition, with no field accuracy threshold attached to them.
    assert data['art_axis_offset_px']['revised'] < data['art_axis_offset_px']['prior']
    from pypdf import PdfReader
    assert len(PdfReader(io.BytesIO(read(FOLDER+'atlas.pdf'))).pages) == 2
    assert not data['junction']['local'] and '断笔' in data['junction']['status']
    assert [seg['id'] for seg in data['segments']] == [
        f'{road}-P0{i}' for road in ('R01','R02') for i in (1,2,3)
    ]
    assert data['temple_axis_offset_px']<2
    original=Image.open(io.BytesIO(read(PRIOR_FULL))).convert('RGB')
    expected=original.copy()
    patch=Image.open(SRC/'retouch.webp').convert('RGBA')
    expected.paste(patch,(395,403),patch)
    actual=Image.open(io.BytesIO(read(FULL))).convert('RGB')
    assert actual.size==original.size==(1672,941) and actual.tobytes()==expected.tobytes()
    assert actual.tobytes()!=original.tobytes()
    return {**metadata(),'source_commit':info['source_commit'],'status':'passed','objects':5,'strokes':6}


def build():
    def read(path):return (SITE/path).read_bytes()
    def put(path,body):
        target=SITE/path
        target.parent.mkdir(parents=True,exist_ok=True)
        target.write_bytes(body)
    original=read('build-info.json')
    info=json.loads(original)
    assert KEY not in info and 'homepage_r28' in info
    assets=make_assets(read)
    files={FOLDER+k:v for k,v in assets.items()}
    files.update({ARCH+'build-info.json':original,ARCH+'release.json':read('release.json'),
                  'release.json':release_page(read('release.json')),**{p:home_page(read(p)) for p in HOMES}})
    for path,body in files.items():put(path,body)
    info['files_sha256'].update({k:sha(v) for k,v in files.items()})
    info[KEY]=metadata()
    put('build-info.json',encode(info))
    print(json.dumps(verify(info,read),ensure_ascii=False))


if __name__=='__main__':
    build()
