"""R36.3. Publish ten registered frames and a reversible update to the R35.6 JPEG."""
import io
import json
import axis_r36 as previous
import light_r356 as city
from plan_r339 import MUTABLE
from quarters_r353 import manifest as read_manifest
from r339_data import ROOT, SITE, encode, sha

KEY = 'places_r363'
FOLDER = 'places-r363/'
SRC = ROOT / 'research' / 'places-r363'
ARCHIVE = FOLDER + 'archive/'
BASE = '330d9ca04067080c0fe25caf3f8181e57271fa53'
OLD = '6079a4304cded3b962437f365de06c7a6ef7fba431aeff9e225180115418b901'
NEW = 'a15ffed896461f2efe12e9d6372c4dc0738f9f3368f19caaa362cf9c5729c082'
AXIS = '817080b27f07fc964e27263cac9a6fd61a435f60b8d3a67f57f56da62de83268'
NAV = '<a href="./places-r363/index.html">街坊与山水</a>'.encode()
TITLE = '北魏洛阳 · 街坊与山水 R36.3'
IDS = ('10a','10b','10c','10d','11','12','13','14','15','16')
FRAMES = ('10167 4153 720 480', '2569 1705 720 480', '1040 1685 720 480',
          '12012 3465 720 480', '3630 4800 1440 960', '8520 1960 1080 720',
          '2940 6000 1170 780', '4330 6540 1290 860', '2380 460 1440 960',
          '11850 7210 1350 900')
REQUIRED = {'index.html', 'style.css', 'viewer.js', 'city.js', 'city.dat',
            'register.json', 'record.js', 'atlas.pdf',
            *(f'plates/{i}-{v}.webp' for i in IDS for v in ('old','new'))}


def metadata():
    return dict(version='places-r363.1', research='R36.3 北魏洛阳 · 街坊与山水 1.0',
                stages=['R36.3'], input_commit=BASE, page=FOLDER+'index.html',
                previous=previous.FOLDER+'index.html', period=[516,528],
                print=FOLDER+'atlas.pdf', register=FOLDER+'register.json',
                master_sha256=NEW, master_base=city.FOLDER+'master.jpg',
                delta=FOLDER+'city.dat', dimensions=list(city.SIZE),
                homepage_art='shengshi-r30.1', new_field_points=0, new_water_links=0)


def publication(prior, old):
    assert prior[previous.KEY] == previous.metadata() and KEY not in prior
    hashes = prior['files_sha256'].copy()
    assert hashes[previous.FOLDER+'manifest.json'] == AXIS
    assert hashes[city.FOLDER+'master.jpg'] == OLD
    assert not any(key.startswith(FOLDER) for key in hashes)
    raw, index = read_manifest(SRC, REQUIRED)
    assert index.keys() == REQUIRED
    controls = {ARCHIVE+k: data for k, data in old.items()}
    for k in MUTABLE:
        assert sha(old[k]) == hashes[k], k
        if k == 'release.json':
            value = json.loads(old[k])
            assert value['current_milestone'] == previous.TITLE and KEY not in value
            controls[k] = encode({**value, KEY:metadata(), 'current_milestone':TITLE})
        else:
            assert old[k].count(previous.NAV)==1 and NAV not in old[k]
            controls[k] = old[k].replace(previous.NAV, previous.NAV+NAV)
    hashes.update({k:sha(data) for k,data in controls.items()})
    hashes.update({FOLDER+k:v for k,v in index.items()})
    hashes[FOLDER+'manifest.json'] = sha(raw)
    return {**prior, KEY:metadata(), 'files_sha256':hashes}, controls


def restore(info, read):
    from gates_r364 import restore as restore_gates
    info,read = restore_gates(info,read)
    if KEY not in info:
        return info, read
    old = {k:read(ARCHIVE+k) for k in (*MUTABLE,'build-info.json')}
    prior = json.loads(old['build-info.json'])
    expected, controls = publication(prior,old)
    assert info == expected
    for k in MUTABLE:
        assert read(k) == controls[k], k
    for k in REQUIRED | {'manifest.json'}:
        assert sha(read(FOLDER+k)) == expected['files_sha256'][FOLDER+k], k
    return prior, lambda k: old[k] if k in old else read(k)


def verify_register(data, audit, geom):
    assert data['version']=='R36.3' and data['input_commit']==BASE
    assert geom['size']==data['dimensions']==list(city.SIZE)
    assert len(geom['anchors'])==data['controls']==28
    assert len(geom['gaps'])==data['gaps']==24 and data['identical_gap_ends']==48
    assert data['market']==geom['anchors']['w_dashi']['pixel']
    assert data['unchanged_questions']==[r['id'] for r in audit['items'] if r['group']=='保留疑问']
    assert data['audit_ids']==[r['id'] for r in audit['items'] if r['group']=='后续处理']
    assert tuple(r['id'] for r in data['regions'])==IDS
    assert data['outside']==0 and data['changed_pixels']==sum(r['changed'] for r in data['regions'])
    for i,(r,rect) in enumerate(zip(data['regions'],FRAMES,strict=True)):
        assert r['crop']==list(map(int,rect.split()))
        x,y,w,h=r['crop']
        has=lambda p: x<=p[0]<x+w and y<=p[1]<y+h
        item=audit['items'][int(r['id'][:2])-1]
        assert r['issue']==item['title'] and r['grade']==item['grade']
        assert has(r['focus']) and 0<r['changed']<w*h
        assert all(r[key].strip() for key in ('name','before','after','limit'))
        assert not any(has(p) for gap in geom['gaps'] for p in gap['ends'])
        if i<4:
            assert r['window']==[x+312,y+212,96,56]
            assert r['focus']==[x+360,y+240] and not has(r['peer'])
            assert r['correlation']['old']==(.9517,.9509,.9495,.9491)[i]
            assert abs(r['correlation']['new']) < .2
        else:
            assert r['focus']==item['pixel']


def verify(info, read):
    from gates_r364 import restore as restore_gates
    info,read = restore_gates(info,read)
    from PIL import Image
    from pypdf import PdfReader
    prior,_ = restore(info,read)
    assert info[KEY]==metadata() and info['source_commit']==prior['source_commit']
    get=lambda k:read(FOLDER+k)
    data=json.loads(get('register.json'))
    assert get('record.js') == b'const edition = '+json.dumps(data,ensure_ascii=False,separators=(',',':')).encode()+b';\n'
    geom=read(city.FOLDER+'geometry/anchors.json')
    assert sha(geom)==data['geometry_sha256']
    verify_register(data,json.loads(read(previous.FOLDER+'audit.json')),json.loads(geom))
    assert data['old_sha256']==OLD and data['new_sha256']==NEW
    assert sha(get('city.dat'))==data['delta_sha256']
    assert sha(read(city.FOLDER+'master.jpg')) == OLD
    for r in data['regions']:
        images=[get('plates/'+r['id']+'-'+v+'.webp') for v in ('new','old')]
        assert images[0]!=images[1]
        for body in images:
            with Image.open(io.BytesIO(body)) as img:
                assert list(img.size)==r['crop'][2:] and img.format=='WEBP'
                img.load()
    pages=PdfReader(io.BytesIO(get('atlas.pdf'))).pages
    assert len(pages)==12 and all(p.annotations and p.mediabox.width>p.mediabox.height for p in pages)
    for i,k in enumerate(IDS,1):
        assert any(a.get_object().get('/A',{}).get('/URI','').endswith(FOLDER+'index.html#'+k)
                   for a in pages[i].annotations)
    return {**metadata(), 'status':'passed', 'source_commit':info['source_commit'],
            'issues':data['audit_ids'],'regions':len(IDS),'pages':len(pages),
            'gaps':data['gaps'],'delta_sha256':data['delta_sha256'],
            'atlas_sha256':sha(get('atlas.pdf'))}


def build():
    read=lambda k:(SITE/k).read_bytes()
    old={k:read(k) for k in (*MUTABLE,'build-info.json')}
    info,controls=publication(json.loads(old['build-info.json']),old)
    for k in REQUIRED | {'manifest.json'}:
        body=(SRC/k).read_bytes()
        assert sha(body)==info['files_sha256'][FOLDER+k], k
        controls[FOLDER+k]=body
    for k,body in controls.items():
        (SITE/k).parent.mkdir(parents=True,exist_ok=True)
        (SITE/k).write_bytes(body)
    (SITE/'build-info.json').write_bytes(encode(info))
    print(json.dumps(verify(info,read),ensure_ascii=False))


if __name__=='__main__':
    build()
