"""R44.1–6. Measured plans and a reversible, opt-in guide to the unchanged Qinglan."""
import csv
import io
import json
from collections import Counter

import qinglan_r431 as prior
from r339_data import SITE, encode, sha
from r44_measure import measure, SRC, SCENE

KEY = 'explore_r44'
DIR = 'explore-r44/'
TITLE = '盛时洛阳 · 从洛水到宫城 R44'
BASE = '15e2e517896a621b61b320885f0378bd5ae520ea'
MUTABLE = prior.prior.MUTABLE
HOME_CSS = (SRC/'home.css').read_bytes()
HOME_JS = (SRC/'home.js').read_bytes()
STYLE = f'_assets/{sha(HOME_CSS)[:20]}-explore-r44.css'
SCRIPT = f'_assets/{sha(HOME_JS)[:20]}-explore-r44.js'
DEPENDENCIES = {STYLE: HOME_CSS, SCRIPT: HOME_JS}
ASSETS = ['index.html','atlas.css','atlas.js','plates.js','scene.json','reference.json']
# Coordinates relative to the painted 960 x 540 artwork. Labels have separate
# positions so the target and the touch area need not obscure one another.
GUIDE = [
    ('palace','宫城',383,120,323,50),
    ('T01','永宁寺',354,181,158,163),
    ('offices','官署',469,191,631,116),
    ('avenue','铜驼街',442,213,441,290),
    ('homes','里坊',371,342,163,329),
    ('T38','景明寺',624,298,803,254),
    ('bridge','永桥',592,431,436,468),
    ('cargo','舟运',751,445,839,377),
]


def metadata():
    return dict(title=TITLE, version='explore-44.1-6', art_version=prior.metadata()['art_version'],
                source_commit=BASE, page=DIR+'index.html', guide=[k for k,*_ in GUIDE],
                field_registration=False, new_field_points=0, new_water_links=0, new_road_links=0,
                source_sha256=SCENE, primary_view='luo_south', period=[516,528],
                plots=68, pairs=2278, temples=86, plans=18, study=DIR+'study.json')


def landing(raw):
    page=raw.decode()
    def insert(marker, new):
        nonlocal page
        assert page.count(marker)==1, marker
        page=page.replace(marker,new+marker)
    insert('</head>', f'<link rel="stylesheet" href="./{STYLE}">'
           f'<script src="./{SCRIPT}" defer></script>')
    insert('<figure class="r28-panorama">','''<div class="walkbar">
    <button type="button" id="walk-toggle" aria-controls="walk-marks" aria-expanded="false" hidden>画中探索</button>
    <a href="./explore-r44/index.html#scale">全城尺度 ↗</a>
    </div>''')
    lines=''.join(f'<path d="M{x} {y} L{u} {v}"/><circle cx="{x}" cy="{y}" r="5"/>'
                  for k,t,x,y,u,v in GUIDE)
    links=''.join(f'<a href="./explore-r44/index.html#{k}" style="left:{u/9.6:.3f}%;top:{v/5.4:.3f}%">{t}</a>'
                  for k,t,x,y,u,v in GUIDE)
    marks=f'''<nav id="walk-marks" hidden aria-label="晴岚画中探索">
    <svg aria-hidden="true" viewBox="0 0 960 540" preserveAspectRatio="none">{lines}</svg>{links}</nav>'''
    insert('<div class="luo-tools">',marks)
    return page.encode()


def table(header, rows):
    out=io.StringIO()
    writer=csv.writer(out)
    writer.writerow(header)
    writer.writerows(rows)
    return out.getvalue().encode('utf-8-sig')


def records(read, plots):
    catalogue=json.loads(read('temples-r41/register.json'))
    sites=json.loads((SRC/'scene.json').read_bytes())['temples']
    assert set(sites)=={p['id'] for p in plots if p['kind']=='寺院'}
    keep='id name phase phaseText juan ref url role period zone display focus fact choice style tower kind parts note'
    rows=[]
    for r in catalogue['records']:
        k=r['id']
        row={key:r[key] for key in keep.split()}
        if k in sites:
            name,x,y,w,d,tower,style=sites[k]
            assert r['period']==0 and (r['name'],r['tower'],r['style'])==(name,tower,style)
            status=('始造，完工待考' if tower.startswith('工') else
                    '532 年始建，盛时不画塔' if k=='T34' else
                    '盛时不设塔图符' if tower=='0' else
                    '三层，未加庄严' if k=='T13' else tower+'层记载')
            decision='图源参照' if k=='T01' else '候选院址'
        else:
            status='未绘'
            decision=['时限内有据，位置待考','年代未定，暂缓入图','仅取前身宅第线索','名号存目'][r['period']]
        row.update(mapped=k in sites,decision=decision,towerStatus=status)
        rows.append(row)
    assert len({r['id'] for r in rows})==len(rows)==86
    assert Counter(r['phase'] for r in rows)==catalogue['counts']
    return rows


def publication(info, read):
    assert info[prior.KEY]==prior.metadata() and KEY not in info
    assert not any(k.startswith(DIR) or k in DEPENDENCIES for k in info['files_sha256'])
    for name,(digest,_) in prior.MEDIA.items():
        assert sha(read(name))==info['files_sha256'][name]==digest
    audit=measure()
    q=audit['plots']
    temples=records(read,q)
    assert len(q)==68 and len(audit['pairs'])==2278 and audit['pairs'][0][2]>=0
    assert not audit['hits']
    files={DIR+k:(SRC/k).read_bytes() for k in ASSETS}
    files.update(DEPENDENCIES)
    files[DIR+'previous.json']=encode(dict(sha256=sha(encode(info))))
    files[DIR+'study.json']=encode({**audit,'temples':temples,'meta':metadata()})
    files[DIR+'gaps.csv']=table(['甲','乙','模型院界最短间距_m'],audit['pairs'])
    files[DIR+'plots.csv']=table(['编号','名称','类别','模型中心东_m','模型中心北_m','宽_m','深_m','逆时针角_rad','最近对象','最短净距_m'],
                                  ([p['id'],p['name'],p['kind'],*p['box'],p['near'],p['gap']] for p in q))
    files[DIR+'temples.csv']=table(['编号','寺名','区域','时段','年代依据','入图决定','塔的处理','形制线索','推绘处理','卷','行标','底本'],
        ([r[k] for k in 'id name zone phase phaseText decision towerStatus fact choice juan ref url'.split()] for r in temples))
    for name in MUTABLE:
        raw=read(name)
        assert sha(raw)==info['files_sha256'][name]
        files[DIR+'archive/'+name]=raw
        if name=='release.json':
            release=json.loads(raw)
            assert release['current_milestone']==prior.TITLE
            release.update(current_milestone=TITLE,**{KEY:metadata()})
            files[name]=encode(release)
        else:
            files[name]=landing(raw)
    hashes={**info['files_sha256'],**{k:sha(v) for k,v in files.items()}}
    return {**info,KEY:metadata(),'files_sha256':hashes},files

def restore(info, read):
    assert info[KEY] == metadata()
    old = {k: read(DIR + 'archive/' + k) for k in MUTABLE}
    before = {k: v for k, v in info.items() if k != KEY}
    hashes = {k: v for k, v in info['files_sha256'].items() if not k.startswith(DIR) and k not in DEPENDENCIES}
    hashes.update({k: sha(v) for k, v in old.items()})
    before['files_sha256'] = hashes
    old['build-info.json'] = encode(before)
    assert sha(old['build-info.json']) == json.loads(read(DIR + 'previous.json'))['sha256']
    return before, lambda k: old[k] if k in old else read(k)


def verify(info, read):
    before, reader = restore(info, read)
    rebuilt, files = publication(before, reader)
    assert rebuilt == info
    for name, data in files.items():
        assert read(name) == data and sha(data) == info['files_sha256'][name], name
    return dict(status='passed', version=metadata()['version'], source_commit=info['source_commit'],
                qinglan_sha256=sha(read(prior.FULL)), plots=68, pairs=2278, temples=86, plans=18, original_inventory_sha256=sha(encode(before)))


def build():
    def current(name):
        return (SITE / name).read_bytes()

    info, files = publication(json.loads(current('build-info.json')), current)
    for name, data in {**files, 'build-info.json': encode(info)}.items():
        dest = SITE / name
        dest.parent.mkdir(parents=True, exist_ok=True)
        temp = dest.with_suffix(dest.suffix + '.r44')
        temp.write_bytes(data)
        temp.replace(dest)
    print(json.dumps(verify(info, current)))


if __name__ == '__main__':
    build()
