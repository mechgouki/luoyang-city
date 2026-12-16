"""R36.4. Review six unjoined pairs in both ground and painting coordinates."""
import csv
import io
import json
import math
from zipfile import ZipFile

import places_r363 as previous
from r339_data import ROOT, SITE, encode, sha
from plan_r339 import MUTABLE

KEY = 'gates_r364'
FOLDER = 'gates-r364/'
SRC = ROOT / 'research' / 'gates-r364'
TITLE = '北魏洛阳 · 城门与永桥 R36.4'
NAV = '<a href="./gates-r364/index.html">城门与永桥</a>'.encode()
BASE = 'fef6db061cf29afa16009366d24db7b40a9f29d3'
GEOM = 'light-r356/geometry/anchors.json'
PROJECT = 'study-r35/data/QGIS.zip'
AUDIT = 'axis-r36/audit.json'
GAPS = ('D19','D03','D17','D14','D15','D16')
FILES = ('index.html','style.css','diagram.js','reader.js','guide.pdf')
EMITTED = (*FILES, 'data.js','review.json','ends.csv','previous.json')
AREAS = {
    '07': ([9660,3330,900,630], [2220,-934,535], ['R02-P02','R02-P01','LW12a','LW12b']),
    '08': ([6900,5050,1450,1015], [472,-2655,1010], ['R01-P02','R01-P03','S26-XUAN-APP']),
    '09': ([6650,6670,1900,1330], [466,-4235,1510], ['S26-XUAN-APP','S26-YONG-CROSS','S26-SIYI-APP',
            'S26-LUO-NW','S26-LUO-NE','S26-LUO-SW','S26-LUO-SE'])
}
SOURCES = {
    'v1': ['杨衒之《洛阳伽蓝记》卷一','昭仪尼寺条，门内道北太仓','https://zh.wikisource.org/wiki/洛陽伽藍記/卷一'],
    'v2': ['《洛阳伽蓝记》卷二','庄严寺条，门外御道','https://zh.wikisource.org/wiki/洛陽伽藍記/卷二'],
    'v3': ['《洛阳伽蓝记》卷三','景明寺、报德寺后永桥及四夷馆里诸条','https://zh.wikisource.org/wiki/洛陽伽藍記/卷三'],
    'gu': ['郦道元《水经注》卷十六','穀水，太仓南渠与东阳门石桥。见《水经注释》影本','https://upload.wikimedia.org/wikipedia/commons/2/22/SSID-12104534_%E6%B0%B4%E7%B6%93%E6%B3%A8%E9%87%8B_%E4%B8%80_part_04.pdf#page=150'],
    'qian': ['钱国祥《北魏洛阳内城的空间格局复原研究》','《华夏考古》2019 年第 4 期，内城城门及道路。链接为转载','https://www.sohu.com/a/351999859_199807'],
    'huang': ['黄学超《汉魏洛阳城周边的水利建设》','第三节，建春门外诸桥。链接为转载','https://www.sohu.com/a/1082362449_121124389'],
    'report': ['《营都六百载 恢弘洛阳城》','《人民日报海外版》2025 年 12 月 23 日，铜驼街残长','https://paper.people.com.cn/rmrbhwb/pc/content/202512/23/content_30126490.html'],
    'river': ['尹玲玲、罗丽娟《从地质背景看汉魏隋唐时期洛阳盆地的河道变迁》','汉魏洛阳城南洛河段的研究回顾','https://www.lsdlyj.com.cn/EN/abstract/article/2096-6822/56666']
}


def metadata():
    return dict(version='gates-r364.1', research='R36.4 北魏洛阳 · 城门与永桥 1.0',
                page=FOLDER+'index.html', register=FOLDER+'review.json', print=FOLDER+'guide.pdf',
                input_commit=BASE, period=[516,528], issues=['07','08','09'], gaps=list(GAPS),
                unresolved_coordinates=['07','08','09'], prior_open_pairs=24, preserved_pairs=24,
                new_field_points=0, new_gate_coordinates=0, new_water_links=0, new_crossings=0)


def publication_data(read):
    geom = json.loads(read(GEOM))
    review = json.loads(read(AUDIT))
    last = json.loads(read('places-r363/register.json'))
    assert sha(read(GEOM)) == last['geometry_sha256'] == 'a13297bc07703d444a1a5aa75fa7b9828ce66895d2759e000d8d4ee177a4e181'
    assert sha(read(AUDIT)) == 'b3ae882a398acf359ef03552c001d9968f7eb7c968a17a7d64f6994880810434'
    raw = read(PROJECT)
    assert sha(raw) == geom['sources']['project_sha256'] == '44317fb3dae5fcdb008bfb17f9154a72b4561c14d6e10b4acc581e7342b6e21f'
    with ZipFile(io.BytesIO(raw)) as z:
        plan = z.read('rebuild/inputs/plan.json')
        assert sha(plan) == '5034726c987876a702370127a77525cb93e48e2d144ddf980f341dba3f8a7d67'
        p = json.loads(plan)
    assert p['catalog']['gate_xuanyang']['label_xy'] is None
    assert len(geom['anchors']) == 28 and len(geom['gaps']) == len(p['gaps']) == 24
    c = geom['camera']

    def project(t):
        x,y=t[0]-c['x0'],t[1]-c['y0']
        d=1+c['q']*y
        return [round((c['u0']+(c['k']*x+c['shear']*y)/d-760)*7.5+7680,3),
                round((c['v0']-c['t']*y/d-443)*7.5+3570,3)]

    def points(w):
        return {'ground':[[round(x,4),round(y,4)] for x,y in w],'pixel':[project(x) for x in w]}

    gaps={r['id']:r for r in p['gaps']}
    for a in geom['gaps']:
        r=gaps[a['id']]
        assert [r['one'],r['two']]==a['source_ids']
        assert [project(pt) for pt in r['points']]==a['ends']
    cases=json.loads((SRC/'cases.json').read_bytes())
    assert list(cases)==last['unchanged_questions']==['07','08','09']
    refs=SOURCES.copy()
    for k,j,title,loc in (
            ('plan','R01-P02','《汉魏洛阳城遗址保护管理规划》','图 06a 道路示意，图 04 城门编号'),
            ('li','LW12a','李诗琪《北魏洛阳城空间研究》','图 11，印页 51，东壕分段取自住宅分布示意'),
            ('zhang','S26-YONG-CROSS','张炜《略论北魏都城城市规划》','图 3.6，印页 29，图内原编号 2-1-4')):
        refs[k]=[title,loc,p['segments'][j]['url']]
    for key,row in cases.items():
        crop,plane,ids=AREAS[key]
        row.update(crop=crop,plane=plane,lines=[],gaps=[],catalog=[])
        for item in row.pop('items'):
            info=p['catalog'][item]
            row['catalog'].append([item, info['name'], info['source_ref'], info['source_url']])
        for k in ids:
            s=p['segments'][k]
            kind=('bridge' if k=='S26-YONG-CROSS' else 'water' if k.startswith(('LW','S26-LUO')) else 'road')
            origin='plan' if k.startswith('R0') else 'li' if k.startswith('LW') else 'zhang'
            row['lines'].append(dict(id=k,kind=kind,source=origin,name=s['name'],
                grade='A' if origin=='plan' else 'C',frame=s['frame'],**points(s['world'])))
        if key=='07':
            # Take only existing east wall strokes, with no line between them.
            wall=p['features']['geo-inner-wall-aboveground']['geometry']['coordinates']
            for n,w in enumerate(wall):
                if any(2000<x<2300 and -1300<y<-570 for x,y in w):
                    row['lines'].append(dict(id='geo-inner-wall-aboveground/'+str(n),kind='wall',name='内城东垣地上段',
                                             grade='A',frame='project',source='plan',**points(w)))
            assert sum(k['kind']=='wall' for k in row['lines'])==2
            row['mark']=geom['anchors']['geo-dongyang-gate']
        if key=='08':
            row['picture_only']=geom['anchors']['xuan-corridor']['pixel']
        for code,name,comment in row.pop('details'):
            a=gaps[code]
            segments=[a['one'],a['two']]
            for k,xy in zip(segments,a['points'],strict=True):
                w=p['segments'][k]['world']
                assert k in ids and xy in (w[0],w[-1]),(k,xy)
            row['gaps'].append(dict(id=code,name=name,comment=comment,segments=segments,
                                    map_distance=round(math.dist(*a['points']),2),
                                    **points(a['points'])))
        for title,description,keys in row['evidence']:
            assert all(k in refs for k in keys)
    assert tuple(g['id'] for r in cases.values() for g in r['gaps'])==GAPS
    assert len(review['items'])==16
    ledger=[]
    for a in review['items']:
        i=a['id']
        if int(i)<7:
            edition='36.2'
            href='../axis-r36/'+('street.jpg' if i=='06' else 'index.html#'+a['view'])
            action=a['action']
        elif i in cases:
            edition='36.4'
            href='#'+i
            action=cases[i]['answer']
        else:
            edition='36.3'
            href='../places-r363/index.html#'+('10a' if i=='10' else i)
            action=next(r['after'] for r in last['regions'] if r['id']==i) if i!='10' else '四对重复样本各改一处，分别保留一处供对照。'
        ledger.append(dict(id=i,title=a['title'],pixel=a['pixel'],version=edition,href=href,
                           finding=a['finding'],action=action,review='../axis-r36/index.html#audit-'+i))
    return {**metadata(),'sources':refs,'cases':cases,'ledger':ledger,'geometry_sha256':sha(read(GEOM)),
            'project_sha256':sha(raw),'plan_input_sha256':sha(plan),'area':[15360,8640],
            'units':'ground 是项目母图米坐标，东、北为正。pixel 为全城画幅像素，右、下为正。map_distance 为两点在母图平面中的直线间距，不表示遗址实测长度。'}


def table(data):
    stream=io.StringIO(newline='')
    w=csv.writer(stream)
    w.writerow(['审图','断口','对象','端序','原段','来源图','图段级别','图面东向米','图面北向米','画幅X','画幅Y',
                '两端图面直距米（非实测）','判断','缺失依据','原图链接'])
    for key,row in data['cases'].items():
        for g in row['gaps']:
            for n,k in enumerate(g['segments']):
                t=next(t for t in row['lines'] if t['id']==k)
                ref=data['sources'][t['source']]
                w.writerow([key,g['id'],g['name'],n+1,k,ref[0],t['grade'],*g['ground'][n],*g['pixel'][n],
                            g['map_distance'],g['comment'],row['need'],ref[2]])
    return stream.getvalue().encode('utf-8-sig')


def fields(d):
    return {'review.json':encode(d),'ends.csv':table(d),'data.js':b'const study364 = '+encode(d).rstrip()+b';\n'}


def source_files():
    data={k:(SRC/k).read_bytes() for k in FILES}
    assert {k:sha(v) for k,v in data.items()}==json.loads((SRC/'manifest.json').read_bytes())
    return data


def publication(old,read):
    assert KEY not in old and old[previous.KEY]==previous.metadata()
    assert not any(k.startswith(FOLDER) for k in old['files_sha256'])
    src=source_files()
    src.update(fields(publication_data(read)))
    # Commit-bound prior digests and a reversible edit to each of the three controls.
    # This avoids a second full copy of the ~900 kB site inventory.
    before={k:read(k) for k in MUTABLE}
    assert all(old['files_sha256'][k]==sha(v) for k,v in before.items())
    src['previous.json']=encode(dict(digests={k:sha(v) for k,v in before.items()},
        inventory_sha256=sha(encode(old)),prior_title=previous.TITLE))
    result={FOLDER+k:v for k,v in src.items()}
    for k,v in before.items():
        if k=='release.json':
            r=json.loads(v)
            assert r['current_milestone']==previous.TITLE and KEY not in r and encode(r)==v
            result[k]=encode({**r,KEY:metadata(),'current_milestone':TITLE})
        else:
            assert v.count(previous.NAV)==1 and NAV not in v
            result[k]=v.replace(previous.NAV,previous.NAV+NAV)
    hashes={**old['files_sha256'],**{k:sha(v) for k,v in result.items()}}
    return {**old,KEY:metadata(),'files_sha256':hashes},result


def restore(info,read):
    from panorama_r37 import restore as restore_panorama37
    info,read=restore_panorama37(info,read)
    if KEY not in info:return info,read
    assert info[KEY]==metadata()
    hashes=info['files_sha256']
    assert {k for k in hashes if k.startswith(FOLDER)}=={FOLDER+k for k in EMITTED}
    for k in [*MUTABLE,*(FOLDER+k for k in EMITTED)]:
        assert sha(read(k))==hashes[k],k
    archive=json.loads(read(FOLDER+'previous.json'))
    assert archive['prior_title']==previous.TITLE
    prior={k:v for k,v in info.items() if k!=KEY}
    clean={k:v for k,v in hashes.items() if not k.startswith(FOLDER)}
    old={}
    for k in MUTABLE:
        body=read(k)
        if k=='release.json':
            data=json.loads(body)
            assert data.pop(KEY)==metadata() and data['current_milestone']==TITLE
            old[k]=encode({**data,'current_milestone':previous.TITLE})
        else:
            assert body.count(previous.NAV+NAV)==1 and body.count(NAV)==1
            old[k]=body.replace(NAV,b'')
        clean[k]=sha(old[k])
        assert clean[k]==archive['digests'][k]
    prior['files_sha256']=clean
    old['build-info.json']=encode(prior)
    assert sha(old['build-info.json'])==archive['inventory_sha256']
    return prior,lambda key: old[key] if key in old else read(key)


def verify(info,read):
    from panorama_r37 import restore as restore_panorama37
    info,read=restore_panorama37(info,read)
    from pypdf import PdfReader
    prior,before=restore(info,read)
    after,files=publication(prior,before)
    assert info==after
    for k,v in files.items():assert read(k)==v,k
    rows=json.loads(read(FOLDER+'review.json'))
    for r in rows['ledger']:
        assert r['href'].startswith('#') or r['href'][3:].partition('#')[0] in info['files_sha256']
    for k in ('light-r356/mobile.jpg','axis-r36/atlas.pdf','places-r363/atlas.pdf',GEOM,PROJECT,AUDIT):
        assert sha(read(k))==info['files_sha256'][k]
    size=sum(len(files[FOLDER+k]) for k in EMITTED)
    assert size<420000,size
    pages=PdfReader(io.BytesIO(read(FOLDER+'guide.pdf'))).pages
    assert len(pages)==7 and all(p.mediabox.width>p.mediabox.height for p in pages)
    for i,k in enumerate(AREAS,1):
        assert any(a.get_object().get('/A',{}).get('/URI','').endswith(FOLDER+'index.html#'+k)
                   for a in pages[i].annotations or [])
    return {**metadata(),'status':'passed','source_commit':info['source_commit'],'bytes':size,
            'ledger':len(rows['ledger']),'endpoints':12,'pages':len(pages),
            'guide_sha256':sha(read(FOLDER+'guide.pdf')),'csv_sha256':sha(read(FOLDER+'ends.csv'))}


if __name__=='__main__':
    read=lambda k:(SITE/k).read_bytes()
    original=read('build-info.json')
    assert original==encode(json.loads(original))
    info,files=publication(json.loads(original),read)
    (SITE/FOLDER).mkdir(exist_ok=True)
    for k,v in files.items():(SITE/k).write_bytes(v)
    (SITE/'build-info.json').write_bytes(encode(info))
    print(json.dumps(verify(info,read),ensure_ascii=False))
