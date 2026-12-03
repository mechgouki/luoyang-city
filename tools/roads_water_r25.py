"""Build registered comparison plates and independent local source frames for R25."""
import csv
import io
import json
import math
import zipfile
from pathlib import Path
from xml.etree import ElementTree as ET

from roads_water_r23 import encode, sha

ROOT = Path(__file__).resolve().parents[1]
SITE = ROOT / '_site'
RESEARCH = ROOT / 'research/roads-water-r25'
PAGE = 'luoyang-roads-water-r25.html'
FOLDER = 'roads-water-r25/'
ARCH = FOLDER + 'archive/'
KEY = 'roads_water_r25'
META = FOLDER + 'metadata.json'
VERSION = 'roads-water-r25.1'
PREVIOUS = 'luoyang-roads-water-r24.html'
MUTABLE = ('index.html', 'v3.0-dual.html', PREVIOUS, 'release.json')
PUBLIC = 'https://mechgouki.github.io/luoyang-city/'

def preview():
    from roads_water_r24 import HOME_PREVIEW
    return HOME_PREVIEW.replace(b'home-r24-preview', b'home-r25-preview').replace(b'roads-water-r24', b'roads-water-r25').replace('外郭御道、城壕与阳渠的候选走向'.encode(), '全城道路与水系的分段研究图'.encode())

def supplement(path, raw):
    if path == 'release.json':
        old = json.loads(raw)
        return encode({**old, 'extensions': sorted(set(old['extensions']) | {VERSION}),
                       'current_milestone':'R25 道路与水系原图对读', KEY:PAGE})
    if path == PREVIOUS:
        anchor = b'</h1>'
        assert raw.count(anchor) == 1
        return raw.replace(anchor, anchor + f'<p><a href="./{PAGE}">查看 R25 新增考古与文献图段</a></p>'.encode(), 1)
    from roads_water_r24 import HOME_PREVIEW
    anchor = b'<a id="home-r24-open"'
    assert raw.count(anchor) == raw.count(HOME_PREVIEW) == 1
    return raw.replace(HOME_PREVIEW, preview(), 1).replace(anchor, f'<a id="home-r25-open" href="./{PAGE}">查看 R25 逐段道路与水系图</a>　'.encode() + anchor, 1)

def restore(info, read):
    from roads_water_r26 import restore as restore_r25
    info,read=restore_r25(info,read)
    if KEY not in info:
        return info, read
    prior = json.loads(read(ARCH + 'build-info.json'))
    meta = info[KEY]
    hashes = info['files_sha256']
    assert meta == json.loads(read(META)) and sha(read(META)) == hashes[META]
    assert KEY not in prior and info['source_commit'] == prior['source_commit'] == meta['source_commit']
    old = {p:read(ARCH + p) for p in MUTABLE}
    for p, raw in old.items():
        assert sha(raw) == prior['files_sha256'][p] and supplement(p, raw) == read(p)
        assert sha(read(p)) == hashes[p]
    assert set(hashes) == set(prior['files_sha256']) | set(meta['added_sha256']) | {META}
    for p, digest in meta['added_sha256'].items():
        assert (p.startswith(FOLDER) or p == PAGE) and hashes[p] == digest == sha(read(p)), p
    assert all(hashes[p] == d for p,d in prior['files_sha256'].items() if p not in old)
    old['build-info.json'] = read(ARCH + 'build-info.json')
    return prior, lambda p:old[p] if p in old else read(p)

def study(commit, prior, baseline):
    models, findings, dossiers = [], [], {}
    from r23_ledger import ledger
    record_ids = {r['id'] for r in ledger()}
    for name in ('city', 'outer', 'east', 'south', 'ponds', 'palace-excavation'):
        dossier = json.loads((RESEARCH / (name + '.json')).read_bytes())
        dossiers[name] = dossier
        models.extend(dossier.get('models', [dossier] if 'segments' in dossier else []))
        findings.extend(dossier.get('findings', []))
    for m in models:
        assert m['source']['url'] and m['source']['locator'] and m['frame']['id']
        fit = m['fit']
        params = fit['coefficients'] if 'coefficients' in fit else [fit[k] for k in ('a','b','tx','ty')]
        a,b,tx,ty = params
        for seg in m['segments']:
            assert seg['period'] and seg['start'] and seg['end'] and seg['record_ids'], seg['id']
            assert len(seg['world_points']) == len(seg['points']) >= 1
            if len(seg['points']) == 1: assert seg.get('geometry_kind') == 'point', seg['id']
            assert all(len(pt)==2 and all(math.isfinite(c) for c in pt) for pt in seg['world_points'] + seg['points'])
            for (x,y),world in zip(seg['points'],seg['world_points']):
                assert math.dist((a*x+b*y+tx,b*x-a*y+ty),world) < .008, seg['id']
            assert set(seg['record_ids']) <= record_ids, seg['record_ids']
    for f in findings:
        assert all(f.get(k) for k in ('title','period','locator','source_url','conclusion','limits','record_ids')), f['id']
        assert set(f['record_ids']) <= record_ids, f['record_ids']
    result = dict(version=VERSION, source_commit=commit, target_years=[516,528], records=prior['records'],
                models=models,findings=findings,source_dossiers=dossiers)
    from r25_plates import assemble
    rows,_ = assemble(result,prior,baseline)
    result['counts'] = counts(result,prior,rows)
    return result

def counts(d, prior, rows):
    from r25_plates import local_marks
    def city_roads(models):
        scope = {r['id'] for r in prior['records'] if not r['id'].startswith('W')}
        return {rid for m in models for seg in m['segments'] if len(seg.get('world_points', [])) >= 2 for rid in seg['record_ids'] if rid in scope}
    before = city_roads([prior['regional'], prior['southern_model']])
    after = city_roads(d['models'])
    return dict(records=len(d['records']),candidate_road_records=len(before | after),
                first_candidate_road_records=sorted(after-before), new_models=len(d['models']),
                new_city_segments=sum(len(s['world_points'])>=2 for m in d['models'] for s in m['segments']),
                new_city_points=sum(len(s['world_points'])==1 for m in d['models'] for s in m['segments']), source_findings=len(d['findings']),
                new_local_marks=sum(len(local_marks(f)) for f in d['findings']),
                all_reader_rows=len(rows), new_verified_complete=0)

def csv_bytes(rows):
    out=io.StringIO(newline='')
    writer=csv.writer(out)
    fields=['id','name','records','period','start','end','stage','role','connections','source','locator','url','frame','raw','world','limits']
    writer.writerow(['段号','名称','对象编号','时期','段首','段尾','资料层','证据含义','连接状态','来源','图号或页码','资料链接','坐标框','原图读点','共同比较图读点','解释限制'])
    for row in rows.values():
        writer.writerow([json.dumps(v, ensure_ascii=False) if isinstance(v,(list,dict)) else v for v in (row.get(k,'') for k in fields)])
    return out.getvalue().encode('utf-8-sig')

def verify(info, read):
    from roads_water_r26 import restore as restore_r25
    info,read=restore_r25(info,read)
    restore(info, read)
    d = json.loads(read(FOLDER + 'study.json'))
    prior=json.loads(read('roads-water-r24/study.json'))
    baseline=json.loads(read('roads-water-r22/atlas.json'))
    assert d == study(info['source_commit'], prior, baseline)
    from r25_plates import assemble
    rows, frames = assemble(d,prior,baseline)
    current = counts(d,prior,rows)
    assert current == info[KEY]['counts'] and current['records']==107 and current['new_city_segments']
    assert read(FOLDER+'segments.csv') == csv_bytes(rows)
    expected = {r['id'] for r in rows.values() if r['world']}
    for view in ('plan','aerial'):
        svg = ET.fromstring(read(FOLDER+view+'.svg'))
        assert {a.get('data-segment') for a in svg.iter() if a.get('data-segment')} == expected
    for frame in frames.values():
        assert read(FOLDER+frame['file']).startswith(b'<svg')
    return dict(status='passed',version=VERSION,source_commit=info['source_commit'],**current)

def build():
    import cairosvg
    from pypdf import PdfReader, PdfWriter
    from pypdf.annotations import Link
    from r25_plates import assemble, render
    def read(path): return (SITE/path).read_bytes()
    def write(path, raw):
        dest=SITE/path
        dest.parent.mkdir(parents=True,exist_ok=True)
        dest.write_bytes(raw)
    info=json.loads(read('build-info.json'))
    assert KEY not in info and 'roads_water_r24' in info
    prior=json.loads(read('roads-water-r24/study.json'))
    baseline=json.loads(read('roads-water-r22/atlas.json'))
    d=study(info['source_commit'], prior, baseline)
    rows,frames=assemble(d, prior, baseline)
    html, plates=render(d,prior,baseline)
    assets={'study.json':encode(d),'segments.csv':csv_bytes(rows),**plates}
    pdf=PdfWriter()
    sources={f['file']:f for f in frames.values()}
    for idx,(name,svg) in enumerate(plates.items()):
        pdf.append(PdfReader(io.BytesIO(cairosvg.svg2pdf(bytestring=svg))))
        source=sources.get(name)
        if source and source['url']:
            page=pdf.pages[idx]
            w,h=float(page.mediabox.width),float(page.mediabox.height)
            pdf.add_annotation(idx,Link(rect=(15,h-45,w-15,h-8),url=source['url']))
    pdf.compress_identical_objects(remove_identicals=True,remove_orphans=True)
    stream=io.BytesIO()
    pdf.write(stream)
    assets['atlas.pdf']=stream.getvalue()
    stream=io.BytesIO()
    with zipfile.ZipFile(stream,'w',zipfile.ZIP_DEFLATED) as z:
        offline=html.replace(b'href="./index.html"', f'href="{PUBLIC}"'.encode()).replace(b'href="./luoyang-roads-water-r24.html',f'href="{PUBLIC}luoyang-roads-water-r24.html'.encode()).replace(f'href="./{FOLDER}offline.zip"'.encode(),f'href="{PUBLIC}{FOLDER}offline.zip"'.encode())
        z.writestr(PAGE,offline)
        for p,raw in assets.items(): z.writestr(FOLDER+p,raw)
    assets['offline.zip']=stream.getvalue()
    for p in ('build-info.json', *MUTABLE): write(ARCH+p,read(p))
    for p in MUTABLE: write(p,supplement(p,read(p)))
    for p,raw in assets.items(): write(FOLDER+p,raw)
    write(PAGE,html)
    added={p:sha(read(p)) for p in (PAGE, *(FOLDER+p for p in assets), *(ARCH+p for p in ('build-info.json',*MUTABLE)))}
    meta=dict(version=VERSION,page=PAGE,source_commit=d['source_commit'],counts=counts(d,prior,rows),added_sha256=added)
    write(META,encode(meta))
    info[KEY]=meta
    info['files_sha256'].update({**added,META:sha(read(META)),**{p:sha(read(p)) for p in MUTABLE}})
    write('build-info.json',encode(info))
    return verify(info,read)

if __name__=='__main__':
    print(json.dumps(build(),ensure_ascii=False))
