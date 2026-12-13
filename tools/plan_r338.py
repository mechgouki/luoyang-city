"""Append the four districts as a reversible layer. Replay source, working tables and downloads."""
from zipfile import ZipFile
from xml.etree import ElementTree as ET
import json,io
from plan_r33 import sha,encode,bundle,MUTABLE,NAV as AFTER
from r338_model import build_data,validate,SRC,SITE,ROOT,VERSION,STUDY,tables
from r338_atlas import pdf,pages,TOTAL
from r338_maps import charts,VIEWS

KEY='plan_r338'
FOLDER='plan-r338/'
ARCHIVE=FOLDER+'archive/'
NAV='<a href="./plan-r338/index.html">四郊与全城校核</a>'.encode()
PRIOR='plan-r33/'
DOWNLOADS={'places.csv':'全城分期','relations.csv':'文献关系','side.csv':'路侧方位','gaps.csv':'断口',
 'roads.csv':'道路','junctions.csv':'接口','contacts.csv':'路笔接触','components.csv':'连通组',
 'footprints.csv':'图形面积','conflicts.csv':'叠压','local.csv':'局部图源','terrain.csv':'现代地表',
 'water.csv':'水系','lines.csv':'路水图元','study.json':'完整数据','README.md':'读图说明'}

def metadata():
    return dict(version=VERSION,research=STUDY,stages=['R33.'+str(i) for i in range(4,9)],
                page=FOLDER+'index.html',atlas=FOLDER+'atlas.pdf',bundle=FOLDER+'offline.zip',
                previous=PRIOR+'index.html',homepage_art='shengshi-r30.1',plates=len(VIEWS),pages=TOTAL)
def revise(k,b):
    if k=='release.json':
        return encode({**json.loads(b),KEY:metadata(),'current_milestone':'盛时洛阳 · 四郊与全城统一校核 R33.4—R33.8'})
    assert b.count(AFTER)==1 and NAV not in b
    return b.replace(AFTER,AFTER+NAV)
def restore(info,read):
    from plan_r339 import restore as restore_plate
    info,read=restore_plate(info,read)
    if KEY not in info:return info,read
    old={k:read(ARCHIVE+k) for k in (*MUTABLE,'build-info.json')}
    prior=json.loads(old['build-info.json'])
    assert 'plan_r33' in prior and KEY not in prior
    for k in MUTABLE:assert sha(old[k])==prior['files_sha256'][k] and revise(k,old[k])==read(k),k
    paths=[FOLDER+k for k in (*DOWNLOADS,'index.html','atlas.pdf','offline.zip')]
    paths.extend(FOLDER+q[0]+'.svg' for q in VIEWS)
    paths.extend(ARCHIVE+k for k in old)
    hashes={**prior['files_sha256'],**{k:sha(read(k)) for k in [*paths,*MUTABLE]}}
    assert info=={**prior,KEY:metadata(),'files_sha256':hashes}
    return prior,lambda k:old[k] if k in old else read(k)

def data(read):
    d=build_data(read)
    d.update(summary=validate(d),views=VIEWS)
    return d
def html(d,plots,inner):
    values={**d,'files':DOWNLOADS,'inner':inner,'drawings':{p.id:p.svg(True) for p in plots}}
    template=(SRC/'reader.html').read_text(encoding='utf8')
    css=(ROOT/'research/plan-r33/reader.css').read_text(encoding='utf8')+(SRC/'reader.css').read_text(encoding='utf8')
    return (template.replace('@@CSS@@',css).replace('@@JS@@',(SRC/'reader.js').read_text(encoding='utf8'))
            .replace('@@ROOT@@','').replace('@@INNER@@',inner).replace('@@DATA@@',encode(values).decode().replace('<','\\u003c'))).encode()
def assets(d,plots,read):
    assert not any(p.missing for p in plots)
    return {'index.html':html(d,plots,'../'+PRIOR),'study.json':encode(d),'README.md':(SRC/'README.md').read_bytes(),
            'water.csv':read(PRIOR+'water.csv'),'lines.csv':read(PRIOR+'lines.csv'),**tables(d),
            **{p.id+'.svg':p.svg().encode() for p in plots}}
def offline(d,plots,out,read):
    with ZipFile(io.BytesIO(read(PRIOR+'offline.zip'))) as z:
        inner={'inner/'+k:z.read(k) for k in z.namelist()}
    return {**out,**inner,'index.html':html(d,plots,'inner/')}
def verify(info,read):
    from pypdf import PdfReader
    prior,_=restore(info,read)
    d=data(read);plots=charts(d)
    assert d['source_commit']==info['source_commit']==prior['source_commit']
    out=assets(d,plots,read)
    out['atlas.pdf']=read(FOLDER+'atlas.pdf')
    atlas=PdfReader(io.BytesIO(out['atlas.pdf']))
    assert len(atlas.pages)==len(atlas.outline)==TOTAL
    assert all(p.mediabox.width>p.mediabox.height for p in atlas.pages)
    for k,b in out.items():
        assert b==read(FOLDER+k),k
        if k.endswith('.svg'):ET.fromstring(b)
    expected=offline(d,plots,out,read)
    with ZipFile(io.BytesIO(read(FOLDER+'offline.zip'))) as z:
        assert len(z.namelist())==len(expected) and set(z.namelist())==set(expected)
        for k,b in expected.items():assert z.read(k)==b,k
    return {**metadata(),**d['summary'],'status':'passed','bundle_files':len(expected),'tables':sum(k.endswith('.csv') for k in out)}
def build(render=None):
    read=lambda k:(SITE/k).read_bytes()
    info=json.loads(read('build-info.json'))
    assert 'plan_r33' in info and KEY not in info
    d=data(read);plots=charts(d)
    out=assets(d,plots,read)
    out['atlas.pdf']=pdf(pages(d,plots),render)
    out['offline.zip']=bundle(offline(d,plots,out,read))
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

