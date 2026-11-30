"""Retain native source paths, their endpoints and separately documented junctions."""
from hashlib import sha256
import json
from math import hypot
from pathlib import Path

GEO = 'research/prosperity-v1/geographic-evidence.json'
LOCAL = 'research/city-plan-r11/yongning-published-plan.json'
ROADS = 'research/roads-r6/roads.json'
PLAN = 'research/homepage-plan-r18/plan.json'
STUDY = 'research/roads-water-r21/study.json'
MAP = 'SOURCE06A'
TEMPLE = 'DPM2025-HK-P61-F2R'
CITY_FRAME = 'frame-06a'
TEMPLE_FRAME = 'yongning-dpm2025-fig2-right-native-px'


def read(root, path):
    return json.loads((root / path).read_bytes())


def distance_to_path(point, vertices):
    """Distance to the recorded subpath, used only to locate a cited junction."""
    distances = []
    for a, b in zip(vertices, vertices[1:]):
        dx, dy = b[0] - a[0], b[1] - a[1]
        qx, qy = point[0] - a[0], point[1] - a[1]
        t = max(0, min(1, (qx * dx + qy * dy) / (dx * dx + dy * dy)))
        distances.append(hypot(qx - t * dx, qy - t * dy))
    return min(distances)


def endpoint(segment_id, side, raw, xy, endpoint_type, note):
    return dict(id=f'{segment_id}-{side}', type=endpoint_type, note=note,
                raw=raw, xy=xy, historical_xy=None)


def source_indexes(geo, local, plan, roads):
    source = geo['sources'][0]
    article = local['source_refs'][0]
    sources = {
        MAP: dict(id=MAP, title='《汉魏洛阳城遗址保护管理规划（2012）》图06a',
                  locator='PDF第3457页／独立图06a；编号对照第3455页图04及附表',
                  url=source['url'] + '#page=3457', sha256=source['sha256'],
                  access='继承原PDF矢量提取与页图核验；本轮逐路径对读封存数据。', record=GEO),
        TEMPLE: dict(id=TEMPLE, title='杭侃《〈洛阳伽蓝记〉慧嶷故事四论》',
                     locator='《故宫博物院院刊》2025年第11期印页061／PDF第9页图二右，转引1996年永宁寺报告第7页',
                     url=article['url'] + '#page=9', sha256=article['pdf_sha256'],
                     access='本轮目核故宫公开重刊图二右全页；1996年原报告第7页未单独取得。',
                     cited_original=article['cited_original_report'], record=LOCAL)
    }
    citation_ids = {ref for j in roads['junctions'] for ref in j['source_refs']}
    citation_ids.update(ref for r in roads['roads'][:8] for ref in r['source_refs'])
    for item in roads['sources']:
        if item['id'] in citation_ids:
            sources[item['id']] = {**item, 'record': ROADS, 'access': item['evidence_type']}
    c = geo['calibration']
    bind = next(b for b in plan['bindings'] if b['id'] == 'bind-yongning-published-plan')
    frames = {
        CITY_FRAME: dict(id=CITY_FRAME, name='图06a整页 PDF 原框', unit='PDF版面点',
                         origin='PDF左上角；x向右、y向下', source_id=MAP,
                         bounds=c['map_frame_pdf_pt'], page_size=c['pdf_page_size_pt'],
                         scale='据印刷经纬刻度拟合；线宽未用作道路宽度。',
                         north='图上经纬网定向；原图投影名称、带号未载。',
                         mapping='16处印刷经纬刻度 → 西安1980经纬度 → R18局部等距方位投影。',
                         calibration=c, shared_frame=plan['frame'], shared_field_controls=0,
                         limits='拟合残差仅衡量刻度内一致性；无遗址绝对地面精度。'),
        TEMPLE_FRAME: dict(id=TEMPLE_FRAME, name='图二右图原生栅格', unit='原生像素',
                           origin='内嵌1203×1077图左上，x向右、y向下', source_id=TEMPLE,
                           size=[local['source_raster']['width_px'], local['source_raster']['height_px']],
                           raster=local['source_raster'], calibration=local['calibration'],
                           scale='157像素的水平标尺为50米，同一等比换算。',
                           north='源图北针相对页上偏西约7°。图示北和外部真北的对应待核。',
                           mapping='以塔座图示中心为局部原点，旋转至图示北；候选平移到06a塔符中心。',
                           binding=bind, shared_frame_id=plan['frame']['id'], shared_field_controls=0,
                           limits='塔座与06a塔符的同点身份和真北尚未独立验证。')
    }
    return sources, frames


def map_roads(roads, geo, features):
    records = []
    for road in roads['roads'][:8]:
        feature_id = road['source_feature_id']
        original = next(f for f in geo['features'] if f['id'] == feature_id)
        world_paths = features[feature_id]['geometry']['coordinates']
        raw_paths = original['source_pdf_geometry']['coordinates']
        if raw_paths != road['geometry']['coordinates']:
            raise ValueError(f'{feature_id}: R6 and source PDF paths differ')
        count = len(raw_paths)
        for i, (raw, xy) in enumerate(zip(raw_paths, world_paths, strict=True)):
            if len(raw) != len(xy):
                raise ValueError(f'{feature_id}: source vertex mismatch')
            key = f"{road['id']}-P{i + 1:02d}"
            endpoints = {}
            connections = []
            for field, side, pos, neighbor in [('start', 'A', 0, i-1), ('end', 'B', -1, i+1)]:
                has_neighbor = 0 <= neighbor < count
                note = ('此处为独立源笔画端；相邻路径另存，未证实两段古路在此连通。'
                        if has_neighbor else '06a此项图示最外端；古路终点及实地末测点未定。')
                endpoints[field] = endpoint(key, side, raw[pos], xy[pos],
                                            '原图断笔端' if has_neighbor else '来源图示外端', note)
                if has_neighbor:
                    target = f"{road['id']}-P{neighbor + 1:02d}"
                    connections.append(dict(id=f"{road['id']}-BREAK-{min(i, neighbor) + 1:02d}",
                                            target=target, node=endpoints[field]['id'],
                                            relation='同项相邻来源子路径', status='续接未定',
                                            evidence='06a中各为独立矢量笔画；没有核实该处道路相通的同期测点。',
                                            source_refs=[MAP], target_node=f"{target}-{'B' if field == 'start' else 'A'}"))
            prefix = road['id']
            south = prefix in {'R01', 'R06', 'R07', 'R08'}
            item = dict(id=key, name=f"{road['name']} · 第{i+1}笔", entity_id='06a-' + road['source_code'],
                        entity_scope='来源图道路著录单元；门外道路及历史异名另行核验。',
                        record_ids=[road['id']], feature_id=feature_id, path_index=i, source_id=MAP,
                        frame_id=CITY_FRAME, raw_points=raw, points=xy, kind='概略道路图示线',
                        pixel_points=original['source_pixel_geometry']['coordinates'][i],
                        source_feature_code=road['source_code'], drawing_index=original['source_drawing_indices'][i],
                        drawing_seqno=original['source_drawing_seqnos'][i],
                        source_pointer=f"/features/{geo['features'].index(original)}/source_pdf_geometry/coordinates/{i}",
                        candidate_entity_ids=original.get('candidate_entity_ids', []),
                        period=road['period'], **endpoints, connections=connections,
                        grades=dict(source='原PDF矢量可回查', location='带经纬刻度的来源概略线；无实地共同控制',
                                    period='遗存附表提供宽时段，逐笔同期未证', connection='视各项独立断言；源笔画端均未证通行'),
                        reason=road['missing_evidence'],
                        gaps=(['G01', 'G03'] if south else ['G03']),
                        road_level_context=dict(start=road['start'], end=road['end'],
                                                water_context=road['water_constraints'],
                                                related=road['inferred_connections'],
                                                scope='整项道路的方位与水系线索，不能逐笔套用为端点位置。'))
            records.append(item)
    return records


# These pairs refer to R6's preserved, separately documented gate directions.
# 06a draws R02 and R05 east to west; its path indexing is never reversed.
GATE_ENDS = {
    'R01': [(2, 'end', 'S03', '宣阳门方向与永桥南北御道，中间缺同期古岸及桥头')],
    'R02': [(0, 'start', 'O08', '东阳门外'), (2, 'end', 'O02', '西阳门外')],
    'R03': [(0, 'start', 'O01', '西明门外'), (2, 'end', 'O09', '青阳门外')],
    'R04': [(0, 'start', 'O03', '内城西垣阊阖门外'), (2, 'end', 'O07', '建春门外')],
    'R05': [(5, 'end', 'O04', '承明门外')],
    'R06': [(2, 'end', 'O10', '开阳门方向')],
    'R07': [(0, 'start', 'O06', '广莫门方向'), (5, 'end', 'O11', '平昌门方向')],
    'R08': [(0, 'start', 'O05', '大夏门方向，另有折经横四的叙述'), (2, 'end', 'T16', '津阳门方向')]
}


def add_connections(segments, roads):
    by_code = {}
    by_record = {}
    for s in segments:
        by_code.setdefault(s['source_feature_code'], []).append(s)
        by_record.setdefault(s['record_ids'][0], []).append(s)
    for record, endpoints in GATE_ENDS.items():
        road_index = next(i for i, row in enumerate(roads['roads']) if row['id'] == record)
        for i, field, target, label in endpoints:
            s = by_record[record][i]
            s['connections'].append(dict(id=f'{record}-{target}', node=s[field]['id'], target=target,
                                         target_node=None, relation=label, status='方向相关，接口未定',
                                         evidence=s['road_level_context']['related'],
                                         source_refs=roads['roads'][road_index]['source_refs'],
                                         original_record=f'{ROADS}#/roads/{road_index}'))
    for junction in roads['junctions']:
        codes = junction['pair']
        key = 'J-' + '-'.join(codes)
        contact = junction.get('intersection_pdf_xy')
        if contact:
            selected = []
            for code in codes:
                matches = [s for s in by_code[code] if distance_to_path(contact, s['raw_points']) < .001]
                if len(matches) != 1:
                    raise ValueError(f'{key}: cited source intersection did not identify one subpath per road')
                selected.append(matches[0])
            attachments = [(selected[0], selected[1]), (selected[1], selected[0])]
            status = '报告述交会；图上相交；目标期通行与同层接口未核'
        else:
            # Horizontal Lh-2 at the gap, bounded by the tip of R01-P01 and head of P02.
            if codes != ['Lh-2', 'Lz-3']:
                raise ValueError(f'Unaudited documented gap junction {codes}')
            h = min(by_code[codes[0]], key=lambda s: distance_to_path(junction['closest_pdf_xy']['horizontal'], s['raw_points']))
            a, b = by_code[codes[1]][:2]
            attachments = [(h, a), (h, b), (a, h), (b, h)]
            status = '报告述丁字交会；纵道原图断笔，交会点未定位'
        for owner, other in attachments:
            owner['connections'].append(dict(id=key, target=other['id'], node=None,
                                             relation='路—路交会', status=status,
                                             evidence=junction['text_relation'] + ' ' + junction['geometry_status'],
                                             source_refs=junction['source_refs'], source_xy=contact,
                                             original_record=ROADS + '#/junctions/' + str(roads['junctions'].index(junction))))


def temple_lines(local, features, highlight_ids):
    lines = []
    for i, component in enumerate(local['components']):
        code = component['id']
        fid = 'r11-yongning-' + code
        if fid not in highlight_ids:
            continue
        f = features[fid]
        raw, xy = component['coordinates_px'], f['geometry']['coordinates']
        key = code + '-P01'
        ditch = component['type'] == 'watercourse_edge' or 'DITCH' in code
        jinyang = 'JINYANG' in code
        family = 'YN11-DITCH-E' if ditch else ('YN11-ROAD-JINYANG' if jinyang else 'YN11-ROAD-LANE')
        if ditch:
            other = 'W04'
            note = '寺东沟与城周阳渠系统的接口、同期通水层、流向及剖面缺实证。'
            gap = 'G05'
        elif jinyang:
            other = 'T16'
            note = '缺津阳门内外连续测线与同一期路面，门外御道和寺旁大道是否一体待核。'
            gap = 'G03'
        else:
            other = None
            note = '原图仅示坊间路东缘；邻坊路网、另一缘和跨图幅接点未核。'
            gap = 'G07'
        ends = {}
        for field, side, pos in [('start', 'A', 0), ('end', 'B', -1)]:
            ends[field] = endpoint(key, side, raw[pos], xy[pos], '刊图近边图示端',
                                   '右图图线在刊图近边收止；是否延续、在何处终止均未探明。')
        exits = [dict(id=f'{code}-OUT', target=other, node=None, relation='图外接续',
                      status='未知', evidence=note, source_refs=[TEMPLE])]
        if ditch or jinyang:
            peer = code[:-1] + ('E' if code.endswith('W') else 'W') + '-P01'
            exits.append(dict(id=family + '-EDGES', target=peer, node=None, relation='同一图示对象的对侧边',
                              status='重刊平面可辨对侧边；不表示两线端点连接', evidence='图二右所标对象及成对线型。',
                              source_refs=[TEMPLE]))
        lines.append(dict(id=key, name=f['label'], entity_id=family, entity_scope='永宁寺重刊局部图示对象。',
                          feature_id=fid, record_ids=[code], path_index=0, source_id=TEMPLE,
                          frame_id=TEMPLE_FRAME, raw_points=raw, points=xy, kind='水沟边线' if ditch else '道路边线',
                          stroke=component['source_legend']['outline_line_style'],
                          source_pointer=f'/components/{i}/coordinates_px', local_m=f['local_geometry_m'],
                          period='遗址使用期516—534年与目标期相交；此图合绘，未将本线独立分期至516—528年。',
                          **ends, connections=exits, grades=dict(source='已核机构期刊整页重刊图',location='原生像素可查；塔符候选绑定',
                                                                period='遗址年代相交；逐线未分期',connection='对侧、图外接续分评'),
                          reason=note, gaps=[gap]))
    return lines


def mapped_segments(root: Path):
    root = Path(root)
    plan = read(root, PLAN)
    study = read(root, STUDY)
    roads = read(root, ROADS)
    geo = read(root, GEO)
    local = read(root, LOCAL)
    if study['source_geometry_features'] != plan['features']:
        raise ValueError('R21 and R18 no longer share a geometry baseline')
    features = {f['id']: f for f in plan['features']}
    sources, frames = source_indexes(geo, local, plan, roads)
    segs = map_roads(roads, geo, features)
    add_connections(segs, roads)
    segs.extend(temple_lines(local, features, study['highlight_feature_ids']))
    if len(segs) != 35 or {s['feature_id'] for s in segs} != set(study['highlight_feature_ids']):
        raise ValueError('Source segments no longer cover the 13 R21 highlighted features')
    for s in sources.values():
        s['record_sha256'] = sha256((root / s['record']).read_bytes()).hexdigest()
    return segs, sources, frames
