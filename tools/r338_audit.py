"""Independent graphic tests. Coordinates and topology are never promoted to field data."""
from collections import Counter, defaultdict
from itertools import combinations
from math import dist
from statistics import median
from r33_model import at

def edges(line):
    return zip(line,line[1:])

def orient(a,b,p):
    return (b[0]-a[0])*(p[1]-a[1])-(b[1]-a[1])*(p[0]-a[0])

def on(a,b,p):
    return abs(orient(a,b,p))<1e-8 and all(min(x,y)<=v<=max(x,y) for x,y,v in zip(a,b,p))

def crossing(a,b,c,d):
    if any(max(min(a[i],b[i]),min(c[i],d[i]))>min(max(a[i],b[i]),max(c[i],d[i])) for i in (0,1)):return
    u,v,w,x=orient(a,b,c),orient(a,b,d),orient(c,d,a),orient(c,d,b)
    if u*v<0 and w*x<0:
        t=u/(u-v)
        return ('交叉', [c[i]+t*(d[i]-c[i]) for i in (0,1)])
    pts={tuple(p) for p in (a,b,c,d) if on(a,b,p) and on(c,d,p)}
    if pts:return ('端部接触' if len(pts)==1 else '共线重叠',list(min(pts)))

def locate(p,ring):
    flag=False
    for a,b in edges(ring):
        if on(a,b,p):return 0
        if (a[1]>p[1])!=(b[1]>p[1]) and ((orient(a,b,p)>0)==(b[1]>a[1])):flag=not flag
    return 1 if flag else -1

def hits(line,ring):
    if any(locate(p,ring)>0 for p in line):return '入内'
    result=''
    for a,b in edges(line):
        for c,d in edges(ring):
            hit=crossing(a,b,c,d)
            if hit:
                if hit[0]=='交叉':return '入内'
                result='触边'
    return result

def polygons(d):
    areas=[]; pairs=[]; incursions=[]
    rings={k:q['geometry']['coordinates'][0] for k,q in d['features'].items() if q['geometry']['type']=='Polygon'}
    def site(k):
        if 'TOWER-' in k:return '永宁寺塔'
        if 'changhe-gate-' in k:return '阊阖门'
        return d['features'][k]['label']
    for k,ring in rings.items():
        assert ring[0]==ring[-1] and len(d['features'][k]['geometry']['coordinates'])==1
        area=abs(sum(orient(ring[0],a,b) for a,b in edges(ring)))/2
        shape=d['features'][k]
        areas.append(dict(id=k,name=shape['label'],site=site(k),area=round(area,2),frame=shape['source_frame_id'],
                     kind='尺度参照' if shape['layer']=='scale' else '图源轮廓',period=shape['period']))
        for q,row in d['segments'].items():
            if len(row['world'])<2:continue
            hit=hits(row['world'],ring)
            if hit:incursions.append(dict(a=k,b=q,kind=hit,domain=row['domain'],frame=row['frame'],
                note='道与门的叠图，须分读构件和通路。' if 'gate' in k.lower() or 'jianchun' in k else '跨图或异期叠压待核，不切削原图。'))
        for q,row in d['catalog'].items():
            p=row['label_xy']
            if row['placement_group']=='candidate' and p and locate(p,ring)>=0:
                incursions.append(dict(a=k,b=q,kind='签入面',domain='label',frame='仅排字',note='复查文字中心，无建筑占地含义。'))
    for (a,first),(b,second) in combinations(rings.items(),2):
        h1,h2=hits(first,second),hits(second,first)
        hit='重叠' if '入内' in (h1,h2) else '触边' if h1 or h2 else '分离'
        note='无图面接触' if hit=='分离' else '同组构件，面积不累加' if site(a)==site(b) else '异组相交待复核'
        pairs.append(dict(a=a,b=b,kind=hit,note=note))
    return areas,pairs,incursions

def network(d):
    # Group only finite strokes with a shared provenance. No snapping even across very small gaps.
    s=d['segments']; tests=Counter(); contacts=[]; chains={}
    for k,q in s.items():
        if q['domain']=='road' and len(q['world'])>1:chains[k]=k
    def root(k):
        while chains[k]!=k:k=chains[k]
        return k
    for (k,a),(l,b) in combinations(s.items(),2):
        if a['frame']!=b['frame'] or min(len(a['world']),len(b['world']))<2:continue
        if 'road' not in (a['domain'],b['domain']):continue
        key='路水' if 'water' in (a['domain'],b['domain']) else '路路'
        tests[key]+=1
        pts={}
        for x,y in edges(a['world']):
            for u,v in edges(b['world']):
                hit=crossing(x,y,u,v)
                if hit:pts[tuple(round(w,5) for w in hit[1])]=hit[0]
        if not pts:continue
        if key=='路路':chains[root(l)]=root(k)
        for p,kind in sorted(pts.items()):
            contacts.append(dict(id=f'C{len(contacts)+1:03}',a=k,b=l,frame=a['frame'],pair=key,kind=kind,point=list(p)))
    parts=defaultdict(list)
    for k in chains:parts[root(k)].append(k)
    components=[dict(id=f'L{i:03}',frame=s[k]['frame'],lines=lines,count=len(lines)) for i,(k,lines) in enumerate(parts.items(),1)]
    return dict(tests=dict(tests),contacts=contacts,components=components)

def newer_gaps(d):
    out=[]
    def add(name,a,b):
        start,end=d['segments'][a]['world'][-1],d['segments'][b]['world'][0]
        assert d['segments'][a]['frame']==d['segments'][b]['frame'] and start!=end
        out.append(dict(id='D%02d'%(20+len(out)),label=name,road='',one=a,two=b,points=[start,end],
                  status='同图分笔',note='按原图笔序比较前笔末端与后笔首端。读图空白不用于推定失路长度或桥位。'))
    for title,a,b in [('大夏门外北路','LR05a','LR05b'),('广莫门外北路','LR06a','LR06b'),('建春门外东郭','LR07a','LR07b'),
                      ('马市石桥北路口','TX26-T10-N','TX26-T10-B'),('东石桥南北两笔','TX26-T10-B','TX26-T22')]:
        add(title,a,b)
    return out

def terrain(samples,meta):
    # Independent N-S columns in the published UTM grid. Never map these to the city frame.
    assert samples['step_pixels']==6 and meta['ancient_registered_nodes']==0
    bands=[]
    for col in (120,150,180):
        pts=[]
        for row in range(45,166):
            value=samples['elevation_m'][row][col]
            point=samples['lonlat'][row][col]
            assert value is not None and point and (not pts or point[1]<pts[-1]['lat'])
            pts.append(dict(row=row,col=col,lon=point[0],lat=point[1],height=value,km=round((row-45)*.18,2)))
        bands.append(dict(id='UTM'+str(col),points=pts,north=round(median(q['height'] for q in pts[:30]),1),
                          south=round(median(q['height'] for q in pts[-30:]),1)))
    return dict(profiles=bands,notice=meta['source_notice'],grid=meta['analysis_crs'],source=meta['sources']['cop30.tif'])

def side(s,keys,p,side):
    axis=int(side in '东西')
    if p is None:return '无签'
    value=at(s,keys,p[axis],axis)
    if value is None:return '无唯一笔'
    diff=p[1-axis]-value
    return ('东' if axis else '北') if diff>0 else ('西' if axis else '南') if diff<0 else '线上'

def compare(d,checks):
    cat=d['catalog'];s=d['segments'];out=[]
    for side_name,keys,ids,note in checks:
        for k in ids.split():
            row=cat[k]
            for road in keys.split('|'):
                out.append(dict(id=k,road=road,side=side_name,prior=side(s,road,row['original'],side_name),
                           now=side(s,road,row['label_xy'],side_name),note=note))
    return out

def relationships(d,plan):
    cat=d['catalog'];s=d['segments'];rows=[]
    old={x['id']:x for x in d['relations']}
    direct=dict(north_of='北',east_of='东',south_of='南',west_of='西')
    for r in plan['constraints']:
        a,b=r['from_entity_ids'],r['to_entity_ids']
        if r['id'] in old:
            rows.append({**old[r['id']],'method':'内城前册'});continue
        t=r['type'];method='按文献保留';state='关系记录'
        if t in direct:
            axis=int(t in ('north_of','south_of'))
            state='留待对读';method='缺独立位置或只存组序'
            first=cat[a[0]] if a else {};second=cat[b[0]] if b else {}
            x=first.get('label_xy');y=second.get('label_xy')
            if x and y:
                method='两签单轴'
                state='方向相符' if (x[axis]-y[axis])*(1 if t in ('north_of','east_of') else -1)>0 else '有分歧'
            elif x and second.get('carrier'):
                test=next((u for u in d['district_sides'] if u['id']==a[0] and u['road']==second['carrier'] and u['side']==direct[t]),None)
                if test:
                    method=test['road']
                    if test['now']!='无唯一笔':state='方向相符' if test['now']==test['side'] else '有分歧'
        rows.append(dict(id=r['id'],a=a,b=b,kind=t,label=r['label'],status=state,origin=r['status'],
                     refs=[x['id'] for x in r['source_refs']],method=method))
    return rows

