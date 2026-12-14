"""Publish R35.1/R35.2. Keep R34 and the homepage paintings byte-for-byte."""
import json,io,math,re,struct
from collections import Counter
from zipfile import ZipFile
from xml.etree import ElementTree as ET
from r339_data import ROOT,SITE,sha,encode,used
from plan_r339 import MUTABLE,bundle,HOME
from bird_r34 import NAV as AFTER,SOURCE as FROZEN,dimensions
KEY='study_r35'
FOLDER='study-r35/'
ARCHIVE=FOLDER+'archive/'
SRC=ROOT/'research'/'study-r35'
NAV='<a href="./study-r35/index.html">叠合与建筑</a>'.encode()
BASE='99bc5ab624ab10b186b0a3dd3285bac8ece8b275'
PLATES='taiji hall changhe gate tower buddha cloister estate court cottage market inn farm'.split()
FILES=['index.html','atlas.pdf','offline.zip','manifest.json','README.md','ref/view.png','ref/home.webp','ref/independent.json',
       'data/registration.svg','data/frame.json','data/QGIS.zip','data/residuals.csv','data/types.json','evidence/sources.md','evidence/sources.json',
       'qa/audit35.md','qa/gis.json']+['draw/'+k+'.svg'for k in PLATES]+['draw/'+k+'.md'for k in ['imperial','temple','wards']]
def metadata():
    return dict(version='study-r35.2',research=['R35.1 全城空间校核 1.0','R35.2 建筑图谱 1.0'],period=[516,528],input_commit=BASE,
        page=FOLDER+'index.html',project=FOLDER+'data/QGIS.zip',print=FOLDER+'atlas.pdf',bundle=FOLDER+'offline.zip',
        previous='bird-r34/index.html',homepage_art='shengshi-r30.1',new_field_points=0,new_water_links=0)
def revise(k,b):
    if k=='release.json':return encode({**json.loads(b),KEY:metadata(),'current_milestone':'盛时洛阳 · 全城空间校核与建筑图谱 R35.1—R35.2'})
    assert b.count(AFTER)==1 and NAV not in b
    return b.replace(AFTER,AFTER+NAV,1)
def restore(info,read):
    if 'quarters_r353' in info:
        from quarters_r353 import restore as restore_quarters
        info,read=restore_quarters(info,read)
    if KEY not in info:return info,read
    old={k:read(ARCHIVE+k) for k in (*MUTABLE,'build-info.json')}
    prior=json.loads(old['build-info.json'])
    assert 'bird_r34' in prior and KEY not in prior
    for k in MUTABLE:assert sha(old[k])==prior['files_sha256'][k] and revise(k,old[k])==read(k),k
    paths=[FOLDER+k for k in FILES]+[ARCHIVE+k for k in old]+list(MUTABLE)
    hashes={**prior['files_sha256'],**{k:sha(read(k)) for k in paths}}
    assert info=={**prior,KEY:metadata(),'files_sha256':hashes}
    return prior,lambda k:old[k] if k in old else read(k)
def profiles(terrain):
    v=['<svg viewBox="0 0 920 212" xmlns="http://www.w3.org/2000/svg" aria-label="三条现代地表剖面">']
    for h in [100,200,300]:
        y=186-(h-100)*.68
        v.append(f'<path d="M58 {y}H904" stroke="#c4c1b3"/><text x="1" y="{y+5}" fill="#414742">{h}</text>')
    for i,part in enumerate(terrain['profiles']):
        c=['#144949','#99511c','#6c4879'][i]
        pts=' '.join('%.2f,%.2f'%(58+q['km']*39,186-(q['height']-100)*.68) for q in part['points'])
        v.append(f'<polyline fill="none" stroke="{c}" stroke-width="2" points="{pts}"/><text x="{405+i*150}" y="22" fill="{c}">'+part['id']+'</text>')
    return ''.join(v)+'</svg>'
def assets(read):
    lock=(SRC/'manifest.json').read_bytes()
    files={k:(SRC/k).read_bytes() for k in json.loads(lock)}
    assert {k:sha(v)for k,v in files.items()}==json.loads(lock)
    files['manifest.json']=lock
    files['ref/home.webp']=read('high-view-r30/shengshi.webp')
    for k in ['anchors.json','paint.json']:files['ref/'+k]=read('bird-r34/'+k)
    for k,name in [('plan-r338/study.json','plan'),('landscape-r32/study.json','land')]:
        b=read(k);frozen=b.replace(json.loads(b)['source_commit'].encode(),FROZEN.encode())
        assert sha(frozen)==json.loads(files['ref/paint.json'])['source_hashes'][k]
        files['data/'+name+'.json']=frozen
    d=json.loads(files['data/plan.json'])
    assert used(d)==json.loads(read('plan-r339/manifest.json'))['input_sha256']
    assert sha(read('plan-r339/gis.zip'))==json.loads(files['qa/gis.json'])['r339_archive_sha256']
    payload=dict(frame=json.loads(files['data/frame.json']),types=json.loads(files['data/types.json']),sources=json.loads(files['evidence/sources.json']))
    def render(offline=False):
        text=files['site/reader.html'].decode()
        fields=dict(CSS=files['site/reader.css'].decode(),JS=files['site/reader.js'].decode(),DATA=encode(payload).decode().replace('<','\\u003c'),
            ROOT=HOME if offline else '../',DL=(HOME+FOLDER if offline else '')+'offline.zip',
            PROFILES=profiles(d['terrain']),NOTICE=d['terrain']['notice'],MAP=files['data/registration.svg'].decode())
        for k,v in fields.items():text=text.replace('@@'+k+'@@',v)
        assert '@@' not in text
        return text.encode()
    files['index.html']=render(True)
    out={k:files[k] for k in FILES if k!='offline.zip'}
    out['index.html']=render()
    return out,files
def verify(info,read):
    assert info[KEY]==metadata()
    prior,earlier=restore(info,read)
    assert prior['source_commit']==info['source_commit']
    out,files=assets(earlier)
    for k,v in out.items():assert read(FOLDER+k)==v,k
    with ZipFile(io.BytesIO(read(FOLDER+'offline.zip')))as z:
        assert sorted(z.namelist())==sorted(files)
        for k,b in files.items():assert z.read(k)==b,k
    assert dimensions(out['ref/home.webp'])==struct.unpack('>II',out['ref/view.png'][16:24])==(1672,941)
    with ZipFile(io.BytesIO(out['data/QGIS.zip'])) as gis:
        assert gis.read('frame.json')==out['data/frame.json'] and gis.read('rebuild/inputs/gis.zip')==read('plan-r339/gis.zip')
        assert gis.read('rebuild/inputs/anchors.json')==files['ref/anchors.json']
        assert all(gis.read('rebuild/inputs/'+k+'.json')==files['data/'+k+'.json']for k in ['land','plan'])
        assert gis.testzip()is None
    audit=json.loads(out['qa/gis.json'])
    assert sha(out['data/QGIS.zip'])==audit['zip_sha256'] and audit['original_vertices_equal']==1809
    assert audit['rebuilt_and_reopened'] and audit['project_tables']==39
    points=json.loads(out['data/frame.json'])
    assert Counter(x['role']for x in points['points'])==dict(fit=4,check=4,scenario=3)
    cam=points['camera']
    a=json.loads(files['ref/anchors.json'])
    for pt in points['points']:
        if pt['role']!='fit':assert a[pt['key']]['world']==pt['world']
        x,y=pt['world'];x-=cam['x0'];y-=cam['y0'];den=1+cam['q']*y
        u=cam['u0']+(cam['k']*x+cam['shear']*y)/den;v=cam['v0']-cam['t']*y/den
        assert math.dist([u,v],pt['projected'])<1e-6
        for name in ['home','observed']:assert round(math.dist([u,v],pt[name]),2)==pt['error_'+name]
    reg=ET.fromstring(out['data/registration.svg'])
    ids=[e.get('id')for e in reg if e.get('id')]
    assert len(set(ids))==len(ids)==14
    assert len(reg.find("*[@id='l-roads']"))==62 and len(reg.find("*[@id='l-water']"))==26 and len(reg.find("*[@id='l-gaps']"))==24
    types=json.loads(out['data/types.json']);sources=json.loads(out['evidence/sources.json'])
    assert len({t['group']for t in types})==7 and [t['id']for t in types]==PLATES
    assert len(sources)==25 and {k for s in sources for k in s['types']}==set(PLATES)
    layers=0
    for k in PLATES:
        b=out['draw/'+k+'.svg'];svg=ET.fromstring(b)
        assert svg.get('viewBox')=='0 0 1200 640' and b'<image' not in b and b'<script' not in b
        ids=[e.get('id')for e in svg.iter()if e.get('id')]
        assert len(ids)==len(set(ids))and b'inkscape:groupmode="layer"'in b
        layers+=b.count(b'inkscape:groupmode="layer"')
    for attr,n in [('storey',9),('eave',9),('chain',4),('disc',11),('footing',124)]:
        assert sorted(map(int,re.findall(rb'data-'+attr.encode()+rb'="(\d+)"',out['draw/tower.svg'])))==list(range(1,n+1))
    from pypdf import PdfReader
    assert len(PdfReader(io.BytesIO(out['atlas.pdf'])).pages)==25
    return {**metadata(),'status':'passed','sheets':13,'categories':7,'sources':25,'architecture_layers':layers,'storeys':9,'eaves':9,
            'gis_tables':39,'rms_px':points['stats'],'outside':audit['outside'],'gaps':24,'input_sha256':audit['canonical_sha256']}
def build():
    read=lambda k:(SITE/k).read_bytes()
    info=json.loads(read('build-info.json'))
    assert KEY not in info and 'bird_r34' in info
    out,srcfiles=assets(read);out['offline.zip']=bundle(srcfiles)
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
