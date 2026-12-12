"""Orthographic plates. Drawings are rebuilt from the same ground coordinates as the audit."""
import math
import random

from landscape_r32 import rect, bounds, overlap, CH, YN

# East, north, width, height on paper, angle from horizontal, yaw.
CAMERAS = {
    'city':(3580, -2470, 29100, 13000, 90, 0),
    'districts':(780,-1650,12800,9200,90,0),
    'palace':(622,-639,1130,919,55,9),
    'gate':(507,-879,498,352,52,6),
    'temple':(138,-1572,507,369,61,11)
}
BG = '#efe6cd'
INK = '#233e39'
RUST = '#92472f'
GOLD = '#c28c40'
WATER = '#367982'
PAPER = '#fff8e8'


def n(x):
    return str(round(x, 2))


def pairs(pts):
    return ' '.join(n(x)+','+n(y) for x,y in pts)


def crown(kind, i):
    rng = random.Random(i+len(kind)*20)
    xml = []
    if kind in ('broad','pine'):
        xml.append('<path d="M-4 0 L-3 -89 L4 -89 L4 0 Z" fill="#574331"/>')
    colors = {
        'pine':('#1a443c','#305e4d','#497253','#75945e','#a5ae6b'),
        'broad':('#3f5736','#677835','#8c984a','#a9ae58','#cbd37d') if i%2 else
                ('#2b4c3e','#476546','#6f884b','#9ba958','#c5cb74'),
        'bamboo':('#536236','#718037','#97a34a','#bdc460','#d5ce72'),
        'herb':('#908e4e','#a2a554','#b7b365','#cebc7d','#dbca92')
    }[kind]
    def leaf(x,y,r,c,s=.81):
        poly=[]
        for j in range(12):
            a=j*math.pi/6
            r1=r*rng.uniform(.83,1.13)
            poly.append((x+math.cos(a)*r1,y+math.sin(a)*r1*s))
        xml.append(f'<polygon points="{pairs(poly)}" fill="{colors[c]}"/>')
    if kind=='broad':
        leaf(3,-54,84,0)
        for j in range(24):
            t=math.tau*j/24
            x=math.cos(t)*61
            y=math.sin(t)*46-60
            leaf(x,y,rng.uniform(25,35),0)
        for j in range(54):
            a=rng.random()*math.tau
            r=math.sqrt(rng.random())*74
            x,y=r*math.cos(a),r*math.sin(a)*.74-67
            t=max(1,min(3,round(2-x/80+(y+65)/86+rng.uniform(-.6,.45))))
            leaf(x,y,rng.uniform(13,25),t)
            if j%2:
                leaf(x-6,y+2,rng.uniform(5,13),t+1)
    if kind=='pine':
        for j in range(7):
            y=-24-j*19
            width=86-j*10
            for layer in range(3):
                path=[(rng.uniform(-6,6),y-47)]
                for k in range(13):
                    x=(k-6)/6*width*(1-layer*.10)
                    path.append((x, y+rng.uniform(-7,7)+(width-abs(x))*.20-layer*6))
                xml.append(f'<polygon points="{pairs(path)}" fill="{colors[layer]}"/>')
            for k in range(10):
                x=rng.uniform(-width*.78,width*.1)
                leaf(x,y-rng.uniform(3,19),rng.uniform(4,12),rng.choice((2,3,3,4)),.5)
    if kind in ('herb','bamboo'):
        for j in range(35):
            x=rng.uniform(-65,65)
            y=rng.uniform(-35,16)
            h=rng.uniform(42,88) if kind=='bamboo' else rng.uniform(11,35)
            tilt=rng.uniform(-24,24)
            xml.append(f'<path d="M{n(x)} {n(y)} l{n(tilt)} {n(-h)}" stroke="{colors[1]}" stroke-width="2"/>')
            leaf(x+tilt,y-h,14,rng.randrange(1,5),.42)
    return ''.join(xml)


def defs():
    out = ['''<defs>
<pattern id="fleck" width="97" height="91" patternUnits="userSpaceOnUse">''']
    r = random.Random(826)
    for _ in range(90):
        out.append(f'<circle cx="{r.randrange(97)}" cy="{r.randrange(91)}" r="{n(r.uniform(.26,1))}" fill="#967747" opacity=".18"/>')
    out.append('''</pattern>
<pattern id="hatch" width="7" height="7" patternUnits="userSpaceOnUse"><path d="M0 7L7 0" stroke="#a65e2c" stroke-width="1" opacity=".7"/></pattern>
<linearGradient id="tile" x2="0%" y2="100%"><stop stop-color="#4d595c"/><stop offset="1" stop-color="#85918b"/></linearGradient>
<linearGradient id="tileside" x2="0%" y2="100%"><stop stop-color="#22363a"/><stop offset="1" stop-color="#495659"/></linearGradient>
<linearGradient id="tileback" x2="0%" y2="100%"><stop stop-color="#8c8977"/><stop offset="1" stop-color="#5c6964"/></linearGradient>
<linearGradient id="plaster" x2="0%" y2="100%"><stop stop-color="#aa8358"/><stop offset="1" stop-color="#e8cd98"/></linearGradient>
<linearGradient id="ground" x2="15%" y2="100%"><stop stop-color="#e6dfc4"/><stop offset=".57" stop-color="#f1e8d2"/><stop offset="1" stop-color="#ebe0c4"/></linearGradient>''')
    for kind in ('pine','broad','herb','bamboo'):
        for i in range(4):
            out.append(f'<g id="{kind}{i}">{crown(kind,i)}</g>')
    return ''.join(out)+'</defs>'


class Plate:
    def __init__(self, data, view):
        self.data=data
        self.view=view.split('-')[0]
        self.flat=view.endswith('-plan') or view in ('city','districts')
        self.city=view in ('city','districts')
        x,y,width,height,pitch,yaw=CAMERAS[self.view]
        if self.flat and not self.city:
            pitch,yaw=90,0
            if self.view=='palace':
                width,height=1320,1075
            if self.view=='temple':
                width,height=540,402
            if self.view=='gate':
                width,height=535,378
        self.x,self.y=x,y
        self.box=(x-width*.76,y-height*.82,x+width*.76,y+height*.82)
        self.s=1560/width
        self.h=int(height*self.s)
        self.sin=math.sin(math.radians(pitch))
        self.cos=math.cos(math.radians(pitch))
        self.a=math.cos(math.radians(yaw))
        self.b=math.sin(math.radians(yaw))
        self.rows={g['id']:g for g in data['guards']}
        self.objects=[]
        self.shadows=[]
        title='洛阳内外城' if view=='districts' else data['areas'][self.view][0]
        self.out=[f'<svg xmlns="http://www.w3.org/2000/svg" width="1560" height="{self.h}" viewBox="0 0 1560 {self.h}" role="img" aria-label="{title}">',
                  f'<title>{title}</title><desc>北魏洛阳 516—528 · R32 评审底稿。添绘与避让范围不是实测。</desc>',
                  defs() if not self.city else '',
                  '<rect width="100%" height="100%" fill="'+(BG if self.city else 'url(#ground)')+'"/>']
        if not self.city:
            self.out.append('<rect width="100%" height="100%" fill="url(#fleck)"/>')

    def pt(self, p, z=0):
        x,y=p[0]-self.x,p[1]-self.y
        return (780+self.s*(x*self.a+y*self.b), self.h/2+self.s*((x*self.b-y*self.a)*self.sin-z*self.cos))

    def path(self, pts, color, line='none', weight=1, z=0, extra=''):
        tag='polyline' if color=='none' else 'polygon'
        coords=pairs([self.pt(p,p[2] if len(p)>2 else z) for p in pts])
        return f'<{tag} points="{coords}" fill="{color}" stroke="{line}" stroke-width="{n(weight)}" stroke-linejoin="round" {extra}/>'

    def group(self, layer, content, key='', extra=''):
        data=f' data-key="{key}"' if key else ''
        return f'<g data-layer="{layer}"{data} {extra}>{content}</g>'

    def ground(self):
        ground=[]
        zones=[]
        records=sorted(self.rows.values(),key=lambda g:g['kind'] in ('site','scale'))
        for g in records:
            k,pts,kind=g['id'],g['path'],g['kind']
            if not self.city and not overlap(self.box, bounds(pts,g['clearance'])):
                continue
            flag=kind=='reserve'
            single=len(pts)==1
            strong=k.startswith(('R01-','R02-','YN11-','PC-Q20-AX-'))
            if flag:
                zones.append(self.path(pts,'#ce8747','#ab5f31',1,extra='fill-opacity=".2" stroke-dasharray="7 6"'))
                continue
            if self.city:
                if single:
                    x,y=self.pt(pts[0])
                    zones.append(f'<circle cx="{n(x)}" cy="{n(y)}" r="6" fill="#a96431" opacity=".22"/>')
                else:
                    zones.append(self.path(pts,'#ce8243' if g['closed'] else 'none','#ce8243',max(3,self.s*2*g['clearance']),extra='opacity=".14" stroke-linecap="round"'))
            else:
                if single:
                    x,y=self.pt(pts[0])
                    zones.append(f'<circle cx="{n(x)}" cy="{n(y)}" r="{n(self.s*g["clearance"])}" fill="#b76d27" opacity=".3"/>')
                else:
                    zones.append(self.path(pts,'#d38e4c' if g['closed'] else 'none','#ca7829',
                                           self.s*2*g['clearance'],extra='opacity=".25" stroke-linecap="round"'))
            alt=g['stage'] in ('本期候选模型','前版复原模型')
            color={'site':INK,'scale':RUST,'road':'#a07242','water':WATER}[kind]
            if 'underground' in k or 'related-remains' in k:
                alt=True
            if single:
                x,y=self.pt(pts[0])
                m=4.1 if self.city else 6
                body=f'<circle cx="{n(x)}" cy="{n(y)}" r="{m}" stroke="{color}" fill="{PAPER}" stroke-width="2"/>'
            elif g['closed']:
                body=self.path(pts,'#ead1ac' if 'FOUNDATION' not in k else 'url(#hatch)',color,1.5,
                               extra='stroke-dasharray="6 4"' if kind=='scale' or 'FOUNDATION' in k else '')
            elif self.city:
                body=self.path(pts,'none',color,1.9 if kind=='site' else 1.45,
                               extra='stroke-dasharray="5 4" opacity=".76"' if alt else '')
            else:
                body=''
                if strong:
                    w=42 if k.startswith('R01-') else 17 if k.startswith('R02-') else 11 if k.startswith('PC-Q20-AX-') else 1
                    body=self.path(pts,'none','#d3b486' if kind=='road' else '#86b0b7',self.s*w,extra='opacity=".81"')
                if 'WALL-' in k or 'palace-wall' in k:
                    body+=self.path(pts,'none','#b09165',max(2.6,self.s*2.8))
                if 'geo-yongning-temple-walls' in k:
                    alt=True
                body+=self.path(pts,'none',color,1.8 if strong else 1.35,
                                extra='stroke-dasharray="6 5" opacity=".63"' if alt else '')
                if k.startswith(('R01-','R02-')):
                    for p in (pts[0],pts[-1]):
                        x,y=self.pt(p)
                        body+=f'<circle cx="{n(x)}" cy="{n(y)}" r="5" stroke="{RUST}" stroke-width="2" fill="{PAPER}"/>'
            ground.append(self.group('candidate' if alt and not strong else 'source',body,k))
        self.out.extend(ground)
        self.out.append(self.group('reserve',''.join(zones)))

    def add(self, pos, layer, shapes, key, shadow='', bias=0):
        if shadow:
            self.shadows.append(self.group(layer,shadow))
        self.objects.append((self.pt(pos)[1]+bias*self.s,self.group(layer,shapes,key)))

    def roof(self, k, x, y, w, d, height, levels, a, layer='mass', tower=False):
        if not overlap(self.box,(x-w,y-d,x+w,y+d)):
            return
        small=layer=='annex'
        trim='#d09a5c' if not small else '#ac9870'
        wall='#98472c' if not small else '#a2825f'
        sx,sy=math.cos(a),math.sin(a)
        def pt(i,j,z):
            return [x+i*sx-j*sy,y+i*sy+j*sx,z]
        def box(u,v,z):
            return [pt(i*u,j*v,z) for i,j in ((-1,-1),(1,-1),(1,1),(-1,1))]
        u,v=w/2,d/2
        base=box(u*.98,v*.98,0)
        shape=[self.path(base,'#ceb78b','#9a805e',.9)]
        top=height*(.835 if tower else 1)
        shadow=self.path([[p[0]+height*.24,p[1]+height*.27] for p in base],'#483b28',extra='opacity=".16"')
        if self.flat:
            if layer=='mass' and not k.startswith('P-HALL'):
                return
            shape.append(self.path(box(u*.82,v*.82,0),'#a16843' if not small else '#d8ae7a',INK,1.3))
            shape.append(self.path([pt(-u*.68,0,0),pt(u*.68,0,0)],'none',PAPER,1.5))
            self.add((x,y),layer,''.join(shape),k)
            return
        for j in range(levels):
            shape.append(f'<g data-storey="{j+1}">')
            z=j*top/levels
            e=z+top/levels*(.61 if not small else .59)
            high=(j+1)*top/levels
            scale=1-j*(.058 if tower else .084)
            ru,rv=u*scale,v*scale
            low=box(ru*.80,rv*.79,z)
            up=box(ru*.80,rv*.79,e)
            for l in (0,1,3):
                m=(l+1)%4
                if l and (self.b*math.cos(a)-self.a*math.sin(a)>0)==(l==1):
                    continue
                shape.append(self.path([low[l],low[m],up[m],up[l]],'url(#plaster)' if l==0 else '#916846','#533e2f',.6))
                count=min(13,max(3,int((ru if not l else rv)/2.8)))
                if k==CH+'main-base' and l==0:
                    count=7
                def post(t,h):
                    return [low[l][0]*(1-t)+low[m][0]*t,low[l][1]*(1-t)+low[m][1]*t,h]
                for t in range(count):
                    i=(t+.09)/count
                    b=(t+.90)/count
                    portal=('GATE-' in k or k==CH+'main-base') and l==0 and j==0 and t in (1,count//2,count-2)
                    opening=z if portal else z+(e-z)*.21
                    shape.append(self.path([post(i,opening),post(b,opening),post(b,e),post(i,e)],
                                           '#342c25' if portal else '#75412d' if not small else '#67513c'))
                    shape.append(self.path([post(t/count,z),post(t/count,e)],'none',wall,max(.55,self.s*.43)))
                shape.append(self.path([post(0,e-.35),post(1,e-.35)],'none',trim,max(.65,self.s*.55)))
            ridge=max(0,ru-rv*.84) if not tower else 0
            for face in (2,1,3,0):
                p,q=box(ru,rv,e)[face],box(ru,rv,e)[(face+1)%4]
                a1=pt(-ridge if face in (0,3) else ridge,0,high)
                a2=pt(ridge if face in (0,1) else -ridge,0,high)
                def edge(t):
                    return [p[0]*(1-t)+q[0]*t,p[1]*(1-t)+q[1]*t,e+(t*2-1)**4*(high-e)*.23]
                rim=[edge(i/12) for i in range(13)]
                tile=['url(#tile)','url(#tileside)','url(#tileback)','url(#tileside)'][face]
                shape.append(self.path(rim+[a2,a1],tile,'#3c4442',.85))
                step=24 if not small else 12
                ribs=[]
                for t in range(1,step):
                    s=t/step
                    start=self.pt(edge(s),edge(s)[2])
                    end=self.pt([a1[0]*(1-s)+a2[0]*s,a1[1]*(1-s)+a2[1]*s],high)
                    ribs.append('M'+pairs([start])+'L'+pairs([end]))
                shape.append('<path d="'+''.join(ribs)+'" stroke="#e1d8af" stroke-width=".65" opacity=".27"/>')
                shape.append(self.path(rim,'none',trim,1.15))
                shape.append(self.path([rim[0],a1,a2],'none','#c4b894',1.23))
            shape.append('</g>')
        if tower:
            shape.append(self.path([pt(0,0,top),pt(0,0,height)],'none','#845727',2.6))
            for j in range(9):
                cx,cy=self.pt((x,y),top+(height-top)*(.04+j*.094))
                r=self.s*(3.4-.24*j)
                shape.append(f'<ellipse cx="{n(cx)}" cy="{n(cy)}" rx="{n(r)}" ry="{n(.34*r)}" fill="#deb86c" stroke="#885727"/>')
        self.add((x,y),layer,''.join(shape),k,shadow)

    def architecture(self):
        for key, levels in [(CH+'main-base',3), ('r11-taiji-scale',1),('r11-gate2-scale',1),
                             (YN+'BUDDHA-HALL',1),(YN+'TOWER-PLINTH',9),(YN+'GATE-S',3),(YN+'GATE-W',2)]:
            pts=self.rows[key]['path'][:-1]
            x,y=(sum(col)/len(col) for col in zip(*pts))
            a=-.1143 if key.startswith(YN) else -.088 if key.startswith(CH) else -.020
            def width(u,v):
                a=[p[0]*u+p[1]*v for p in pts]
                return max(a)-min(a)
            w,d=width(math.cos(a),math.sin(a)),width(-math.sin(a),math.cos(a))
            if key==YN+'GATE-W':
                a+=math.pi/2
                w,d=d,w
            self.roof(key,x,y,w,d,self.data['heights'][key],levels,a,tower=levels==9)
        for k,x,y in [('west',461,-898),('east',533,-905)]:
            self.roof(CH+k+'-que',x,y,17,15,13,1,-.088)
        for row in self.rows.values():
            k=row['id']
            if self.flat or not k.startswith((YN+'WALL-','geo-palace-walls')):
                continue
            for a,b in zip(row['path'],row['path'][1:]):
                segs=[(a,b)]
                if k.startswith('geo-palace') and a[0]<500<b[0] and a[1]<-800:
                    segs=[([528,-862],b)]
                if k.startswith('geo-palace') and a[0]<478<b[0]<500 and a[1]<-800:
                    segs=[(a,[478,-860.5])]
                for p,q in segs:
                    z=4.8 if k.startswith(YN) else 7
                    body=self.path([p,q,[*q,z],[*p,z]],'url(#plaster)','#86633d',.9)
                    body+=self.path([p,q],'none','#515b57',max(2,self.s*1.9),z)
                    self.add([(p[0]+q[0])/2,(p[1]+q[1])/2],'mass',body,k)

    def planting(self):
        for i,o in enumerate(self.data['placements']):
            x,y,a=o['x'],o['y'],o['angle']
            if not overlap(self.box,bounds(o['footprint'])):
                continue
            layer,k=o['layer'],o['id']
            if o['kind']=='roof':
                if o['group']=='P-HALL':
                    layer='mass'
                self.roof(k,x,y,o['w'],o['h'],o['z'],1,a,layer)
                continue
            r=o['w']*.5*self.s
            cx,cy=self.pt([x,y])
            shade=f'<ellipse cx="{n(cx+r*.44)}" cy="{n(cy-r*.36)}" rx="{n(r*1.09)}" ry="{n(r*.73)}" fill="#63562e" opacity=".19"/>'
            bed=f'<ellipse cx="{n(cx)}" cy="{n(cy)}" rx="{n(r)}" ry="{n(r*self.sin)}" fill="#94a155" opacity=".34"/>'
            self.shadows.append(self.group(layer,bed))
            sc=r/100
            if self.flat:
                body=f'<circle cx="{n(cx)}" cy="{n(cy)}" r="{n(r*.9)}" fill="'+dict(herb='#c4b76e',pine='#3e6753',broad='#7c9147',bamboo='#a2ac57')[o['kind']]+'" fill-opacity=".88" stroke="#f8efd2" stroke-width=".8"/>'
            else:
                body=f'<use href="#{o["kind"]}{i%4}" transform="translate({n(cx)} {n(cy)}) scale({round(sc,5)})"/>'
            self.add((x,y),layer,body,k,shade)


    def labels(self):
        marks={
            'city':[(505,-850,408,188,'宫城与御道'),(138,-1595,432,445,'永宁寺'),
                    (10800,-730,1194,226,'阳渠东段'),(1660,-4000,835,568,'洛南道路'),
                    (-4330,-1500,206,335,'城西水道')],
            'districts':[(505,-850,592,294,'宫城南门'),(138,-1595,509,607,'永宁寺'),
                         (2770,-156,1162,294,'城东阳渠'),(490,-3920,896,903,'洛水两岸'),
                         (-4330,-1500,220,357,'西郭')],
            'palace':[(514,-285,234,126,'太极殿'),(505,-684,209,548,'三号门残存尺度'),
                      (504,-763,209,669,'二号宫门'),(503,-858,232,855,'阊阖门'),
                      (750,-907,1318,995,'宫前横街'),(495,-1055,756,1170,'御道方向'),
                      (820,-448,1315,364,'东侧庭院试排')],
            'gate': [(503,-859,764,140,'阊阖门 · 三门道'),(459,-900,356,520,'西阙'),
                     (533,-903,1180,534,'东阙'),(502,-911,1210,816,'纵道断笔'),
                     (396,-902,208,755,'宫前横街'),(502,-983,690,987,'御道')],
            'temple':[(149,-1505,287,218,'佛殿'),(138,-1595,280,493,'九层木塔 · 基座'),
                       (124,-1715,512,1016,'南门'),(29,-1584,167,658,'西门'),
                       (236,-1620,1336,701,'东门标位'),(279,-1532,1330,341,'寺东沟'),
                       (157,-1426,993,88,'北墙 · 不补门址')]}
        out=[]
        for x,y,tx,ty,text in marks[self.view]:
            if self.flat and not self.city:
                ty*=self.h/(1560*CAMERAS[self.view][3]/CAMERAS[self.view][2])
            px,py=self.pt([x,y])
            width=len(text)*23+36
            out.append(f'<path d="M{n(px)} {n(py)}L{tx} {n(ty)}" fill="none" stroke="#745034" stroke-width="1.7"/>'
                       f'<circle cx="{n(px)}" cy="{n(py)}" r="5" fill="{RUST}" stroke="{PAPER}" stroke-width="2"/>'
                       f'<rect x="{tx-width/2}" y="{n(ty-22)}" width="{width}" height="44" rx="4" fill="{PAPER}" stroke="#ad946d"/>'
                       f'<text x="{tx}" y="{n(ty+8)}" text-anchor="middle" font-size="22" font-weight="600" fill="{INK}">{text}</text>')
        ux,uy=self.b,-self.a*self.sin
        out.append(f'<path d="M1460 117 l{n(ux*50)} {n(uy*50)}" stroke="{INK}" stroke-width="3"/>'
                   f'<text x="1460" y="56" fill="{INK}" font-size="21" text-anchor="middle">北</text>')
        self.out.append(self.group('notes',''.join(out)))

    def render(self):
        self.ground()
        if not self.city:
            self.architecture()
            self.planting()
            self.out.extend(self.shadows)
            self.out.extend(body for _,body in sorted(self.objects,key=lambda t:t[0]))
        self.labels()
        self.out.append(f'<g data-layer="caption"><rect x="20" y="{self.h-48}" width="520" height="34" fill="{PAPER}" opacity=".94"/>'
                        f'<text x="33" y="{self.h-24}" font-size="18" fill="{INK}">盛时洛阳　·　R32 研究试绘　/　图面位置与高度仅供比较</text></g>')
        return ('\n'.join(self.out)+'</svg>').encode()


def plate(data, view):
    return Plate(data,view).render()
