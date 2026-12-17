"""Temple readings, illustrations and two R41 homepage paintings, reversible to R40."""
import csv
import io
import json
import math
import re
from collections import Counter, defaultdict
from types import SimpleNamespace

from PIL import Image
import river_r40 as prior
from r339_data import ROOT, SITE, encode, sha, rows
from r339_map import Panel

KEY='temples_r41'
DIR='temples-r41/'
SRC=ROOT/'research'/'temples-r41'
BASE='e7b708d758ff7b747092360e4996753eca22c4f3'
TITLE='北魏洛阳 · 全城佛寺 R41'
FULL=DIR+'Luoyang-R41.jpg'
WIDE=DIR+'city.webp'
POCKET=DIR+'city-s.webp'
SIZES=[DIR+f'view-{w}.webp' for w in (960,1440,2200)]
SETS=', '.join(f'./{v} {w}w' for v,w in zip(SIZES,(960,1440,2200)))
MEDIA={p.name:sha(p.read_bytes()) for p in sorted((SRC/'media').glob('*')) if p.is_file()}
FRAMES=json.loads((SRC/'frames.json').read_bytes())
MUTABLE=prior.prev.MUTABLE
NEAR={'T01':[550,354,1260,1000],'T03':[0,500,395,360],'T04':[320,353,460,320],
      'T05':[2162,894,900,348],'T13':[2875,473,325,182],'T32':[2910,615,434,323]}
PHASES=['时限内有据','年代未定','宅在寺先','仅存名号']
PHASE_COUNTS=[30,47,7,2]
CAPTION='洛水北望。御道西侧为永宁寺，东侧为景乐寺的候选画法。院落、街坊和桥头为推绘。'
ALT='沿浮桥北望，御道西侧的永宁寺有九层塔、佛殿和三重南门，东侧景乐寺堂庑相连。'
HOMECSS=(SRC/'home.css').read_bytes()
STYLE=f'_assets/{sha(HOMECSS)[:20]}-temples-r41.css'

def metadata():
    return dict(title=TITLE, version='temples-r41.1', research='洛阳佛寺建筑复原 1.0', period=[516,528],
                page=DIR+'index.html', art_version='luo-south-41.1', art_full=FULL, art_small=SIZES[0],
                art_medium=SIZES[1], art_large=SIZES[2], download=FULL, download_sha256=MEDIA['Luoyang-R41.jpg'],
                dimensions=[3344,1882],wide={'art_full':WIDE,'art_small':POCKET,'dimensions':[3360,1890]},
                near_views=list(NEAR),street_source=prior.FULL, city_source='crossings-r39/full.webp',
                source_commit=BASE,source_sha256=prior.PNG,counts=dict(zip(PHASES,PHASE_COUNTS)),
                listed=86,located=18,reference=1,candidates=17,unplaced_active=12,
                new_field_points=0,new_water_links=0,new_road_links=0,field_registration=False,
                catalogue=DIR+'register.json',table=DIR+'temples.csv',plan=DIR+'distribution.svg')

def source_map(study):
    """Use precisely the older road, water, gap and wall strokes. Labels are separate."""
    doc=SimpleNamespace(d=study, rows={}, defs='', layers=defaultdict(list))
    panel=Panel(doc,'city',0,0,1290,1200,-3380,2360,25000,'城域')
    panel.geography()
    picture=''.join(''.join(panel.content[l]) for l in ('water','roads','walls','sites'))
    pattern='<pattern id="ripples" width="24" height="12" patternUnits="userSpaceOnUse"><rect width="24" height="12" fill="#bad6d4"/><path d="M0 3h13 M6 9h15" stroke="#9fc6c3"/></pattern>'
    return '<defs>'+pattern+doc.defs+'</defs><rect width="1290" height="1200" fill="#f7f4e7"/><g opacity=".72" clip-path="url(#crop-city)">'+picture+'</g>',panel

# Text displacement in the printed sheet. No edits to underlying label positions.
LABELS={
 'T01':(-115,6),'T03':(83,31),'T04':(-82,-26),'T05':(82,-12),'T07':(-99,24),
 'T13':(70,-35),'T32':(0,-49),'T33':(71,-13),'T34':(72,-8),'T35':(78,6),
 'T38':(88,-10),'T40':(-90,-2),'T41':(-139,22),'T55':(-84,19),'T57':(-84,-7),
 'T63':(-20,-54),'T65':(-83,0),'T70':(-97,20)}

def map_art(study,items):
    back,m=source_map(study)
    body='<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1290 1200" width="1290" height="1200" stroke-linecap="round" font-family="Noto Sans CJK SC, PingFang SC, sans-serif" role="img" aria-label="全城十八处寺院的方位关系">'+back
    for text,x,y,size in [('北郭',580,56,29),('西郭',133,335,31),('东郭',1151,315,31),('城南',749,840,29),('宫城',621,372,22),('洛  水',297,1001,26)]:
        body+=f'<text x="{x}" y="{y}" fill="#446059" text-anchor="middle" stroke="#f7f4e7" stroke-width="6" paint-order="stroke" font-size="{size}">{text}</text>'
    body+='<path d="M68 112V46l-10 24 10-5 10 5-10-24" stroke="#184b42" stroke-width="3" fill="#184b42"/><text x="68" y="34" font-size="22" text-anchor="middle" fill="#16473e">北</text>'
    for t in items:
        if not t['xy']:continue
        k=t['id'];x,y=m.xy(t['xy']);dx,dy=LABELS[k];sx,sy=x+dx,y+dy
        name=t['name'];w=20*len(name)+17;c='#91442b' if k=='T01' else '#145548'
        fill=c if k=='T01' else '#fffdf4'
        body+=(f'<a href="#{k}" data-link="{k}" aria-label="{name}"><path d="M{x:.1f} {y:.1f} L{sx:.1f} {sy:.1f}" stroke="{c}" stroke-width="2.5"/>'
               f'<circle cx="{x:.1f}" cy="{y:.1f}" r="7" stroke="{c}" stroke-width="3.7" fill="{fill}"/>'
               f'<rect x="{sx-w/2:.1f}" y="{sy-17:.1f}" width="{w}" height="34" rx="3" stroke="{c}" stroke-width="1.4" fill="#fffdf6"/>'
               f'<text x="{sx:.1f}" y="{sy+7:.1f}" text-anchor="middle" font-weight="600" font-size="20" fill="{c}">{name}</text></a>')
    body+='<rect x="15" y="1093" width="435" height="88" rx="6" fill="#fffdf5" stroke="#c6c9b5"/><text x="32" y="1129" font-weight="600" font-size="24" fill="#194e43">洛阳佛寺　516—528 年河阴之变前</text><text x="32" y="1160" font-size="19" fill="#425f50">● 图源参照 1　○ 方位候选 17　位置示意</text></svg>'
    return body.encode()

def projected(xy):
    camera=json.loads((ROOT/'research/light-r356/geometry/anchors.json').read_bytes())['camera']
    x,y=xy[0]-camera['x0'],xy[1]-camera['y0']
    g=1+camera['q']*y
    u=camera['u0']+(camera['k']*x+camera['shear']*y)/g
    v=camera['v0']-camera['t']*y/g
    return [round(((u-760)*7.5+7680)*7/32,2),round(((v-443)*7.5+3570)*7/32,2)]

def catalogue(study):
    by_key={q['id']:q for q in rows(study)}
    override=json.loads((ROOT/'data/research-prosperity_overrides.json').read_bytes())
    original={q['id']:q for q in json.loads((ROOT/'data/research-places.json').read_bytes())['entities']}
    baseline={v['map_id']:k for k,v in override.items()}
    records=[]
    for i,raw in enumerate((SRC/'sites.txt').read_text().splitlines(),1):
        t,kind,style,tower,parts,focus,fact,choice,see=raw.split('|')
        assert t==f'T{i:02}',t
        k=baseline[t];a=by_key[k];b=override[k];e=original[k]
        assert t==e['map_id'] and t==b['map_id'] and e['id']==k
        phase=PHASES.index(a['phase'])
        xy=a['xy'] if phase==0 else None
        assert bool(xy)==(t in FRAMES)==(t in LABELS)
        assert not phase or t not in NEAR
        if xy:
            assert math.dist(projected(xy),FRAMES[t][:2])<24,t
        num=int(t[1:])
        region=('郭外' if 72<=num<=85 else '城内' if t=='T27' else '城西' if t in ['T28','T29']
                else '方位待核' if t in ['T54','T71'] else '金墉城西' if num==86 else a['region'])
        item=dict(id=t,key=k,name=b['name'],period=phase,phase=a['phase'],region=region,
                  zone=a['region'],phaseText=b['note'],display=a['name'],role=a['role'],xy=xy,
                  projected=projected(xy) if xy else None,frame=FRAMES.get(t),near=NEAR.get(t),
                  photo=t+'.webp' if t+'.webp' in MEDIA else None,style=style,tower=tower,parts=parts,kind=kind,
                  focus=focus,fact=fact,choice=choice,juan=e['juan'],ref=a['source'],url=a['url'],
                  see=['T'+g for g in see.split()],note=a['detail'])
        records.append(item)
    assert len(baseline)==len(records)==86 and set(baseline)=={t['id'] for t in records}
    assert Counter(t['phase'] for t in records)==dict(zip(PHASES,PHASE_COUNTS))
    assert sum(t['xy'] is not None and t['role']=='图源参照' for t in records)==1
    assert all(t['id'] not in t['see'] and set(t['see'])<=set(baseline) and t['url'].startswith('https://') for t in records)
    return records

def sheet(items):
    buf=io.StringIO(newline='')
    c=csv.writer(buf)
    c.writerow('编号 目录ID 寺名 盛时名称 分期 阅读分区 原图索引区 底图取舍 入盛时图 类型 画法 塔层或工程 读图重点 依据 推绘与保留 断代 书卷 页行 链接 参读'.split())
    for t in items:
        c.writerow([t[k] for k in ('id','key','name','display','phase','region','zone','role')]+['是' if t['xy'] else '否', t['kind'],t['style'],
                   {'工5':'五层工程','工7':'七层工程','0':'未画塔'}.get(t['tower'],t['tower'])]+
                   [t[k] for k in ('focus','fact','choice','phaseText','juan','ref','url')]+[' '.join(t['see'])])
    return buf.getvalue().encode('utf-8-sig')

def landing(raw):
    page=raw.decode()
    a=page.index('<figure class="r28-panorama">');b=page.index('</figure>',a)
    fig=page[a:b]
    for old,new in [(prior.SETS,SETS),(prior.FULL,FULL),(prior.QUICK,FULL),('download="Luoyang-R40.jpg"','download="Luoyang-R41.jpg"'),
                    (prior.CAPTION,CAPTION),('crossings-r39/full.webp',WIDE),('crossings-r39/pocket.webp',POCKET),
                    ('R39 全城鸟瞰。','R41 全城鸟瞰。18 处寺院按图源或方位候选推绘。'),
                    ('从洛水南岸北望，浮桥从右下通向城门，御道西侧是永宁寺塔，远处为宫城。',ALT)]:
        assert old in fig,old
        fig=fig.replace(old,new)
    start=fig.index('<a class="river-launch"')
    end=fig.index('</a>',start)+4
    previous=fig[start:end].replace('放大对照','旧图对照')
    fig=fig[:start]+f'<a class="temple-launch" href="./{DIR}index.html#T01">全城佛寺</a>'+fig[end:]
    at=fig.index('<nav class="main39"')
    fig=fig[:at]+(f'<nav class="temple41" aria-label="佛寺复原专题"><a href="./{DIR}index.html#map/T01">寺院分布</a>'
                  f'<a href="./{DIR}index.html#compare/T01">六处新旧对照</a>{previous}</nav>')+fig[at:]
    page=page[:a]+fig+page[b:]
    return page.replace('</head>',f'<link rel="stylesheet" href="./{STYLE}"></head>',1).encode()

def publication(info,read):
    assert info[prior.KEY]==prior.metadata() and KEY not in info
    assert not any(p.startswith(DIR) for p in info['files_sha256'])
    study=json.loads(read('plan-r338/study.json'))
    items=catalogue(study)
    files={STYLE:HOMECSS}
    for k,v in MEDIA.items():
        data=(SRC/'media'/k).read_bytes()
        assert sha(data)==v
        files[DIR+k]=data
    for k in ['atlas.css','atlas.js','draw.js','index.html','yongning.svg']:
        files[DIR+k]=(SRC/k).read_bytes()
    files[DIR+'distribution.svg']=map_art(study,items)
    files[DIR+'register.json']=encode(dict(**metadata(),records=items))
    files[DIR+'temples.csv']=sheet(items)
    for k in MUTABLE:
        raw=read(k)
        assert sha(raw)==info['files_sha256'][k]
        files[DIR+'archive/'+k]=raw
        if k=='release.json':
            release=json.loads(raw)
            assert release['current_milestone']==prior.TITLE
            release.update(current_milestone=TITLE,homepage_art_revision=metadata()['art_version'],
                           homepage_primary_metadata=DIR+'register.json',**{KEY:metadata()})
            files[k]=encode(release)
        else:files[k]=landing(raw)
    files[DIR+'previous.json']=encode(dict(sha256=sha(encode(info))))
    newhash=info['files_sha256'].copy()
    newhash.update({k:sha(v) for k,v in files.items()})
    return {**info,KEY:metadata(),'files_sha256':newhash},files

def restore(info,read):
    assert info[KEY]==metadata()
    old={k:read(DIR+'archive/'+k) for k in MUTABLE}
    before={k:v for k,v in info.items() if k!=KEY}
    hashes={k:v for k,v in info['files_sha256'].items() if not k.startswith(DIR) and k!=STYLE}
    hashes.update({k:sha(v) for k,v in old.items()})
    before['files_sha256']=hashes
    old['build-info.json']=encode(before)
    assert sha(old['build-info.json'])==json.loads(read(DIR+'previous.json'))['sha256']
    return before,lambda k:old[k] if k in old else read(k)

def verify(info,read):
    before,reader=restore(info,read)
    rebuilt,files=publication(before,reader)
    assert rebuilt==info
    for k,v in files.items():assert read(k)==v and sha(v)==info['files_sha256'][k],k
    for name,dims in [(FULL,(3344,1882)),(WIDE,(3360,1890)),(POCKET,(1280,720)),*zip(SIZES,[(960,540),(1440,810),(2200,1238)])]:
        with Image.open(io.BytesIO(files[name])) as im:
            assert im.size==dims,(name,im.size)
            im.load()
    return dict(status='passed',version=metadata()['version'],source_commit=info['source_commit'],counts=metadata()['counts'],
                positions=len(FRAMES),closeups=len(NEAR),original_inventory_sha256=sha(encode(before)),
                register_sha256=sha(files[DIR+'register.json']),jpg_sha256=MEDIA['Luoyang-R41.jpg'],city_sha256=MEDIA['city.webp'])

def build():
    current=lambda k:(SITE/k).read_bytes()
    info,files=publication(json.loads(current('build-info.json')),current)
    for name,data in {**files,'build-info.json':encode(info)}.items():
        dest=SITE/name
        dest.parent.mkdir(parents=True,exist_ok=True)
        tmp=dest.with_suffix(dest.suffix+'.r41')
        tmp.write_bytes(data)
        tmp.replace(dest)
    print(json.dumps(verify(info,current),ensure_ascii=False))

if __name__=='__main__':build()
