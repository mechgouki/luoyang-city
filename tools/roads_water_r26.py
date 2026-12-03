"""Release the all-object atlas and preserve the exact predecessor for old verifiers."""
import io
import json
import zipfile
from pathlib import Path
from xml.etree import ElementTree as ET
from r26_data import VERSION, make, tables
from r26_maps import PAGE, FOLDER, render, atlas_pdf
from roads_water_r23 import encode, sha

SITE=Path(__file__).resolve().parents[1]/'_site'
KEY='roads_water_r26'
PREVIOUS='luoyang-roads-water-r25.html'
ARCH=FOLDER+'archive/'
META=FOLDER+'metadata.json'
MUTABLE=('index.html','v3.0-dual.html',PREVIOUS,'release.json')
PUBLIC='https://mechgouki.github.io/luoyang-city/'

def preview():
    from roads_water_r25 import preview as previous
    return previous().replace(b'home-r25-preview',b'home-r26-preview').replace(b'roads-water-r25',b'roads-water-r26')

def supplement(p,raw):
    if p=='release.json':
        old=json.loads(raw)
        return encode({**old,'extensions':sorted(set(old['extensions'])|{VERSION}),'current_milestone':'R26 全城道路与水系总图',KEY:PAGE})
    if p==PREVIOUS:
        anchor=b'</h1>'
        assert raw.count(anchor)==1
        return raw.replace(anchor,anchor+f'<p><a href="./{PAGE}">R26 全城道路、水系与交会总图</a></p>'.encode(),1)
    from roads_water_r25 import preview as previous
    anchor=b'<a id="home-r25-open"'
    assert raw.count(anchor)==raw.count(previous())==1
    return raw.replace(previous(),preview(),1).replace(anchor,f'<a id="home-r26-open" href="./{PAGE}">全城道路、水系与交会总图</a>　'.encode()+anchor,1)

def restore(info,read):
    from homepage_r27 import restore as restore_r26
    info,read=restore_r26(info,read)
    if KEY not in info:return info,read
    hashes=info['files_sha256'];meta=info[KEY];original=read(ARCH+'build-info.json')
    prior=json.loads(original)
    assert meta==json.loads(read(META)) and hashes[META]==sha(read(META))
    assert KEY not in prior and info['source_commit']==prior['source_commit']==meta['source_commit']
    old={p:read(ARCH+p) for p in MUTABLE}
    for p,b in old.items():
        assert prior['files_sha256'][p]==sha(b) and supplement(p,b)==read(p) and sha(read(p))==hashes[p]
    assert set(hashes)==set(prior['files_sha256'])|set(meta['added_sha256'])|{META}
    for p,h in meta['added_sha256'].items():
        assert (p.startswith(FOLDER) or p==PAGE) and hashes[p]==h==sha(read(p)),p
    assert all(hashes[p]==v for p,v in prior['files_sha256'].items() if p not in old)
    old['build-info.json']=original
    return prior,lambda p:old[p] if p in old else read(p)

def study(info,read):
    return make(info['source_commit'],*(json.loads(read(p)) for p in ('roads-water-r25/study.json','roads-water-r24/study.json','roads-water-r22/atlas.json')))

def verify(info,read):
    from homepage_r27 import restore as restore_r26
    info,read=restore_r26(info,read)
    restore(info,read)
    d=study(info,read)
    assert json.loads(read(FOLDER+'study.json'))==d and info[KEY]['counts']==d['counts']
    ids={k for k,r in d['segments'].items() if r['world']}
    for p in ('plan.svg','aerial.svg'):
        tree=ET.fromstring(read(FOLDER+p))
        assert {a.get('data-segment') for a in tree.iter() if a.get('data-segment')}==ids
    displayed=set()
    for group in {j['group'] for j in d['junctions'].values()}:
        tree=ET.fromstring(read(FOLDER+'junctions-'+group+'.svg'))
        displayed.update(a.get('data-junction') for a in tree.iter() if a.get('data-junction'))
    assert displayed==set(d['junctions'])
    for k,b in tables(d).items():assert read(FOLDER+k)==b
    return dict(version=VERSION,status='passed',source_commit=info['source_commit'],**d['counts'])

def build():
    def read(p):return (SITE/p).read_bytes()
    def write(p,b):
        path=SITE/p;path.parent.mkdir(parents=True,exist_ok=True);path.write_bytes(b)
    info=json.loads(read('build-info.json'))
    assert KEY not in info and 'roads_water_r25' in info
    d=study(info,read);html,plates=render(d)
    assets={'study.json':encode(d),**tables(d),**plates,'atlas.pdf':atlas_pdf(plates,d)}
    stream=io.BytesIO()
    offline=html.replace(b'href="./index.html"',f'href="{PUBLIC}"'.encode()).replace(f'href="./{PREVIOUS}"'.encode(),f'href="{PUBLIC}{PREVIOUS}"'.encode()).replace(f'href="./{FOLDER}offline.zip"'.encode(),f'href="{PUBLIC}{FOLDER}offline.zip"'.encode())
    with zipfile.ZipFile(stream,'w',zipfile.ZIP_DEFLATED) as z:
        z.writestr(PAGE,offline)
        for p,b in assets.items():z.writestr(FOLDER+p,b)
    assets['offline.zip']=stream.getvalue()
    for p in ('build-info.json',*MUTABLE):write(ARCH+p,read(p))
    for p in MUTABLE:write(p,supplement(p,read(p)))
    write(PAGE,html)
    for p,b in assets.items():write(FOLDER+p,b)
    added={p:sha(read(p)) for p in (PAGE,*(FOLDER+p for p in assets),*(ARCH+p for p in ('build-info.json',*MUTABLE)))}
    meta=dict(version=VERSION,source_commit=info['source_commit'],page=PAGE,counts=d['counts'],added_sha256=added,pdf_pages=len(plates))
    info[KEY]=meta;write(META,encode(meta))
    info['files_sha256'].update({**added,META:sha(read(META)),**{p:sha(read(p)) for p in MUTABLE}})
    write('build-info.json',encode(info))
    print(json.dumps(verify(info,read),ensure_ascii=False))

if __name__=='__main__':build()
