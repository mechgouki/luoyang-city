"""Recompute project-space measurements independently of the illustration."""
from collections import Counter
from itertools import combinations
from math import atan2, cos, degrees, dist, hypot, sin
from pathlib import Path
from hashlib import sha256
import json

SRC = Path(__file__).resolve().parents[1]/'research'/'explore-r44'
SCENE = 'edd7faf2b992bb5b001acb6159da9246603d20debf8fd58d1fb52cd718b72e03'


def paper(m, xyz):
    v = [*xyz[:2], 1, xyz[2] if len(xyz) > 2 else 0]
    u, w, q = (sum(a*b for a,b in zip(row,v)) for row in m['H'])
    assert q > 0
    return [u/q/4096, w/q/2304]


def rect(x,y,w,d,angle=0):
    assert w>0 and d>0
    return [(x+cos(angle)*u-sin(angle)*v, y+sin(angle)*u+cos(angle)*v)
            for u,v in [(-w/2,-d/2),(w/2,-d/2),(w/2,d/2),(-w/2,d/2)]]


def edges(poly):
    return list(zip(poly,poly[1:]+poly[:1]))


def point_segment(p, a, b):
    x,y = b[0]-a[0],b[1]-a[1]
    q = max(0,min(1,((p[0]-a[0])*x+(p[1]-a[1])*y)/(x*x+y*y)))
    return hypot(p[0]-a[0]-q*x,p[1]-a[1]-q*y)


def offset(a,b,early=False):
    """Positive Euclidean edge gap, or negative minimum separating translation."""
    sep = -float('inf')
    for poly in (a,b):
        for (x,y),(u,v) in edges(poly)[:2]:
            dx,dy = v-y,x-u
            p = [i*dx+j*dy for i,j in a]
            q = [i*dx+j*dy for i,j in b]
            sep = max(sep, max(min(p)-max(q),min(q)-max(p))/hypot(dx,dy))
            if early and sep > 0: return sep
    if sep<=0: return sep
    return min(point_segment(p,u,v) for q,r in [(a,b),(b,a)] for p in q for u,v in edges(r))


def blocks(m):
    for i,c in enumerate(m['courts'],1):
        yield f'C{i:02}',c['id'],[c['x'],c['y'],c['w'],c['d'],0]
    for i,box in enumerate(m['markets']):
        yield f'M0{i+1}',('大市','小市')[i],[*box,0]
    for k,(name,x,y,w,d,*_) in m['temples'].items():
        a = 0
        if k=='T01':
            east,north = m['anchors']['r11-yongning-YN11-BUDDHA-HALL']
            a = -atan2(east-x,north-y)
            x -= 29.5*sin(a)
            y += 29.5*cos(a)
        yield k,name,[x,y,w,d,a]


def segments(m):
    for i,(pts,w,kind) in enumerate(m['streets']):
        yield f'街{i+1:02}',pts,w
    yield from m['waters']
    for k in ('inner','fort','palace'):
        yield k,m[k],17.5 if k=='inner' else 8


def calculate(m):
    plots = []
    for k,name,box in blocks(m):
        polygon = rect(*box)
        plots.append(dict(id=k,name=name,kind='寺院' if k[0]=='T' else '市' if k[0]=='M' else
                          name.split(' · ')[0],box=box,poly=polygon))
    pairs,hit = [],[]
    for a,b in combinations(plots,2):
        d=offset(a['poly'],b['poly'])
        pairs.append([a['id'],b['id'],round(d,4)])
    pairs.sort(key=lambda t:t[-1])
    for p in plots:
        x,y,w,d,r = p['box']
        p['near'],p['gap'] = next((b if a==p['id'] else a,q) for a,b,q in pairs if p['id'] in (a,b))
        p['poly']=[[round(x,4),round(y,4)] for x,y in p['poly']]
    count=0
    for name,points,width in segments(m):
        for i,(a,b) in enumerate(zip(points,points[1:]),1):
            if dist(a,b) < 1e-6:continue
            count+=1
            x,y=(a[0]+b[0])/2,(a[1]+b[1])/2
            bound=rect(x,y,dist(a,b),width,atan2(b[1]-a[1],b[0]-a[0]))
            for p in plots:
                d=offset(bound,p['poly'],True)
                if d < -.005:hit.append([p['id'],name,i,round(-d,3)])
    anchors=m['anchors'];controls=m['controls']
    for edge,k in [('bank','bridge-N'),('south','bridge-S')]:
        assert anchors[k] in m[edge]
    names=['永桥南端','永桥北端','宣阳门','阊阖门','二号宫门','三号宫门','太极殿']
    legs=[[a,b,round(dist(controls[a][:2],controls[b][:2]),4)] for a,b in zip(names,names[1:])]
    legacy=anchors['geo-taiji-hall-reference']
    camera=json.loads((SRC/'reference.json').read_bytes())
    errors={n:round(dist(paper(m,pt),camera['points'][n])*1000000,5) for n,pt in controls.items()}
    assert max(errors.values()) < 0.1
    return dict(plots=plots,pairs=pairs,hits=hit,columns=count,legs=legs,controls=controls,
                counts=dict(Counter(t['kind'] for t in plots)),anchors=anchors,legacy=legacy,
                shift=round(dist(legacy,controls['太极殿'][:2]),3),camera=camera,errors=errors,
                oldDistance=round(dist(legacy,[0,0]),3))


def measure():
    raw=(SRC/'scene.json').read_bytes()
    assert sha256(raw).hexdigest()==SCENE
    return calculate(json.loads(raw))


if __name__=='__main__':
    q=measure()
    print(q['counts'],q['legs'],len(q['pairs']),q['pairs'][:6],q['shift'],q['columns'],len(q['hits']),q['hits'][:24],q['errors'])
