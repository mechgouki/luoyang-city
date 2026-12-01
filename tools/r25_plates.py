"""R25 map reader and downloadable plates, with explicit paper and city-frame coordinates."""
from html import escape
import json
from pathlib import Path
from urllib.parse import urlencode

from r22_maps import (INNER_WALLS, Viewport, bounds, context_paths, label, length_anchor,
                      mass_reference, north, padded, point_string, source_lines)
from r24_maps import load

ROOT = Path(__file__).resolve().parents[1]
PAGE = 'luoyang-roads-water-r25.html'
COLORS = {'old-road':'#423b32', 'old-water':'#286777', 'candidate-road':'#a06039',
          'candidate-water':'#527da5', 'new-road':'#ad3449','new-water':'#007b78',
          'local':'#694680','east-survey':'#007d78','east-conjecture':'#27778e'}
DASHES = {'candidate-road':'6 4', 'candidate-water':'6 4', 'new-road':'12 3 2 3',
          'new-water':'12 3 2 3','east-conjecture':'4 5'}
VIEW_NAMES = {'plan':'全城研究平面','aerial':'全城研究鸟瞰','palace':'宫城道路与水系放大图'}
INHERITED = '继承来源图'
PRIOR = '前版复原模型'
NEW = '本期候选模型'
LOCAL = '独立图框'


def text(value):
    if isinstance(value, list):
        return '、'.join(text(x) for x in value)
    if isinstance(value, dict):
        return '　'.join(text(v) for v in value.values() if v is not None)
    return str(value) if value is not None else ''


def endpoint(value):
    if isinstance(value, dict):
        return '　'.join(text(value[k]) for k in ('id','type','note') if value.get(k))
    return text(value)


def local_marks(finding):
    geo=finding.get('geometry') or {}
    marks=list(geo.get('paths') or [])
    for index,marker in enumerate(geo.get('markers', []),1):
        marks.append(dict(id=f"{finding['id']}-M{index}",name=marker['name'],
                          points=[marker['xy']],role='来源图点状标记'))
    window=geo.get('label_window_xyxy_px')
    if window:
        x0,y0,x1,y1=window
        marks.append(dict(id=f"{finding['id']}-LABEL", name=finding['title']+'（原图题签）',
                          points=[[(x0+x1)/2,(y0+y1)/2]],role='题签框的中心。此点用于在作者图中找到文字。'))
    return marks


def assemble(data, r24, previous):
    rows = {}
    frames = {}

    def add(row, group):
        key = row['id']
        if key in rows:
            raise ValueError('Duplicate segment ID in R25 map reader: '+key)
        rows[key]=row
        if group and row['raw']:
            frame_id=group['id']
            frames.setdefault(frame_id,dict(**group,rows=[]))['rows'].append(key)

    for seg in previous['segments']:
        if not seg.get('points'):
            continue
        source=previous['sources'][seg['source_id']]
        fid=seg['frame_id']
        frame=previous['frames'].get(fid,{})
        coords=seg['raw_points']
        add(dict(id=seg['id'],name=seg['name'],domain='water' if 'DITCH' in seg['feature_id'] else 'road',
                 stage=INHERITED, frame=fid, raw=coords,world=seg['points'],records=seg.get('record_ids',[]),
                 period=text(seg['period']), limits=text(seg.get('limits') or seg.get('entity_scope')),
                 start=endpoint(seg['start']),end=endpoint(seg['end']), role=seg.get('kind','来源图笔段'),
                 url=source['url'],locator=source['locator'],source=source['title'],
                 connections=[' '.join(text(c.get(key)) for key in ('status','relation','target')) for c in seg.get('connections',[])]),
            dict(id=fid,title=source['title'],locator=source['locator'],axes=text(frame.get('unit') or frame.get('origin') or '来源图原单位'),
                 url=source['url'],sha256=source.get('sha256')))

    model_pairs=[(r24['regional'],PRIOR),(r24['southern_model'],PRIOR)]
    model_pairs.extend((m,NEW) for m in data['models'])
    for model,stage in model_pairs:
        src,frame=model['source'],model['frame']
        for seg in model['segments']:
            fid=seg.get('frame_id') or frame['id']
            add(dict(id=seg['id'],name=seg['name'],domain=seg.get('domain','road'),
                     stage=stage, evidence_class=seg.get('evidence_class'), frame=fid,raw=seg['points'],world=seg['world_points'],records=seg.get('record_ids',[]),
                     role=text(seg.get('role') or model['fit'].get('grade') or '研究图候选位置'),
                     period=text(seg.get('period')),limits=text(seg.get('limit') or seg.get('limits') or model['fit'].get('extrapolation')),
                     start=endpoint(seg.get('start')),end=endpoint(seg.get('end')),
                     source=src['title'],url=src['url'],locator=text(src['locator']),connections=[text(seg.get('connection_status') or '仅标原图读点；与其他对象的同期接续须另证。')]),
                dict(id=fid,title=src['title'],locator=text(src['locator']),axes=text(frame.get('origin') or '原图坐标'),
                     url=src['url'],sha256=src.get('image_sha256') or src.get('pdf_sha256')))
    for f in data['findings']:
        geo=f.get('geometry') or {}
        fid=geo.get('frame','')
        paths=local_marks(f)
        src=f.get('source_title') or f.get('source') or f['title']
        frame=dict(id=fid,title=text(geo.get('title') or geo.get('locator') or f['locator'].split('。')[0]),locator=text(f['locator']),
                   axes=text(geo.get('axes') or geo.get('coordinate_system') or '来源图原坐标'),url=f.get('figure_url') or geo.get('image_url') or f['source_url'],
                   sha256=geo.get('sha256') or geo.get('frame_image_sha256') or f.get('image_sha256'))
        if not paths:
            add(dict(id=f['id'],name=f['title'],domain='local',stage=LOCAL,raw=[],world=[],frame='',
                     records=f['record_ids'],period=text(f['period']),role=text(f['conclusion']),limits=text(f['limits']),
                     start=endpoint(f.get('start')) or '未定位',end=endpoint(f.get('end')) or '未定位',
                     source=text(src),locator=text(f['locator']),url=f['source_url'],connections=[text(f.get('connection_status') or f['conclusion'])]),None)
            continue
        for i,p in enumerate(paths):
            sid=p.get('id') or f"{f['id']}-{i+1}"
            if sid in rows:
                sid=f["id"]+'/'+sid
            coords=p['points'];assert coords
            add(dict(id=sid,name=text(p.get('name') or f['title']),domain='local',stage=LOCAL,raw=coords,world=[],
                     frame=fid,records=p.get('record_ids',f['record_ids']),period=text(p.get('period') or f['period']),role=text(p.get('role') or f['conclusion']),
                     limits=text(f['limits']),start=endpoint(p.get('start') or f.get('start')) or '本次读图首点',
                     end=endpoint(p.get('end') or f.get('end')) or ('同一读点' if len(coords)==1 else '本次读图末点'),
                     source=text(src),locator=text(f['locator']),url=f['source_url'],finding=f['id'],connections=[text(p.get('connection_status') or f.get('connection_status') or '仅在此资料图框内可查；同期接口见定位与分期限制。')]),frame)
    for number,group in enumerate(frames.values(),1):
        # Stable name within this release, independent from user-facing, potentially Unicode frame IDs.
        group['file']=f"frames/frame-{number:03}.svg"
    return rows,frames


def style_for(row):
    if not row['world']:
        return 'local'
    if row.get('evidence_class')=='survey_compilation': return 'east-survey'
    if row.get('evidence_class')=='author_conjecture': return 'east-conjecture'
    phase={NEW:'new',PRIOR:'candidate',INHERITED:'old'}[row['stage']]
    return phase+'-'+('water' if row['domain']=='water' else 'road')


def ink(row, points, mode):
    sid=row['id']; x,y=points[0]
    name=escape(sid+' '+row['name'])
    href='../'*(1+(mode=='source'))+PAGE+'#'+urlencode({'view':mode,'segment':sid})
    out=[f'<a data-segment="{escape(sid,quote=True)}" tabindex="0" href="{escape(href,quote=True)}" aria-label="{name}"><title>{name}</title>']
    style=style_for(row); color=COLORS[style]
    if len(points)==1:
        out.append(f'<circle cx="{x:.2f}" cy="{y:.2f}" r="9" fill="transparent"/><circle class="ink" cx="{x:.2f}" cy="{y:.2f}" r="4" fill="{color}" stroke="{color}"/>')
    else:
        pts=point_string(points)
        dash=DASHES.get(style,'')
        out.append(f'<polyline points="{pts}" stroke="transparent" stroke-width="12" fill="none"/>')
        out.append(f'<polyline class="ink" points="{pts}" stroke="{color}" stroke-width="{3 if row["stage"]==NEW else 2.2}" stroke-dasharray="{dash or "none"}" stroke-linecap="round" stroke-linejoin="round" fill="none"/>')
        if mode=='source':
            for p in [points[0],points[-1]]:
                out.append(f'<circle cx="{p[0]:.2f}" cy="{p[1]:.2f}" r="2.5" fill="#fff" stroke="{color}" stroke-width="1.4"/>')
    out.append('</a>')
    return ''.join(out)


def safe_window(box):
    return padded(box,max(1, .05*max(box[2]-box[0],box[3]-box[1])))


def svg_start(title,height=700):
    return [f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1080 {height}" width="1080" height="{height}" role="group" aria-label="{escape(title,quote=True)}" font-family="Noto Sans CJK SC, sans-serif">',
            '<title>'+escape(title)+'</title><style>a:hover .ink,a:focus .ink,a.selected .ink{stroke:#bf2165;stroke-width:5}</style>',
            f'<rect width="1080" height="{height}" fill="#faf9f1"/>',label(28,40,title,25,'#223b34','font-weight="bold"')]


def city_plates(rows):
    geom={r['id']:r for r in rows.values() if r['world']}
    feats={v['id']:v for v in load('research/homepage-plan-r18/plan.json')['features']}
    wall=feats['geo-palace-walls']
    city=padded(bounds(pt for r in geom.values() for pt in r['world']),380)
    palace=padded(bounds(pt for line in source_lines(wall) for pt in line),140)
    camera=load('research/roads-water-r21/camera.json')
    meshes={v['id']:v for v in load('research/city-panorama-r20/scene.json')['surface_meshes']}
    order=next(v['drawn_mesh_ids'] for v in camera['views'] if v['id']=='city')
    plates={}
    gate_labels=[('geo-daxia-gate','大夏门'),('geo-jianchun-gate','建春门'),('geo-ximing-gate','西明门'),('geo-changhe-palace-gate','宫阊阖门')]
    for mode,title in VIEW_NAMES.items():
        box=palace if mode=='palace' else city
        matrix=camera['raw_projection_matrix'] if mode=='aerial' else [[1,0,0],[0,-1,0]]
        v=Viewport(matrix,box,(38,86,1004,480))
        e=svg_start(title)
        e.extend([label(30,66,'516—528 年目标时层　｜　点选路段或水段查证据',15),
                  f'<defs><clipPath id="clip-{mode}"><rect x="30" y="78" width="1020" height="500"/></clipPath></defs>',
                  f'<g clip-path="url(#clip-{mode})">',context_paths(feats,v,('geo-outer-city-related-remains',*INNER_WALLS))])
        if mode=='aerial':
            e.append(mass_reference(meshes,order,v))
        annotations=[]
        occupied=[]
        for r in geom.values():
            coords=r['world']
            if mode=='palace':
                l,b,rr,t=bounds(coords)
                if l>box[2] or rr<box[0] or b>box[3] or t<box[1]:
                    continue
            pts=[v.project(p) for p in coords]
            e.append(ink(r,pts,mode))
            if r['stage']==NEW:
                width=max(26,len(r['id'])*6.8)
                for fraction in (.5,.2,.8):
                    ax,ay=length_anchor(pts,fraction) if len(pts)>1 else pts[0]
                    x,y=ax+5,ay-6
                    if not (45<x<1020-width and 95<y<555):
                        continue
                    if any(x<t and a<x+width and y-13<u and b<y+2 for a,b,t,u in occupied):
                        continue
                    occupied.append((x,y-13,x+width,y+2))
                    annotations.append(label(x,y,r['id'],11,COLORS[style_for(r)],
                        'pointer-events="none" paint-order="stroke" stroke="#faf9f1" stroke-width="3"'))
                    break
        e.extend(annotations)
        for key,name in gate_labels:
            x,y=v.project(feats[key]['geometry']['coordinates'])
            if 38<=x<=1025 and 95<=y<=550:
                e.append(label(x+5,y-4,name,12,'#38443a','paint-order="stroke" stroke="#faf9f1" stroke-width="3" pointer-events="none"'))
        e.extend(['</g>',north(v,1000,120)])
        e += [label(30,604,'原有来源线',14,'#3a5148'), label(192,604,'前版候选：道路／水系',14,'#805c38'),
              label(488,604,'本期候选：道路／水系',14,'#943f56'),label(746,604,'城东北道调查汇编／南道推测',14,'#216661')]
        for x,style in [(32,'old-road'),(91,'old-water'),(194,'candidate-road'),(260,'candidate-water'),(490,'new-road'),(556,'new-water'),(748,'east-survey'),(816,'east-conjecture')]:
            e.append(f'<path d="M{x} 620h48" stroke="{COLORS[style]}" stroke-width="3.5" stroke-dasharray="{DASHES.get(style,"none")}"/>')
        e.extend([label(30,657,'线段保留原图断笔。独立图框的局部发现见「来源分图」，图面交叉的年代与接续须另核。',16),
                  '</svg>'])
        plates[mode+'.svg']=''.join(e).encode()
    return plates


def frame_plate(group,rows):
    subset=[rows[k] for k in group['rows']]
    n=len(subset)
    height=max(560,140+22*n)
    compact_title=group['title'] if len(group['title'])<44 else group['title'][:41]+'…'
    e=svg_start(compact_title,height)
    e.append(label(28,69,'独立来源坐标　｜　空心圆为读图端点　｜　序号对应右侧段表',15))
    box=safe_window(bounds(p for r in subset for p in r['raw']))
    v=Viewport([[1,0,0],[0,1,0]],box,(30,90,642,height-150))
    placed=[]
    for i,r in enumerate(subset,1):
        pts=[v.project(p) for p in r['raw']]
        e.append(ink(r,pts,'source'))
        x,y=length_anchor(pts,.47) if len(pts)>1 else pts[0]
        if all((x-a)**2+(y-b)**2>290 for a,b in placed):
            e.append(label(x+4,y-3,i,12,'#5b2948','paint-order="stroke" stroke="#faf9f1" stroke-width="2" pointer-events="none"'))
            placed.append((x,y))
        title=r['name'][:15]+'…' if len(r['name'])>16 else r['name']
        key=escape(r['id'],quote=True)
        href='../../'+PAGE+'#'+urlencode(dict(view='source',segment=r['id']))
        e.append('<a href="'+escape(href,quote=True)+'" data-segment="'+key+'"><title>'+escape(r['id']+' '+r['name'])+'</title>'+label(702,102+22*(i-1),f'{i:02}　{r["id"]}　{title}',12,'#3d4e43')+'</a>')
    e.append(label(28,height-20,'坐标只适用于本图框。完整页图定位、资料入口与各笔端点见专题及随附数据。',14))
    e.append('</svg>')
    return ''.join(e).encode()


def render(data,r24,previous):
    rows,frames=assemble(data,r24,previous)
    plates=city_plates(rows)
    for group in frames.values():
        plates[group['file']]=frame_plate(group,rows)
    # Standalone HTML also runs from the offline zip. Embed the geometry and metadata,
    # keeping external citations as links, not network dependencies.
    template=(ROOT/'research/roads-water-r25/reader.html').read_text()
    def safe_json(obj):
        return json.dumps(obj,ensure_ascii=False,separators=(',',':')).replace('<','\\u003c')
    maps={k[:-4]:plates[k].decode() for k in ('plan.svg','aerial.svg','palace.svg')}
    fs={k:{**g,'svg':plates[g['file']].decode()} for k,g in frames.items()}
    records={}
    for r in r24['records']:
        item={k:text(r.get(k)) for k in ('id','name','period','start','end','source','segment','limits')}
        item['relations']=[{k:text(e.get(k)) for k in ('from','to','kind','basis','locator','source','source_url','period','limit')}
                           for e in r['relations']]
        records[r['id']]=item
    vars={'@@DATA@@':safe_json({'rows':rows,'frames':fs,'maps':maps,'records':records}),
          '@@VERSION@@':escape(data['version']),
          '@@READING@@':f"原缺 76 项道路中，{data['counts']['candidate_road_records']} 项已有全城图上的候选线段。31 项水系中，13 项为河渠壕沟，另有 16 项池泉陂、2 项水工。按全程、两端和盛时使用同时核实，本期新完成 0 项。" }
    for field,value in vars.items():
        template=template.replace(field,value)
    return template.encode(),plates
