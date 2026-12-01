"""Publish both city-frame views, local readings, and the complete outstanding cohort."""
import argparse
import csv
import io
import json
import zipfile
from pathlib import Path

from r23_ledger import ledger
from roads_water_r23 import sha, encode
from r24_reader import render, plain
from r24_maps import comparison_plates, plate

ROOT=Path(__file__).resolve().parents[1]
STUDY=ROOT/'research/roads-water-r24'
SITE=ROOT/'_site'
FOLDER='roads-water-r24/'
PAGE='luoyang-roads-water-r24.html'
KEY='roads_water_r24'
META=FOLDER+'metadata.json'
ARCH=FOLDER+'archive/'
PREVIOUS='luoyang-roads-water-r23.html'
MUTABLE=('index.html','v3.0-dual.html',PREVIOUS,'release.json')
VERSION='roads-water-r24.1'


HOME_PREVIEW=('<figure id="home-r24-preview" style="margin:18px 0"><a href="./'+PAGE+'"><img loading="lazy" src="./'+FOLDER+'aerial.svg" width="1100" height="685" style="display:block;width:min(100%,780px);height:auto;margin:auto" alt="研究鸟瞰：外郭御道、城壕与阳渠的候选走向"></a><figcaption style="text-align:center">盛时洛阳 · 道路与水系研究鸟瞰。虚线可在专题中逐段回查。</figcaption></figure>').encode()


def source(name):
    return json.loads((STUDY/name).read_bytes())


def study(commit):
    roads=source('roads.json')
    water=source('water.json')
    baseline=ledger()
    assert {r['id'] for r in roads}=={r['id'] for r in baseline if r['domain']=='road' and not r['common']}
    assert {r['id'] for r in water}=={r['id'] for r in baseline if r['domain']=='water' and r['target']}
    assert len(roads)==76 and len(water)==31
    for r in roads+water:
        assert r['source'] and r['period'] and r['limits'] and r['relations'],r['id']
    studies={f:source(f+'.json') for f in ('hongchi','interior','east-water','south','palace','subai')}
    regional=source('regional.json')
    southern=source('southern-model.json')
    from r24_regional import update
    from copy import deepcopy
    for comparison in (regional,southern):
        rebuilt=update(deepcopy(comparison))
        assert all(i['world_points']==j['world_points'] for i,j in zip(comparison['segments'],rebuilt['segments']))
        assert rebuilt['fit']['holdout_rms_m']==comparison['fit']['holdout_rms_m']
    findings=[r for s in studies.values() for r in s['findings']]
    ids={r['id'] for r in baseline}
    for r in findings:
        assert r['conclusion'] and r['locator'] and r['limits'] and set(r['record_ids'])<=ids,r['id']
    return dict(version=VERSION,source_commit=commit,target_years=[516,528],records=roads+water,
                findings=findings,source_dossiers=studies,regional=regional,southern_model=southern,
                scope='两种证据须分别计数：R23 的 8 项道路已有共同底图来源线。本版为此前缺项补充发表研究的候选走向、局部可见段和文献连接；全程、两端及盛时使用三项均核实的新增数为 0。')


def csv_data(header,rows):
    stream=io.StringIO(newline='')
    writer=csv.writer(stream)
    writer.writerow(header)
    writer.writerows(rows)
    return stream.getvalue().encode('utf-8-sig')


def csvs(d):
    records=d['records']
    associations=lambda r: '、'.join(s['id'] for s in d['regional']['segments']+d['southern_model']['segments'] if r['id'] in s['record_ids'])
    reads=lambda r:'、'.join(f['id'] for f in d['findings'] if r['id'] in f['record_ids'])
    return {
        'records.csv':csv_data(['编号','名称','时期','地段','起点','终点','关系条数','全城对照段','来源读图','文献或报告','限制'],
                              ([r['id'],r['name'],plain(r['period']),r.get('segment',''),r.get('start',''),r.get('end',''),len(r['relations']),associations(r),reads(r),plain(r['source']),plain(r['limits'])] for r in records)),
        'relations.csv':csv_data(['所属记录','对象一','关系语义','对象二','依据','关系时期','出处','资料入口','限制'],
                                ([r['id'],e['from'],e['kind'],e['to'],e['basis'],e.get('period',r['period']),plain(e.get('locator') or e.get('source') or r['source']),e.get('source_url') or r.get('source_url',''),e.get('limit') or r['limits']] for r in records for e in r['relations']))}


def supplement(path, raw):
    if path=='release.json':
        d=json.loads(raw)
        return encode({**d,'extensions':sorted(set(d['extensions'])|{VERSION}),'current_milestone':'R24 全城道路与水系分层复原',KEY:PAGE})
    if path==PREVIOUS:
        anchor=b'</h1>'
        assert raw.count(anchor)==1
        return raw.replace(anchor,anchor+('<p><a href="./'+PAGE+'">查看本期全城研究平面、鸟瞰与逐段复原</a></p>').encode(),1)
    anchor=b'<a id="home-r23-open"'
    assert raw.count(anchor)==1
    image_anchor=b'<section id="home-plan-r18"'
    assert raw.count(image_anchor)==1
    raw=raw.replace(image_anchor,HOME_PREVIEW+image_anchor,1)
    return raw.replace(anchor,('<a id="home-r24-open" href="./'+PAGE+'">查看全城道路与水系研究图</a>　').encode()+anchor,1)


def restore(info,read):
    from roads_water_r25 import restore as restore_r24
    info,read=restore_r24(info,read)
    if KEY not in info:
        return info,read
    prior=json.loads(read(ARCH+'build-info.json'))
    meta=info[KEY]; hashes=info['files_sha256']
    assert meta==json.loads(read(META)) and sha(read(META))==hashes[META]
    assert KEY not in prior and info['source_commit']==prior['source_commit']==meta['source_commit']
    old={p:read(ARCH+p) for p in MUTABLE}
    for path,raw in old.items():
        assert sha(raw)==prior['files_sha256'][path] and supplement(path,raw)==read(path)
        assert sha(read(path))==hashes[path]
    assert set(hashes)==set(prior['files_sha256'])|set(meta['added_sha256'])|{META}
    for name,digest in meta['added_sha256'].items():
        assert (name.startswith(FOLDER) or name==PAGE) and hashes[name]==digest==sha(read(name)), name
    assert all(hashes[p]==digest for p,digest in prior['files_sha256'].items() if p not in old)
    old['build-info.json']=read(ARCH+'build-info.json')
    return prior,lambda p:old[p] if p in old else read(p)


def verify(info,read):
    from roads_water_r25 import restore as restore_r24
    info,read=restore_r24(info,read)
    restore(info,read)
    meta=info[KEY]
    from roads_water_r22 import strip_home
    for home in MUTABLE[:2]:
        assert strip_home(read(home))==strip_home(read(ARCH+home))
    data=json.loads(read(FOLDER+'study.json'))
    assert study(info['source_commit'])==data
    for name,raw in csvs(data).items():
        assert raw==read(FOLDER+name)
    from xml.etree import ElementTree as ET
    expected={s['id'] for s in data['regional']['segments']+data['southern_model']['segments'] if s.get('world_points')}
    assert expected
    for name in ('plan','aerial'):
        svg=ET.fromstring(read(FOLDER+name+'.svg'))
        assert expected=={n.get('data-regional') for n in svg.iter() if n.get('data-regional')}
        assert 35==len([n for n in svg.iter() if n.get('data-inherited')])
    return {'status':'passed','version':VERSION,'source_commit':info['source_commit'],**meta['counts']}


def build():
    from pypdf import PdfWriter, PdfReader
    import cairosvg
    read=lambda p:(SITE/p).read_bytes()
    info=json.loads(read('build-info.json'))
    assert KEY not in info and 'roads_water_r23' in info
    commit=info['source_commit']; d=study(commit)
    plates={v:plate(d['regional']['segments']+d['southern_model']['segments'],json.loads(read('roads-water-r22/atlas.json')),v) for v in ('plan','aerial')}
    assets={'study.json':encode(d),'regional.json':encode(d['regional']),'southern-model.json':encode(d['southern_model']),**csvs(d),**{k+'.svg':v for k,v in plates.items()}}
    gallery=comparison_plates(d)
    pdf=PdfWriter()
    for drawing in [*plates.values(),*(g['svg'] for g in gallery)]:
        pdf.append(PdfReader(io.BytesIO(cairosvg.svg2pdf(bytestring=drawing))))
    from pypdf.annotations import Link
    for page_number,g in enumerate(gallery,start=2):
        if g['source_url']:
            page=pdf.pages[page_number]
            width,height=float(page.mediabox.width),float(page.mediabox.height)
            pdf.add_annotation(page_number,Link(rect=(width*.77,height-37,width*.98,height-12),url=g['source_url']))
    pdf.compress_identical_objects(remove_identicals=True,remove_orphans=True)
    out=io.BytesIO(); pdf.write(out); assets['atlas.pdf']=out.getvalue()
    html=render(d,plates,gallery)
    out=io.BytesIO()
    with zipfile.ZipFile(out,'w',compression=zipfile.ZIP_DEFLATED) as z:
        base='https://mechgouki.github.io/luoyang-city/'
        offline=html.replace(b'href="./index.html"',f'href="{base}"'.encode()).replace(b'href="./luoyang-',f'href="{base}luoyang-'.encode())
        z.writestr(PAGE,offline.replace(b'<a download href="./roads-water-r24/atlas.zip">',f'<a href="{base}{FOLDER}atlas.zip">'.encode()))
        for path,raw in assets.items():z.writestr(FOLDER+path,raw)
    assets['atlas.zip']=out.getvalue()
    (SITE/ARCH).mkdir(parents=True,exist_ok=True)
    for p in ('build-info.json',*MUTABLE):
        (SITE/(ARCH+p)).write_bytes(read(p))
    for p in MUTABLE:
        (SITE/p).write_bytes(supplement(p,read(p)))
    for p,raw in assets.items():
        (SITE/(FOLDER+p)).write_bytes(raw)
    (SITE/PAGE).write_bytes(html)
    additions={p.relative_to(SITE).as_posix():sha(p.read_bytes()) for p in [SITE/PAGE,*(SITE/FOLDER).rglob('*')] if p.is_file() and p!=SITE/META}
    counts={'records':len(d['records']),'relations':sum(len(r['relations']) for r in d['records']),'candidate_segments':sum(bool(s.get('world_points')) for s in d['regional']['segments']+d['southern_model']['segments']),'new_verified_complete':0}
    info[KEY]=dict(version=VERSION,source_commit=commit,counts=counts,page=PAGE,added_sha256=additions)
    (SITE/META).write_bytes(encode(info[KEY]))
    info['files_sha256'].update({**additions,META:sha(read(META)),**{p:sha(read(p)) for p in MUTABLE}})
    (SITE/'build-info.json').write_bytes(encode(info))
    return verify(info,read)


if __name__=='__main__':
    parser=argparse.ArgumentParser()
    parser.add_argument('--verify',action='store_true')
    args=parser.parse_args()
    read=lambda p:(SITE/p).read_bytes()
    print(json.dumps(verify(json.loads(read('build-info.json')),read) if args.verify else build(),ensure_ascii=False))
