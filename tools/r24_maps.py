"""Two views of the identical city-frame strokes, with a separate model overlay."""
from html import escape
from pathlib import Path
import json

from r22_maps import (Viewport, INNER_WALLS, bounds, padded, context_paths, mass_reference,
                      label, point_string)

ROOT = Path(__file__).resolve().parents[1]


def load(path):
    return json.loads((ROOT / path).read_bytes())


def plate(segments, previous, mode):
    camera = load('research/roads-water-r21/camera.json')
    features = {row['id']: row for row in load('research/homepage-plan-r18/plan.json')['features']}
    matrix = camera['raw_projection_matrix'] if mode == 'aerial' else [[1,0,0],[0,-1,0]]
    mapped = [s for s in segments if s.get('world_points')]
    inherited = [s for s in previous['segments'] if s.get('points')]
    area = padded(bounds(p for line in [s['world_points'] for s in mapped] + [s['points'] for s in inherited] for p in line), 420)
    view = Viewport(matrix, area, (42,74,1004,518))
    title = '全城道路与水系 · ' + ('研究鸟瞰' if mode=='aerial' else '研究平面')
    elements = ['<svg xmlns="http://www.w3.org/2000/svg" width="1100" height="685" viewBox="0 0 1100 685" role="img" font-family="Noto Sans CJK SC, sans-serif">',
                '<title>'+title+'</title><rect width="1100" height="685" fill="#f8f6ef"/>',
                label(32,43,title,26,'#263a33','font-weight="bold"'),
                label(1060,40,'516—528 年  /  多时相来源对读',16,'#56675d','text-anchor="end"'),
                context_paths(features,view,('geo-outer-city-related-remains',*INNER_WALLS))]
    if mode=='aerial':
        meshes = {m['id']:m for m in load('research/city-panorama-r20/scene.json')['surface_meshes']}
        order = next(v['drawn_mesh_ids'] for v in camera['views'] if v['id']=='city')
        elements.append(mass_reference(meshes,order,view))
    for seg in mapped:
        water = seg['domain']=='water'
        colour = '#097ca1' if water else '#ae633f'
        southern = seg['id'].startswith('SLW')
        dash='10 4 2 4' if southern else '5 3'
        if southern:
            colour='#4c6797'
        pts = point_string(view.project(p) for p in seg['world_points'])
        elements.append(f'<g data-regional="{escape(seg["id"])}"><title>{escape(seg["name"])}</title><polyline points="{pts}" fill="none" stroke="{colour}" stroke-dasharray="{dash}" stroke-width="2.6"/></g>')
        if southern:
            x,y=view.project(seg['world_points'][len(seg['world_points'])//3])
            elements.append('<g data-south-label="1">'+label(x,y+20,'洛水（候选）' if seg['id']=='SLW01' else '伊水（候选）',15,colour)+'</g>')
    for seg in inherited:
        pts = point_string(view.project(p) for p in seg['points'])
        colour = '#165c72' if 'DITCH' in seg['feature_id'] else '#362c27'
        elements.append(f'<g data-inherited="{escape(seg["id"])}"><title>{escape(seg["name"])}</title><polyline points="{pts}" fill="none" stroke="{colour}" stroke-width="1.65"/></g>')
    # Label only independent reference points. Gate symbols are easier to check than guessed street ends.
    for fid,dx,dy in [('geo-daxia-gate',-8,-9),('geo-jianchun-gate',9,-6),('geo-ximing-gate',-8,20),
                      ('geo-qingyang-gate',9,16),('geo-xiyang-gate',-8,-6),('geo-changhe-palace-gate',2,22)]:
        f=features[fid]; x,y=view.project(f['geometry']['coordinates'])
        name=f['label'].replace('内城','').replace('位置参考','').replace('宫城阊阖门','宫阊阖门')
        elements.extend([f'<circle cx="{x:.3f}" cy="{y:.3f}" r="2.8" fill="#293f31"/>',
                         label(x+dx,y+dy,name,12,'#243a31', 'text-anchor="'+('end' if dx<0 else 'start')+'"')])
    elements.extend([label(32,623,'实线  来源图既有笔段　　棕虚线  研究图道路　　蓝虚线  研究图水路　　蓝点划线  洛、伊粗略走向　　灰线  城垣参照',16,'#253c34'),
                     label(32,655,'虚线取自发表复原示意图，门符用于图面比对。线的交叉、相邻及显示宽度均不提供接口或古岸实测。',15,'#455b50'),'</svg>'])
    return ''.join(elements).encode()


def comparison_plates(data):
    """Combine strokes only when they refer to the exact same source image and axes."""
    from collections import defaultdict

    groups=defaultdict(dict)
    titles={'SHIOZAWA2012-F7':'鸿池陂北缘 · 勘察图所见的两端渠段与自然沟口','BAIMA-2024-RELATIONS':'白马寺里坊六街 · 据发掘文字绘制的方位关系','HUANG-2026-FIG1':'洛阳城周边水系 · 黄学超总图','HUANG-2026-FIG2':'千金堨水路 · 黄学超图二','HUANG-2026-FIG4':'城东阳渠与七里涧 · 黄学超图四','1973-redraw-800':'内城街道勘查图转绘','SUN-LIU-2025-FIG4':'洛水与伊水 · 2025 年研究模型',
            'HUANG2026-F4':'建春门至东郭 · 两期渠线','HUANG2026-F2':'千金堨及上、下游渠道',
            'ZHOU1963-XIE2009-P45-SOUTH':'城南伊、洛 · 周祖谟复原图',
            'Q18-F07-sina':'东閤门 · 门限与铺砖路','Q18-F08-sina':'东堂北宫院 · 道路与暗渠','Q18-F09-sina':'廊道式宫门 · 踏道与雨落沟'}
    titles.update({'frame-qian2018':'外郭门道 · 钱国祥示意图分段','frame-sima2023':'司马门内南北道路','Q18-F06-sina':'太极殿与东堂 · 宫院门位置','frame-yongxiang2021':'宫内永巷 · 原图走向标记','frame-changhe-s37':'宫城阊阖门 · 三条门道','Q18-F02-sina':'建春门下的汉晋暗渠','SHIOZAWA2012-F1':'城东阳渠 · 调查北道与推定南道','LIUTAO2024-P68-SOUTH':'汉代明堂两侧道路 · 跨期对照'})
    def add(g, name, rid, src):
        if not g: return
        frame=g['frame']
        for i,p in enumerate(g.get('paths') or []):
            if isinstance(p,dict):
                pts=p['points']; key=p.get('id') or f'{rid}-{i}'; label_name=p.get('name') or name
                style=p.get('style') or p.get('kind') or ''
            else:
                pts=p; key=f'{rid}-{i}'; names=g.get('path_labels') or []
                label_name=names[i] if i<len(names) else name;style=''
            if len(pts)>1:
                groups[frame].setdefault(key,(str(label_name),pts,style,src))
    for r in data['records']:
        for g in [r.get('geometry'),*r.get('supplementary_geometry',[]),*r.get('additional_geometries',[])]:
            add(g,r['name'],r['id'],(g or {}).get('source_url') or r.get('source_url'))
    for f in data['findings']:
        add(f.get('geometry'),f['title'],f['id'],f['source_url'])
    pages=[]
    for frame, lines in groups.items():
        if not lines: continue
        title=titles.get(frame) or next(iter(lines.values()))[0]
        strokes=list(lines.values())
        box=bounds(p for _,pts,_,_ in strokes for p in pts)
        n=len(strokes); height=max(480,140+22*n)
        # All source images have y increasing downwards. Respect the source axes.
        area=padded(box,max(box[2]-box[0],box[3]-box[1],1)*.055)
        view=Viewport([[1,0,0],[0,1,0]],area,(24,88,650,height-160))
        elems=[f'<svg xmlns="http://www.w3.org/2000/svg" width="1100" height="{height}" viewBox="0 0 1100 {height}" font-family="Noto Sans CJK SC,sans-serif">',
               '<title>'+escape(title)+'</title>',f'<rect width="1100" height="{height}" fill="#f8f6ef"/>',label(24,39,title,25,'#20372f'),label(24,66,frame+'  /  独立来源图框',14)]
        palette=['#14657b','#aa5133','#526f39','#765387','#926514','#277d76','#704850']
        for i,(name,pts,style,_) in enumerate(strokes):
            colour=palette[i%len(palette)]
            xy=[view.project(p) for p in pts]; x,y=xy[len(xy)//2]
            dash='stroke-dasharray="5 4"' if '虚' in style or '推定' in style or '东汉' in style or style=='dashed' else ''
            elems.append(f'<polyline points="{point_string(xy)}" fill="none" stroke="{colour}" stroke-width="2.3" {dash}/>')
            elems.append(label(x+3,y-3,str(i+1),13,colour,'font-weight="bold"'))
            elems.append(label(698,100+i*22,f'{i+1:02}  {name[:24]}',14,colour))
        ref=next((v[3] for v in strokes if v[3]),None)
        if ref:
            elems.append('<a xmlns:xlink="http://www.w3.org/1999/xlink" xlink:href="'+escape(ref,quote=True)+'">'+label(855,39,'打开图源 / 校核出处',15,'#176561')+'</a>')
        elems += [label(24,height-28,('按发掘报道的相对关系分列六街，图示线长与间距不供量测。' if frame=='BAIMA-2024-RELATIONS' else '逐笔据来源图转录。图幅截断、印刷断笔与古代终点分别记录；多时期的图线不能据此判作同期。'),15),' </svg>']
        pages.append({'frame':frame,'title':title,'source_url':next((s[3] for s in strokes if s[3]),None),
                      'svg':''.join(elems).encode(),'count':n})
    return pages
