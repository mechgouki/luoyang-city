"""A1 drawing in quarter-millimetres. Each panel has its own exact map-to-page affine transform."""
from html import escape as esc
from collections import defaultdict
from math import floor,ceil,hypot
from r339_data import *

W,H=3364,2376
SANS='Noto Sans CJK SC, Source Han Sans SC, Microsoft YaHei, sans-serif'
SERIF='Noto Serif CJK SC, Source Han Serif SC, Songti SC, SimSun, serif'
INK='#183731';DARK='#27382f';FADED='#56665a';TAN='#a99470';GOLD='#b38545';RED='#9f3729';RUST='#954622'
WATER='#286e80';BLUE='#416d78';JADE='#2b6556';WALL='#264b43';ROAD='#ad7647';EARTH='#81562e'
PAPER='#fbf8ee';IVORY='#f6f0df';LEGEND='#eae6d5'
LAYERS={'paper':'图纸与坐标格','water':'水系与两岸间晕色','roads':'道路与过河候选段','walls':'城垣和外郭遗存范围','sites':'建筑构件与遗址参照','toponyms':'山川、街道与区域名称','candidates':'文献方位候选','captions':'图框、图例与题记','gaps':'校核附层 · 二十四处断口'}
VIEWS={'all':[0,0,W,H],'city':[57,226,2200,1952],'inner':[2296,227,1020,1460],
       'west':[117,648,920,738],'east':[1352,604,813,735],'north':[765,250,852,599],
       'south':[840,1140,839,936],'gate':[91,1640,412,389],'temple':[514,1640,434,389]}
def number(a):return f'{a:.2f}'.removesuffix('.00')
def line(pts,col,width,dash='',fill='none',closed=False,other=''):
    points=' '.join(number(x)+','+number(y) for x,y in pts)
    attr=' stroke-dasharray="'+dash+'"' if dash else ''
    return f'<{"polygon" if closed else "polyline"} points="{points}" stroke="{col}" fill="{fill}" stroke-width="{width}"{attr}{other}/>'
def rect(x,y,w,h,fill,edge='none',sw=0):
    return f'<rect x="{number(x)}" y="{number(y)}" width="{number(w)}" height="{number(h)}" fill="{fill}" stroke="{edge}" stroke-width="{sw}"/>'
def dot(x,y,r,col,fill='none',sw=1):
    return f'<circle cx="{number(x)}" cy="{number(y)}" r="{number(r)}" fill="{fill}" stroke="{col}" stroke-width="{sw}"/>'
def tx(x,y,s,z,col=INK,align='start',bold=False,serif=False,halo=0,rotate=0,spacing=0):
    attrs=(' transform="rotate(%s %s %s)"'%(rotate,number(x),number(y)) if rotate else '')
    if spacing:attrs+=f' letter-spacing="{spacing}"'
    if halo:attrs+=f' style="paint-order:stroke fill;stroke:{PAPER};stroke-width:{halo}px;stroke-linejoin:round"'
    return f'<text x="{number(x)}" y="{number(y)}" text-anchor="{align}" font-family="{SERIF if serif else SANS}" font-size="{z}" font-weight="{700 if bold else 400}" fill="{col}"{attrs}>{esc(s)}</text>'
def item(k,t,phase=None,alias=''):
    if not k:return t
    return '<g data-key="'+esc(k)+'"'+(' data-phase="'+esc(phase)+'"' if phase else '')+(' data-also="'+esc(alias)+'"' if alias else '')+'>'+t+'</g>'
def symbol(x,y,kind,r=7):
    if kind=='source':
        return rect(x-r-1,y-r-1,2*r+2,2*r+2,PAPER)+rect(x-r,y-r,2*r,2*r,INK)
    if kind=='gate':
        return rect(x-r*1.4-1,y-r-1,2.8*r+2,2*r+2,PAPER)+rect(x-r*1.4,y-r,2.8*r,2*r,INK)+rect(x-r*.4,y-r*.4,.8*r,r*1.42,PAPER)
    if kind=='temple':
        return line([(x,y-r),(x+r,y),(x,y+r),(x-r,y)],RED,2.1,fill=PAPER,closed=True)
    if kind=='garden':return dot(x,y,r*.86,JADE,PAPER,2.2)
    if kind=='market':return rect(x-r,y-r,2*r,2*r,PAPER,RED,2.2)+dot(x,y,2,RED,RED)
    return dot(x,y,r*.76,EARTH,PAPER,2.15)
def keytype(k,p):
    if p['role']=='图源参照':return 'gate' if 'gate' in k or k=='ic_changhe_palace' else 'source'
    if k in ('w_dashi','market_small'):return 'market'
    return {'寺院':'temple','宫苑与园林':'garden','池泉井':'garden'}.get(p['family'],'place')
def tone(kind):return dict(temple=RED,garden=JADE,place='#62482f',gate=INK,market=RED,source=INK)[kind]
def scale(x,y,units,denom,w=16,caption='图面米'):
    dx=units*4000/denom
    t=''
    for j in range(4):t+=rect(x+dx*j/4,y,dx/4,7,INK if j%2==0 else PAPER,INK,1)
    for j in (0,2,4):t+=tx(x+dx*j/4,y-8,str(int(units*j/4)),w,INK,'middle')
    return t+tx(x+dx+18,y+7,caption,w,FADED)
def north(x,y):
    a=tx(x,y-49,'北',23,INK,'middle',True,True)
    a+=line([(x,y-35),(x-14,y+25),(x,y+11),(x+14,y+25)],INK,1.8,fill=INK,closed=True)
    return a+line([(x,y-28),(x,y+9),(x+11,y+20)],PAPER,0,fill=PAPER,closed=True)
def riverband(north,south,move):
    # Only shade the common east interval of two independently transcribed bank lines.
    # The four ends have no cross stroke. Never bridge the two shaded polygons.
    assert all(a[0]<b[0] for pts in (north,south) for a,b in zip(pts,pts[1:]))
    x0=max(north[0][0],south[0][0]);x1=min(north[-1][0],south[-1][0])
    def part(pts):
        def y(x):
            for (u,v),(r,s) in zip(pts,pts[1:]):
                if u<=x<=r:return v+(s-v)*(x-u)/(r-u)
            raise ValueError(x)
        return [(x0,y(x0))]+[p for p in pts if x0<p[0]<x1]+[(x1,y(x1))]
    pts=[move(p) for p in part(north)+part(south)[::-1]]
    return line(pts,'none',0,fill='url(#ripples)',closed=True)
def weight(t):return sum(1 if ord(c)>255 else .61 for c in t)
def boxover(a,b,g=0):
    return a[0]<b[2]+g and b[0]<a[2]+g and a[1]<b[3]+g and b[1]<a[3]+g
class Panel:
    def __init__(self,doc,key,x,y,w,h,west,north,denom,title):
        self.key=key;self.doc=doc;self.content=defaultdict(list)
        self.box=(x,y,x+w,y+h);self.src=(west,north);self.z=4000/denom
        self.title=title;self.d=doc.d;self.rows=doc.rows;self.labels=[];self.dots=[];self.ghost=[]
        self.block=[];self.small=key in ('gate','temple');self.inner=key=='inner'
        self.lines=[];self.anchors={}
        doc.defs+='<clipPath id="crop-'+key+'">'+rect(x,y,w,h,'white')+'</clipPath>'
        self.add('paper',rect(x,y,w,h,PAPER))
        self.add('captions',rect(x,y,w,h,'none',TAN,1.6))
    def xy(self,p):return (self.box[0]+(p[0]-self.src[0])*self.z,self.box[1]+(self.src[1]-p[1])*self.z)
    def near(self,p,margin=0):
        x,y=p;l,t,r,b=self.box
        return l+margin<=x<=r-margin and t+margin<=y<=b-margin
    def add(self,layer,s,key=None):self.content[layer].append(item(key,s))
    def include(self,k,t):
        if t and t not in self.doc.labels[k]:self.doc.labels[k].append(t)
    def finish(self):
        for key,data in self.content.items():
            t=''.join(data)
            if key!='captions':t='<g clip-path="url(#crop-'+self.key+')">'+t+'</g>'
            self.doc.layers[key].append('<g data-panel="'+self.key+'">'+t+'</g>')
    def reserve(self,x,y,w,h):self.block.append((x,y,x+w,y+h))
    def mesh(self,step):
        x,y,r,b=self.box
        xs=range(ceil(self.src[0]/step)*step,int(self.src[0]+(r-x)/self.z),step)
        ys=range(floor(self.src[1]/step)*step,int(self.src[1]-(b-y)/self.z),-step)
        for a in xs:
            X,_=self.xy((a,0))
            self.add('paper',line([(X,y),(X,b)],'#e7e2d2',.86)+line([(X,y),(X,y+9)],TAN,1.45)+line([(X,b-9),(X,b)],TAN,1.45))
        for a in ys:
            _,Y=self.xy((0,a))
            self.add('paper',line([(x,Y),(r,Y)],'#e7e2d2',.86)+line([(x,Y),(x+9,Y)],TAN,1.45)+line([(r-9,Y),(r,Y)],TAN,1.45))
    def path(self,k,pts,kind,col,width,dash='',fill='none',polygon=False):
        p=[self.xy(q) for q in pts]
        if not boxover(self.box,bound(p),3):return
        self.add(kind,line(p,col,width,dash,fill,polygon),k)
        if kind in ('water','roads','walls'):self.lines.extend((a,b)for a,b in zip(p,p[1:]))
    def geography(self):
        s=self.d['segments']
        if self.key=='city':
            for a in ('W','E'):
                self.add('water',riverband(s['S26-LUO-N'+a]['world'],s['S26-LUO-S'+a]['world'],self.xy))
        for k,q in s.items():
            cat=segclass(k,q)
            if cat in ('道路对照','水系对照','异图题签','局部门符'):continue
            if self.key=='gate' and not k.startswith(('PC-S37','Q26-')):continue
            if self.key=='temple' and not k.startswith('YN11-'):continue
            if q['domain']=='water':
                if cat=='寺沟' and self.key!='temple':continue
                self.path(k,q['world'],'water',WATER,3.3 if k.startswith('S26') else 2.3 if cat=='寺沟' else 2.65)
            else:
                if cat=='局部路段':
                    if self.key=='city' or (self.inner and not k.startswith(('PC-Q20','PC-SIMA','PC-YX'))):continue
                    self.path(k,q['world'],'roads',ROAD,1.55 if self.inner else 2.2)
                elif cat=='过河候选':self.path(k,q['world'],'roads',RED,4.3,'7 5')
                elif cat=='南郊读线':self.path(k,q['world'],'roads','#9e7d56',1.65,'5 3')
                elif cat=='主轴':
                    self.path(k,q['world'],'roads','#a66539',6.6 if self.inner else 5.9)
                    self.path(k,q['world'],'roads','#eac796',3.5 if self.inner else 3)
                else:
                    special=k in ('LR10','LR11','TX26-T16','TX26-T23','TX26-T10-B','TX26-T10-N','TX26-T22')
                    self.path(k,q['world'],'roads',ROAD,3.1 if not special else 2.5,'10 4' if special else '')
        for k,v in self.d['features'].items():
            cat=featureclass(k,v);g=v['geometry'];typ=g['type'];a=g['coordinates']
            if cat in ('封存旧签','参照点','尺度片'):continue
            if self.small:
                if self.key=='gate' and not k.startswith('r11-changhe'):continue
                if self.key=='temple' and not k.startswith('r11-yongning'):continue
                if 'DITCH-' in k or 'ROAD-' in k:continue
            elif cat in ('构件线','构件面'):
                if not self.inner or not k.startswith('r11-yongning') or any(s in k for s in ('ACCESS','ROAD','DITCH','FOUNDATION')):continue
            if self.inner and k=='geo-yongning-temple-walls':continue
            for pts in ([a] if typ=='LineString' else a):
                if cat=='外郭范围':self.path(k,pts,'walls','#817c63',3.1,'17 7 3 7')
                elif cat=='墙段':
                    if 'underground' in k:self.path(k,pts,'walls',WALL,4.7,'9 4')
                    elif 'temple' in k:self.path(k,pts,'walls',JADE,2.1,'5 3')
                    else:
                        self.path(k,pts,'walls',WALL,7.5 if self.inner else 6)
                        self.path(k,pts,'walls','#b2b9a0',2.0 if self.inner else 1.5)
                elif typ=='LineString':
                    self.path(k,pts,'sites',JADE,3.6 if self.small else 1.65)
                else:
                    clr='#b6c9b0';dash=''
                    if 'underground' in k or 'FOUNDATION' in k:clr='#e9e5d4';dash='6 5'
                    if 'passage' in k:clr=PAPER
                    if 'PLINTH' in k:clr='#6a9384'
                    self.path(k,pts,'sites',WALL,2.25 if self.small else 1.1,dash,clr,True)
        if self.key=='city':
            for q in self.d['gaps']:
                a,b=map(self.xy,q['points']);x=(a[0]+b[0])/2;y=(a[1]+b[1])/2
                r=max(10,hypot(a[0]-b[0],a[1]-b[1])/2+6)
                t=f'<circle cx="{x:.2f}" cy="{y:.2f}" r="{r:.2f}" stroke="{RED}" fill="none" stroke-width="2" stroke-dasharray="5 3"/>'
                for p in (a,b):t+=dot(*p,2.8,RED,RED,.3)
                self.add('gaps',t,q['id'])

    def direct(self,k,x,y,t,z,col,angle=0,strong=False,space=0):
        X,Y=self.xy((x,y))
        w=weight(t)*z+space*len(t);h=z*1.25
        if abs(angle)>50:w,h=h,w
        self.reserve(X-w/2-3,Y-h/2,w+6,h+2)
        if abs(angle)>50:
            chars=t.replace(' ','')
            self.add('toponyms',''.join(tx(X,Y+(j-(len(chars)-1)/2)*z*1.2+z*.36,char,z,col,'middle',strong,True,4) for j,char in enumerate(chars)),k)
        else:self.add('toponyms',tx(X,Y+z*.34,t,z,col,'middle',strong,True,5,angle,space),k)
        if k:self.include(k,self.title+' · '+t.strip())
    def tag(self,keys,side='r',title='',fs=None):
        key=keys.split()[0];p=self.rows.get(key)
        if p:
            assert p['xy'] and p['role'] in ('图源参照','方位候选'),key
            anchor=p['xy'];kind=keytype(key,p);phase=p['phase']
            t=title or p['short']
            if phase=='年代未定':t+='*'
            cand=p['role']=='方位候选'
            for other in keys.split():assert self.rows[other]['xy']==anchor
        else:
            anchor=self.d['features'][key]['geometry']['coordinates'];kind='source';phase='';t=title;cand=False
        x,y=self.xy(anchor);assert self.near((x,y),4),(key,x,y)
        r=6.4 if cand else 8
        if self.inner and cand:r=5.7
        size=fs or ((19 if self.inner else 21) if cand else (21 if self.inner else 23))
        self.labels.append((keys,x,y,t,side,size,r,kind,phase,cand))
        self.dots.append((x-r-1.6,y-r-1.6,x+r+1.6,y+r+1.6))
    def place(self):
        def clash(a,b,box):
            x,y=a;X,Y=b;l,t,r,z=box
            if min(x,X)>r or min(y,Y)>z or max(x,X)<l or max(y,Y)<t:return False
            if x==X or y==Y:return True
            u,v=sorted(((l-x)/(X-x),(r-x)/(X-x)))
            j,k=sorted(((t-y)/(Y-y),(z-y)/(Y-y)))
            return max(u,j,0)<=min(v,k,1)
        for keys,x,y,t,pref,size,r,kind,phase,cand in self.labels:
            key=keys.split()[0]
            w=weight(t)*size+6;h=size*1.16+2
            col=tone(kind)
            choices=[]
            for dist in (0,10,23,40,65,92,125):
                for a,(u,v) in {'r':(1,0),'l':(-1,0),'tr':(1,-1),'tl':(-1,-1),'br':(1,1),'bl':(-1,1),'t':(0,-1),'b':(0,1)}.items():
                    for off in ([0] if dist==0 else [0,-dist*.52,dist*.52]):
                        cx=x+u*(w/2+r+5+dist)+(0 if u else off)
                        cy=y+v*(h/2+r+5+dist*(.52 if u else 1))+(off if u else 0)
                        l,b=cx-w/2,cy-h/2
                        box=(l,b,l+w,b+h)
                        if not self.near((l,b),5) or not self.near((l+w,b+h),5):continue
                        if any(boxover(box,p,2.5) for p in self.block)or any(boxover(box,p,1.5) for p in self.dots):continue
                        ex=min(max(x,l),l+w);ey=min(max(y,b),b+h)
                        span=hypot(ex-x,ey-y)
                        cost=span+(0 if a==pref else 7 if a in ('l','r','t','b') else 14)
                        if a not in (pref,) and a[-1]!=pref[-1]:cost+=6
                        if cost>min((c[0] for c in choices),default=9999):continue
                        cost+=sum(24 for m,n in self.lines if clash(m,n,box))
                        cost+=sum(54 for q in self.block if clash((x,y),(ex,ey),q))
                        if dist:cost+=sum(28 for q in self.dots if clash((x,y),(ex,ey),q) and not(q[0]<=x<=q[2] and q[1]<=y<=q[3]))
                        choices.append((cost,box,cx,cy,ex,ey,span))
                if choices and min(choices)[0]<=dist+19:break
            if not choices:raise ValueError(('label',self.key,key,t))
            score,box,cx,cy,ex,ey,span=min(choices)
            self.block.append(box)
            self.doc.checks.append((self.key,key,t,box,span))
            parts=symbol(x,y,kind,r)
            if span>17.8:
                parts+=line([(x+(ex-x)*(r+1)/span,y+(ey-y)*(r+1)/span),(ex,ey)],col,1.25)
                self.lines.append(((x,y),(ex,ey)))
            parts+=tx(cx,cy+.35*size,t,size,col,'middle',not cand or kind=='market',True,4)
            self.add('candidates' if cand else 'sites',item(key,parts,phase,' '.join(keys.split()[1:])))
            for s in keys.split():self.include(s,self.title+' · '+t)
    def manual(self,k,x,y,t,size=17,angle=0,clr=INK):
        self.add('toponyms',tx(x,y,t,size,clr,'middle',True,False,4,angle),k)
        self.include(k,self.title+' · '+t)
def plate_main(doc):
    m=Panel(doc,'city',60,230,2192,1944,-5350,2860,22000,'全城')
    m.mesh(1000);m.geography()
    m.add('captions',north(2168,346))
    for x,y,t,z,c in [(-3240,1280,'西   郭',48,'#8e8165'),(4040,1280,'东   郭',48,'#8e8165'),
                       (2190,2440,'北   郭',36,'#8e8165'),(2860,-3115,'城   南',42,'#8e8165'),
                       (953,-6210,'洛   南',36,'#8e8165'),(730,210,'宫  城',26,JADE),(1490,-1680,'内 城',24,JADE)]:
        m.direct(None,x,y,t,z,c,strong=True)
    for k,x,y,t,z,c,a in [
        ('LW04',-2790,644,'千 金 渠 标 注 区',23,WATER,0),('LW02',-4730,-1460,'长 分 沟',23,WATER,74),
        ('LW10',4540,-458,'阳   渠',23,WATER,5),('S26-LUO-NW',-2620,-3515,'洛   水',37,WATER,-6),
        ('S26-LUO-SE',3370,-5675,'洛   水',37,WATER,3),('S26-YI-N',2025,-6940,'伊 水 北 缘',23,WATER,0),
        ('LR02',-3240,-745,'西阳门道',19,EARTH,0),('LR03',-3140,137,'西城阊阖门道',19,EARTH,-3),
        ('LR01',-3180,-2015,'西明门道',19,EARTH,-3),('LR07a',4800,-72,'建春门道',19,EARTH,1),
        ('LR08',4750,-833,'东阳门道',19,EARTH,1),('LR09',4760,-2076,'青阳门道',19,EARTH,0),
        ('R01-P02',646,-1740,'铜 驼 街',20,EARTH,90),
        ('S26-XUAN-APP',346,-3330,'宣阳门道',18,EARTH,90),('TX26-T16',-140,-3210,'津阳门道',18,EARTH,90),
        ('LR10',1800,-3420,'开阳门道',18,EARTH,90),('LR11',1365,-3420,'平昌门道',18,EARTH,90),
        ('S26-YONG-CROSS',-30,-4130,'永桥候选段',18,RED,0),
        ('S26-SIYI-APP',620,-4850,'桥南御道',18,EARTH,90)]:
        m.direct(k,x,y,t,z,c,a)
    m.direct('v3_qintaigong_w',800,-3620,'秦太上公二寺',17,RED)
    m.add('toponyms',item('geo-outer-city-related-remains',tx(360,330,'外郭相关遗存范围',19,FADED,'start',False,False,4)))
    m.add('toponyms',line([(359,348),(325,366)],FADED,1.25))
    m.add('captions',scale(1784,2087,2000,22000,19))
    m.add('captions',rect(1433,1436,481,185,'#f8f4e7','#bba986',1.3))
    for j,(a,b) in enumerate([('四馆','金陵、燕然、扶桑、崦嵫'),('四里','归正、归德、慕化、慕义')]):
        m.add('captions',tx(1456,1480+45*j,a,21,RED,'start',True)+tx(1554,1480+45*j,b,21,INK))
    m.add('captions',line([(1456,1550),(1890,1550)],TAN,1.1)+tx(1456,1590,'各组只示道侧，组内先后未定。',19,FADED))
    m.add('captions',tx(102,2065,'洛南两市',22,RED,'start',True)+tx(102,2107,'四通市又称永桥市，归正里另有鱼鳖市。',21,INK)+tx(102,2143,'两市都未确定市界，图中不设市址。',19,FADED))
    m.add('captions',tx(1784,2137,'全城图    1 ∶ 22 000',23,INK,'start',True))
    for k,side,t in [('gate_daxia','br',''),('gate_guangmo','bl',''),('gate_jianchun','tl',''),('gate_dongyang','tl',''),
                    ('gate_qingyang','tl','青阳门'),('gate_xiyang','tl',''),('gate_ximing','tl',''),('ic_jinyong','tr','金墉丙城'),
                    ('ic_changhe_palace','tr','宫城阊阖门'),('geo-taiji-hall-reference','r','太极殿'),('ic_yongning','l','永宁寺')]:
        m.tag(k,side,t)
    for k,side,t in [('w_dashi','t','洛阳大市'),('market_small','r','小市'),('w_baima_xiyang','l','白马寺'),
        ('n_ningxuan n_yongping','r','凝玄寺 · 永平里'),('n_guangfeng','r','光风园'),('n_chanxu','l','禅虚寺'),
        ('gate_changhe_west','bl','西城阊阖门'),('gate_chengming','l','承明门'),
        ('w_tongshang w_dahuo','r','通商 · 达货'),('w_yangu w_zhishang','l','延酤 · 治觞'),('w_cixiao w_fengzhong','r','慈孝 · 奉终'),
        ('w_tiaoyin w_yuelv','b','调音 · 乐律'),('w_huangnv','b','皇女台'),('w_heyang','l','河阳县'),('w_hougang','r','侯刚宅'),
        ('w_xuanzhong','tl','城阳王徽宅'),('w_wangdianyu','br','王典御寺'),('w_shouqiu','l','寿丘里'),
        ('w_tushan_yuchi','l','土山鱼池'),('w_fayun','l','法云寺'),('w_baoguang','r','宝光寺'),('w_linhuaizhai','l','临淮王彧宅'),
        ('w_yongming','r','永明寺'),('w_dajue','l','大觉寺'),('w_yinian','l','宜年里'),('w_rongjue','r','融觉寺'),('w_chongjue','r','冲觉寺'),
        ('ic_hualin','r','华林园'),('ic_xiyou_garden','b','西游园'),('ic_yaoguang','l','瑶光寺'),('ic_changqiu','r','长秋寺'),
        ('ic_taicang_wei','l','太仓署'),('ic_jingle','r','景乐寺'),('ic_taishe','l','太社'),('ic_taimiao','r','太庙'),
        ('v2_mingxuan','l','明悬尼寺'),('v2_longhua','r','龙华寺'),('v2_yingluo','l','璎珞寺'),('v2_weichang','r','魏昌尼寺'),
        ('li_jianyang','r','建阳里'),('li_suimin','r','绥民里'),('li_chongyi','r','崇义里'),('v2_changmancang','tr','租场'),
        ('v2_zhuangyan','l','庄严寺'),('v2_qintaishangjun','l','秦太上君寺'),('li_dongan','r','东安里'),('li_huiwen','r','晖文里'),
        ('v2_zhengshi','l','正始寺'),('li_jingyi','r','敬义里'),('li_zhaode','r','昭德里'),('li_xiaojing','r','孝敬里'),
        ('v2_pingdeng','l','平等寺'),('v2_jingning','l','景宁寺'),('li_jingning','r','景宁里'),('li_xiaoyi','r','孝义里'),('li_zhihuo','r','殖货里'),
        ('v3_jingming','tr','景明寺'),('v3_datong','t','大统寺'),('v3_zhaofu house_gaoxian','r','招福寺'),
        ('v3_qintaigong_w','b','西寺'),('v3_qintaigong_e','r','东寺'),
        ('guan_jinling guan_yanran guan_fusang guan_yanzi','r','四馆'),('li_guizheng li_guide li_muhua li_muyi','l','四里')]:
        m.tag(k,side,t,24 if k in ('market_small','w_dashi','w_baima_xiyang') else 20)
    m.place()
    m.add('captions',tx(91,280,'01    全  城',25,FADED,'start',True))
    m.finish()

def plate_inner(doc):
    m=Panel(doc,'inner',2312,320,990,1336,-612,1430,12500,'内城')
    m.mesh(500);m.geography()
    m.direct(None,713,84,'宫   城',33,JADE,strong=True)
    for k,x,y,t,ang in [('R01-P02',566,-1640,'铜  驼  街',90),('R02-P02',1530,-855,'宫前横街',0),
                       ('R03-P02',1363,-2345,'南横道',0),('R04-P02',1576,-199,'中横道',0),('R05-P02',94,655,'北横道',0)]:
        m.direct(k,x,y,t,18,EARTH,ang)
    for k,side,t in [('gate_daxia','tr',''),('gate_guangmo','tr',''),('gate_jianchun','tl',''),('gate_dongyang','tr',''),
        ('gate_qingyang','br','青阳门'),('gate_xiyang','br',''),('gate_ximing','br',''),('ic_jinyong','tr','金墉丙城'),('ic_changhe_palace','tr','宫城阊阖门'),
        ('geo-taiji-hall-reference','r','太极殿'),('ic_yongning','l','永宁寺'),('ic_qianqiu_gate','tl',''),('geo-yunlong-gate','tr','云龙门')]:
        m.tag(k,side,t)
    for k,side,t in [('ic_hualin','t','华林园'),('ic_xiyou_garden','l','西游园'),('ic_tianyuan','r','天渊池'),
       ('ic_xuanwu_pool','l','玄武池'),('ic_hualin_ice','l','藏冰室'),('ic_liangfeng_guan','r','凉风观'),('ic_lingyun_platform','l','凌云台'),
       ('ic_bajiao_well','l','八角井'),('ic_lingzhi','r','灵芝钓台'),('ic_jiulong','r','九龙殿'),('ic_xuanguang','r','宣光殿'),
       ('ic_jiafu','r','嘉福殿'),('ic_diquan','r','翟泉'),('ic_baiguo','l','百果园'),('ic_qingshu','l','清暑殿'),
       ('ic_linjian','r','临涧亭'),('ic_xihe','r','羲和岭'),('ic_henge','l','姮娥峰'),
       ('gate_changhe_west','r','西城阊阖门'),('gate_chengming','r','承明门'),
       ('ic_changqiu','l','长秋寺'),('ic_yaoguang','l','瑶光寺'),('ic_jingle','r','景乐寺'),
       ('ic_yushi','l','御史台'),('ic_taiwei','l','太尉府'),('ic_youwei','l','右卫府'),('ic_zuowei','r','左卫府'),
       ('ic_situ','r','司徒府'),('ic_guozixue','r','国子学'),('ic_zongzheng','r','宗正寺'),('ic_taimiao','r','太庙'),
       ('ic_hujun','r','护军府'),('ic_yiguan','r','衣冠里'),('ic_jiangzuo','l','将作曹'),('ic_jiuji','r','九级府'),
       ('ic_taishe','l','太社'),('ic_lingyin','l','凌阴里'),('ic_zhaoxuan','b','昭玄曹'),('ic_hutong','l','胡统寺'),
       ('ic_yongkang','l','永康里'),('ic_mengfan_pool','l','濛汜池'),('ic_jianzhong ic_liuteng_house ic_yannian','t','刘腾宅 · 延年里'),
       ('ic_taicang_wei','r','太仓署'),('ic_daoguan','l','导官署'),('ic_sinong','r','司农寺'),('ic_taipu','t','太仆寺'),('ic_chenghuang','t','乘黄署'),('ic_wuku','t','武库署'),
       ('ic_xuanci','b','宣慈观'),('ic_yijing_well','r','甘井'),('ic_henan_yin','r','河南尹廨'),('ic_linwei','l','临危台'),
       ('ic_yonghe_pool_north','r','永和里北池'),('ic_yonghe_pool_south','r','永和里南池'),
       ('ic_goudun ic_diannong ic_jitian','r','勾盾 · 典农 · 籍田'),('ic_yijing','r','义井里'),('ic_gaozhao_house','b','高肇宅'),
       ('ic_zhaoyi','r','昭仪尼寺'),('ic_yuanhui','r','愿会寺'),('ic_yishou','r','宜寿里'),
       ('ic_yonghe','r','永和里'),('ic_xiufan','r','修梵寺'),('ic_songming','l','嵩明寺')]:
        m.tag(k,side,t,18)
    m.place();m.finish()
def details(doc):
    for key,x,w,title,west,top,den,num in [('gate',109,380,'宫城阊阖门',404,-809,2000,40),('temple',534,392,'永宁寺',-186,-1350,6250,100)]:
        l=x-13;r=x+w+13
        doc.layers['captions'].append(rect(l,1644,w+26,369,'#f8f4e7','#bba986',1.3)+tx(x,1682,'03   '+title if key=='gate' else '04   '+title,22,INK,'start',True,True)+tx(x+w,1682,'1 ∶ '+str(den),18,FADED,'end'))
        m=Panel(doc,key,x,1695,w,268,west,top,den,title)
        m.geography()
        if key=='gate':
            pref='r11-changhe-gate-'
            m.manual(pref+'main-base',x+199,1740,'主门基')
            for q,xx,yy,t in [('passage-west',x+95,1806,'西道'),('passage-central',x+195,1862,'中道'),
                              ('passage-east',x+289,1805,'东道'),('west-que',x+98,1937,'西阙'),('east-que',x+262,1942,'东阙')]:
                m.manual(pref+q,xx,yy,t,16)
                if 'passage' in q:
                    a=m.xy({'passage-west':(490,-857),'passage-central':(503,-858),'passage-east':(515,-859)}[q])
                    m.add('toponyms',line([a,(xx,yy-16)],FADED,1.4))
        else:
            pref='r11-yongning-YN11-'
            for q,xx,yy,t in [('BUDDHA-HALL',x+216,1778,'佛殿'),('TOWER-PLINTH',x+211,1857,'塔基'),('GATE-S',x+199,1954,'南门'),
                              ('GATE-W',x+99,1855,'西门'),('WALL-N',x+214,1724,'北墙')]:m.manual(pref+q,xx,yy,t,15)
            m.manual('YN11-ROAD-JINYANG-W-P01',x+46,1834,'津阳门道',16,0,EARTH)
            m.manual('YN11-DITCH-E-W-P01',x+345,1834,'寺东水沟',16,0,WATER)
        m.add('captions',scale(x+18,1995,num,den,14))
        m.add('captions',tx(x+w,1999,'分列三门道' if key=='gate' else '北门位置待考',15,FADED,'end'))
        m.finish()
class Drawing:
    def __init__(self,d):
        self.d=d;self.rows={r['id']:r for r in rows(d)}
        self.layers=defaultdict(list);self.labels=defaultdict(list);self.checks=[]
        self.defs='<pattern id="ripples" patternUnits="userSpaceOnUse" width="64" height="18"><rect width="64" height="18" fill="#d1e6e2"/><path d="M0 1h42 M22 10h42" stroke="#b5d7d4" fill="none" stroke-width="1.25"/></pattern>'
        self.layers['paper'].append(rect(0,0,W,H,IVORY))
        plate_main(self);plate_inner(self)
        # The fixed captions and two detail windows are deliberately above the continuous main map.
        plates=Drawing.__new__(Drawing);plates.__dict__.update(self.__dict__)
        plates.layers=defaultdict(list);plates.defs=''
        details(plates);self.defs+=plates.defs
        self.detail=plates.layers
        self.border()
        for k,p in self.rows.items():
            if p['carrier']:
                self.labels[k]=['查图段 '+' / '.join(p['carrier'])]
    def border(self):
        a=rect(27,27,3310,2322,'none',INK,2.6)+rect(35,35,3294,2306,'none',TAN,1)
        a+=rect(68,78,110,104,RED)+rect(75,85,96,90,'none',IVORY,1.7)
        a+=tx(123,124,'北 魏',32,IVORY,'middle',True,True)+tx(123,163,'洛 陽',32,IVORY,'middle',True,True)
        a+=tx(216,162,TITLE,79,INK,'start',True,True,0,0,6)
        a+=tx(1533,112,'熙平元年 至 河阴之变前',28,INK,'start',True,True,0,0,2)
        a+=tx(1533,165,'公元 516—528 年    /    多年合成时层',24,FADED)
        a+=tx(3298,110,'洛 阳 历 史 地 图     ·     盛 时 卷',26,INK,'end',True)
        a+=tx(3298,166,'R33.9       全城平面    第一版       /       2026.12',23,FADED,'end')
        a+=line([(60,205),(3302,205)],INK,2.25)
        a+=tx(2312,283,'02    内城与宫城',41,INK,'start',True,True)+tx(3301,281,'1 ∶ 12 500',25,INK,'end',True)
        a+=line([(2280,230),(2280,2174)],TAN,1.5)
        a+=scale(2330,1708,500,12500,17)+tx(3302,1709,'全城每格 1 千图面米    ·    内城每格 500 图面米',20,FADED,'end')
        a+=line([(2312,1740),(3302,1740)],INK,2)
        a+=tx(2315,1790,'图例与读法',32,INK,'start',True,True)+tx(3301,1788,'各图北向上',20,FADED,'end')
        for j,(name,color,sw,ds) in enumerate([('墙垣遗存',WALL,6,''),('地下墙段',WALL,4,'8 4'),('外郭相关范围','#817c63',3,'14 5 3 5'),
                                               ('街道与门道',ROAD,3.5,''),('水道与岸线',WATER,3,''),('永桥候选段',RED,4,'8 5')]):
            x=2318+j%3*332;y=1840+j//3*53
            a+=line([(x,y-7),(x+66,y-7)],color,sw,ds)+tx(x+86,y,name,22,INK)
        for j,(kind,t) in enumerate([('gate','城门参照'),('source','位置参照'),('place','其他候选'),('temple','寺院候选'),('garden','园池候选'),('market','市场候选')]):
            x=2318+j%3*332;y=1946+j//3*53
            a+=symbol(x+31,y-8,kind,8)+tx(x+86,y,t,22,INK)
        a+=line([(2312,2030),(3302,2030)],TAN,1.3)
        for i,t in enumerate(['空心符号只示文献方位。星号标年代未定，无星号也可能未单独断代。','洛水仅在两岸都有图线处晕色。伊水只绘北缘。断口不接，南墙不补。','褐虚线为对读路段。图线宽度与门符大小不代表实际宽度或建筑占地。']):
            a+=tx(2315,2074+41*i,t,22,INK)
        a+=line([(60,2203),(3302,2203)],INK,2)
        a+=tx(66,2253,'主要依据',23,RED,'start',True)+tx(226,2253,'《洛阳伽蓝记》序及卷一至五   ·   汉魏洛阳城遗址保护管理规划图 06a   ·   李诗琪图 11   ·   都城复原图 3.6   ·   宫门与永宁寺考古图',23,INK)
        a+=tx(66,2304,'图面坐标',23,RED,'start',True)+tx(226,2304,'沿用西安 1980 来源图的局部等距方位投影。比例尺按 A1 原幅，距离仅供图面比较。候选位置保留原始条目，不作实地测量依据。',22,FADED)
        a+=tx(3299,2253,'文献与图源对读    /    339 条目录',23,INK,'end',True)+tx(3299,2304,'mechgouki.github.io/luoyang-city/plan-r339/',21,FADED,'end')
        self.layers['captions'].append(a)
    def svg(self):
        parts=['<svg xmlns="http://www.w3.org/2000/svg" xmlns:inkscape="http://www.inkscape.org/namespaces/inkscape" width="841mm" height="594mm" viewBox="0 0 3364 2376" stroke-linejoin="round" stroke-linecap="butt" role="img" aria-labelledby="plate-title"><title id="plate-title">'+TITLE+'</title><defs>'+self.defs+'</defs>']
        for key,name in LAYERS.items():
            attr=' style="display:none"' if key=='gaps' else ''
            parts.append(f'<g id="layer-{key}" inkscape:groupmode="layer" inkscape:label="{name}"{attr}>'+''.join(self.layers[key])+'</g>')
        for key in ('captions','paper','roads','walls','water','sites','toponyms'):
            if self.detail[key]:
                parts.append('<g inkscape:groupmode="layer" id="detail-'+key+'" inkscape:label="局部 · '+LAYERS[key]+'">'+''.join(self.detail[key])+'</g>')
        parts.append('</svg>')
        return ''.join(parts).encode()

