"""R33.9. Publish the formal sheet with its editorial index and portable GIS source."""
from zipfile import ZipFile,ZipInfo,ZIP_DEFLATED
from xml.etree import ElementTree as ET
from r339_data import *
from r339_map import Drawing,VIEWS,LAYERS

KEY='plan_r339'
FOLDER='plan-r339/'
ARCHIVE=FOLDER+'archive/'
HOME='https://mechgouki.github.io/luoyang-city/'
MUTABLE=('index.html','v3.0-dual.html','release.json')
AFTER='<a href="./plan-r338/index.html">四郊与全城校核</a>'.encode()
NAV='<a href="./plan-r339/index.html">全城复原图</a>'.encode()
FILES=['index.html','plan.pdf','plan.svg','gis.zip','places.csv','gaps.csv','README.md','manifest.json','offline.zip']
def metadata():
    return dict(version=VERSION,research=STUDY,page=FOLDER+'index.html',print=FOLDER+'plan.pdf',vector=FOLDER+'plan.svg',
                project=FOLDER+'gis.zip',bundle=FOLDER+'offline.zip',previous=PRIOR+'index.html',homepage_art='shengshi-r30.1',
                scales=[22000,12500,2000,6250],sheet_mm=[841,594],input_commit=SOURCE,period=[516,528],new_field_points=0,new_water_links=0)
def revise(k,b):
    if k=='release.json':
        return encode({**json.loads(b),KEY:metadata(),'current_milestone':'盛时洛阳 · 全城平面复原图 R33.9'})
    assert b.count(AFTER)==1 and NAV not in b
    return b.replace(AFTER,AFTER+NAV)
def restore(info,read):
    from bird_r34 import restore as restore_bird
    info,read=restore_bird(info,read)
    if KEY not in info:return info,read
    old={k:read(ARCHIVE+k) for k in (*MUTABLE,'build-info.json')}
    prior=json.loads(old['build-info.json'])
    assert 'plan_r338' in prior and KEY not in prior
    for k in MUTABLE:assert sha(old[k])==prior['files_sha256'][k] and revise(k,old[k])==read(k),k
    paths=[FOLDER+k for k in FILES]+[ARCHIVE+k for k in old]+list(MUTABLE)
    hashes={**prior['files_sha256'],**{k:sha(read(k)) for k in paths}}
    assert info=={**prior,KEY:metadata(),'files_sha256':hashes}
    return prior,lambda k:old[k] if k in old else read(k)

def html(d,drawing,svg,offline=False):
    r=index(d)
    for k,p in r.items():
        p['kind']='文献目录' if k in d['catalog'] else '路水原笔' if k in d['segments'] else '遗存构件' if k in d['features'] else '断口'
    values=dict(rows=list(r.values()),labels=drawing.labels,views=VIEWS,alias=SOURCE_KEYS,previous=HOME+PRIOR+'index.html',
                transform={'city':[60,230,-5350,2860,4/22],'inner':[2312,320,-612,1430,4/12.5]})
    home=HOME if offline else '../'
    return ((SRC/'reader.html').read_text('utf8').replace('@@HOME@@',home).replace('@@PREV@@',home+PRIOR+'index.html')
        .replace('@@CSS@@',(SRC/'reader.css').read_text('utf8')).replace('@@MAP@@',svg.decode())
        .replace('@@JS@@',(SRC/'reader.js').read_text('utf8')).replace('@@DATA@@',encode(values).decode().replace('<','\\u003c'))).encode()
def assets(d,read):
    drawing=Drawing(d);svg=drawing.svg()
    out={k:(SRC/k).read_bytes() for k in ('plan.pdf','gis.zip','README.md','manifest.json')}
    out.update({'plan.svg':svg,'places.csv':decisions(d,drawing.labels),'gaps.csv':read(PRIOR+'gaps.csv'),'index.html':html(d,drawing,svg)})
    lock=json.loads(out['manifest.json'])
    assert lock==dict(input_sha256=used(d),base=SOURCE,sha256={k:sha(out[k]) for k in ('plan.pdf','plan.svg','gis.zip')}),'Reproof required for changed data, graphics or GIS'
    offline={**out,'index.html':html(d,drawing,svg,True),'sources/study.json':read(PRIOR+'study.json')}
    for k in ['relations','water','roads','lines','junctions']:offline['sources/'+k+'.csv']=read(PRIOR+k+'.csv')
    return out,offline
def bundle(files):
    stream=io.BytesIO()
    with ZipFile(stream,'w')as z:
        for k,b in files.items():z.writestr(ZipInfo(k,(2026,12,13,0,0,0)),b,compress_type=ZIP_DEFLATED)
    return stream.getvalue()
def verify(info,read):
    from pypdf import PdfReader
    assert KEY in info
    prior,_=restore(info,read)
    d=json.loads(read(PRIOR+'study.json'))
    assert d['source_commit']==prior['source_commit']==info['source_commit'] and d['version']=='plan-r33.8'
    out,offline=assets(d,read)
    for k,b in out.items():assert read(FOLDER+k)==b,k
    doc=PdfReader(io.BytesIO(out['plan.pdf']))
    assert len(doc.pages)==1
    p=doc.pages[0];assert all(abs(float(x)*25.4/72-y)<.02 for x,y in zip([p.mediabox.width,p.mediabox.height],[841,594]))
    root=ET.fromstring(out['plan.svg'])
    assert root.get('viewBox')=='0 0 3364 2376' and all(root.find(f".//*[@id='layer-{k}']") is not None for k in LAYERS)
    with ZipFile(io.BytesIO(out['gis.zip'])) as z:
        assert set(z.namelist())=={'Luoyang.qgz','Luoyang.gpkg','frame.json','README.md'}
        assert z.read('README.md')==(SRC/'GIS.md').read_bytes()
        g=json.loads(z.read('frame.json'));assert g['input_sha256']==used(d) and g['frame']==d['frame']
    with ZipFile(io.BytesIO(read(FOLDER+'offline.zip'))) as z:
        assert len(z.namelist())==len(offline) and set(z.namelist())==set(offline)
        for k,b in offline.items():assert z.read(k)==b,k
    return {**metadata(),'status':'passed','catalog':check(d),'views':len(VIEWS),'records':len(index(d)),
            'gaps':len(d['gaps']),'gis_layers':len(g['counts']),'offline_files':len(offline),'input_sha256':used(d)}
def build():
    read=lambda k:(SITE/k).read_bytes()
    info=json.loads(read('build-info.json'))
    assert 'plan_r338' in info and KEY not in info
    d=json.loads(read(PRIOR+'study.json'))
    out,offline=assets(d,read);out['offline.zip']=bundle(offline)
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
