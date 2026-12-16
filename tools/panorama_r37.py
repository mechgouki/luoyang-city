"""Serve the registered R37 panorama. The comparison images stay in their original releases."""
import io
import json
from pathlib import Path
import re
from xml.etree import ElementTree
from PIL import Image
import gates_r364 as previous
from plan_r339 import MUTABLE
from r339_data import ROOT, SITE, sha, encode

KEY='panorama_r37'
FOLDER='panorama-r37/'
SRC=ROOT/'research'/'panorama-r37'
TITLE='北魏洛阳 · 盛时全景 R37'
BASE='c5424f56bab7acf272cb8d767b83a1104096c93d'
NAV='<a href="./panorama-r37/index.html">全城精绘</a>'.encode()
ART='shengshi-r37.1'
MASTER='4f28ac97a88b3c5a6172ca740ba5f76f89f3c37fab2234b96f0cde0a7f983e7e'
FILES=('index.html','atlas.css','atlas.js','scenes.js','frame.js','strips.js',
       'register.json','pocket.webp','full.webp','overview.webp')
EDITS=(
    ('./high-view-r30/shengshi-small.webp','./panorama-r37/pocket.webp'),
    ('./high-view-r30/shengshi.webp','./panorama-r37/full.webp'),
    ('./panorama-r37/full.webp 1672w','./panorama-r37/full.webp 1920w'),
    ('width="1672" height="941" alt="自南向北俯看','width="1920" height="1080" alt="自南向北俯看'),
    ('全城高视角。街坊密度、城墙补段与洛水两岸为艺术示意。','R37 全城精绘。由洛水北望宫城，寺院方位、街坊与桥头含推绘。'),
    ('>查看全幅</a>','>查看全幅</a>'+NAV.decode()),
    ('<a href="./high-view-r30/index.html">','<a href="./high-view-r30/shengshi.webp">旧版全景</a><a href="./high-view-r30/index.html">'),
)

def metadata():
    return dict(version='panorama-r37.1',research='R37 盛时洛阳全景精绘 1.0',
                stages=['R37.'+str(n) for n in range(1,9)],input_commit=BASE,period=[516,528],
                art_version=ART,art_full=FOLDER+'full.webp',art_small=FOLDER+'pocket.webp',
                page=FOLDER+'index.html',register=FOLDER+'register.json',master_sha256=MASTER,
                dimensions=[15360,8640],map_tiles=90,axis_tiles=12,scenes=20,
                retained_controls=28,preserved_pairs=24,new_field_points=0,
                new_gate_coordinates=0,new_crossings=0,new_water_links=0)

def homepage(body,reverse=False):
    for a,b in (reversed(EDITS) if reverse else EDITS):
        old,new=(b,a) if reverse else (a,b)
        assert old.encode() in body,old
        body=body.replace(old.encode(),new.encode())
    return body

def tile_paths():
    return {*(f'map/{i:02}.jpg' for i in range(90)),*(f'axis/{i:02}.webp' for i in range(12)),
              *(f'thumb/{i:02}.webp' for i in range(20))}

def assets():
    result={f:(SRC/f).read_bytes() for f in FILES}
    blocks=(SRC/'blocks.json').read_bytes()
    assert json.loads((SRC/'manifest.json').read_bytes())=={
        **{k:sha(v) for k,v in result.items()},'blocks.json':sha(blocks)}
    expected=tile_paths()
    for index,(name,entries) in enumerate(json.loads(blocks)):
        assert name==f'{index:02}.pack'
        packet=(SRC/name).read_bytes()
        offset=0
        for path,size,digest in entries:
            assert path in expected and 0<size<=len(packet)-offset
            expected.remove(path)
            body=packet[offset:offset+size]
            assert sha(body)==digest,path
            offset+=size
            result[path]=body
        assert offset==len(packet)
    assert not expected
    return result

def publication(old,read):
    assert KEY not in old and old[previous.KEY]==previous.metadata()
    hashes=old['files_sha256'].copy()
    assert not any(k.startswith(FOLDER) for k in hashes)
    files={FOLDER+k:v for k,v in assets().items()}
    for k in MUTABLE:
        body=read(k)
        assert sha(body)==hashes[k]
        files[FOLDER+'archive/'+k]=body
        if k=='release.json':
            r=json.loads(body)
            assert r['current_milestone']==previous.TITLE and r['homepage_art_revision']==old['high_view_r30']['art_version']
            files[k]=encode({**r,KEY:metadata(),'current_milestone':TITLE,'homepage_art_revision':ART})
        else:
            files[k]=homepage(body)
            assert homepage(files[k],True)==body
    files[FOLDER+'previous.json']=encode({'inventory_sha256':sha(encode(old)),
                                         'digests':{k:hashes[k] for k in MUTABLE}})
    hashes.update({k:sha(v) for k,v in files.items()})
    return {**old,KEY:metadata(),'files_sha256':hashes},files

def restore(info,read):
    from route_r38 import restore as restore_route38
    info,read=restore_route38(info,read)
    if KEY not in info:return info,read
    assert info[KEY]==metadata()
    # Earlier release verifiers also traverse this path. Verify every public
    # byte before removing the R37 namespace from the reconstructed inventory.
    emitted=set(FILES)|tile_paths()|{'previous.json'}|{'archive/'+k for k in MUTABLE}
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

def check_tiles(read,expected=MASTER):
    # Independent JPEG reconstruction. Preserve the entropy stream and restart markers.
    columns=[]
    for n in range(90):
        raw=read(FOLDER+f'map/{n:02}.jpg')
        p=raw.index(b'\xff\xda')
        p+=int.from_bytes(raw[p+2:p+4],'big')+2
        if not n:
            header=raw[:p]
            assert b'\xff\xdd\x00\x04\x00\x60' in header
        assert raw[:p]==header and raw[-2:]==b'\xff\xd9'
        pieces=re.split(b'\xff[\xd0-\xd7]',raw[p:-2])
        assert len(pieces)==60 and all(pieces)
        columns.append(pieces)
    h=header.index(b'\xff\xc0')+5
    assert header[h:h+4]==b'\x03\xc0\x06\x00'
    body=bytearray(header[:h]+b'\x21\xc0\x3c\x00'+header[h+4:])
    for i in range(5400):
        body+=columns[(i//600)*10+i%10][(i//10)%60]
        body.extend((255,217 if i==5399 else 208+i%8))
    assert sha(body)==expected
    return len(body)

def verify(info,read):
    from route_r38 import restore as restore_route38
    info,read=restore_route38(info,read)
    prior,before=restore(info,read)
    rebuilt,files=publication(prior,before)
    assert info==rebuilt
    for k,v in files.items():assert read(k)==v,k
    d=json.loads(read(FOLDER+'register.json'))
    geom=read(previous.GEOM)
    assert sha(geom)==d['reference_sha256']==prior['files_sha256'][previous.GEOM]
    ref=json.loads(geom)
    assert d['controls']==ref['anchors'] and len(d['controls'])==28
    assert d['gaps']==ref['gaps'] and len(d['gaps'])==24
    assert d['changes']==ref['changes'] and not any(d['changes'].values())
    assert [row[:2] for row in d['protected_disks']]==[[g['id'],p] for g in ref['gaps'] for p in g['ends']]
    axis=json.loads(read('axis-r36/register.json'))
    assert d['axis_points']==axis['anchors'] and d['eaves']==axis['eaves'] and len(d['eaves'])==9
    assert d['axis_crop']==axis['crop'] and d['axis_size']==axis['dimensions']
    assert d['base']==BASE and d['base_sha256']==prior['places_r363']['master_sha256']
    assert d['master']=={'sha256':MASTER,'bytes':check_tiles(read)}
    assert len(d['art'])==14 and len(d['old'])==10
    frame=json.loads(read(FOLDER+'frame.js').decode().removeprefix('const frame37=').strip().removesuffix(';'))
    assert all(frame[k]==d[k] for k in frame if k!='lines')
    # Rebuild every visible stroke from the sealed control drawing.
    lines=[]
    segments=ref['segments']
    svg=ElementTree.fromstring(read('light-r356/geometry/control.svg'))
    for group in svg.iter('{http://www.w3.org/2000/svg}g'):
        key=group.get('data-segment') or group.get('data-wall')
        if not key or key in segments['outside']:continue
        if key in segments['roads_trace']:kind='road'
        elif key in segments['roads_candidate'] or key==segments['crossing']:kind='candidate'
        elif key.split('/')[0] in segments['walls']:kind='wall'
        else:
            assert key in {w['key'] for w in segments['water']}
            kind='water'
        path=group.find('{http://www.w3.org/2000/svg}path').get('d')
        assert path.startswith('M')
        lines.append([key,kind,[list(map(float,p.split(','))) for p in path[1:].split()]])
    assert len(lines)==124 and lines==frame['lines']
    for k in ['pocket','full','overview']+[f'axis/{n:02}' for n in range(12)]:
        width={'pocket':960,'full':1920,'overview':3200}.get(k,1320)
        with Image.open(io.BytesIO(read(FOLDER+k+'.webp'))) as im:
            assert im.size==(width,width if width==1320 else width*9//16)
    return {**metadata(),'source_commit':info['source_commit'],'status':'passed',
            'master_bytes':d['master']['bytes'],'new_bytes':sum(len(v) for k,v in files.items() if k.startswith(FOLDER)),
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
