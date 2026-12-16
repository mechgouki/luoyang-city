"""Publish R38 as a verifiable delta against R37 and retain the formal R33.9 plan."""
import csv
from collections import Counter
import io
import json
import re
from zipfile import ZipFile
from PIL import Image, ImageChops
import gates_r364 as gates
import panorama_r37 as previous
from plan_r339 import MUTABLE
from r339_data import ROOT, SITE, encode, sha, group, SOURCE_KEYS

KEY='route_r38'
FOLDER='route-r38/'
SRC=ROOT/'research'/'route-r38'
TITLE='北魏洛阳 · 全城与御道 R38'
BASE='63f07678c6fa8b30bf647886bfc62b6cbd98b209'
MASTER='7f0e32c93b577a614f027a3154a55135d0301785ed21826b3a3d23b7117df13d'
ART='shengshi-r38.1'
FILES=('index.html','route.css','reader.js','full.webp','pocket.webp')
CHANGED=(52,47,53,48,14,84,13,85,42,58,24)
CLASS={'图源参照':11,'方位候选':135,'路水图段':19,'仅录文献':172,'分期附记':2}
NAV='<nav class="route38" aria-label="R38 盛时全城"><a href="./route-r38/index.html">看全城</a><a href="./route-r38/index.html#tour1">沿御道</a><a href="./route-r38/index.html#catalog">查依据</a></nav>'
STYLE='''<style>
#home-hero .route38{display:grid;grid-template-columns:repeat(3,1fr);gap:7px;margin:12px auto 4px;padding:0;width:min(100%,800px)}
#home-hero .route38 a{display:block;min-height:42px;text-align:center;font-size:16px;font-weight:600;line-height:42px;background:#234940;color:#fff8df;letter-spacing:.08em;text-decoration:none;border-radius:4px}
#home-hero .route38 a:first-child{background:#903f2a}
#home-hero .route38 a:hover,#home-hero .route38 a:focus-visible{background:#583922}
</style>'''
EDITS=(('./panorama-r37/full.webp','./route-r38/full.webp'),
       ('./panorama-r37/pocket.webp','./route-r38/pocket.webp'),
       ('R37 全城精绘。由洛水北望宫城，寺院方位、街坊与桥头含推绘。','R38 盛时洛阳。由洛水北望宫城，沿御道分八站读图。街坊、塔身与桥头含推绘。'),
       ('<figcaption><span id="view-caption"',NAV+'<figcaption><span id="view-caption"'),
       ('</head>',STYLE+'</head>'))

def metadata():
    return dict(version='route-r38.1',research='R38 盛时洛阳 · 御道与四郭校读 1.0',
                stages=['R38.'+str(i) for i in range(1,8)],input_commit=BASE,period=[516,528],
                art_version=ART,art_full=FOLDER+'full.webp',art_small=FOLDER+'pocket.webp',
                page=FOLDER+'index.html',register=FOLDER+'register.json',master_sha256=MASTER,
                dimensions=[15360,8640],retained_scenes=20,retained_controls=28,stops=8,
                reviewed_pairs=24,retained_ends=48,zones=4,edited_tiles=11,reused_whole=79,
                catalogue=CLASS,new_field_points=0,new_gate_coordinates=0,new_crossings=0,new_water_links=0)

def homepage(body,reverse=False):
    for a,b in (reversed(EDITS) if reverse else EDITS):
        old,new=(b,a) if reverse else (a,b)
        assert old.encode() in body,old
        body=body.replace(old.encode(),new.encode())
    return body

def split(raw):
    i=raw.index(b'\xff\xda')
    p=i+2+int.from_bytes(raw[i+2:i+4],'big')
    assert raw[-2:]==b'\xff\xd9'
    return raw[:p],re.split(b'\xff[\xd0-\xd7]',raw[p:-2])

def pack(head,rows):
    pos=head.index(b'\xff\xc0')+5
    body=bytearray(head[:pos]+(len(rows)*16).to_bytes(2,'big')+head[pos+2:])
    for i,row in enumerate(rows):
        body+=row
        body.extend((255,217 if i==len(rows)-1 else 208+i%8))
    return bytes(body)

def paint(read):
    rec=json.loads((SRC/'painting.json').read_bytes())
    assert rec['master']['sha256']==MASTER and [r['tile'] for r in rec['art']]==list(CHANGED)
    payload=b''.join((SRC/f'paint-{i:02}.pack').read_bytes() for i in range(3))
    offset=0
    files={}
    for r in rec['art']:
        n=r['tile']
        old=read(previous.FOLDER+f'map/{n:02}.jpg')
        assert sha(old)==r['source']
        lo,hi,size=r['splice']
        new=old[:lo]+payload[offset:offset+size]+old[-hi:]
        offset+=size
        assert sha(new)==r['sha256'] and r['bytes']==len(new)
        h,a=split(old)
        h2,b=split(new)
        assert h==h2 and len(a)==len(b)==60
        changed=[i for i in range(60) if a[i]!=b[i]]
        start,end=changed[0],changed[-1]+1
        r['rows']=[start,end-start]
        files[f'cuts/{n:02}.jpg']=pack(h,b[start:end])
    assert offset==len(payload)
    return rec,files

def ground(read):
    with ZipFile(io.BytesIO(read(gates.PROJECT))) as z:
        raw=z.read('rebuild/inputs/plan.json')
    assert sha(raw)=='5034726c987876a702370127a77525cb93e48e2d144ddf980f341dba3f8a7d67'
    plan=json.loads(raw)
    geom=json.loads(read(gates.GEOM))
    c=geom['camera']
    def project(pt):
        x,y=pt[0]-c['x0'],pt[1]-c['y0']
        d=1+c['q']*y
        return [round((c['u0']+(c['k']*x+c['shear']*y)/d-760)*7.5+7680,3),
                round((c['v0']-c['t']*y/d-443)*7.5+3570,3)]
    def table(name):
        return csv.reader(io.StringIO(read('plan-r339/'+name+'.csv').decode('utf-8-sig')))
    idx=table('places')
    next(idx)
    entries={}
    anchors={v:k for k,v in SOURCE_KEYS.items()}
    for row in idx:
        k,name,area,kind,period,role,tag,ids,rule,note,time,loc,url=row
        item=plan['catalog'][k]
        assert role==group(k,item) and name==item['name'] and k not in entries
        # A label can supply context for a broad view, never a new place marker.
        xy=None
        if role in ('图源参照','方位候选'):
            xy=project(item['label_xy'])
        if role=='路水图段':
            ps=[project(p) for s in item['carrier'].split() for p in plan['segments'][s]['world']]
            shown=[p for p in ps if 0<=p[0]<=15360 and 0<=p[1]<=8640]
            if shown:xy=shown[len(shown)//2]
        if xy and not (0<=xy[0]<=15360 and 0<=xy[1]<=8640):xy=None
        if k in anchors:assert geom['anchors'][anchors[k]]['pixel']==xy
        entries[k]=[name,area,kind,period,role,ids,rule,note,time,loc,url,xy,anchors.get(k)]
    assert Counter(row[4] for row in entries.values())==CLASS
    refs={**gates.SOURCES,
        'cross':['新华社《汉魏洛阳城东西向大道重现天日 见证500多年间王朝更迭》','2020 年 9 月 22 日，青阳门至西明门道路','https://www.xinhuanet.com/politics/2020-09/22/c_1126525395.htm'],
        'storm':['杨衒之《洛阳伽蓝记》卷二','明悬尼寺条，孝昌三年雨毁桥事','https://zh.wikisource.org/zh/洛陽伽藍記/卷二'],
        'horse':['杨衒之《洛阳伽蓝记》卷二','建春门外一里余，东石桥、桥南马市、桥北大道','https://zh.wikisource.org/zh/洛陽伽藍記/卷二']}
    rows={r['id']:r for r in plan['gaps']}
    views={r['id']:r for r in geom['gaps']}
    csvrows={r[0]:r for r in table('gaps')}
    checks=json.loads((SRC/'review.json').read_bytes())
    assert [len(g[1]) for g in checks]==[5,4,6,5,4]
    reviews={}
    lines={}
    out=io.StringIO(newline='')
    writer=csv.writer(out)
    writer.writerow(['编号','组别','名称','原笔一','原笔二','端一（底图）','端二（底图）','图号一','图号二',
                     '年代一','年代二','关系','争点','校读','缺证与处理','图源一','图源二','参读','本次接线'])
    for i,(title,checks_in_group) in enumerate(checks):
        for key,question,analysis,decision,refs_str in checks_in_group:
            g=rows[key]
            a,b=g['one'],g['two']
            assert key not in reviews and [a,b]==views[key]['source_ids']==csvrows[key][2:4]
            assert [project(p) for p in g['points']]==views[key]['ends']
            assert all(ref in refs for ref in refs_str.split())
            for sid in (a,b):
                seg=plan['segments'][sid]
                lines[sid]={t:seg[t] for t in ('name','frame','source','locator','period','url','limits')}
            A,B=lines[a],lines[b]
            reviews[key]=dict(group=i,title=title,name=views[key]['name'],ids=[a,b],ground=g['points'],
                 ends=views[key]['ends'],status=g['status'],road=g['road'],question=question,
                 reading=analysis,decision=decision,refs=refs_str.split(),join=False)
            writer.writerow([key,title,views[key]['name'],a,b,*csvrows[key][4:6],A['locator'],B['locator'],
                A['period'],B['period'],g['status'],question,analysis,decision,A['url'],B['url'],
                ' | '.join(refs[k][1]+' '+refs[k][2] for k in refs_str.split()),'否'])
    assert len(rows)==24 and rows.keys()==reviews.keys()==views.keys()
    return dict(entries=entries,refs=refs,lines=lines,reviews=reviews),out.getvalue().encode('utf-8-sig')


def assets(read):
    result={k:(SRC/k).read_bytes() for k in FILES}
    art,files=paint(read)
    result.update(files)
    result['strips.js']=read(previous.FOLDER+'strips.js').replace(b'return {city,tiles};',b'return {city,tiles,split,pack};')
    docs,result['gaps.csv']=ground(read)
    views=json.loads((SRC/'views.json').read_bytes())
    assert len(views['tour'])==8 and len(views['zones'])==4
    result['guide.js']=b'const Guide38='+encode({**docs,**views,'master':art['master'],
        'cuts':{r['tile']:r['rows'] for r in art['art']}}).rstrip()+b';\n'
    result['register.json']=encode({**metadata(),**art,**views,'base_sha256':previous.MASTER,
        'frame':previous.FOLDER+'frame.js','locations':'plan-r339/places.csv',
        'controls_and_ends':sha(read(gates.GEOM)),'review':FOLDER+'gaps.csv',
        'sources':docs['refs'],'notes':['四区以生成图像辅助，按原图蒙版合成。街坊、树木、作坊与舟车均属推绘。',
         '沿用 R37 的控制线、题签与相机。节点坐标为底图读数，不代表北魏实测距离。',
         '北魏熙平元年至河阴之变前的合成视图。保留原笔，未据画面推定新增连接。']})
    return result

def publication(old,read):
    assert KEY not in old and old[previous.KEY]==previous.metadata()
    hashes=old['files_sha256'].copy()
    assert not any(k.startswith(FOLDER) for k in hashes)
    files={FOLDER+k:v for k,v in assets(read).items()}
    for k in MUTABLE:
        body=read(k)
        assert sha(body)==hashes[k]
        files[FOLDER+'archive/'+k]=body
        if k=='release.json':
            r=json.loads(body)
            assert r['current_milestone']==previous.TITLE and r['homepage_art_revision']==old[previous.KEY]['art_version']
            files[k]=encode({**r,KEY:metadata(),'current_milestone':TITLE,'homepage_art_revision':ART})
        else:
            files[k]=homepage(body)
            assert homepage(files[k],True)==body
    files[FOLDER+'previous.json']=encode({'inventory_sha256':sha(encode(old)),
                                         'digests':{k:hashes[k] for k in MUTABLE}})
    hashes.update({k:sha(v) for k,v in files.items()})
    return {**old,KEY:metadata(),'files_sha256':hashes},files

def restore(info,read):
    if KEY not in info:return info,read
    assert info[KEY]==metadata()
    # Earlier release verifiers also traverse this path. Verify every public
    # byte before removing the R38 namespace from the reconstructed inventory.
    emitted=set(FILES)|{f'cuts/{i:02}.jpg' for i in CHANGED}|{'guide.js','register.json','strips.js','gaps.csv'}|{'previous.json'}|{'archive/'+k for k in MUTABLE}
    actual={k for k in info['files_sha256'] if k.startswith(FOLDER)}
    assert actual=={FOLDER+k for k in emitted}
    for k in sorted(actual):
        assert sha(read(k))==info['files_sha256'][k],k
    prior={k:v for k,v in info.items() if k!=KEY}
    sums={k:v for k,v in info['files_sha256'].items() if not k.startswith(FOLDER)}
    old={k:read(FOLDER+'archive/'+k) for k in MUTABLE}
    seal=json.loads(read(FOLDER+'previous.json'))
    for k,v in old.items():
        sums[k]=sha(v)
        assert sums[k]==seal['digests'][k]
        assert sha(read(k))==info['files_sha256'][k]
        if k!='release.json':assert homepage(v)==read(k)
        else:assert read(k)==encode({**json.loads(v),KEY:metadata(),'current_milestone':TITLE,'homepage_art_revision':ART})
    prior['files_sha256']=sums
    old['build-info.json']=encode(prior)
    assert sha(old['build-info.json'])==seal['inventory_sha256']
    return prior,lambda k:old[k] if k in old else read(k)

def verify(info,read):
    prior,before=restore(info,read)
    rebuilt,files=publication(prior,before)
    assert info==rebuilt
    for k,v in files.items():assert read(k)==v,k
    src=json.loads(read(previous.FOLDER+'register.json'))
    assert src['master']['sha256']==previous.MASTER
    reg=json.loads(read(FOLDER+'register.json'))
    assert reg['controls_and_ends']==sha(read(gates.GEOM))
    points=[p['pixel'] for p in src['controls'].values()]+[p for g in src['gaps'] for p in g['ends']]
    assert len(points)==76 and len(src['eaves'])==9
    tiles={}
    for row in reg['art']:
        i=row['tile']
        name=previous.FOLDER+f'map/{i:02}.jpg'
        old=read(name)
        h,rows=split(old)
        start,n=row['rows']
        cut=read(FOLDER+f'cuts/{i:02}.jpg')
        head,patch=split(cut)
        assert pack(h,patch)==cut and len(patch)==n and start+n<=60
        rows[start:start+n]=patch
        body=tiles[name]=pack(h,rows)
        assert sha(body)==row['sha256'] and len(body)==row['bytes']
        with Image.open(io.BytesIO(old)) as a, Image.open(io.BytesIO(body)) as b:
            assert a.size==b.size==(1536,960)
            diff=ImageChops.difference(a,b)
            assert diff.getbbox()
            for x,y in points:
                x,y=round(x)-i%10*1536,round(y)-i//10*960
                if 0<=x<1536 and 0<=y<960:
                    assert not diff.crop((x-5,y-5,x+6,y+6)).getbbox()
            for box in [(0,0,1536,14),(0,946,1536,960),(0,0,14,960),(1522,0,1536,960)]:
                assert not diff.crop(box).getbbox()
    size=previous.check_tiles(lambda k:tiles[k] if k in tiles else read(k),MASTER)
    assert reg['master']=={'bytes':size,'sha256':MASTER}
    for key,w in [('full',1920),('pocket',960)]:
        with Image.open(io.BytesIO(read(FOLDER+key+'.webp'))) as im:assert im.size==(w,w*9//16)
    return {**metadata(),'source_commit':info['source_commit'],'status':'passed',
            'master_bytes':size,'new_bytes':sum(len(v) for k,v in files.items() if k.startswith(FOLDER)),
            'preserved_files':len(prior['files_sha256'])-len(MUTABLE)}

if __name__=='__main__':
    read=lambda k:(SITE/k).read_bytes()
    info,files=publication(json.loads(read('build-info.json')),read)
    for path,data in {**files,'build-info.json':encode(info)}.items():
        target=SITE/path
        target.parent.mkdir(parents=True,exist_ok=True)
        tmp=target.with_suffix(target.suffix+'.tmp')
        tmp.write_bytes(data)
        tmp.replace(target)
    print(json.dumps(verify(info,read),ensure_ascii=False))
