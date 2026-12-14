"""R35.6. Project every ground point through the published south-to-north registration.
Run with path to R35.1 QGIS.zip and a directory for the eleven SVG plates.
Street marks never replace or reconnect surveyed catalogue geometry.
"""
from zipfile import ZipFile
from pathlib import Path
from random import Random
from math import sqrt,hypot,cos,sin,pi,floor
import sys,json,hashlib,re
from collections import defaultdict,Counter
import numpy as np
from scipy.ndimage import distance_transform_edt
from matplotlib.path import Path as Outline
import monuments,houses,trees,water
src=Path(sys.argv[1]);out=Path(sys.argv[2])
out.mkdir(exist_ok=True,parents=True)
rng=Random(3569172);R=rng.random;U=rng.uniform;C=rng.choice;I=rng.randint
with ZipFile(src) as z:
    d=json.loads(z.read('rebuild/inputs/plan.json'))
    r32=json.loads(z.read('rebuild/inputs/land.json'))
    camera=json.loads(z.read('frame.json'))['camera']
S=d['segments'];F=d['features']
def geom(k):return F[k]['geometry']['coordinates']
def way(k):return S[k]['world']
W,H=15360,8640
def sizes(x,y):
    return camera['k']*7.5/(1+camera['q']*(y-camera['y0']))
def P(x,y):
    X=x-camera['x0']
    Y=y-camera['y0']
    g=1+camera['q']*Y
    u=camera['u0']+(camera['k']*X+camera['shear']*Y)/g
    v=camera['v0']-camera['t']*Y/g
    return ((u-760)*7.5+7680,(v-443)*7.5+3570)
def pix(x,y):return '%.2f %.2f'%(x,y)
def D(p):return 'M'+' '.join(pix(*z) for z in p)
def G(p):return [P(*z) for z in p]
def poly(p,c,op=1):return '<path d="'+D(p)+'Z" fill="'+c+'"'+(' fill-opacity="%.3f"'%op if op!=1 else '')+'/>'
def line(p,c,w,op=1,attr=''):
    return '<path d="'+D(p)+'" fill="none" stroke="'+c+'" stroke-width="%.2f"'%w+(' stroke-opacity="%.3f"'%op if op!=1 else '')+attr+'/>'
def ellipse(x,y,w,h,c,op):return f'<ellipse cx="{x:.2f}" cy="{y:.2f}" rx="{w:.2f}" ry="{h:.2f}" fill="{c}" fill-opacity="{op:.2f}"/>'
def rect(x,y,w,h,c):return f'<rect x="{x}" y="{y}" width="{w}" height="{h}" fill="{c}"/>'
def grad(id,cols):
    return '<linearGradient id="'+id+'" x1="0" x2="0" y1="0" y2="1">'+''.join(f'<stop offset="{k}" stop-color="{c}" stop-opacity="{alpha}"/>'for k,c,alpha in cols)+'</linearGradient>'
def fmt(n):return ('%.1f'%n).rstrip('0').rstrip('.')
def center(k):
    pts=geom(k)
    if isinstance(pts[0],(int,float)):return tuple(pts)
    if isinstance(pts[0][0],list):
        pts=pts[0]
        if pts[-1]==pts[0]:pts=pts[:-1]
        return tuple(map(float,np.mean(pts,axis=0)))
    return tuple((min(q)+max(q))/2 for q in zip(*pts))
order=[]
stats=Counter()
def emit(name,layer,stuff,defs=''):
    order.append([name,layer])
    f=out/(name+'.svg')
    with f.open('w',encoding='utf8') as fp:
        fp.write('<svg xmlns="http://www.w3.org/2000/svg" xmlns:xlink="http://www.w3.org/1999/xlink" width="15360" height="8640" viewBox="0 0 15360 8640"><defs>'+defs+'</defs><g id="'+name+'" stroke-linejoin="round">')
        for i in stuff:fp.write(i+'\n')
        fp.write('</g></svg>\n')
    print(name,layer,len(stuff),round(f.stat().st_size/1e6,1),'MB',flush=True)
# All colour choices in the next passages are interpretive.
def blend(c,d,t):
    return '#'+''.join(f'{min(255,max(0,round(int(c[i:i+2],16)*(1-t)+int(d[i:i+2],16)*t))):02x}'for i in [1,3,5])
tiny=trees.small_defs()
# Surface. All farmland and the distant horizon are interpretive pigment only.
sky=grad('sky',[(0,'#92acbc',1),(.28,'#d1d5ca',1),(.41,'#ffefd2',1),(1,'#f1e9d7',1)])
land=grad('land',[(0,'#a3a975',1),(.55,'#b0ad70',1),(1,'#a7a353',1)])
ground=[rect(0,0,W,H,'url(#land)')]
crops=['#b79850','#b28e49','#758248','#9a9749','#78804d','#999e5b','#a68653','#839549','#ac9454','#b79360','#9b9055','#d2b577','#839248','#80834b','#bf9d52','#a39157','#b1a36a','#907d49','#788749','#99804e','#a89455','#cda757','#ac9157','#7f883f','#919450','#637945','#ae975d']
def plow(x,y):
    return P(x+93*sin(y/625+x/1220)+174*cos(y/1511-x/2450)+30*sin(y/255+x/443),y+102*sin(x/635+y/1800)+53*cos(x/400-y/530)+9*sin(x/163+y/238))
def mix(p,q,r):return (p[0]*(1-r)+q[0]*r,p[1]*(1-r)+q[1]*r)
y=-9590
while y<4450:
    h=U(49,183);x=-9400
    while x<9500:
        w=U(43,170)
        mid=plow(x+w*.5,y+h*.5)
        if -240<mid[0]<W+240 and 330<mid[1]<H+280:
            u,v,z,t=[plow(*q)for q in ((x,y),(x+w,y),(x+w,y+h),(x,y+h))]
            col=blend(C(crops),C(['#858c59','#776445','#ab9a6a']),U(.09,.34))
            ground.append(poly([u,v,z,t],col))
            ground.append(line([u,v,z],'#766739',U(1,4),.3))
            ground.append(line([mix(u,t,.04),mix(v,z,.04),mix(z,t,.025)],'#f7e3a2',U(.9,3),.50))
            n=I(9,35)
            if R()<.76:
                if R()<.37:u,v,z,t=v,z,t,u
                strokes=''.join('M%s %s'%(pix(*mix(u,v,j/n)),pix(*mix(t,z,j/n)))for j in range(1,n))
                ground.append(f'<path d="{strokes}" fill="none" stroke="{C(["#efe3a2","#5c652c"])}" stroke-width="{U(.4,2.1):.1f}" stroke-opacity=".23"/>')
        x+=w
    y+=h
ground.append(rect(0,0,W,628,'url(#sky)'))
# Stratified loess ridges. Keep them low and broad, and fade ridges with distance.
for n,(base,col) in enumerate([(162,'#94a9b6'),(225,'#7f98a6'),(300,'#698591'),(379,'#527481'),(469,'#536e66'),(556,'#5d744c')]):
    phi=U(0,6);ofs=U(0,6)
    def rim(x):
        return base+73*sin(x/1086+phi)+33*cos(x/324+ofs)+12*sin(x/73+ofs)+3*sin(x/21+phi)+2*sin(x/9+phi)
    edge=[(x,rim(x)+U(-2,2)) for x in range(-5,15370,5)]
    ground.append(poly(edge+[(15370,base+244),(0,base+244)],'url(#h'+str(n)+')'))
    sky+=grad('h'+str(n),[(0,col,.95),(.36,col,.9),(.72,blend(col,'#d2c393',.48),.64),(1,'#d2c393',0 if n==5 else .98)])
    for j in range(512):
        x=U(-30,15380);y=rim(x)+U(0,41)
        w=U(30,134);h=U(16,83)
        ground.append(poly([(x,y),(x-w*.3,y+h*.43),(x-w,y+h),(x+20,y+h*.6),(x+w*.5,y+h*.55)],C(['#f7dfac','#1f4945']),U(.015,.12)))
    if n>=3:
        for j in range(245):
            x=U(-50,W);y=rim(x)+U(5,68)
            for j in range(I(7,28)):
                xx=x+U(-74,74);yy=y+U(-7,7)
                ground.append(ellipse(xx,yy,U(4,17),U(2,8),'#233f31',U(.09,.29)))
emit('earth','wash',ground,sky+land);del ground
# World-space constraints, in plan units. Shape used solely for density.
edge=geom('geo-outer-city-related-remains')
urban=Outline([v for p in edge for v in p],closed=True)
parks=Outline([(300,-870),(1024,-902),(1036,-102),(965,583),(301,593),(300,-870)],closed=True)
temple=Outline([(1,-1698),(39,-1401),(265,-1426),(228,-1742),(1,-1698)],closed=True)
def protected(x,y):
    if 277<x<1060 and -900<y<596 and parks.contains_point((x,y)):return True
    if 249<x<848 and -1110<y<-750:return True
    if -10<x<275 and -1755<y<-1390 and temple.contains_point((x,y)):return True
    return False
def isgarden(x,y):return (1040<x<1980 and 25<y<898) or (322<x<970 and -170<y<485)
def bank(k):return way('S26-LUO-'+k)
def extend(ch):
    north=ch=='N';b1=bank(ch+'W');b2=bank(ch+'E')
    pts=[(-8800,-4450),(-6940,-3920),(-5644,-4200),(-5026,-4061)] if north else [(-8800,-5320),(-6925,-4820),(-5770,-5025),(-4918,-4901)]
    pts+=b1+b2
    pts+=[(5750,-5495),(6230,-5630),(7170,-5850),(8940,-5905)] if north else [(5800,-6180),(6320,-6280),(7100,-6585),(8940,-6565)]
    return pts
upper=extend('N');lower=extend('S')
yi=way('S26-YI-N')
def interp(seg):
    import bisect
    xs,ys=zip(*seg)
    def inside(x):
        j=min(len(xs)-1,max(1,bisect.bisect_left(xs,x)))
        return ys[j-1]+(ys[j]-ys[j-1])*(x-xs[j-1])/(xs[j]-xs[j-1])
    return inside
N=interp(upper);L=interp(lower);YI=interp(yi)
def dry(x,y,margin=0):
    return (y>N(x)+margin or y<L(x)-margin) and (not yi[0][0]<=x<=yi[-1][0] or y>YI(x)+margin)
WATER=water.data(d)
roads={k:v['world']for k,v in S.items()if (k.startswith('R0')or (k.startswith('LR') and k not in ['LR12','LR13','LR14','LR15','LR16','LR17'])or k in ['S26-XUAN-APP','S26-SIYI-APP','TX26-T16','TX26-T10-N','TX26-T10-B','TX26-T22','TX26-T23']or k.startswith('R26-O25-')) and len(v['world'])>1}
def roadw(k):
    if k.startswith('R01-'):return 83
    if k.startswith('R02-'):return 51
    if k.startswith('R0'):return 34
    if k.startswith('S26-'):return 53
    return 26 if k.startswith('LR') else 16
walls={'geo-inner-wall-aboveground':(21,18),'geo-inner-wall-underground':(18,14),'geo-palace-walls':(17,16),'geo-jinyong-bing-wall':(14,14)}
gw=[(k,p,w,h)for k,(w,h)in walls.items() for p in geom(k)]
gw.extend((k,geom(k),5,7)for k in F if k.startswith('r11-yongning-YN11-WALL-')or k.endswith('-link') and k.startswith('r11-changhe-'))
gw.extend(('geo-outer-city-related-remains',p,14,3) for p in edge)
# Soft guard masks sampled every 4 m. Rendering does not add connections between separate source strokes.
dx,dy=7500,8600
grid=np.ones((3420,3800),dtype=np.uint8)
def avoid(p,w):
    r=round(w/4)
    for s,t in zip(p,p[1:]):
        n=max(1,int(hypot(s[0]-t[0],s[1]-t[1])/3))
        for j in range(n+1):
            x,y=mix(s,t,j/n);i=int((x+dx)/4);m=int((y+dy)/4)
            grid[m-r:m+r+1,i-r:i+r+1]=0
for k,p in roads.items():avoid(p,roadw(k)*.51)
for k,p,w,h in gw:avoid(p,w*.56)
for item in WATER:
    if item['kind']!='luo_fill':avoid(item['points'],item['width']*.7+5)
anchors={}
def record(k,x,y,grade,why):
    anchors[k]=dict(world=[x,y],screen=list(P(x,y)),grade=grade,reason=why)
for k in F:
    if k.startswith('geo-') and F[k]['geometry']['type']=='Point':
        x,y=center(k);record(k,x,y,'A',F[k]['limits'][0]+' A 指承接图源，地上形制另属复原。');avoid([(x,y)]*2,34)
for a32 in r32['placements']:
    x,y=a32['x'],a32['y'];avoid([(x,y)]*2,a32['w']*.58)
for k in ['w_dashi','market_small']:
    x,y=center('r11-candidate-object-'+k);record(k,x,y,'C','文献方位候选，非市场边界。')
# Reserve the gap south of the axial road, without a geometric southern wall.
avoid([(474,-2490),(470,-2885)],49)
avoid([(462,-4331),(456,-4541)],43)
distance=distance_transform_edt(grid).astype('f')*4
del grid
def clear(x,y):
    i=round((x+dx)/4);j=round((y+dy)/4)
    return distance[j,i] if 0<=i<3800 and 0<=j<3420 else 175
print('constraints ready',flush=True)

# Light broken water, with open-edged wash across missing reaches.
rgrad=grad('river',[(0,'#92a39a',1),(.24,'#527a7f',1),(.43,'#426874',1),(.63,'#486d77',1),(1,'#79948d',1)])
surface=[];hydro=[];margins=[];drift=[]
shore=G(upper+lower[::-1])
surface.append(poly(shore,'url(#river)'))
# The painted foreshore drifts within a few metres of the control
# strokes, which remain available in the independent register.
for linepts,sgn,elev in [(upper,1,N),(lower,-1,L)]:
    fine=[]
    for i in range(-5700,6600,7):
        fine.append((i,elev(i)+U(-2,2)+1.2*sin(i/6)+3.1*cos(i/21)))
    for k,col,op in [(74,'#7c824a',.63),(44,'#9b8353',.67),(33,'#c6af7b',.94),(21,'#e3cb96',.92),(8,'#7b7556',.77)]:
        env=[(x,y+sgn*k*(.65+.28*sin(x/128)+.08*cos(x/25)+U(-.1,.17)))for x,y in fine]
        surface.append(poly(G(fine+env[::-1]),col,op))
    for k,col,op in [(85,'#abb58c',.14),(42,'#c3d4a2',.29),(22,'#c9c69c',.37)]:
        env=[(x,y-sgn*k*(.68+.26*cos(x/90)+U(-.09,.10)))for x,y in fine]
        surface.append(poly(G(fine+env[::-1]),col,op))
    surface.append(line(G(fine),'#f6ecc5',2,.60))
    for i in range(2300):
        x=U(-5250,5580);y=elev(x)+sgn*U(0,32)
        surface.append(ellipse(*P(x,y),U(1,9),U(.7,3),C(['#4a5832','#927b50','#e3d69c','#828143']),U(.24,.68)))
for j in range(250):
    t=U(.05,.95);x=U(-5900,5600);p=[]
    for i in range(I(2,17)):
        p.append(P(x,L(x)+(N(x)-L(x))*t+11*sin(x/98+t*32)));x+=53
    surface.append(line(p,C(['#ecf3de','#3a787d','#f2e3a4']),U(2,18),U(.02,.12)))
for j in range(14100):
    x=U(-5900,6030);y=U(L(x)+20,N(x)-20);X,Y=P(x,y)
    u=U(4,61)
    surface.append(line([(X,Y),(X+u*.29,Y+U(-.8,1)),(X+u,Y+U(-1.5,2))],C(['#f6f1cd','#cee2d7','#204c45']),U(.45,1.7),U(.12,.51)))
# Scoured shoals: only the pigment layer, never a measured island.
for cx,t,half,r0 in [(-2240,.61,133,18),(-2480,.68,51,8),(-186,.76,68,9),(963,.28,74,13),(1207,.22,49,6),(-3410,.33,95,10),(1745,.7,38,9)]:
    for frac,c,op in [(1.7,'#a8beab',.36),(1.1,'#eddfb7',.78),(.85,'#c2a777',.84),(.51,'#9c996c',.71)]:
        pts=[]
        for i in range(60):
            a=i*2*pi/60
            x=cx+cos(a)*half*frac
            y=L(x)+(N(x)-L(x))*t+r0*(sin(a)*frac+U(-.11,.12))
            pts.append(P(x,y))
        surface.append(poly(pts,c,op))
for k in ('LUO-FILL-W','LUO-FILL-E'):
    q=next(i for i in WATER if i['key']==k)
    surface.append(poly(G(q['points']),'#a9c5a6',.026))
# Only the known near edge of Yi, gently fading out of the picture.
yr=G(yi);surface.append(poly([(yr[0][0]-290,H+480)]+yr+[(yr[-1][0],H+900),(yr[0][0],H+900)],'url(#yiwash)'))
for j in range(530):
    x=U(-2270,3500);y=YI(x)-U(12,640);X,Y=P(x,y)
    surface.append(line([(X,Y),(X+U(4,60),Y+1)],'#c5dbb0',U(.7,2.1),U(.12,.46)))
rgrad+=grad('yiwash',[(0,'#87a78b',1),(.09,'#588785',1),(.56,'#537771',1),(1,'#4c7468',1)])
for w in WATER:
    if w['kind']=='luo_fill':continue
    p=G(w['points']);wid=w['width']*sizes(*w['points'][0])
    if w['kind'] in ('canal','moat','ditch'):
        hydro.append(line(p,'#725e38',wid*1.52,.84))
        hydro.append(line(p,'#d5c799',wid*1.34,.97))
        hydro.append(line(p,'#486f66',wid,1))
        hydro.append(line(p,'#84aca0',wid*.68,.95))
    else:hydro.append(line(p,'#687858',wid,.91))
# Roads use the drawing scale of their centres, shaded shoulders, open ends.
pavement=[]
for k,pts in roads.items():
    p=G(pts);A,B=p[0];Z,T=p[-1];sk=abs(Z-A)/max(1,hypot(Z-A,T-B))
    w=roadw(k)*sizes(*pts[len(pts)//2])*(1-.28*sk)
    pavement.append(line(p,'#a58e64',w*1.11,.84))
    pavement.append(line(p,'#c9b38a',w,.99))
    if w>15:
        pavement.append(line(p,'#e2ca9e',w*.6,.87))
        pavement.append(line(p,'#cfbb95',w*.33,.81))
    if k.startswith(('R01','S26-')):pavement.append(line(p,'#dcc497',w*.25,.92))
# Low retaining walls, their top edge lifted on paper. No hypothetical southern circuit.
rampart=[]
def wall(p,w,h,kind=''):
    out=[];x,y=p[0];q=sizes(x,y);w=w*q;h=h*q
    low=G(p)
    top=[(x,y-h)for x,y in low]
    if kind=='geo-outer-city-related-remains':
        for j,(x,y)in enumerate(low[:-1]):
            u,v=low[j+1]
            length=hypot(x-u,y-v)
            cuts=max(1,int(length/11))
            for k in range(cuts):
                if not dry(*mix(p[j],p[j+1],(k+.5)/cuts),23):continue
                xx,yy=mix((x,y),(u,v),k/cuts);rr,ss=mix((x,y),(u,v),(k+1)/cuts)
                out.append(line([(xx,yy),(rr,ss)],'#836d49',w*1.53,.75))
                out.append(line([(xx,yy-h),(rr,ss-h)],'#d9c08d',w*1.06,.95))
        return out
    for tx,ty in [low[0],low[-1]]:
        out.append(ellipse(tx-h*.47,ty-h*.13,w*.78,w*.41,'#4e4726',.23))
    out.append(line([(x-h*.74,y-h*.18)for x,y in low],'#2e3330',w*1.41,.52))
    out.append(line(low,'#856041',w*1.08,.99))
    out.append(poly(low+top[::-1],'#91683e'))
    out.append(line(top,'#785036',w*.97,1))
    out.append(line(top,'#e2c594',w*.76))
    out.append(line(top,'#bc9661',w*.4))
    out.append(line(top,'#efe0b9',w*.15,.95))
    if h>9:
        out.append(line([(x,y-h*.22)for x,y in low],'#695440',1.42,.8))
        out.append(line([(x,y-h*.18)for x,y in top],'#fff0c5',2,.92,' stroke-dasharray="4 2.3"'))
    return out
for k,p,w,h in gw:rampart.extend(wall(p,w,h,k))
# Courtyard footprints, layered fields, road dust, tiny roofs and trees.
ground=[]
# Neutral earth at the city centre. No field stripes beneath the palatial or ritual quarters.
ground.append(poly(G([(-372,885),(910,879),(1356,1202),(2050,1162),(2138,-957),(1989,-2560),(1902,-2715),(1161,-2672),(326,-2600),(-408,-2470),(-425,-1093),(-411,-72)]),'#b69971',.93))
guess=[];housing=[];plant=[];front=[];inferred=[];recorded=[];roofidx=0;treeidx=0
def shrub(x,y,h,zone='ward',back=False,smallonly=False):
    global treeidx
    X,Y=P(x,y);size=h*sizes(x,y)*(1.12 if zone in ('ward','villa','field') else 1.)
    if X<-45 or X>W+45 or Y<655 or Y>H+50:return
    treeidx+=1
    t=trees.small(X,Y,size,treeidx) if smallonly or (size<14 and zone not in ("pine","broad","herb","bamboo","reed","bank")) else trees.tree(X,Y,size,zone,treeidx)
    (plant if back else front).append((Y,t));stats['tree.'+zone]+=1
def roof(x,y,w,kind='common',target=None):
    global roofidx
    if target is None:target=housing
    X,Y=P(x,y)
    if X<-40 or X>W+40 or Y<821 or Y>H+60:return
    roofidx+=1
    t=monuments.landmark(kind,X,Y,w*sizes(x,y)) if kind in houses.LANDMARKS else houses.house(X,Y,w*sizes(x,y),kind,roofidx)
    target.append((Y,t));stats['roof.'+kind]+=1
def patch(x,y,w,h,col,op,angle=.025):
    return poly(G([(x+u+v*angle,y+v-u*angle)for u,v in ((-w,-h),(w,-h),(w,h),(-w,h))]),col,op)
def zone(x,y):
    if -2110<x<-1460 and -2770<y<-2282:return 'dashi'
    if 3970<x<4450 and -2180<y<-1750:return 'small'
    if 505<x<941 and -6000<y<-4620:return 'inn'
    if 20<x<430 and -6000<y<-5080:return 'ward'
    if -3320<x<-2210 and -1920<y<-960:return 'villa'
    if -360<x<1950 and -2140<y<885:return 'city'
    return 'ward'
def tile(x,y,w,h,z,fine):
    if protected(x,y) or isgarden(x,y) or not dry(x,y,35):return
    lim=clear(x,y)
    if lim<13:return
    w=min(w,lim*1.42);h=min(h,lim*1.42)
    if w<16 or h<17:return
    market=z in ('dashi','small')
    affluent=z in ('villa','inn')or (z=='city'and R()<.48)or R()<.06
    farm=z=='farm'
    col=C(['#caae79','#dabf8b','#c6ab78','#d6c28f','#bc9c67','#e3c794','#c7ae75','#d8b77c','#c4b181','#c1a268'])
    ground.append(patch(x,y,w*.488,h*.476,blend(col,'#827352',.19),U(.77,.98)))
    if not farm and R()<(.94 if affluent else .68):
        p=G([(x-w*.45,y-h*.43),(x-w*.46,y+h*.42),(x+w*.46,y+h*.4),(x+w*.45,y-h*.43),(x+w*.1,y-h*.43)])
        ground.append(line(p,'#775a3f',1.9,.68))
        ground.append(line([(i,j-1.5)for i,j in p],'#efe1b8',1.6,.92))
    if market:
        # Stalls oriented in both directions, with spare room inside for trading.
        for j in [-.255,.245]:
            if R()<.86:roof(x+w*j,y+h*U(.09,.33),w*U(.32,.46),'shop')
        if R()<.53:roof(x+w*U(-.13,.16),y-h*.22,w*U(.31,.59),C(['shop','shed','wing']))
        for n in range(I(2,6)):
            xx,yy=P(x+w*U(-.38,.37),y+h*U(-.38,.05))
            ground.append(ellipse(xx,yy,U(.9,2.5),1,C(['#a54c28','#ead3a6','#58412a','#964527']),.93))
    else:
        theta=R()
        name=('wealthy' if affluent else C(['common','common','common','common','shed','wing','common','common','granary' if farm else 'common']))
        mainw=min(w*U(.55,.80),h*.79,53 if affluent else 41)
        roof(x+w*U(-.087,.087),y+h*U(.10,.24),mainw,name)
        if theta<.38 or affluent:
            flag=C([-1,1])
            if w>=37:roof(x+w*.32*flag,y-h*.14,w*U(.16,.245),'wing')
            if w>=41 and ((affluent and R()<.53) or R()<.17):roof(x-w*.31*flag,y-h*.13,w*U(.17,.23),'wing')
        if theta>.7 or (affluent and R()<.72):
            roof(x+w*U(-.14,.12),y-h*U(.25,.34),w*U(.26,.5),C(['common','shed','shed','shop' if z=='city'else 'shed']))
    count=(I(3,7) if affluent else I(1,4) if not market else I(0,2))
    for j in range(count):
        u=x+w*C([-1,1])*U(.21,.46);v=y+h*U(-.39,.46)
        if clear(u,v)>4 and dry(u,v,8):
            shrub(u,v,U(12,26)if affluent else U(7,19),'villa'if affluent else 'field' if farm else 'ward',back=v>y or R()<.23)
    stats['yard.'+z]+=1
# The outer trace is a density mask only. Every lot, alley and market stall is removable.
def partitions(lo,hi,w):
    v=[lo]
    while v[-1]<hi-w*1.43:v.append(v[-1]+w*U(.73,1.27))
    return v+[hi]
row=partitions(-6920,2260,312)
for y0,y1 in zip(row,row[1:]):
    col=partitions(-4710,5840,U(280,385))
    for x0,x1 in zip(col,col[1:]):
        x=(x0+x1)*.5;y=(y0+y1)*.5
        if not (urban.contains_point((x,y)) or urban.contains_point((x0,y0)) or urban.contains_point((x1,y1))or urban.contains_point((x0,y1))or urban.contains_point((x1,y0))):continue
        # Vary street directions slightly from ward to ward. No hypothetical numbered wards.
        z=zone(x,y);occ=U(.80,.99)
        density=1.-max(0,(y-360)/2600)-max(0,(abs(x-490)-2840)/6200)
        if y<-4470:density=.7 if -250<x<1050 else .36
        if y<-3000 and x>2200:density*=.78
        if z in ['dashi','small','city','villa','inn']:density=1.
        if R()>density+.08:continue
        if dry(x,y,290) and not protected(x,y) and not isgarden(x,y) and not (-725<x<2350 and -3030<y<1300):
            # Pale bare soils between illustrative plots. Irregular and open at the edge.
            t0=.026*y;t1=-.014*x
            corners=G([(x0+t0+4,y0+t1+4),(x1+t0-4,y0+t1+4),(x1+t0-4,y1+t1-4),(x0+t0+4,y1+t1-4)])
            ground.append(poly(corners,'#998152',.77))
            ground.append(line(corners,'#74613f',3,.71))
            ground.append(line([(u,v-1)for u,v in corners],'#e0c28a',2.6,.95))
            ground.append(line(G([(x0+t0,y0+t1-1),(x1+t0,y0+t1-1),(x1+t0,y1+t1)]),'#e2c698',6.5,.93))
        if R()<.085 and z in ['ward']:occ=U(.34,.58)
        if z in ('city','dashi','small'):occ=.98
        t=U(-.036,.044);w=U(25,48) if z!='villa' else U(55,85)
        nh=U(27,56) if z!='villa' else U(56,87)
        cols=partitions(x0+14,x1-13,w);rows=partitions(y0+10,y1-11,nh)
        for a0,a1 in zip(cols,cols[1:]):
            for b0,b1 in zip(rows,rows[1:]):
                xx=(a0+a1)*.5+t*((b0+b1)*.5-y)+.026*y
                yy=(b0+b1)*.5-t*((a0+a1)*.5-x)-.014*x
                zz=zone(xx,yy)
                if not urban.contains_point((xx,yy)) or not dry(xx,yy,35):continue
                if R()>occ and zz not in ('dashi','small','inn'):
                    if R()<.42 and clear(xx,yy)>22 and not protected(xx,yy):
                        for j in range(I(2,7)):
                            u=xx+U(-16,16);v=yy+U(-13,13)
                            if clear(u,v)>7:shrub(u,v,U(13,25),'ward',True)
                    continue
                tile(xx,yy,a1-a0,b1-b0,zz,True)
print('urban',len(housing),flush=True)

# Foreground villages and groves, screened from the water and inner town.
for _ in range(910):
    x,y=U(-7100,7120),U(-7570,3310)
    if urban.contains_point((x,y)) or not dry(x,y,85) or clear(x,y)<46:continue
    if R()<.37 and P(x,y)[1]>680:
        for i in range(I(1,4)):
            for j in range(I(1,6)):
                u=x+51*j+U(-9,9);v=y+53*i+U(-7,7)
                if not urban.contains_point((u,v)) and P(u,v)[1]>670:
                    tile(u,v,U(38,54),U(43,59),'farm',False)
    for j in range(I(6,22)):
        u,v=x+rng.gauss(0,60),y+rng.gauss(0,35)
        if dry(u,v,17)and clear(u,v)>8 and not urban.contains_point((u,v)):
            shrub(u,v,U(10,33),'field',True)
# Distant belts, terrain transition.
for j in range(3100):
    x=U(-8520,8810);y=U(1530,2540)
    w=U(30,160)
    for i in range(I(7,29)):
        u=x+rng.gauss(0,w);v=y+rng.gauss(0,27)
        if v<1730 and -4450<u<5660:continue
        if clear(u,v)>9:shrub(u,v,U(12,35),'forest',True,True)
for j in range(680):
    x=U(-5950,6050);y=U(-7460,-2240)
    if urban.contains_point((x,y))or not dry(x,y,42):continue
    for i in range(I(6,33)):
        u=x+rng.gauss(0,72);v=y+rng.gauss(0,21)
        if dry(u,v,9) and clear(u,v)>11 and not urban.contains_point((u,v)):shrub(u,v,U(8,30),'field',True)
for Y0,sgn in ((N,1),(L,-1)):
    for j in range(810):
        x=U(-5960,6350);y=Y0(x);w=U(25,145);h=U(22,150)
        if 342<x<580:continue
        for i in range(I(2,23)):
            u=x+U(-w,w);v=Y0(u)+sgn*U(13,h+22)
            if not dry(u,v,9) or clear(u,v)<8 or 410<u<515:continue
            if abs(v-Y0(u))<27:shrub(u,v,U(4,10),'reed',True)
            else:shrub(u,v,U(11,32),'bank',True)
# Inhabit the plan's two incoming garden hypotheses only with scattered paint.
for x,y,w,h,col in [(657,-157,316,662,'#c3ad79'),(143, -1580,112,139,'#d5c090'),(504,-1011,260,66,'#cfb27b')]:
    ground.append(patch(x,y,w,h,col,.9,.093 if x==143 else .02))
for j in range(2780):
    x,y=U(332,2010),U(-130,906)
    if not isgarden(x,y) or clear(x,y)<11 or (469<x<561 and y<260):continue
    if x>1030 and ((x-1502)/143)**2+((y-397)/90)**2<1:continue
    if R()<.74 and not (x<970 and y<400 and (x-550)**2+(y-212)**2<217**2):shrub(x,y,U(12,31),'palace',True)
# Palace-garden pool: pictorial extent, not a new surveyed bank.
for r,tone in [(1.13,'#897d49'),(1.06,'#cbb481'),(1,'#557574'),(.87,'#496a72')]:
    loop=[]
    for j in range(96):
        ang=2*pi*j/96
        k=r*(1+sin(ang*4+.24)*.125+.095*cos(7*ang)+U(-.028,.028))
        loop.append(P(1502+135*k*cos(ang),397+75*k*sin(ang)))
    surface.append(poly(loop,tone,.93))
for k in range(25):
    x=1502+U(-90,90);y=397+U(-46,46)
    if clear(x,y)>40:
        surface.append(ellipse(*P(x,y),U(26,44),U(14,20),'#598d7e',U(.16,.39)))
# Anonymous palace service courts in the background only. Respect recesses and the noncentral main axis.
for x,y,w,kind in [(500,260,85,'sidehall'),(830,296,53,'wealthy'),(398,197,22,'wing'),(605,202,22,'wing'),(724,85,26,'wing'),(877,120,28,'wing'),(786,170,73,'sidehall'),(810,-38,38,'wing'),(484,24,45,'wealthy'),(427,86,20,'wing')]:
    if clear(x,y)>w*.36+2:
        ground.append(patch(x,y,w*.65,w*.38,'#c6ac7c',.93))
        roof(x,y,w,kind)
for ct in [[(413,130),(414,360),(619,355),(619,124)],[(691,33),(697,374),(920,365),(919,58)],[(394,-356),(395,-602)],[(721,-353),(721,-572)]]:
    ground.append(line(G(ct),'#846949',4.6,.89))
    ground.append(line([(x,y-2) for x,y in G(ct)],'#e8cec2',2.6,.91))
# Palace forecourt as an open powder-coloured surface. Axial break before the gate retained.
ground.append(patch(508,-494,44,147,'#e4cb9a',.9,.016))
for off in [-24,24]:ground.append(line(G([(510+off,-346),(505+off,-645)]),'#b99a63',2,.95))
# R32 imports. Original offsets, widths and IDs preserved on the evidence sheet.
for place in r32['placements']:
    k=place['id'];x,y=place['x'],place['y'];w=place['w'];h=place['h']
    record(k,x,y,place['grade'],'R32 '+place['group']+' · 原位投影，'+('侧堂推演' if place['grade']=='B' else '建筑或植物试排'))
    if place['kind']=='roof':
        side=place['group']=='P-HALL'
        if side:roof(x,y,w*1.08,'sidehall',inferred)
        elif h>w*1.23:roof(x,y,min(34,max(w*1.24,h*.4)),'wing')
        else:roof(x,y,w,'wealthy' if w>48 else 'common')
    else:
        shrub(x,y,max(w,place['z'])*1.16,place['kind'],True)
for k,pts in roads.items():
    if k.startswith('R01-P02')or k.startswith('S26-'):
        m=roadw(k)/2+9
        for p,q in zip(pts,pts[1:]):
            le=int(hypot(p[0]-q[0],p[1]-q[1])/24)
            for j in range(le):
                x,y=mix(p,q,j/le)
                for t in [1,-1]:
                    X=x+t*(m+U(0,6))
                    if clear(X,y)>4 and dry(X,y,24)and R()<.87 and not protected(X,y):shrub(X,y,U(10,17),'locust',True)
# Draw exact footprint fragments, then movable roof symbols on a separate layer.
# A small number of detached service courts in the two wings. Keep
# the audience court and all the 474 pre-existing placements clear.
for cx,cy in [(824,-619),(848,-92),(894,261),(943,-495),(756,-760),(344,79),(557,457),(366,-156)]:
    for j in range(3):
        for i in range(2):
            x,y=cx+i*53+U(-3,3),cy+j*44+U(-4,4)
            if clear(x,y)<24 or not parks.contains_point((x,y)):continue
            ground.append(patch(x,y,22,18,'#ba9766',.87))
            roof(x,y,U(24,39),'wealthy' if j==2 else 'common')
            shrub(x-16,y-9,U(9,16),'palace',True)
# Copses mixed into the ward margins, avoiding the axes and gardens.
for j in range(2450):
    cx=U(-4920,5900);cy=U(-5480,2010)
    if not dry(cx,cy,45) or protected(cx,cy) or isgarden(cx,cy):continue
    n=I(3,9) if urban.contains_point((cx,cy)) else I(6,24)
    for i in range(n):
        x=cx+rng.gauss(0,44);y=cy+rng.gauss(0,22)
        if clear(x,y)>8 and dry(x,y,24) and not protected(x,y) and not isgarden(x,y):
            shrub(x,y,U(10,24),'field',True,True)
# Further tonal treatment of the broad carriageway does not join its strokes.
for key in ('R01-P02','S26-XUAN-APP','S26-SIYI-APP'):
    pts=roads[key]
    for frac in (-.32,-.26,.26,.32):
        pavement.append(line(G([(x+frac*roadw(key),y) for x,y in pts]),'#886943',1.4,.45))
    for p,q in zip(pts,pts[1:]):
        for j in range(int(hypot(p[0]-q[0],p[1]-q[1])/4)):
            x,y=mix(p,q,R())
            X,Y=P(x+C([-1,1])*U(.18,.43)*roadw(key),y)
            pavement.append(line([(X,Y),(X-.16,Y+U(2,20))],'#765940',U(.4,1.1),U(.09,.42)))
for k,v in F.items():
    if not (k.startswith('r11-yongning-YN11-') or k.startswith('r11-changhe-')or k in ['r11-gate2-scale','r11-gate3-surviving-scale']):continue
    g=v.get('geometry',{})
    if g.get('type')=='Polygon':
        if k.endswith('-FOUNDATION'):continue
        recorded.append(poly(G(geom(k)[0]),'#9f714f'if 'passage' in k else '#e3d2a8',.98))
        recorded.append(line(G(geom(k)[0]),'#765538',1,.91))
    elif k.endswith(('-que','-underground')):recorded.append(line(G(geom(k)),'#9a7844',2))
for k,ww,kind in [('geo-taiji-hall-reference',111,'hall'),('r11-gate2-scale',51,'gate'),('r11-gate3-surviving-scale',45,'gate'),('geo-changhe-palace-gate',53,'changhe'),('r11-changhe-gate-west-que',32,'que_w'),('r11-changhe-gate-east-que',32,'que_e'),('r11-yongning-YN11-BUDDHA-HALL',59,'temple'),('r11-yongning-YN11-GATE-S',49,'temple_gate'),('r11-yongning-YN11-GATE-W',20,'temple_west')]:
    x,y=center(k);roof(x,y,ww,kind,inferred)
    if k not in anchors:record(k,x,y,'B','基址图形中心作绘图参照，上部形制属推定。')
for nm in ['daxia','guangmo','jianchun','xiyang','dongyang','ximing','qingyang','qianqiu','yunlong']:
    x,y=center('geo-'+nm+'-gate');fronton=nm in ('daxia','guangmo')
    roof(x,y,46 if fronton else 25,'gate' if fronton else 'gate_side',inferred)
for k in ('geo-yongning-pagoda-reference','geo-taiji-hall-reference','geo-changhe-palace-gate'):
    x,y=center(k);X,Y=P(x,y)
    recorded.append(ellipse(X,Y,6,3,'#9a5e3e',1))
xx,yy=center('geo-yongning-pagoda-reference');X,Y=P(xx,yy)
towerdrawing=monuments.tower(X,Y,270)
eaves=monuments.eaves(X,Y,270)
# Deliberately conditional southern gate in the axial corridor. No continuous south wall is invented.
record('xuan-corridor',472,-2704,'C','宣阳门仅作延长方向上的示意门影，封存旧签不作门址。无可靠门址坐标。')
for x,y,w,h in [(472,-2690,59,204),(458,-4437,49,100)]:
    # A soft gap in the ground colour, not a new road line.
    for i in range(7):
        guess.append((P(x,y)[1]-80,patch(x,y,w*(1-i*.11),h*(1-i*.007),'#dfc48e',.19,.02)))
roof(472,-2704,56,'gate',guess)
# Low boat bridge. Two ends deliberately unextended. Hull count represents brush rhythm, not excavated hulls.
pt=way('S26-YONG-CROSS');p,q=pt[0],pt[-1]
for k,lo in [('bridge-N',p),('bridge-S',q)]:record(k,*lo,'C','浮桥候选线端，非固定桥头。')
def craft(x,y,w):
    X,Y=P(x,y)
    t='<g transform="translate(%.2f %.2f) scale(%.3f)">'%(X,Y,w*.01)
    t+=ellipse(-4,0,52,12,'#172f38',.54)
    t+=poly([(-50,-7),(-36,5),(30,6),(50,-6),(34,11),(-33,10)],'#3d3126')
    t+=poly([(-50,-7),(-33,-14),(28,-14),(50,-6),(32,6),(-32,5)],'#b18b5a')
    t+=poly([(-43,-6),(-32,-10),(31,-10),(41,-6),(29,2),(-33,1)],'#594533')
    for xx in [-30,-16,1,20,30]:t+=line([(xx,-10),(xx,3)],'#dfbb80',2)
    t+=line([(-42,-9),(-31,-13),(29,-13),(43,-9)],'#f0d69e',1.8)
    return t+'</g>'
barge=[]
for j in range(34):
    x,y=mix(p,q,(j+.5)/34);barge.append(craft(x,y,U(41,48)))
barge.extend([line(G(pt),'#42362d',21),line(G(pt),'#a17448',18),line(G(pt),'#d5b07c',15,.98,' stroke-dasharray="1.8 0.7"')])
for off in (-8,8):
    barge.append(line([(i+off,j-1.4) for i,j in G(pt)],'#e6c28e',1.35))
for j in range(56):
    t=R();X,Y=P(*mix(p,q,t));barge.append(ellipse(X+U(-4,4),Y-2,1.2,1.8,C(['#452e21','#86382c','#dbc89e','#4d5549']),.94))
guess.append((P(*q)[1],''.join(barge)))
for j in range(55):
    x=U(-4900,5380);y=U(L(x)+68,N(x)-73)
    if 355<x<584:continue
    drift.append(craft(x,y,U(15,37)))
# Field marks and scattered activity, scaled to feet. No named processions.
for k,pts in roads.items():
    if k.startswith(('R05','R04')):continue
    for p,q in zip(pts,pts[1:]):
        length=hypot(p[0]-q[0],p[1]-q[1]);w=roadw(k)
        for j in range(int(length/U(18,69))):
            x,y=mix(p,q,R());xx=x+U(-.28,.28)*w*(p[1]-q[1])/length;yy=y+U(-.28,.28)*w*(q[0]-p[0])/length
            if not dry(xx,yy,25)or protected(xx,yy):continue
            for z in range(I(1,5)):
                X,Y=P(xx+U(-4,5),yy+U(-8,8));h=U(1.6,2.8)*sizes(xx,yy)
                housing.append((Y,ellipse(X-h*.48,Y-h*.13,h*.84,h*.34,'#695434',.46)+poly([(X-h*.24,Y),(X,Y-h),(X+h*.33,Y)],C(['#7e4430','#4f4131','#9e673f','#524643','#493d2e','#977338']))+ellipse(X,Y-h,h*.18,h*.18,'#382d22',1)))
            if R()<.21:
                X,Y=P(xx,yy)
                housing.append((Y,ellipse(X+2,Y+1,4,1.7,'#503d2a',.56)+poly([(X-2,Y-1),(X-1,Y-4),(X+2,Y-4),(X+2,Y)],'#775439')+line([(X-1,Y-3.4),(X+1.8,Y-3)],'#d9b689',1.8)))
# Recessive blue-grey distance graded through the centre. No simulated weather measurement.
mist=grad('air',[(0,'#f5dfba',.02),(.042,'#e9e5d7',.13),(.074,'#c7d1d7',.52),(.105,'#b9ced8',.50),(.18,'#a0b9c6',.34),(.305,'#92a8bd',.18),(.48,'#a2b1b7',.059),(.65,'#fae2b6',.018),(.85,'#efbd70',0),(1,'#fbddb3',.025)])
haze=[rect(0,0,W,H,'url(#air)')]
for j in range(185):
    x=U(-150,W);y=U(0,960)
    haze.append(ellipse(x,y,U(80,750),U(2,18),'#fff5e5',U(.005,.061)))
def ordered(seq):return [z[1]for z in sorted(seq,key=lambda it:it[0])]
emit('lots','yards',ground)
emit('water','water',surface+drift+hydro,rgrad)
# Hide only the road pigment in the scenic horizon. Unclipped control
# geometry remains visible via the registration overlay.
fade='<linearGradient id="hdr" x1="0" y1="0" x2="0" y2="1120" gradientUnits="userSpaceOnUse"><stop offset="0.51" stop-color="#fff" stop-opacity="0"/><stop offset="1" stop-color="#fff"/></linearGradient><mask id="distance"><rect width="15360" height="8640" fill="url(#hdr)"/></mask>'
emit('roads','base',['<g mask="url(#distance)">',*pavement,*rampart,*recorded,'</g>'],fade)
emit('groves','verdure',ordered(plant),tiny+trees.defs())
emit('houses','homes',ordered(housing),houses.defs())
emit('trees','verdure',ordered(front),tiny+trees.defs())
emit('buildings','built',ordered(inferred))
emit('guess','suppose',ordered(guess))
emit('tower','tower',[towerdrawing])
emit('light','light',haze,mist)
def dump(n,v):(out/n).write_text(json.dumps(v,ensure_ascii=False,indent=1)+'\n',encoding='utf8')
dump('anchors.json',anchors)
meta=dict(projection=dict(camera=camera,U=760,V=443,px=7680,py=3570,zoom=7.5,emblem=270),order=order,stats=dict(stats),water=[{k:item[k] for k in ('key','kind','grade')}for item in WATER],roads=list(roads),wall_segments=len(gw),place_count=len(r32['placements']),eaves=eaves,source_sha256=hashlib.sha256(src.read_bytes()).hexdigest())
dump('paint.json',meta)
(out/'layers.txt').write_text(''.join(str(out/(k+'.svg'))+'\n'for k,v in order))
