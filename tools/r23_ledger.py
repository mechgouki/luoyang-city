"""Audit the repository's road evidence and water index at their original counting units."""
import csv
import io
import json
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
RESEARCH = ROOT / 'research/roads-water-r23'
ROAD_GROUP = {'legacy':'主干与单列发掘记录', 'documentary':'文献道路', 'palace':'宫路', 'ward':'坊路', 'gate':'门道', 'bridge':'桥及桥头'}
WATER_GROUPS = {
    '河、渠、壕、沟': 'W01 W03 W04 W05 W06 W08 W09 W10 W11 W12 W31 W32 W33'.split(),
    '池、泉、陂及池组': [f'W{i:02}' for i in range(15,31)],
    '复合水工': ['W07','W34'],
    '时代参照': ['W02','W13','W14'],
}
WATER_STAGES = {'no_target_phase_common_frame_water_line':'同期线位或边界待核',
                'candidate_point_only':'已有候选点，线面待核',
                'composite_landmark_reference':'已有复合地标参照，池界待核',
                'associated_temple_reference':'已有寺址参照，池界待核'}
WATER_PERIOD = {'northern_wei_or_multiperiod_unsplit':'北魏或跨期未分段，目标期 516—528 年',
                '1997_aerial_1999_survey':'1997 航片／1999 测绘', 'Han_Jin_older_strata':'汉晋较早地层', 'Wei_Jin':'魏晋遗迹'}


def read_json(path):
    return json.loads(path.read_bytes())


def prose(value):
    return ' '.join(str(x) for x in value) if isinstance(value, list) else str(value or '')


def ledger():
    base = read_json(ROOT / 'research/roads-water-r21/study.json')
    catalogue = {r['id']: r for r in read_json(ROOT / 'research/roads-r62/catalog.json')['records']}
    water_groups = {rid: kind for kind, ids in WATER_GROUPS.items() for rid in ids}
    rows = []
    for entry in base['road_records']:
        rid = entry['id']
        record = catalogue[rid]
        common = entry['geometry_status'] == 'source_frame_trace_already_in_city'
        rows.append(dict(id=rid,name=entry['name'],domain='road',group=ROAD_GROUP[record['group']],
                         stage='已接入全城来源线' if common else '尚缺全城来源线',
                         period=prose(entry['period']),why=prose(entry['missing_evidence']),
                         source_href='./luoyang-all-roads.html#'+rid,source_record=entry['source_record'],
                         common=common,target=True,full=bool(record.get('surveyed_full_line') and entry['target_phase_independently_verified']),
                         native_geometry=entry['native_geometry_refs']))
    for entry in base['water_records']:
        rid=entry['id']
        kind=water_groups[rid]
        target=kind!='时代参照'
        rows.append(dict(id=rid,name=entry['name'],domain='water',group=kind,
                         stage=WATER_STAGES[entry['geometry_status']] if target else '本期统计外参照',
                         period=WATER_PERIOD[entry['period']],why=entry['relative_topology_note'],
                         source_href='./luoyang-water-atlas.html#'+rid,source_record=entry['source_record'],
                         common=bool(entry['ancient_geographic_line_or_polygon_verified']),target=target,
                         full=bool(entry['ancient_geographic_line_or_polygon_verified'] and target)))
    if {r['id'] for r in rows if r['domain']=='water'} != set(water_groups):
        raise ValueError('Water classification must cover the complete index.')
    if len({(r['domain'],r['id']) for r in rows})!=len(rows):
        raise ValueError('Duplicate catalogue record.')
    return rows


def counts(rows):
    roads=[r for r in rows if r['domain']=='road']
    water=[r for r in rows if r['domain']=='water']
    groups=Counter(r['group'] for r in water)
    common=sum(r['common'] for r in roads)
    return dict(road_total=len(roads),road_common=common,road_unmapped=len(roads)-common,
                road_full=sum(r['full'] for r in roads),road_groups=dict(Counter(r['group'] for r in roads)),
                water_total=len(water),water_target=sum(r['target'] for r in water),
                water_full=sum(r['full'] for r in water),water_courses=groups['河、渠、壕、沟'],
                water_ponds=groups['池、泉、陂及池组'],water_works=groups['复合水工'],
                water_references=groups['时代参照'],historical_entity_total=None)


def csv_bytes(rows):
    out=io.StringIO(newline='')
    fields=['id','name','domain','group','stage','period','why','source_href','target','full']
    writer=csv.writer(out)
    writer.writerow(['来源记录编号','名称','目录','分类','全城线位进度','使用时期','未定原因或证据边界','正式专题网址','纳入目标清点','同期全段或线面已核实'])
    for row in rows:
        record={**row,'domain':'道路' if row['domain']=='road' else '水系',
                'target':'是' if row['target'] else '否','full':'是' if row['full'] else ('否' if row['target'] else '不适用'),
                'source_href':'https://mechgouki.github.io/luoyang-city/'+row['source_href'][2:]}
        writer.writerow([record[key] for key in fields])
    return out.getvalue().encode('utf-8-sig')
