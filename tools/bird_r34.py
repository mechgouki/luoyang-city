"""Deliver the R34 two-dimensional city panorama. Stored plates need no graphics runtime in CI."""
from pathlib import Path
import json,gzip,re,io,math
from zipfile import ZipFile
from r339_data import ROOT,SITE,sha,encode,used
from plan_r339 import NAV as AFTER,MUTABLE,bundle
SOURCE='a783acf36475dfc3fd87f4be07879016b22fe942'
FOLDER='bird-r34/'
KEY='bird_r34'
ARCHIVE=FOLDER+'archive/'
SRC=ROOT/'research'/'bird-r34'
NAV='<a href="./bird-r34/index.html">盛时鸟瞰</a>'.encode()
VIEWS={'all':(3072,1728),'axis':(1920,1080),'tower':(1536,864),'bridge':(1536,864)}
LAYERS='silk earth lots watercolour survey groves homes boughs buildings pagoda light'.split()
PLATES=['panorama.webp','interpretation.png']+[v+'/'+k+'.webp' for v in VIEWS for k in LAYERS]
FILES=['index.html','source.zip','notes.md','anchors.json','paint.json','manifest.json',*PLATES]
def metadata():
    return dict(version='bird-r34.0',research='北魏盛时洛阳全城鸟瞰图 1.0',input_commit=SOURCE,period=[516,528],
        page=FOLDER+'index.html',poster=FOLDER+'panorama.webp',bundle=FOLDER+'source.zip',art=FOLDER+'interpretation.png',
        previous='plan-r339/index.html',homepage_art='shengshi-r30.1',dimensions=[9600,5400],new_field_points=0,new_water_links=0)
def revise(k,b):
    if k=='release.json':
        return encode({**json.loads(b),KEY:metadata(),'current_milestone':'盛时洛阳 · 全城鸟瞰图 R34'})
    assert b.count(AFTER)==1 and NAV not in b
    return b.replace(AFTER,AFTER+NAV,1)
def restore(info,read):
    if "study_r35" in info:
        from study_r35 import restore as restore_study
        info,read=restore_study(info,read)
    if KEY not in info:return info,read
    old={k:read(ARCHIVE+k) for k in (*MUTABLE,'build-info.json')}
    prior=json.loads(old['build-info.json'])
    assert 'plan_r339' in prior and KEY not in prior
    for k in MUTABLE:assert sha(old[k])==prior['files_sha256'][k] and revise(k,old[k])==read(k),k
    paths=[FOLDER+k for k in FILES]+[ARCHIVE+k for k in old]+list(MUTABLE)
    hashes={**prior['files_sha256'],**{k:sha(read(k)) for k in paths}}
    assert info=={**prior,KEY:metadata(),'files_sha256':hashes}
    return prior,lambda k:old[k] if k in old else read(k)
def assets(read):
    lock=(SRC/'manifest.json').read_bytes()
    src={k:(SRC/k).read_bytes() for k in json.loads(lock)}
    assert {k:sha(v) for k,v in src.items()}==json.loads(lock)
    html=src['reader.html'].replace(b'@@CSS@@',src['reader.css']).replace(b'@@JS@@',src['reader.js'])
    assert b'@@' not in html
    out={k:src['plates/'+k] for k in PLATES}
    out['manifest.json']=lock;out['index.html']=html
    srcfiles={k:b for k,b in src.items() if k.startswith('drawing/')}
    for k in ['notes.md','anchors.json','paint.json']:out[k]=srcfiles[k]=src[k]
    srcfiles['Luoyang_R34.svg']=gzip.decompress(src['atlas.svgz'])
    paint=json.loads(src['paint.json'])
    for path,digest in paint['source_hashes'].items():
        raw=read(path)
        current=json.loads(raw)['source_commit']
        frozen=raw.replace(current.encode(),SOURCE.encode())
        assert sha(frozen)==digest,path
        srcfiles['data/'+path]=frozen
    return out,srcfiles
def dimensions(raw):
    assert raw[:4]==b'RIFF' and raw[8:12]==b'WEBP'
    integer=lambda i,j:int.from_bytes(raw[i:j],'little')
    if raw[12:16]==b'VP8X':return integer(24,27)+1,integer(27,30)+1
    if raw[12:16]==b'VP8 ':return integer(26,28)&16383,integer(28,30)&16383
    assert raw[12:16]==b'VP8L'
    p=integer(21,25)
    return (p&16383)+1,((p>>14)&16383)+1
def verify(info,read):
    assert info[KEY]==metadata()
    prior,_=restore(info,read)
    assert prior['source_commit']==info['source_commit']
    d=json.loads(read('plan-r338/study.json'));r=json.loads(read('landscape-r32/study.json'))
    assert used(d)==json.loads(read('plan-r339/manifest.json'))['input_sha256']
    out,files=assets(read)
    for k,v in out.items():assert read(FOLDER+k)==v,k
    with ZipFile(io.BytesIO(read(FOLDER+'source.zip')))as z:
        assert sorted(z.namelist())==sorted(files)
        for k,b in files.items():assert z.read(k)==b,k
    for view,size in VIEWS.items():
        for name in LAYERS:assert dimensions(out[view+'/'+name+'.webp'])==size,(view,name)
    assert dimensions(out['panorama.webp'])==(9600,5400)
    assert out['interpretation.png'][:8]==b'\x89PNG\r\n\x1a\n'
    svg=files['Luoyang_R34.svg']
    assert svg.count(b'inkscape:groupmode="layer"')==11
    for attr,n in [('storey',9),('eave',9),('disc',11),('chain',4)]:
        assert sorted(map(int,re.findall(rb'data-'+attr.encode()+rb'="(\d+)"',svg)))==list(range(1,n+1))
    a=json.loads(out['anchors.json']);p=json.loads(out['paint.json'])
    assert len(a)==499 and p['place_count']==len(r['placements'])==474
    assert [q[0]for q in p['order']]==LAYERS
    for item in r['placements']:
        q=a[item['id']]
        assert q['world']==[item['x'],item['y']] and q['grade']==item['grade']
    for k,pt in a.items():
        x,y=pt['world']
        if k.startswith('geo-'):assert [x,y]==d['features'][k]['geometry']['coordinates']
        b=math.sqrt(1-.137**2)
        t=.137*(x-510)-b*(y+1700);z=.82/(1-t/28000)
        xx=4800+(b*(x-510)+.137*(y+1700))*z;yy=2350+.534*t*z
        assert math.dist((xx,yy),pt['screen'])<1e-6 and 0<xx<9600 and 0<yy<5400 and pt['reason'],k
    assert len(p['roads'])==62 and all(q in d['segments'] for q in p['roads'])
    assert len({row['key']for row in p['water'] if row['kind']!='luo_fill'})==26
    assert len(d['gaps'])==24 and len(d['catalog'])>0
    return {**metadata(),'status':'passed','layers':11,'plates':44,'storeys':9,'eaves':9,'anchors':len(a),'prior_placements':len(r['placements']),
            'water_lines':26,'gaps':len(d['gaps']),'road_segments':len(p['roads']),'input_sha256':used(d)}
def build():
    read=lambda k:(SITE/k).read_bytes()
    info=json.loads(read('build-info.json'))
    assert KEY not in info and 'plan_r339' in info
    out,srcfiles=assets(read);out['source.zip']=bundle(srcfiles)
    assert set(out)==set(FILES)
    files={FOLDER+k:b for k,b in out.items()}
    for k in (*MUTABLE,'build-info.json'):files[ARCHIVE+k]=read(k)
    for k in MUTABLE:files[k]=revise(k,read(k))
    for k,b in files.items():
        (SITE/k).parent.mkdir(exist_ok=True,parents=True)
        (SITE/k).write_bytes(b);info['files_sha256'][k]=sha(b)
    info[KEY]=metadata()
    (SITE/'build-info.json').write_bytes(encode(info))
    print(json.dumps(verify(info,read),ensure_ascii=False))
if __name__=='__main__':build()
