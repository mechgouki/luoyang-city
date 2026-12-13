"""R33.9 editorial rules: select from the sealed R33.8 catalogue without moving geometry."""
from pathlib import Path
from hashlib import sha256
from collections import Counter
import json,csv,io
ROOT=Path(__file__).resolve().parents[1]
SRC=ROOT/'research/plan-r339'
SITE=ROOT/'_site'
SOURCE='a6f6386e9b5fd77cbf8272d61e487c97e62833f7'
STUDY='北魏盛时洛阳全城平面复原图 1.0'
VERSION='plan-r33.9'
PRIOR='plan-r338/'
TITLE='北魏盛时洛阳全城平面复原图'
def sha(b):return sha256(b).hexdigest()
def encode(v):return (json.dumps(v,ensure_ascii=False,sort_keys=True,separators=(',',':'))+'\n').encode()
def clean(v):return ' '.join(v) if isinstance(v,list) else v or ''
def csvdata(header,rows):
    f=io.StringIO(newline='')
    w=csv.writer(f);w.writerow(header);w.writerows(rows)
    return f.getvalue().encode('utf-8-sig')
EXCLUDE={'ic_donggong_reserved','ic_taicang_jin'}
SOURCE_KEYS={'geo-daxia-gate':'gate_daxia','geo-guangmo-gate':'gate_guangmo','geo-xiyang-gate':'gate_xiyang','geo-dongyang-gate':'gate_dongyang','geo-jianchun-gate':'gate_jianchun','geo-qingyang-gate':'gate_qingyang','geo-ximing-gate':'gate_ximing','geo-yongning-pagoda-reference':'ic_yongning','geo-jinyong-bing-reference':'ic_jinyong','geo-qianqiu-gate':'ic_qianqiu_gate','geo-changhe-palace-gate':'ic_changhe_palace'}
def group(k,q):
    if k in EXCLUDE:return '分期附记'
    if q['carrier']:return '路水图段'
    if q['label_xy'] is None:return '仅录文献'
    if q['placement_group']=='source':return '图源参照'
    return '方位候选'
def segclass(k,v):
    """Absence from the face of the map never deletes a research stroke."""
    if k.startswith('S26-LABEL'):return '异图题签'
    if len(v['world'])==1:return '局部门符'
    if v['domain']=='water':
        if k.startswith(('LW','S26-LUO-','S26-YI-')):return '水系'
        if k.startswith('YN11-'):return '寺沟'
        return '水系对照'
    if k.startswith(('R01-','R02-')):return '主轴'
    if k.startswith('R0'):return '城街'
    if k.startswith('LR') and k not in ('LR12','LR13','LR14','LR15','LR16','LR17'):return '门道'
    if k in ('S26-XUAN-APP','S26-SIYI-APP','TX26-T16','TX26-T10-N','TX26-T10-B','TX26-T22','TX26-T23'):return '门道'
    if k=='S26-YONG-CROSS':return '过河候选'
    if k.startswith('R26-O25-'):return '南郊读线'
    if k.startswith(('Q26-','YN11-','PC-')):return '局部路段'
    return '道路对照'
def featureclass(k,v):
    if v['layer']=='candidate':return '封存旧签'
    if v['layer']=='scale':return '尺度片'
    if v['geometry']['type']=='Point':return '参照点'
    if k=='geo-outer-city-related-remains':return '外郭范围'
    if k.startswith('geo-'):return '墙段'
    if v['geometry']['type']=='Polygon':return '构件面'
    return '构件线'
def tagname(k,v):
    return {'ic_jianzhong':'刘腾旧宅','ic_changhe_palace':'宫城阊阖门','gate_changhe_west':'西城阊阖门','gate_qingyang':'清阳门（青阳门）',
        'ic_jinyong':'金墉丙城','ic_yongning':'永宁寺','w_xuanzhong':'城阳王徽宅','ic_hualin_ice':'藏冰室','w_baima_xiyang':'白马寺',
        'ic_taimiao':'太庙','ic_taishe':'太社','ic_xuanwu_pool':'玄武池','ic_jiulong':'九龙殿'}.get(k,v['name'].split('〔')[0].split('（')[0])
def phase_note(k,v):
    if k in EXCLUDE:return '东宫预留地与晋太仓旧址按不同年代分别收录，正图不画已建东宫。'
    if v['phase']=='宅在寺先':return '采用宅第阶段的名称，不画后出的寺院。'
    if v['carrier']:return '所指为来源图上的有限图段，未增加端点或桥台。'
    if v['action']=='撤回旧签':return '旧签已撤回，未给出独立落点。'
    if v['label_xy'] is None:return '资料不足以在正图单独定位。'
    if v['placement_group']=='source':return '取来源图的参照位置。其精度与年代以原图为限。'
    return '文献方位排字。符号中心仅用于读图，不表示遗址中心或建筑占地。'
def check(d):
    c=d['catalog'];s=d['segments'];f=d['features']
    assert (len(c),len(s),len(d['relations']),len(d['gaps']))==(339,197,302,24)
    assert len(d['water'])==31 and len(d['roads'])==84 and len(d['junctions'])==72
    counts=Counter(group(k,p) for k,p in c.items())
    assert counts=={'图源参照':11,'方位候选':135,'路水图段':19,'分期附记':2,'仅录文献':172},counts
    assert set(SOURCE_KEYS.values())=={k for k,p in c.items() if group(k,p)=='图源参照'}
    for k,v in SOURCE_KEYS.items():assert c[v]['label_xy']==f[k]['geometry']['coordinates'],(k,v)
    for k,p in c.items():
        if p['carrier']:assert all(segclass(x,s[x]) in ('门道','城街','主轴','局部路段','水系','过河候选') for x in p['carrier'].split())
    assert all(p['points'][0]!=p['points'][1] for p in d['gaps'])
    assert d['summary']['new_field_points']==d['summary']['new_water_links']==0
    assert d['frame']['units']=='m' and not d['frame']['is_wgs84']
    return dict(counts)
def used(d):
    """Canonical inputs pinned for print and GIS. Keep the per-build SHA out of the fingerprint."""
    check(d)
    keys='frame features catalog segments gaps relations'.split()
    return sha(encode({k:d[k] for k in keys}))
def rows(d):
    for k,v in d['catalog'].items():
        kind=group(k,v)
        xy=v['label_xy'] if kind in ('图源参照','方位候选') else None
        yield dict(id=k,name=v['name'],short=tagname(k,v),family=v['family'],region=v['region'],phase=v['phase'],role=kind,
            xy=xy,carrier=(v['carrier'] or '').split(),rule=phase_note(k,v),detail=v['change'] or v['unplaced_reason'] or '',
            period=v['temporal_note'] or '',source=v['source_ref'],url=v['source_url'])
def index(d):
    r={v['id']:v for v in rows(d)}
    for k,v in d['segments'].items():
        r[k]=dict(id=k,name=v['name'],role=segclass(k,v),source=clean(v['source'])+' '+clean(v['locator']),url=v['url'],
            detail=clean(v['limits']),period=clean(v['period']),rule=clean(v['role']),bounds=bound(v['world']))
    for k,v in d['features'].items():
        if v['layer']=='candidate':continue
        r[k]=dict(id=k,name=v['label'],role=featureclass(k,v),detail=clean(v['limits']),period=clean(v['period']),
                 source=v['source_frame_id'],bounds=bound(flat(v['geometry']['coordinates'])))
    for a in d['gaps']:
        r[a['id']]=dict(id=a['id'],name=a['label'],role='断口',rule=a['status'],detail=a['note'],source=a['one']+'  /  '+a['two'],bounds=bound(a['points']),carrier=[a['one'],a['two']])
    for v in r.values():
        if v.get('carrier') and v.get('role')!='断口':
            v['bounds']=bound([p for k in v['carrier'] for p in d['segments'][k]['world']])
    assert len(r)==339+197+24+sum(v['layer']!='candidate' for v in d['features'].values())
    return r
def bound(pts):
    xs,ys=zip(*pts)
    return [min(xs),min(ys),max(xs),max(ys)]
def flat(a):
    if isinstance(a[0],(int,float)):return [a]
    return [q for p in a for q in flat(p)]
def decisions(d,labels):
    return csvdata(['目录号','名称','分区','类别','分期','正图取舍','印刷图注记或共签','关联线段','判读规则','补充','断代说明','页行','底本'],
        ([p['id'],p['name'],p['region'],p['family'],p['phase'],p['role'],'、'.join(labels.get(p['id'],[])) or '查索引',' '.join(p['carrier']),p['rule'],p['detail'],p['period'],p['source'],p['url']] for p in rows(d)))

