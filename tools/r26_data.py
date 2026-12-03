"""Combine source figures, record decisions and dated junctions without joining gaps."""
import csv
import io
import json
import math
from pathlib import Path

from r23_ledger import ledger
from r25_plates import assemble, text

ROOT=Path(__file__).resolve().parents[1]
RESEARCH=ROOT/'research/roads-water-r26'
PARTS=('inner','outer','text-roads','palace','south','water','ponds')
LABELS={'map':'线段或局部形状可绘','point':'仅有点位或图符','text':'只录文献或相对关系','skip':'缺定位资料，跳过'}
VERSION='roads-water-r26.1'

def add_older_local(rows, frames, old):
    """R24's object plates include source figures absent from R25's city overlays."""
    seen={}
    def enroll(g, rid, name, period, src, locator, limitation, records):
        if not g or not g.get('frame'):return
        fid='R24-'+g['frame']
        url=g.get('source_url') or src
        if not url:return
        frame=dict(id=fid,title=text(g.get('source') or locator or name),locator=text(g.get('locator') or locator),
                   axes=text(g.get('coordinate_system') or g.get('axes') or '来源图原单位'),url=url)
        paths=list(g.get('paths') or [])
        if g.get('label_window_xyxy_px'):
            x,y,xx,yy=g['label_window_xyxy_px']
            paths.append(dict(id=rid+'-label',name=name+' · 题签中心',points=[[(x+xx)/2,(y+yy)/2]],kind='题签中心'))
        for n,p in enumerate(paths,1):
            if not isinstance(p,dict):p=dict(points=p,name=(g.get('path_labels') or [])[n-1] if n<=len(g.get('path_labels') or []) else name)
            if g.get('focus_path') and p.get('id')!=g['focus_path']:continue
            coords=p.get('points')
            if not coords:continue
            key=(fid,json.dumps(coords,sort_keys=True))
            if key in seen:
                row=rows[seen[key]]
                row['records']=sorted(set(row['records'])|set(records))
                continue
            sid='R24-'+rid+'-'+str(n)
            if sid in rows:sid+='-'+str(len(rows))
            seen[key]=sid
            rows[sid]=dict(id=sid,name=text(p.get('name') or name),records=records.copy(),stage='R24 来源分图',
                domain='local',frame=fid,raw=coords,world=[],source=frame['title'],url=url,locator=frame['locator'],
                period=text(period),start=text(p.get('start') or '来源读点'),end=text(p.get('end') or '来源读点'),
                role=text(p.get('kind') or p.get('style') or g.get('note') or g.get('kind') or '独立来源图示'),
                limits=text(limitation),connections=[])
            frames.setdefault(fid,{**frame,'rows':[]})['rows'].append(sid)
    for r in old['records']:
        primary=next((e.get('source_url') for e in r['relations'] if e.get('source_url')),None)
        for g in [r.get('geometry'),*r.get('additional_geometries',[]),*r.get('supplementary_geometry',[])]:
            enroll(g,r['id'],r['name'],r['period'],r.get('source_url') or primary,r.get('source'),r['limits'],[r['id']])
    for f in old['findings']:
        enroll(f.get('geometry'),f['id'],f['title'],f['period'],f['source_url'],f['locator'],f['limits'],f['record_ids'])

def make(commit, previous, old, base):
    dossiers={name:json.loads((RESEARCH/(name+'.json')).read_bytes()) for name in PARTS}
    catalogue={r['id']:r for r in ledger()}
    targets={k for k,r in catalogue.items() if r['target']}
    decisions=[r for ds in dossiers.values() for r in ds['records']]
    assert len(decisions)==len(targets)==115 and {r['id'] for r in decisions}==targets
    models=[m for ds in dossiers.values() for m in ds.get('models',[])]
    junctions=[dict(j,group=name) for name,ds in dossiers.items() for j in ds['junctions']]
    assert len({j['id'] for j in junctions})==len(junctions)
    new_findings=[]
    for j in junctions:
        assert set(j['record_ids'])<=set(catalogue) and all(j.get(k) for k in ('id','name','source_url','period','locator','status','description','limits')), j['id']
        if j.get('geometry'):
            new_findings.append(dict(id=j['id'],title=j['name'],record_ids=j['record_ids'],source_url=j['source_url'],
                    locator=j['locator'],period=j['period'],limits=j['limits'],conclusion=j['description'],
                    geometry=j['geometry'],figure_url=j.get('geometry_source_url') or j['geometry'].get('source_url') or j['source_url'],connection_status=j['status']))
    for m in models:
        assert m['frame']['id'] and m['source']['url'] and m['source']['locator']
        for s in m['segments']:
            assert len(s['world_points'])==len(s['points'])>=1 and set(s['record_ids'])<=set(catalogue),s['id']
            assert all(len(p)==2 and all(math.isfinite(v) for v in p) for p in s['world_points']+s['points'])
            assert s['period'] and s['start'] and s['end'] and (s.get('limit') or s.get('limits') or m['fit'].get('extrapolation'))
    before,_=assemble(previous,old,base)
    rows,frames=assemble({'models':previous['models']+models,'findings':previous['findings']+new_findings},old,base)
    add_older_local(rows,frames,old)
    figure_links={f['id']:f['figure_url'] for f in new_findings}
    for row in rows.values():
        if row.get('finding') in figure_links:
            row['url']=figure_links[row['finding']]
    for m in [old['regional'],old['southern_model'],*previous['models'],*models]:
        if m['frame']['id'] in frames:
            frames[m['frame']['id']]['registration']=m['fit']
    for index,(k,f) in enumerate(frames.items(),1):
        f['file']=f'frames/source-{index:03}.svg'
    for s in rows.values():
        s['generation']='R26' if s['id'] not in before and s['stage']!='R24 来源分图' else '既有'
    indexed_junctions={}
    for j in junctions:
        for ref in j.get('refs',[]):
            assert ref in rows,(j['id'],ref)
        for marker in j.get('pins',[]):
            marker['world']=rows[marker['segment']]['world'][marker['vertex']]
        j['local']=[s['id'] for s in rows.values() if s.get('finding')==j['id']]
        for k in j['record_ids']:indexed_junctions.setdefault(k,[]).append(j['id'])
    old_records={r['id']:r for r in old['records']}
    results={}
    for r in decisions:
        rid=r['id'];entry=catalogue[rid]
        assert r['disposition'] in LABELS and all(k in r for k in ('result','source_url','locator','period','limits','missing')),rid
        assert r['result'] and r['source_url'] and r['locator'],rid
        refs=r.get('segments',[])
        for ref in refs:assert ref in rows,(rid,ref)
        ids=list(dict.fromkeys([s['id'] for s in rows.values() if rid in s['records']]+refs))
        world=[k for k in ids if len(rows[k]['world'])>=2 and (rid in rows[k]['records'] or k in refs)]
        results[rid]={**r,'name':entry['name'],'domain':entry['domain'],'group':entry['group'],
                   'segments':ids,'common_segments':world,'junctions':indexed_junctions.get(rid,[]),
                   'relations':old_records.get(rid,{}).get('relations',[])}
    before_roads={r for s in before.values() if len(s['world'])>1 for r in s['records'] if r in targets and catalogue[r]['domain']=='road'}
    after_roads={r for r,v in results.items() if v['domain']=='road' and v['common_segments'] and v['disposition']=='map'}
    assert before_roads<=after_roads,sorted(before_roads-after_roads)
    finished=[r['id'] for r in results.values() if r.get('verified_full') is True]
    for k in finished:assert all(results[k].get(v) for v in ('full_extent_evidence','both_ends_evidence','peak_period_evidence'))
    counts=dict(targets=len(results),roads=84,waters=31,reference_only=3,common_roads=len(after_roads),new_common_roads=sorted(after_roads-before_roads),
        decisions={k:sum(r['disposition']==k for r in results.values()) for k in LABELS},junctions=len(junctions),
        verified_complete=finished, new_common_lines=sum(len(s['world_points'])>=2 for m in models for s in m['segments']),
        new_common_points=sum(len(s['world_points'])==1 for m in models for s in m['segments']))
    return dict(version=VERSION,source_commit=commit,target_years=[516,528],counts=counts,labels=LABELS,records=results,
            junctions={j['id']:j for j in junctions},segments=rows,frames=frames,models=models,dossiers=dossiers,
            reference_only=[r for r in catalogue.values() if not r['target']])

def table(fields, records):
    out=io.StringIO(newline='');w=csv.writer(out)
    w.writerow(list(fields.values()))
    for r in records:
        w.writerow([json.dumps(r[k],ensure_ascii=False) if isinstance(r.get(k),(dict,list)) else r.get(k,'') for k in fields])
    return out.getvalue().encode('utf-8-sig')

def tables(d):
    records=[{**r,'decision':LABELS[r['disposition']]} for r in d['records'].values()]
    return {'catalog.csv':table(dict(id='编号',name='名称',group='分类',decision='本轮处置',result='已核到',period='时期',segments='可回查图段或记录',common_segments='共同图框候选或资料段',junctions='交会记录',locator='出处页或图',source_url='来源',limits='证据界限',missing='跳过的未证部分'),records),
        'junctions.csv':table(dict(id='交会编号',name='位置或关系',record_ids='对象',status='连接状态',description='依据',period='时期',locator='出处',source_url='来源',refs='参照笔段',local='本期独立图段',limits='缺口'),d['junctions'].values()),
        'gaps.csv':table(dict(id='编号',name='对象',decision='已有资料',missing='缺件或未画部分',limits='限制',locator='已核出处',source_url='资料入口'),[r for r in records if r['missing']]),
        'segments.csv':table(dict(id='段号',name='名称',records='相关对象',frame='来源图框',raw='原图读点',world='全城比较读点',start='起点',end='终点',period='时期',role='证据含义',source='来源',url='链接',locator='出处',limits='限制'),d['segments'].values())}
