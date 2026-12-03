"""Publish the segment map, its independent-frame evidence and a reversible home reading window."""
import argparse
import csv
import math
from functools import lru_cache
from hashlib import sha256
import io
import json
from pathlib import Path
import re
import xml.etree.ElementTree as ET
from zipfile import ZipFile

from r22_paths import mapped_segments
from r22_maps import make_map
from r22_reader import PAGE, FOLDER, endpoint, reader as render_reader, text
from roads_water_r21 import deterministic_zip, HOMEPAGE_ARTWORK

ROOT = Path(__file__).resolve().parents[1]
SITE = ROOT / '_site'
RESEARCH = ROOT / 'research' / FOLDER
KEY = 'roads_water_r22'
VERSION = 'roads-water-r22.1'
MUTABLE = ('index.html','v3.0-dual.html','release.json')
ARCHIVE = FOLDER + '/archive/'
MANIFEST = FOLDER + '/manifest.json'
BUNDLE = FOLDER + '/offline.zip'
META = FOLDER + '/metadata.json'


def load(path):
    return json.loads(path.read_bytes())


def encode(value):
    return (json.dumps(value, ensure_ascii=False, indent=2) + '\n').encode()


def digest(raw):
    return sha256(raw).hexdigest()


def study(commit):
    segments, sources, frames = mapped_segments(ROOT)
    raw = {k: load(RESEARCH / (k+'.json')) for k in ('G01','G02','G03','G04-G07')}
    frames['TEXT'] = dict(name='文献方位与地层关系', mapping='无可绑定到全城的原图坐标')
    for s in raw['G01']['sources']:
        sources[s['id']] = s
    for f in raw['G01']['frames']:
        if f['id'] != 'TEXT':
            frames[f['id']] = dict(f, name=f['id'], unit=f.get('units',''))
    def add(r, gap, source_id, frame_id, target, status, relation, grades, record_ids, **extra):
        segments.append(dict(id=r['id'],name=r['name'],kind=relation,source_id=source_id,frame_id=frame_id or 'TEXT',
                             locator=r.get('locator'),entity_id=None,feature_id=None,path_index=None,
                             start=r['start'],end=r['end'],start_node_id=r['id']+'-A',end_node_id=r['id']+'-B',
                             field_start_xy=None,field_end_xy=None,points=None,period=r['period'],gaps=[gap],
                             connections=[dict(id=r['id']+'-C',target=target,relation=relation,status=status,
                                               source_refs=extra.pop('source_refs',[source_id]))],
                             grades=grades, reason=r['reason'],next=r.get('next') or r.get('needed'),
                             record_ids=record_ids,**extra))
    for r in raw['G01']['records']:
        src=sources[r['source_id']]
        add(r,'G01',r['source_id'],r['frame_id'],r['connection_to'],r['connection_status'],r['kind'],
            dict(source=src['acquisition'],location='独立复原图示' if r['source_xy'] else '未有现场端点',period=r['period'],connection=r['connection_status']),
            r['original_ids'],raw_points=r['source_xy'],source_refs=[r['source_id'],*r.get('cross_check_sources',[])])
    for k,s in raw['G02']['sources'].items():
        sources[k]=dict(s,id=k,title=s['citation'])
    for k,f in raw['G02']['frames'].items():
        frames[k]=dict(f,name=f['note'])
    for r in raw['G02']['segments']:
        g=r['evidence']
        add(r,'G02',r['source_ids'][0],r['frame_id'],r['connection_object'],r['status'],r['record_type'],
            dict(source=g['source'],location=g['spatial'],period=g['period'],connection=g['connection']),r['prior_ids'],
            source_refs=r['source_ids'],page_region=r['page_region'])
    for s in raw['G03']['source_audit']:
        sources[s['id']]=s
    for f in raw['G03']['source_frames']:
        frames[f['id']]=f
    roads={r['id']:r for r in raw['G03']['records']}
    for r in raw['G03']['interfaces']:
        g=r['evidence_grade']
        grades=dict(source=g['source'],location=g.get('line',r['frame']),period=g.get('phase',r['period']),connection=g['connection'])
        road=roads.get(r.get('road_record')) if r.get('segment_ids') else None
        sections=road['segments'] if road else [None]
        for section in sections:
            row=dict(r)
            geometry={}
            if section:
                row.update(id=section['segment_id'], start=section['start_node']['name'],end=section['end_node']['name'])
                coords=section['native_geometry']
                geometry=dict(raw_points=coords['coordinates'],geometry_type=coords['type'],original_nodes=[section['start_node'],section['end_node']])
                if len(sections)>1:
                    row['name'] += ' · 摘绘段'+row['id'][-2:]
            add(row,'G03',r['source_ids'][0],r['frame_id'],r['target'],r['status'],'门道与涉水接口' if section else '桥梁文献关系',
                grades,[r['id'],r['road_record']],source_refs=r['source_ids'],**geometry)
    for r in raw['G04-G07']:
        k=r['id']+'-src'
        sources[k]=dict(id=k,title=r['source'],locator=r['locator'],url=r['url'],supplemental_urls=r.get('supplemental_urls',[]),
                        record_hashes=r.get('repository_evidence_sha256',{}),access=r['grades']['source'])
        frame_id=r['id']+'-frame'
        frames[frame_id]=dict(name=r['frame'],source_id=k)
        g=r['grades']
        add(r,r['gap'],k,frame_id,r['end'],r['status'],r['relation'],
            dict(source=g['source'],location=g['geometry'],period=g['period'],connection=g['connection']),r['record_ids'])
    gaps=load(ROOT/'research/roads-water-r21/gaps.json')['gaps']
    ids=[r['id'] for r in segments]
    assert len(ids)==len(set(ids))
    mapped=[r for r in segments if r['points']]
    assert len(mapped)==35 and sum(len(r['points']) for r in mapped)==129
    return dict(version=VERSION,source_commit=commit,baseline='eb21718e9d088ffc20070218ef0a55a2e41acb1b',
                target_years=[516,528],sources=sources,frames=frames,segments=segments,gaps=gaps,
                counts=dict(mapped_segments=len(mapped),mapped_source_features=13,mapped_source_vertices=129,
                            common_frame_endpoints=70,interface_records=len(segments)-len(mapped),
                            mapped_catalogue_units=len({r['entity_id'] for r in mapped}),
                            historical_entity_total=None,road_evidence_baseline=84,water_index_baseline=34),
                changes='R21 的13项高亮线按原路径拆为35段；新增逐段端点、连接断言和三处优先区的原页复核。地面坐标与原图断笔沿用，现场新坐标为零。宫西沟3接沟4限于发掘窗，外郭南墙候选、桥符和文献水流次序分别登记。',
                dossier_files={k:FOLDER+'/'+k+'.json' for k in raw},
                historic_entity_count_note='来源图的著录单元、证据记录与实际历史实体分别统计；门内外和异名尚未去重，历史实体总数未定。')


def csv_bytes(data):
    buf=io.StringIO(newline='')
    writer=csv.writer(buf)
    writer.writerow(['稳定编号','名称','对象/著录单元','类型','来源记录','来源','页图','原件入口','原图框','框说明','使用时期','起点','终点','原图坐标','连接对象、性质、状态','来源证据','线位证据','年代证据','连接证据','未定原因','补证','缺口'])
    for r in data['segments']:
        s=data['sources'][r['source_id']]
        f=data['frames'][r['frame_id']]
        g=r['grades']
        writer.writerow([r['id'],r['name'],r.get('entity_id'),r['kind'],text(r['record_ids']),s['title'],r.get('locator') or s.get('locator'),s.get('url'),r['frame_id'],f.get('name'),r['period'],endpoint(r['start']),endpoint(r['end']),json.dumps(r.get('raw_points'),ensure_ascii=False),
                         ' / '.join(' · '.join(text(c.get(k)) for k in ('target','relation','status')) for c in r['connections']),g['source'],g['location'],g['period'],g['connection'],r['reason'],r.get('next') or r['reason'],text(r['gaps'])])
    return buf.getvalue().encode('utf-8-sig')


def home_window(mapped):
    local=[s for s in mapped if s['feature_id'].startswith('r11-yongning-')]
    vertices=[p for s in local for p in s['points']]
    xmin=min(p[0] for p in vertices); xmax=max(p[0] for p in vertices)
    ymin=min(p[1] for p in vertices); ymax=max(p[1] for p in vertices)
    scale=min(270/(xmax-xmin),94/(ymax-ymin))
    paths=[]
    for s in local:
        points=' '.join(f'{15+(x-xmin)*scale:.3f},{12+(ymax-y)*scale:.3f}' for x,y in s['points'])
        ditch='DITCH' in s['feature_id']
        dash=' stroke-dasharray="4 2 1 2"' if ditch else ''
        paths.append(f'<a href="./{PAGE}#s={s["id"]}&amp;v=plan"><title>{s["name"]}</title><polyline points="{points}" fill="none" stroke="{"#267480" if ditch else "#8c542c"}" stroke-width="2.5"{dash}/></a>')
    return (f'<aside id="home-r22" aria-label="艺术全景与来源线位对读" style="background:#f3f1e5;padding:clamp(12px,2vw,26px);color:#263d35"><strong>盛时洛阳 · 永宁寺路沟对读</strong><div style="display:flex;align-items:center;gap:1em;flex-wrap:wrap"><svg viewBox="0 0 308 123" aria-label="永宁寺原图五条边线，北方在上" style="width:260px;max-width:100%;height:auto;background:#faf9f4">{"".join(paths)}<text x="230" y="25" fill="#415448" font-size="13">北 ↑</text></svg><div style="flex:1 1 230px"><p>褐线标出津阳门大道两侧和坊间路单侧，青色点划线标出寺东沟两侧。五线按来源图比例另开图窗。全景中的河岸与桥梁仍待同期定位。</p><p><a href="./{PAGE}#v=relations&amp;s=G01-R02">城南浮桥与两岸</a> · <a href="./{PAGE}#v=relations&amp;s=RW-G02-02">城东阮曲入陂</a> · <a href="./{PAGE}#v=relations&amp;s=G03-B01">建春门外的桥</a></p><a id="home-r22-open" href="./{PAGE}#v=plan">打开逐段连接图与依据表 →</a>　<a href="./{PAGE}#v=relations">查七区接口 →</a></div></div></aside>').encode()


OLD_TITLE='先交付一张可逐段回查的道路—水系连接图。'.encode()
NEW_TITLE='道路—水系第一版连接图已可逐段回查。'.encode()
OLD_KICK='下一阶段 · 先核连接，再同步平面与研究鸟瞰'.encode()
NEW_KICK='研究交接 · G01—G03 的优先补证方向'.encode()


def update_home(raw,window):
    anchor=b'</figure>\n  <div class="r21-home-grid">'
    assert raw.count(anchor)==1 and raw.count(OLD_TITLE)==raw.count(OLD_KICK)==1
    return raw.replace(anchor,b'</figure>\n'+window+b'\n  <div class="r21-home-grid">').replace(OLD_TITLE,NEW_TITLE).replace(OLD_KICK,NEW_KICK)


def strip_home(raw):
    from homepage_r27 import strip_home as strip_r27_home
    raw=strip_r27_home(raw)
    from roads_water_r24 import HOME_PREVIEW
    from roads_water_r25 import preview
    from roads_water_r26 import preview as r26_preview
    raw=raw.replace(r26_preview(),b'',1)
    raw=raw.replace(preview(),b'',1)
    raw=raw.replace(HOME_PREVIEW,b'',1)
    if b'id="home-r22"' not in raw:
        return raw
    result,n=re.subn(rb'<aside id="home-r22".*?</aside>\n',b'',raw,count=1,flags=re.S)
    assert n==1
    return result.replace(NEW_TITLE,OLD_TITLE).replace(NEW_KICK,OLD_KICK)


def release(previous):
    return {**previous,'extensions':sorted(set(previous['extensions'])|{VERSION}),KEY:PAGE,'current_milestone':'R22 道路—水系连接图与逐段依据','connection_atlas_version':VERSION,'artwork_reading_window':'r22-home-1'}


def restore(info,read):
    from roads_water_r23 import restore as restore_r22
    info,read=restore_r22(info,read)
    if KEY not in info:
        return info,read
    get=lru_cache(maxsize=None)(read)
    meta=info[KEY]; hashes=info['files_sha256']
    assert meta==json.loads(get(META)) and digest(get(META))==hashes[META]
    old=json.loads(get(ARCHIVE+'build-info.json'))
    assert old['source_commit']==meta['source_commit']==info['source_commit'] and KEY not in old
    assert set(hashes)==set(old['files_sha256'])|set(meta['added_sha256'])|{META}
    for p,h in meta['added_sha256'].items():
        assert digest(get(p))==hashes[p]==h and (p.startswith(FOLDER+'/') or p==PAGE),p
    overrides={p:get(ARCHIVE+p) for p in MUTABLE}
    overrides['build-info.json']=get(ARCHIVE+'build-info.json')
    for p,h in old['files_sha256'].items():
        if p in MUTABLE:
            assert digest(overrides[p])==h and digest(get(p))==hashes[p]
        else:
            assert hashes[p]==h,p
    for p in MUTABLE[:2]:
        assert strip_home(get(p))==overrides[p] and update_home(overrides[p],get(FOLDER+'/home-window.html'))==get(p)
    assert json.loads(get('release.json'))==release(json.loads(overrides['release.json']))
    return old,lambda path: overrides[path] if path in overrides else get(path)


def build():
    import cairosvg
    from pypdf import PdfReader,PdfWriter
    info=load(SITE/'build-info.json')
    assert KEY not in info and 'roads_water_r21' in info
    commit=info['source_commit']
    d=study(commit)
    mapped=[s for s in d['segments'] if s['points']]
    public=SITE/FOLDER
    (public/'archive').mkdir(parents=True,exist_ok=True)
    for name in ('build-info.json',*MUTABLE):
        (public/'archive'/name).write_bytes((SITE/name).read_bytes())
    maps={view:make_map(ROOT,mapped,view) for view in ('plan','axon')}
    pdf=PdfWriter()
    for view,svg in maps.items():
        external_svg = re.sub(r'href="#([^"]+)"',lambda m:f'href="../{PAGE}#s={m[1]}&amp;v={view}"',svg)
        (public/(view+'.svg')).write_text(external_svg)
        pdf.add_page(PdfReader(io.BytesIO(cairosvg.svg2pdf(bytestring=svg.encode()))).pages[0])
    pdf.add_metadata({'/Title':'北魏洛阳道路—水系连接图 R22','/Keywords':VERSION+' source_commit='+commit})
    pdf.write(public/'atlas.pdf')
    (SITE/PAGE).write_text(render_reader(ROOT,d,maps))
    (public/'segments.csv').write_bytes(csv_bytes(d))
    (public/'atlas.json').write_bytes(encode(d))
    for src in RESEARCH.iterdir():
        if src.suffix in ('.json','.pdf'):
            (public/src.name).write_bytes(src.read_bytes())
    window=home_window(mapped)
    (public/'home-window.html').write_bytes(window)
    for name in MUTABLE[:2]:
        (SITE/name).write_bytes(update_home((SITE/name).read_bytes(),window))
    (SITE/'release.json').write_bytes(encode(release(load(SITE/'release.json'))))
    def read(path):return (SITE/path).read_bytes()
    names=[PAGE]+[p.relative_to(SITE).as_posix() for p in sorted(public.iterdir()) if p.is_file() and p.name not in ('manifest.json','offline.zip','metadata.json')]
    members={p:read(p) for p in names}
    manifest=dict(version=VERSION,source_commit=commit,files_sha256={p:digest(b) for p,b in members.items()})
    (SITE/MANIFEST).write_bytes(encode(manifest))
    deterministic_zip(SITE/BUNDLE,{**members,MANIFEST:read(MANIFEST)})
    all_paths=[PAGE]+[p.relative_to(SITE).as_posix() for p in public.rglob('*') if p.is_file() and p!=SITE/META]
    added={p:digest(read(p)) for p in sorted(all_paths)}
    meta=dict(version=VERSION,source_commit=commit,homepage_revision='r22-home-1',page=PAGE,manifest=MANIFEST,bundle=BUNDLE,
              counts=d['counts'],open_gaps=[g['id'] for g in d['gaps']],added_sha256=added)
    (SITE/META).write_bytes(encode(meta))
    info[KEY]=meta
    info['files_sha256'].update({**added,META:digest(read(META)),**{p:digest(read(p)) for p in MUTABLE}})
    (SITE/'build-info.json').write_bytes(encode(info))
    print(json.dumps(verify(info,read),ensure_ascii=False))


def verify(info,read):
    from roads_water_r23 import restore as restore_r22
    info,read=restore_r22(info,read)
    from pypdf import PdfReader
    old,_=restore(info,read)
    data=json.loads(read(FOLDER+'/atlas.json'))
    assert data==study(info['source_commit'])
    mapped=[r for r in data['segments'] if r['points']]
    assert json.loads(read('release.json'))['roads_water_homepage_artwork']==HOMEPAGE_ARTWORK
    assert read(FOLDER+'/segments.csv')==csv_bytes(data)
    assert read(FOLDER+'/home-window.html')==home_window(mapped)
    for r in data['segments']:
        assert r['source_id'] in data['sources'] and r['frame_id'] in data['frames'] and all(r[k] for k in ('name','period','start','end','connections','reason','grades'))
        for c in r['connections']:
            assert all(ref in data['sources'] for ref in c.get('source_refs',[])), (r['id'],c)
    for view in ('plan','axon'):
        svg=ET.fromstring(read(FOLDER+'/'+view+'.svg'))
        paths=[e.get('data-path-segment') for e in svg.iter() if e.get('data-path-segment')]
        assert sorted(paths)==sorted(r['id'] for r in mapped)
        matrix = [[1,0,0],[0,-1,0]] if view=='plan' else load(ROOT/'research/city-panorama-r20/camera.json')['raw_projection_matrix']
        by_id={row['id']:row for row in mapped}
        for group in svg.iter():
            if group.get('data-window') not in ('inner','yongning'):
                continue
            assert json.loads(group.get('data-ground-projection'))==matrix
            offset=json.loads(group.get('data-translation'))
            scale=float(group.get('data-uniform-scale'))
            for line in group.iter():
                sid=line.get('data-path-segment')
                if not sid:
                    continue
                actual=[tuple(map(float,p.split(','))) for p in line.get('points').split()]
                expected=[tuple(scale*(axis[0]*x+axis[1]*y)+shift for axis,shift in zip(matrix,offset)) for x,y in by_id[sid]['points']]
                assert len(actual)==len(expected) and all(math.dist(a,b)<0.00001 for a,b in zip(actual,expected)),sid
    manifest=json.loads(read(MANIFEST))
    with ZipFile(io.BytesIO(read(BUNDLE))) as archive:
        assert set(archive.namelist())==set(manifest['files_sha256'])|{MANIFEST}
        for p,h in manifest['files_sha256'].items():
            assert digest(read(p))==h and archive.read(p)==read(p)
    pdf=PdfReader(io.BytesIO(read(FOLDER+'/atlas.pdf')))
    assert len(pdf.pages)==2 and info['source_commit'] in pdf.metadata['/Keywords']
    for page, title in zip(pdf.pages, ('道路与水系连接图', '道路与水系研究鸟瞰')):
        assert title in page.extract_text().splitlines(), f'PDF heading missing glyphs: {title}'
    assert len(old['files_sha256'])>1100
    return dict(status='passed',version=VERSION,source_commit=info['source_commit'],**data['counts'],offline_members=len(manifest['files_sha256'])+1)


if __name__=='__main__':
    parser=argparse.ArgumentParser()
    parser.add_argument('--verify',action='store_true')
    if parser.parse_args().verify:
        print(json.dumps(verify(load(SITE/'build-info.json'),lambda p:(SITE/p).read_bytes()),ensure_ascii=False))
    else:
        build()
