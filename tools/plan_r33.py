"""Reversible R33 publication and independent replay for the live verifier."""
from hashlib import sha256
import io
import json
from zipfile import ZipFile,ZipInfo,ZIP_DEFLATED
from xml.etree import ElementTree as ET
from r33_model import SITE, SRC, ROOT, VERSION, STUDY, study, tables, validate
from r33_map import maps, VIEWS
from r33_atlas import pages, pdf

KEY='plan_r33'
FOLDER='plan-r33/'
PAGE=FOLDER+'index.html'
ARCHIVE=FOLDER+'archive/'
MUTABLE=('index.html','v3.0-dual.html','release.json')
NAV='<a href="./plan-r33/index.html">内城平面图</a>'.encode()
AFTER='<a href="./landscape-r32/index.html">景观评审</a>'.encode()
PUBLIC='https://mechgouki.github.io/luoyang-city/'+FOLDER
DOWNLOADS={'gates.csv':'城门','axis.csv':'中轴','inner.csv':'内城目录','sides.csv':'街道方位',
           'relations.csv':'文献关系','transverse.csv':'四条横道','gaps.csv':'断口','lines.csv':'路水图元',
           'catalog.csv':'全城目录','water.csv':'水系','study.json':'完整数据','README.md':'读图说明'}

def sha(b):return sha256(b).hexdigest()
def encode(v):return (json.dumps(v,ensure_ascii=False,separators=(',',':'))+'\n').encode()
def metadata():
    return dict(version=VERSION,research=STUDY,page=PAGE,atlas=FOLDER+'atlas.pdf',bundle=FOLDER+'offline.zip',
                homepage_art='shengshi-r30.1',new_field_points=0,new_water_connections=0,
                stages=['R33.0','R33.1','R33.2','R33.3'])

def strip_home(body):
    if b'./route-r38/full.webp' in body:
        from route_r38 import homepage as route_home
        body=route_home(body,True)
    from plan_r338 import NAV as OUTER_NAV
    from plan_r339 import NAV as PLATE_NAV
    from bird_r34 import NAV as BIRD_NAV
    from study_r35 import NAV as STUDY_NAV
    from quarters_r353 import NAV as QUARTERS_NAV, MOBILE as QUARTERS_MOBILE
    from seasons_r354 import NAV as SEASONS_NAV
    from light_r356 import NAV as LIGHT_NAV
    from axis_r36 import NAV as AXIS_NAV
    from places_r363 import NAV as PLACES_NAV
    from gates_r364 import NAV as GATES_NAV
    from panorama_r37 import NAV as PANO_NAV, homepage as panorama_home
    if PANO_NAV in body:body=panorama_home(body,True)
    for token in (GATES_NAV, PLACES_NAV, AXIS_NAV, LIGHT_NAV, SEASONS_NAV, QUARTERS_NAV, QUARTERS_MOBILE, STUDY_NAV, BIRD_NAV,
                  PLATE_NAV, OUTER_NAV, NAV):
        body=body.replace(token,b'')
    return body

def revise(path,raw):
    if path=='release.json':
        return encode({**json.loads(raw),KEY:metadata(),'current_milestone':'盛时洛阳 · 全城平面与内城校核 R33.0—R33.3'})
    assert raw.count(AFTER)==1 and NAV not in raw
    return raw.replace(AFTER,AFTER+NAV,1)

def restore(info,read):
    from plan_r338 import restore as restore_districts
    info,read=restore_districts(info,read)
    if KEY not in info:return info,read
    old={p:read(ARCHIVE+p) for p in (*MUTABLE,'build-info.json')}
    previous=json.loads(old['build-info.json'])
    assert 'landscape_r32' in previous and KEY not in previous
    for p in MUTABLE:
        assert previous['files_sha256'][p]==sha(old[p]) and revise(p,old[p])==read(p),p
    files=[FOLDER+p for p in [*DOWNLOADS,'index.html','atlas.pdf','offline.zip']]
    files.extend(FOLDER+v[0]+'.svg' for v in VIEWS)
    files.extend(ARCHIVE+p for p in old)
    hashes={**previous['files_sha256'],**{p:sha(read(p)) for p in files+list(MUTABLE)}}
    assert info=={**previous,KEY:metadata(),'files_sha256':hashes}
    return previous,lambda p:old[p] if p in old else read(p)

def data(read):
    plan=json.loads((ROOT/'research/homepage-plan-r18/plan.json').read_bytes())
    roads=json.loads(read('roads-water-r26/study.json'))
    outer=json.loads(read('outer-r31/study.json'))
    high=json.loads(read('high-view-r30/study.json'))
    d=study(plan,roads,outer)
    assert {k:r['world'] for k,r in d['segments'].items()}=={k:r['world'] for k,r in high['segments'].items()}
    assert {r['id']:r['geometry'] for r in high['features']}=={k:r['geometry'] for k,r in d['features'].items() if r['layer']!='candidate'}
    d['views']=VIEWS
    d['source_commit']=roads['source_commit']
    assert outer['source_commit']==high['source_commit']==d['source_commit']
    return d

def html(d,charts,root=''):
    values={**d,'root':root,'files':DOWNLOADS,'drawings':{chart.id:chart.svg(True) for chart in charts}}
    body=(SRC/'reader.html').read_text(encoding='utf8')
    body=body.replace('@@CSS@@',(SRC/'reader.css').read_text(encoding='utf8')).replace('@@JS@@',(SRC/'reader.js').read_text(encoding='utf8'))
    return body.replace('@@ROOT@@',root).replace('@@DATA@@',encode(values).decode().replace('<','\\u003c')).encode()

def assets(d,charts):
    return {'index.html':html(d,charts),'study.json':encode(d),'README.md':(SRC/'README.md').read_bytes(),
            **tables(d),**{chart.id+'.svg':chart.svg().encode() for chart in charts}}

def bundle(files):
    buf=io.BytesIO()
    with ZipFile(buf,'w') as archive:
        for name,body in sorted(files.items()):
            archive.writestr(ZipInfo(name,(2026,12,12,0,0,0)),body,compress_type=ZIP_DEFLATED)
    return buf.getvalue()

def verify(info,read):
    from pypdf import PdfReader
    prior,_=restore(info,read)
    d=data(read)
    assert d['source_commit']==prior['source_commit']==info['source_commit']
    result=validate(d)
    charts=maps(d)
    assert all(not chart.missing for chart in charts)
    private=assets(d,charts)
    private['atlas.pdf']=read(FOLDER+'atlas.pdf')
    atlas=PdfReader(io.BytesIO(private['atlas.pdf']))
    assert len(atlas.pages)==25 and all(p.mediabox.width>p.mediabox.height for p in atlas.pages)
    with ZipFile(io.BytesIO(read(FOLDER+'offline.zip'))) as z:
        assert set(z.namelist())==set(private) and len(private)==len(z.namelist())
        for name,b in private.items():
            assert b==read(FOLDER+name)==z.read(name),name
            if name.endswith('.svg'):ET.fromstring(b)
    return {**metadata(),**result,'plates':len(charts),'pages':25,'bundle_files':len(private)}

def build():
    read=lambda k:(SITE/k).read_bytes()
    info=json.loads(read('build-info.json'))
    assert 'landscape_r32' in info and KEY not in info
    d=data(read)
    validate(d)
    charts=maps(d)
    outputs=assets(d,charts)
    outputs['atlas.pdf']=pdf(pages(d,charts))
    outputs['offline.zip']=bundle(outputs)
    files={FOLDER+name:raw for name,raw in outputs.items()}
    for k in (*MUTABLE,'build-info.json'):files[ARCHIVE+k]=read(k)
    for k in MUTABLE:files[k]=revise(k,read(k))
    for k,b in files.items():
        (SITE/k).parent.mkdir(exist_ok=True,parents=True)
        (SITE/k).write_bytes(b)
        info['files_sha256'][k]=sha(b)
    info[KEY]=metadata()
    (SITE/'build-info.json').write_bytes(encode(info))
    print(json.dumps(verify(info,read),ensure_ascii=False))

if __name__=='__main__':build()
