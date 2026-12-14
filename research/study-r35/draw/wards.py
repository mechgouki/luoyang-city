# -*- coding: utf-8 -*-
"""R35.2 – Anonymous ward types, drawn as editable SVG linework.
Run 'python3 wards.py' with no third-party packages. Drawing ratios are
illustrative. A shared pair of oblique page axes keeps the signs consistent.
"""
from pathlib import Path
from math import sin,cos,pi,atan2,hypot
from random import Random
from contextlib import contextmanager
from collections import defaultdict
INK='#433930'; LIGHT='#f3e1bd'; DUST='#b48d5d'; EARTH='#ddbf8e'
MODELS=['estate','court','cottage','market','inn','farm']
OUT=Path(__file__).resolve().parent
def start(name,w,d,rot=.159):
    global q,write,xy,index,model,R,U,C,I,W,D,A
    model=name;W=w;D=d; A=rot
    R=Random('north-luoyang-'+name);U=R.uniform;C=R.choice;I=R.randint
    q=[];write=q.append;xy=[];index=defaultdict(int)
def fmt(v):
    t=f'{v:.3f}'.rstrip('0').rstrip('.')
    return '0' if t=='-0' else t
@contextmanager
def section(k,layer=False):
    index[k]+=1; key=model+'-'+k+'-'+str(index[k])
    opt=f' inkscape:groupmode="layer" inkscape:label="{k}"' if layer else ''
    write(f'<g id="{key}"{opt}>')
    yield
    write('</g>')
def P(u,v,z=0):
    return (u+.47*v,A*u-.53*v-.91*z)
def add(p,x=0,y=0):return p[0]+x,p[1]+y
def lerp(a,b,t):return tuple(x+(y-x)*t for x,y in zip(a,b))
def blend(a,b,t):return '#'+''.join(f'{min(255,max(0,round(int(a[i:i+2],16)*(1-t)+int(b[i:i+2],16)*t))):02x}' for i in [1,3,5])
def tint(a,t):return blend(a,LIGHT if t>0 else INK,abs(t))
def attrs(c,k,l,a):
    return (f' fill="{c}"' if c!='none' else '')+(f' stroke="{k}" stroke-width="{fmt(l)}"' if k else '')+(f' opacity="{fmt(a)}"' if a<1 else '')
def brush(pts,c=INK,w=.026,a=1):
    parts=[]
    for p in pts:
        if not p:continue
        xy.extend(p)
        parts.append('M'+' '.join(fmt(x)+','+fmt(y)for x,y in p))
    if parts:write('<path d="' + ''.join(parts)+'"'+attrs('none',c,w,a) + '/>')
def line(p,c=INK,w=.026,a=1):brush([p],c,w,a)
def poly(p,c,k=INK,w=.026,a=1):
    xy.extend(p)
    write('<polygon points="'+' '.join(fmt(x)+','+fmt(y)for x,y in p)+'"'+attrs(c,k,w,a) + '/>')
def oval(p,rx,ry,c,k=None,w=.022,a=1):
    x,y=p;xy.extend([(x-rx,y-ry),(x+rx,y+ry)])
    write(f'<ellipse cx="{fmt(x)}" cy="{fmt(y)}" rx="{fmt(rx)}" ry="{fmt(ry)}"'+attrs(c,k,w,a) + '/>')
def path(p,c=INK,w=.026,a=1):line([P(*pt) for pt in p],c,w,a)
def face(p,c,k=INK,w=.026,a=1):poly([P(*pt) for pt in p],c,k,w,a)
def mat(x,y,w,d,c,z=0,k=None,t=.024,a=1):face([(x,y,z),(x+w,y,z),(x+w,y+d,z),(x,y+d,z)],c,k,t,a)
def box(x,y,w,d,h,c,z=0,edge=INK,t=.022):
    face([(x,y,z),(x+w,y,z),(x+w,y,z+h),(x,y,z+h)],c,edge,t)
    face([(x+w,y,z),(x+w,y+d,z),(x+w,y+d,z+h),(x+w,y,z+h)],tint(c,-.38),edge,t)
    mat(x,y,w,d,tint(c,.40),z+h,edge,t)
def shade(x,y,w,d,h=1,k=.25):
    s=h*.49
    face([(x,y),(x+.9*s,y-.12*s),(x+w+.9*s,y-.12*s),(x+w+.9*s,y+d-.12*s),(x+w,y+d),(x,y+d)],'#64533b',None,0,k)
def end():
    assert all(hi>lo for lo,hi in [(min(xs),max(xs)) for xs in zip(*xy)])
    X,Y=zip(*xy);s=min(1114/(max(X)-min(X)),555/(max(Y)-min(Y)))
    offset=(600-s*(min(X)+max(X))*.5,320-s*(min(Y)+max(Y))*.5)
    head=('<svg xmlns="http://www.w3.org/2000/svg" xmlns:inkscape="http://www.inkscape.org/namespaces/inkscape" version="1.1" width="1200" height="640" viewBox="0 0 1200 640">'
          f'<g id="{model}-drawing" fill="none" stroke-linejoin="round" stroke-linecap="round" transform="translate({fmt(offset[0])} {fmt(offset[1])}) scale({s:.7f})">')
    data='\n'.join([head,*q,'</g></svg>'])+'\n'
    (OUT/(model+'.svg')).write_text(data,encoding='utf8')
    print(model,len(data),f'{s:.2f}')

def ground(border=1):
    with section('ground',True):
        # Chamfered corners distinguish these typology plates from a plot map.
        shape=[(.4*border,0),(W-border,0),(W,.62*border),(W,D-.46*border),(W-.52*border,D),(.64*border,D),(0,D-.72*border),(0,.52*border)]
        face([(x+.10,y-.12)for x,y in shape],'#aa875f',None,.02,.3)
        face(shape,'#e7d3ac','#bca17b',.035)
        for _ in range(int(W*D*.24)):
            x=U(.81,W-.8); y=U(.48,D-.5)
            oval(P(x,y),U(.085,.6),U(.03,.175),C(['#c1a070','#f4dfbc','#dac389','#bfa577','#faf0d4']),None,0,U(.2,.58))
        lines=[]
        for _ in range(int(W*D*.48)):
            x=U(.7,W-.7);y=U(.4,D-.3);d=U(.02,.15)
            lines.append((P(x,y),P(x+d,y+U(-.03,.05))))
        brush(lines,'#856e4d',.023,.42)
def track(x,y,w,dx=0):
    with section('wheel-ruts'):
        for offset in [-w/2,w/2]:
            a=[]
            for i in range(13):
                a.append(P(x+offset+dx*i/12+U(-.04,.04),y*i/12))
            line(a,'#9b7647',.102,.29)
            line([add(p,-.06,0)for p in a],'#fcf3dd',.052,.61)
def flagstones(x,y,w,d,n=4,m=5):
    with section('paving'):
        for i in range(n):
            for j in range(m):
                mat(x+w*i/n,y+d*j/m,w/n-.02,d/m-.024,C(['#b7aa95','#c9bca3','#d4c7af','#c4b69f']),.015,'#847965',.018,.92)
def irregular(p,w,h,c,rot=0,n=13,a=1,k=None,t=.02):
    poly([add(p,cos(r)*w*U(.76,1.14)+sin(r)*rot,sin(r)*h*U(.74,1.13)) for r in [i*pi*2/n for i in range(n)]],c,k,t,a)
def grass(x,y,h=.26):
    p=P(x,y);oval(add(p,.12),h*.86,h*.21,'#5f563d',a=.34)
    brush([[p,add(p,U(-1.2,1.2)*h,-h*U(.25,.93))]for _ in range(I(4,8))],C(['#75804c','#8a8c47','#677044','#827847']),.034)
def crown(p,h,c,fruit=False):
    irregular(p,h,h*.78,tint(c,-.52),h*.05,16,k='#4e5232',t=h*.023)
    for i in range(7):
        r=i*pi*2/7
        cen=add(p,cos(r)*h*.52,sin(r)*h*.39)
        color=tint(c,-.14-.22*sin(r)-.18*cos(r))
        irregular(cen,h*.54,h*.43,color,h*.09,13)
    for i in range(20):
        r=U(0,pi*2);dist=U(.22,.83)
        cen=add(p,cos(r)*h*dist-h*.14,sin(r)*h*dist*.68-h*.14)
        irregular(cen,h*U(.13,.31),h*U(.11,.22),tint(c,U(-.08,.42)-.11*sin(r)),0,8)
    speck=[];dark=[]
    for i in range(42):
        r=U(0,pi*2);d=U(.13,.98);u=cos(r)*h*d;v=sin(r)*h*d*.68
        a=add(p,u-.09*h,v-.08*h)
        qpt=add(a,h*U(.018,.085),h*U(-.06,.06))
        (speck if u+v<U(-.3,.42)*h else dark).append([a,qpt])
    brush(speck,'#eee1a2',.041*h,.69);brush(dark,'#293d2e',.03*h,.56)
    if fruit:
        for _ in range(I(1,4)):oval(add(p,U(-h,h)*.68,U(-h,h)*.49),h*.06,h*.057,'#b55933','#6c4e28',h*.015)
def tree(x,y,h=5,r=.34,fruit=False,slender=False):
    with section('tree'):
        p=P(x,y);d=h*r; c=C(['#8b9148','#7d8a4f','#8c985a','#768352','#879549']) if not slender else '#58704e'
        for i in range(7):
            irregular(add(p,h*.29+U(-d,d)*.57,U(-.25,.35)*d),d*.62,d*.29,'#705e3a',0,15,.19)
        pts=[p,add(p,-.026*h,-.21*h),add(p,.03*h,-.44*h),add(p,-.04*h,-.72*h)]
        for w,col in [(.038,INK),(.028,'#836446'),(.012,'#b89360')]:
            line([add(v,-.014*h if w<.015 else 0)for v in pts],col,w*h)
        roots=[[p,add(p,.045*h,.004*h)],[p,add(p,-.043*h,.019*h)]]
        brush(roots,'#715732',h*.023)
        for i in range(3):
            h0=h*(.25+i*.13)
            side=(-1 if i%2==0 else 1)
            line([add(p,0,-h0),add(p,side*d*.46,-h0-h*.075),add(p,side*d*.61,-h0-h*.23)],'#604732',h*.023)
        if slender:
            for i in range(8):
                crown(add(p,0,-h*(.34+.082*i)),d*(1.05-.10*i),tint(c,U(-.32,.17)))
        else:
            for u,v,b in [(-.58,-.52,.58),(.51,-.57,.69),(-.24,-.71,.65),(.23,-.80,.62),(-.53,-.74,.50),(-.12,-.55,.59)]:
                crown(add(p,d*u,h*v),d*b,tint(c,U(-.14,.14)),fruit)
def bush(x,y,h=.72):
    p=P(x,y);oval(add(p,.20),h*.91,h*.21,'#6e603c',a=.46)
    crown(add(p,0,-.36*h),h*.64,C(['#8e9049','#839450','#91985b','#66784b']))
def wall(x1,y1,x2,y2,h=1.9,t=.31,tile=False):
    with section('wall'):
        vert=abs(x1-x2)<.01
        assert vert or abs(y1-y2)<.01
        if vert:
            x=x1-t/2;y=min(y1,y2);w=t;d=abs(y1-y2)
        else:x=min(x1,x2);y=y1-t/2;d=t;w=abs(x1-x2)
        c='#e8cfa0' if tile else '#d6af76'
        shade(x,y,w,d,h,.26);box(x,y,w,d,h,c,.01)
        box(x,y,w,d,.21,'#a6906e',0)
        lines=[]
        for j in range(1,int(h/.30)):
            z=.3*j
            if vert:lines.append([P(x+w,y,z),P(x+w,y+d,z)])
            else:lines.append([P(x,y,z),P(x+w,y,z)])
        brush(lines,'#806849',.017,.43)
        for _ in range(int((w+d)*1.6)):
            z=U(.26,h-.17);a=U(.04,max(w,d)-.12);b=min(max(w,d),a+U(.08,.53))
            if vert:path([(x+w,y+a,z),(x+w,y+b,z)],'#664d35',.038,.22)
            else:path([(x+a,y,z),(x+b,y,z)],'#755133',.04,.27)
        box(x-.058,y-.058,w+.116,d+.116,.092,'#656a64'if tile else '#b9915c',h)
        if tile:
            if vert:face([(x-.11,y,h+.06),(x,y,h+.25),(x,y+d,h+.25),(x-.11,y+d,h+.06)],'#778182')
            else:face([(x-.048,y-.1,h+.06),(x-.048,y+.14,h+.25),(x+w+.048,y+.14,h+.25),(x+w+.048,y-.1,h+.06)],'#626c6c')
            path([(x,y,h+.24),(x+w-t,y+d-t,h+.24)],'#494f52',.08)
def sticks(x,y,dx,dy,h=1.14):
    with section('palisade'):
        n=max(2,round(hypot(dx,dy)/.32))
        for i in range(n+1):
            a=x+dx*i/n;b=y+dy*i/n
            q=P(a,b);z=add(P(a,b,h*U(.88,1.12)),U(-.045,.045))
            line([q,add(q,.38*h,.03*h)],'#6c5838',.07,.34)
            line([q,z],INK,.114);line([q,z],'#a27749',.076)
        for z in [.35*h,.81*h]:
            path([(x,y,z),(x+dx,y+dy,z)],INK,.10)
            path([(x,y,z+.01),(x+dx,y+dy,z+.01)],'#a7784f',.054)
def pond(x,y,w,d):
    with section('garden-pool'):
        edge=[]
        for i in range(39):
            r=i*2*pi/39;s=.90+.088*cos(3*r)+.085*sin(5*r)
            edge.append(P(x+w*s*cos(r),y+d*s*sin(r)))
        poly(edge,'#80998d','#a49668',.42)
        poly(edge,'#83a99b','#495f54',.058)
        poly([lerp(P(x,y),p,.83)for p in edge],'#6d978e',None)
        for p in edge:
            if U(0,1)<.63:irregular(p,U(.12,.32),U(.08,.19),C(['#c4af8b','#b59c7c','#a39479']),0,8,k='#6a624a')
        for j in range(36):
            p=P(x+w*U(-.62,.61),y+d*U(-.55,.56))
            if j<11:oval(p,.17,.077,C(['#859751','#707b47']),'#546548',.017)
            else:line([p,add(p,U(.16,.59),U(-.024,.042))],'#dce2c3',.026,.65)

def roof(F,w,d,z,style='tile',e=.47,hip=0):
    with section('roof-'+style):
        straw=style=='straw'
        crest=d/2; rise=(d+e*2)*(.207 if straw else .177)
        low=(.05 if straw else .098)
        pal={'straw':('#ceb17a','#9d774a','#efd498','#a17d50'),
             'tile':('#69716f','#4c5453','#a5aba0','#343b3b'),
             'estate':('#626d70','#475356','#939e9a','#323d41'),
             'old':('#827e6c','#5b584d','#abac96','#3a403a')}
        col,side,shine,edge=pal[style]
        # Eaves curve slightly only at the last portion of the overhang.
        def qpt(u,t,back=False):
            end=abs(2*u-1)**7
            v=crest+((d/2+e)*t*(1 if back else -1))
            h=z+rise*(1-t)-(.00 if straw else .16*rise)*sin(pi*t)+low*end*(1.2 if hip else .64)
            return F(-e+(w+e*2)*u+hip*(1-t)*(1-2*u),v,h)
        ridge=[qpt(i/12,0)for i in range(13)]
        rear=[qpt(i/12,1,True)for i in range(13)];front=[qpt(i/12,1)for i in range(13)]
        poly(ridge+rear[::-1],tint(side,-.14),INK,.042)
        nrear=round((w+e*2)/(.10 if straw else .18))
        brush([[qpt(j/nrear,0),qpt(j/nrear,1,True)] for j in range(1,nrear)],edge,.036,.72)
        brush([[add(qpt(j/nrear,0),-.023),add(qpt(j/nrear,1,True),-.023)] for j in range(1,nrear)],shine,.022,.34)
        line(rear,edge,.07)
        if hip:
            for i in [0,12]:
                poly([rear[i],ridge[i],front[i]],side,INK,.04)
                m=int(d/.22)
                for j in range(m):
                    a=lerp(rear[i],front[i],j/m)
                    line([ridge[i],a],edge,.038,.72)
        def span(u):return [qpt(u,t)for t in [0,.25,.5,.75,1]]
        poly(ridge+span(1)[1:]+front[::-1][1:]+span(0)[::-1][1:],col,edge,.032)
        m=round((w+2*e)/(.085 if straw else .175))
        for j in range(m):
            t=j/m
            if U(0,1)<.23:
                k=j+1;strip=span(j/m)+span(k/m)[::-1]
                poly(strip,tint(col,U(-.34,.21)),None)
        if straw:
            ls=[[],[],[]]
            for j in range(m*2):
                u=U(.02,.98); t=U(.01,.98)
                a=qpt(u,t);b=qpt(u+U(-.008,.008),min(t+U(.12,.48),1.02))
                ls[I(0,2)].append([a,b])
            for j,f in enumerate([side,shine,'#997343']):brush(ls[j],f,.038,.68)
            for t in [.25,.7]:
                line([qpt(i/18,t)for i in range(19)],'#906a43',.055)
            for j in range(1,max(2,int(w/.83))):line(span(j/int(w/.83)),side,.064)
            eaves=[add(qpt(i/m,1),0,U(.07,.22))for i in range(m+1)]
            poly(front+eaves[::-1],side,'#755a39',.022)
        else:
            for t in [.15,.32,.50,.67,.82,.95]:line([qpt(i/12,t) for i in range(13)],edge,.019,.69)
            ls=[span(i/m) for i in range(m+1)]
            brush(ls,edge,.061,.83)
            brush([[add(a,-.016,-.024)for a in pp]for pp in ls],shine,.025,.85)
            poly(front+[add(p,0,.117)for p in front[::-1]],side,INK,.028)
            for j in range(m):
                pos=add(qpt(j/m,1),0,.041)
                oval(pos,.059,.046,edge,INK,.016)
                oval(add(pos,-.01,-.009),.031,.023,shine)
            for p in [span(0),span(1)]:
                line(p,edge,.086)
                line([add(a,-.02,-.015)for a in p],shine,.031)
        line(ridge,edge,.155 if straw else .16)
        line([add(p,-.009,-.025)for p in ridge],shine,.070)
        for i in [0,-1]:
            q0=ridge[i]
            if style=='estate':
                delta=.14*(-1 if i==0 else 1)
                poly([add(q0,-delta,.01),add(q0,-delta*.35,-.14),add(q0,delta,-.23),add(q0,delta*.6,-.04),q0],side,edge,.05)
def structure(x,y,w,d,h,bays,style='tile',kind='house',wing=False,pl=.25,hip=0,over=None):
    with section(kind):
        noble=style=='estate';straw=style=='straw'
        def F(a,b,c=0):return P(x-b,y+a,c) if wing else P(x+a,y+b,c)
        def front(u,v,W,H,b,c,k=INK,sz=.023):poly([F(u,b,v),F(u+W,b,v),F(u+W,b,v+H),F(u,b,v+H)],c,k,sz)
        def beam(u,v,b,dz,width=.126,color=None):
            pts=[F(u,b,v),F(u,b,v+dz)]
            line(pts,INK,width+.045);line(pts,color or wood,width)
            line([add(p,-width*.23,0)for p in pts],tint(color or wood,.3),width*.21)
        over=over if over is not None else (.73 if noble else .48 if not straw else .36)
        half=w*.5; gap=w/bays; ez=pl+h; pitch=(d+2*over)*(.207 if straw else .177)
        wood='#884531' if noble else '#795134'if not straw else '#795936'
        paper='#e9d7af' if not noble else '#eddfc1'
        piers=.18 if noble else .143 if not straw else .107
        portico=.68 if noble else .31 if not straw else .16
        openwork=kind in ('gate','barn','gallery','stall')
        with section('platform'):
            mx,my,mw,md=(x-d,y,d,w) if wing else (x,y,w,d)
            shade(mx-.32,my-.31,mw+.64,md+.58,h+.35,.31)
            base='#b9ab8e'if not straw else '#b89c6e'
            box(mx-.22,my-.27,mw+.44,md+.47,pl,base)
            if pl>.29:
                for j in range(int(w/.65)):
                    line([F(j*.65,-.269,0),F(j*.65,-.269,pl)],'#7a6b52',.023)
                box(mx-.29,my-.34,mw+.58,md+.60,.09,'#ddccae',pl-.09)
                n=max(2,round(pl/.16));sx=half-gap*.5
                for j in range(n):
                    if wing:box(x+.31+.25*j,y+sx-.22,.255,gap+.44,pl*(1-j/n),base)
                    else:box(x+sx-.20,y-.56-.25*j,gap+.4,.25,pl*(1-j/n),base)
        with section('gable'):
            end=0 if wing else w
            wallshade=tint(paper,-.40 if not wing else .1)
            if not openwork:
                poly([F(end,0,pl),F(end,d,pl),F(end,d,ez),F(end,d/2,ez+pitch-.07),F(end,0,ez)],wallshade,INK,.039)
                poly([F(end,0,pl),F(end,d,pl),F(end,d,pl+.28),F(end,0,pl+.28)],tint(wallshade,-.37),None)
                if not hip:
                    line([F(end,0,ez-.24),F(end,d,ez-.24)],wood,.17)
                    line([F(end,d/2,ez-.24),F(end,d/2,ez+pitch)],wood,.145)
                    for z in [.25,.75]:
                        line([F(end,d*z,ez-.24),F(end,d*z,ez+pitch*.46)],wood,.075)
                # Mortised small openings in the exposed end wall.
                if kind in ('store','room','wing','home'):
                    for ca in [.35,.65]:
                        y0=ca*d;z0=pl+h*.6
                        poly([F(end,y0-.40,z0-.32),F(end,y0+.40,z0-.32),F(end,y0+.40,z0+.32),F(end,y0-.40,z0+.32)],'#473d2d',wood,.073)
                        for inc in [-.24,-.08,.08,.24]:line([F(end,y0+inc,z0-.30),F(end,y0+inc,z0+.30)],'#b68d59',.045)
            else:
                for p in range(bays+1):beam(p*gap,pl,d,h,piers)
                line([F(0,d,ez-.21),F(w,d,ez-.21)],wood,.22)
                if kind=='barn':front(0,pl,w,h,d-.025,'#9c805a')
                if kind in ('stall','barn') and not wing:
                    poly([F(w,0,ez),F(w,d/2,ez+pitch-.09),F(w,d,ez),F(w,d,ez-.06),F(w,0,ez-.06)],'#957049',INK,.033)
                    line([F(w,0,ez-.09),F(w,d,ez-.09)],wood,.13)
                    for u in [0,w]:
                        line([F(u,0,ez-.66),F(u,d*.23,ez-.07)],wood,.087)
                        line([F(u,d*.65,ez-.07),F(u,d,ez-.71)],wood,.10)
                if kind=='stall':
                    poly([F(0,0,pl),F(0,d,pl),F(0,d,ez),F(0,0,ez)],'#916f4c',INK,.033)
                    poly([F(w,d*.39,pl),F(w,d,pl),F(w,d,ez),F(w,d*.39,ez)],'#926d46',INK,.03)
                    line([F(w,d*.39,pl),F(w,d*.39,ez)],wood,.14)
                    front(0,pl,w,h,d-.03,'#5c4a36')
                    for slot in [.5,1.3,2.1]:
                        line([F(0,d-.1,pl+slot),F(w,d-.1,pl+slot)],'#96734c',.09)
                    for t in range(int(w/.7)):
                        for sl in [.5,1.3]:
                            front(t*.7+.06,sl+pl,.44,U(.2,.57),d-.15,C(['#caa266','#a3734f','#cfb98f','#84503a']))
        with section('front'):
            if not openwork:
                front(0,pl,w,h,portico,tint(paper,-.27) if wing else paper)
                front(0,pl,w,.23,portico-.01,'#98866b')
                for j in range(bays):
                    mid=gap*(j+.5);door=(j==(bays-1)//2 or kind in ('rooms','store') or noble and bays>4 and abs(mid-half)<gap*1.42)
                    lp=gap*(.61 if door else .57)
                    b0=pl if door else pl+h*.32
                    th=h*(.763 if door else .415)
                    if not door and straw:lp*=.68;th*=.76;b0+=.24
                    x0=mid-lp*.5
                    front(x0,b0,lp,th,portico-.02,'#3b3326',wood,.126 if noble else .087)
                    if door:
                        isopen=(kind in ('rooms','store') and j==1 or (not wing and j==bays//2))
                        if isopen:
                            front(x0+.05,b0+.02,lp*.28,th-.05,portico-.04,tint(wood,-.33))
                            front(x0+lp*.82,b0+.02,lp*.165,th-.05,portico-.04,wood)
                        else:
                            for i in range(8):front(x0+lp*i/8,b0,lp/8,th,portico-.04,tint(wood,U(-.22,.12)),INK,.019)
                            for i in [.15,.84]:front(x0,b0+th*i,lp,.078,portico-.046,tint(wood,.19))
                            beam(mid,b0,portico-.05,th,.054,tint(wood,-.54))
                            for v in [-1,1]:oval(F(mid+v*.095,portico-.066,b0+th*.48),.04,.052,'#bc9d59',INK,.012)
                    else:
                        n=max(4,round(lp/.16))
                        for i in range(1,n):beam(x0+lp*i/n,b0,portico-.04,th,.033,'#a07b52')
                        if noble:front(x0,b0+th*.47,lp,.055,portico-.08,tint(wood,.31))
                    if j>0:beam(j*gap,pl,portico,h,.078,wood)
                front(0,pl+h*.78,w,h*.22,portico-.10,'#59452e',None)
                if noble:
                    for t in [pl+h*.285,pl+h*.745]:
                        for j in range(bays):
                            if not (j==(bays-1)//2 or bays>4 and abs(gap*(j+.5)-half)<gap*1.42):
                                front(j*gap,t,gap,.09,portico-.16,'#9d5937')
                # A flat translucent shadow under the eaves.
                poly([F(0,portico,ez),F(w,portico,ez),F(w,portico,ez-.82),F(0,portico,ez-.94)],'#33291e',None,0,.23)
            if kind in ('stall','barn'):
                for j in range(bays):
                    front(j*gap,ez-.75,gap,.69,0,'#674d32')
                    for i in range(8):
                        a=j*gap+i*gap/8
                        front(a,ez-.72,gap/8,.67,0,tint('#996d43',U(-.22,.16)))
                if kind=='stall':
                    for j in range(bays):
                        u=j*gap+.13
                        front(u,pl,gap-.26,.54,.13,'#946438')
                        for i in range(7):
                            front(u+i*(gap-.26)/7,pl,(gap-.26)/7,.52,.12,tint('#9f7449',U(-.19,.13)))
                        front(u-.05,pl+.55,gap-.16,.09,.11,'#bb976a')
                        for i in range(5):
                            jar(x+u+(i+.47)*(gap-.26)/5,y+.35,U(.35,.68),C(['black','glaze','earth','ice']),pl+.68)
            for j in range(bays+1):
                xx=j*gap
                beam(xx,pl,0,h,piers)
                beam(xx,pl,0,.13,piers+.089,'#a69779')
                if noble:
                    for wi,z0 in [(.28,.44),(.50,.33),(.72,.20)]:
                        front(xx-wi/2,ez-z0,wi,.13,-.04,tint(wood,.08))
                elif not straw:
                    front(xx-.16,ez-.28,.32,.106,-.045,'#845838')
            if kind=='gallery':
                for x1,x2 in [(0,w*.33),(w*.67,w)]:
                    for i in range(6):
                        u=x1+(x2-x1)*i/5
                        beam(u,pl,.01,.59,.063 if i in (0,5) else .031,wood)
                    for zz in [.15,.59]:
                        line([F(x1,.01,pl+zz),F(x2,.01,pl+zz)],INK,.099)
                        line([F(x1,.01,pl+zz),F(x2,.01,pl+zz)],'#aa6038',.065)
            front(-.11,ez-.18,w+.22,.16,-.05,wood)
            front(-.12,ez-.036,w+.24,.07,-.07,tint(wood,.22))
            if not wing:
                for v in [d*.5,d-.034]:beam(w,pl,v,h,piers*.8)
            if wing:
                for v in [d*.5,d-.034]:beam(0,pl,v,h,piers*.8)
        roof(F,w,d,ez+.13,style,over,hip)

def jar(x,y,s=.84,kind='earth',base=0):
    p=P(x,y,base);color={'earth':'#a2603d','glaze':'#5c7266','ice':'#dbcaab','black':'#6d5f50'}[kind]
    oval(add(p,.14*s,.012*s),.41*s,.125*s,'#564329',a=.33)
    profile=[(.194,0),(.28,.17),(.33,.48),(.28,.60),(.12,.68),(.158,.78)]
    poly([add(p,a*s,-b*s)for a,b in profile]+[add(p,-a*s,-b*s)for a,b in profile[::-1]],color,INK,.024)
    poly([add(p,a*s,-b*s)for a,b in profile]+[add(p,.028*s,-.78*s),add(p,.14*s,-.47*s),add(p,.06*s,0)],tint(color,-.4),None)
    line([add(p,-.18*s,-.34*s),add(p,-.20*s,-.51*s),add(p,-.10*s,-.64*s)],tint(color,.66),s*.057)
    oval(add(p,0,-.78*s),.185*s,.062*s,'#443a2c',tint(color,.55),.035*s)
def basket(x,y,s=.68,fill='',base=0):
    p=P(x,y,base);u=lambda i,j:add(p,i*s,j*s)
    oval(u(.15,.02),.64*s,.23*s,'#514329',a=.36)
    poly([u(-.39,0),u(-.58,-.54),u(.58,-.54),u(.39,0)],'#b28a57',INK)
    for i in range(9):line([u(-.37+.097*i,0),u(-.53+.13*i,-.49)],'#70542f',.018)
    for k in [.14,.29,.43]:line([u(-.39-k*.27,-k),u(.39+k*.27,-k)],'#e1c387',.023)
    oval(u(0,-.54),.58*s,.225*s,'#785631','#6b4a30',.035)
    if fill:
        for j in range(14):oval(u(U(-.38,.35),U(-.72,-.42)),.102*s,.09*s,tint(fill,U(-.17,.32)),'#664e34',.013)
def cart(x,y,s=1):
    with section('wagon'):
        mat(x-.17,y-.16,s*2.48,s*1.84,'#655134',k=None,a=.23)
        for yy in [.18,1.18]:
            path([(x-2.12*s,y+yy*s,.14*s),(x+.73*s,y+yy*s,.68*s)],INK,.11*s)
            path([(x-2.12*s,y+yy*s,.16*s),(x+.73*s,y+yy*s,.68*s)],'#ac8256',.064*s)
        for yy in [1.43,-.05]:
            if yy<0:
                box(x,y,2.26*s,1.41*s,.14*s,'#a27644',.72*s)
                for j in [1,0]:
                    for i in range(3):
                        box(x+i*.69*s+.10*s,y+.61*s*j+.10*s,.64*s,.60*s,U(.58,.81)*s,C(['#cdaf7c','#d6bc89','#bb9864']),.86*s)
                        box(x+(i*.69+.35)*s,y+.61*s*j+.11*s,.062*s,.59*s,.72*s,'#8d6239',.86*s)
                for i in range(8):path([(x+i*.32*s,y,.85*s),(x+i*.32*s,y,1.24*s)],'#64452b',.095*s)
                path([(x,y,1.18*s),(x+2.26*s,y,1.18*s)],'#63412e',.11*s)
            p=P(x+1.03*s,y+yy*s,.71*s)
            for i in range(12):
                a=i*pi/6;line([p,add(p,.65*s*cos(a),.62*s*sin(a))],INK,.052*s)
            oval(p,.66*s,.626*s,'none',INK,.116*s)
            oval(p,.645*s,.633*s,'none','#ad8248',.051*s)
            oval(p,.13*s,.125*s,'#7f5739',INK,.02*s)
def well(x,y,s=1):
    with section('well'):
        p=P(x,y);oval(add(p,.25*s),1.15*s,.56*s,'#695433',a=.38)
        for i in range(3):
            oval(add(p,0,-i*.22*s),s,.49*s,'#b7a68b','#77684c',.03)
        oval(add(p,0,-.49*s),s,.48*s,'#e0cca5','#77684c',.04)
        oval(add(p,0,-.49*s),.71*s,.32*s,'#60523c','#77684c',.021)
        for j in range(11):
            a=2*pi*j/11;line([add(p,cos(a)*s,.48*s*sin(a)-.49*s),add(p,.71*s*cos(a),.32*s*sin(a)-.49*s)],'#77684c',.026)
        for a in [-.84,.84]:
            path([(x+a*s,y,.53*s),(x+a*s,y,2.10*s)],INK,.13*s)
        path([(x-s,y,1.92*s),(x+s,y,1.92*s)],'#71492b',s*.22)
        path([(x,y+s*.09,1.91*s),(x,y+s*.1,.32*s)],INK,.032*s)
        oval(P(x+s,y,1.92*s),.093*s,.12*s,'#b2854d',INK,.04*s)


def person(x,y,s=1,flip=False,colour=None,action=False):
    with section('visitor'):
        coat=colour or C(['#975439','#846046','#686c62','#505954','#b79666','#674c3f','#768055'])
        p=P(x,y);f=-1 if flip else 1
        def v(a,b):return add(p,a*s*f,-b*s)
        def part(a,c):poly([v(*j)for j in a],c,INK,.019)
        oval(add(p,.24*s),.55*s,.119*s,'#665037',a=.39)
        for a in [-.13,.12]:
            line([v(a,.225),v(a,0),v(a+.14,.01)],INK,s*.095)
        part([(-.11,1.22),(-.24,.99),(-.18,.86),(-.29,.18),(.028,.15),(.28,.22),(.16,.89),(.18,1.18),(.07,1.24)],coat)
        part([(.043,1.18),(.18,1.16),(.14,.8),(.28,.23),(.085,.17),(.05,.75)],tint(coat,-.30))
        line([v(-.18,.8),v(.16,.81)],INK,.085*s)
        line([v(-.05,1.22),v(.108,1.01),v(.17,1.21)],'#dfc491',.046*s)
        if action:
            oval(v(.61,1.05),.07*s,.052*s,'#c69571',INK)
            part([(-.14,1.15),(-.19,.93),(.067,.72),(.55,.81),(.54,1.09),(.13,.946)],tint(coat,.14))
        else:
            part([(-.10,1.16),(-.24,1.08),(-.20,.65),(.21,.51),(.23,.8),(.018,.90)],tint(coat,.173))
            oval(v(.252,.772),.055*s,.052*s,'#c59467',INK,.018)
        oval(v(.02,1.34),.142*s,.167*s,'#d09a6a',INK,.019)
        part([(-.118,1.26),(-.18,1.38),(-.086,1.53),(.054,1.56),(.14,1.44),(.011,1.405),(-.047,1.272)],'#393328')
        oval(v(-.091,1.569),.098*s,.084*s,'#473928',INK,.021)
def awning(x,y,w,d,c,z=2.48):
    with section('awning'):
        shade(x,y,w,d,z,.34)
        for u in [x,x+w]:
            path([(u,y),(u,y,z+.17)],INK,.109)
            path([(u-.008,y),(u-.008,y,z+.18)],'#a4794c',.065)
            path([(u,y,z-.52),(u,y+.43,z+.16)],'#745131',.082)
            path([(u,y,z),(u,y+d,z+.44)],'#694727',.13)
        path([(x-.1,y,z),(x+w+.1,y,z)],INK,.15)
        def loc(a,b,fringe=0):
            sag=.192*sin(a*pi)+.054*sin(a*pi*5)+.075*sin(a*pi*11)
            return P(x+a*w,y+d*b,z+.47*b-sag*(1-b)-.15*sin(pi*b)-fringe)
        n=12
        for i in range(n):
            p=poly([loc((i+q)/n,k/4)for q in [0,1]for k in (range(5) if q==0 else range(4,-1,-1))],tint(c,U(-.045,.13)),None)
            line([loc(i/n,k/4)for k in range(5)],tint(c,-.32),.018,.66)
            poly([loc(i/n,0),loc((i+1)/n,0),loc((i+1)/n,0,.16),loc((i+.54)/n,0,.19),loc(i/n,0,.15)],tint(c,-.22),tint(c,-.48),.025)
        line([loc(i/n,0)for i in range(n+1)],tint(c,.43),.046)
        line([loc(0,0),loc(0,1),loc(1,1),loc(1,0)],tint(c,-.69),.026)
def marketgoods(x,y,w,kind):
    with section('market-counter'):
        shade(x,y,w,.89,.83)
        for u in [x+.24,x+w-.28]:
            for v in [y+.06,y+.58]:box(u,v,.13,.12,.66,'#735238')
        box(x,y,w,.7,.12,'#b58c5d',.67)
        box(x+.14,y,w-.32,.12,.09,'#79512e',.39)
        if kind=='vases':
            for i in range(round(w/.57)):jar(x+.28+i*.57,y+.34,U(.5,.86),C(['earth','black','glaze','ice']),.81)
        elif kind=='fruits':
            for i in range(round(w/.83)):basket(x+.44+i*.83,y+.38,.67,C(['#879244','#a85130','#c9a35a']),.8)
        else:
            for i in range(round(w/1.03)):
                for j in range(I(2,5)):
                    box(x+.07+i*1.03+U(-.04,.04),y+.093,.92,.51,.121,C(['#a66351','#a89069','#c7b47d','#708886','#c5a784','#8d7a56']),.81+j*.121)
                if i==2:face([(x+2.15,y-.01,.94),(x+2.9,y-.01,.94),(x+2.9,y-.01,.22),(x+2.16,y-.01,.13)],'#a06958')
def stack(x,y,s=1):
    with section('straw-stack'):
        p=P(x,y);f=lambda a,b:add(p,a*s,-b*s)
        oval(f(.24,0),1.12*s,.54*s,'#76512d',a=.37)
        shape=[f(-1,.14),f(-.94,1.05),f(-.63,1.76),f(-.23,2.09),f(.15,2.19),f(.72,1.69),f(1.04,.7),f(.96,.0),f(.34,-.26),f(-.39,-.23)]
        poly(shape,'#c79b56',INK,.034)
        poly(shape[4:9]+[f(.66,.76),f(.51,1.46)],'#a77b43',None)
        for i in range(62):
            a=U(-.9,.91)
            b=U(.0,.78)
            ht=2.13-a*a*1.4
            line([f(a,b),f(a*.89+U(-.062,.08),.44*b+ht*.49),f(a*.53+U(-.07,.07),ht)],C(['#d1ac60','#eacb80','#72522d']),.034,.81)
        for t in [.26,1.06]:
            line([f(a*.91,t+.19*a*a)for a in [-1,-.7,-.4,0,.4,.7,1]],'#805d38',.048)
def firewood(x,y,s=1):
    with section('firewood'):
        for j in range(3):
            for n in range(5-j):
                a=x+.25*n+j*.121
                p=P(a,y,.155+.221*j)
                line([p,P(a,y+s,.155+.221*j)],INK,.252)
                line([p,P(a,y+s,.155+.221*j)],tint('#86633e',U(-.27,.16)),.212)
                oval(p,.117,.11,'#c99863',INK,.026)
                oval(p,.055,.06,'#b18b5d','#765439',.021)
def sheep(x,y,s=1,flip=False):
    with section('sheep'):
        p=P(x,y)
        f=lambda a,b:add(p,a*s*(-1 if flip else 1),-b*s)
        oval(f(0,0),.67*s,.16*s,'#61462c',a=.39)
        for a in [-.42,-.25,.15,.31]:
            line([f(a,.45),f(a+U(-.08,.09),.05)],'#554535',s*.065)
        oval(f(0,.47),.524*s,.269*s,'#dcc99d',INK,.033)
        oval(f(-.04,.567),.449*s,.209*s,'#f1e3c4')
        for _ in range(14):
            oval(f(U(-.35,.33),U(.39,.66)),.04*s,.028*s,'#c0ac8d')
        oval(f(.455,.625),.135*s,.218*s,'#c3a372',INK,.025)
        line([f(.48,.62),f(.61,.537)],'#52432b',.16*s)
        oval(f(.535,.718),.028*s,.031*s,INK)
        line([f(.493,.732),f(.29,.73)],INK,.062*s)
        line([f(.345,.76),f(.462,.822)],'#a2804e',.051*s)
def crops(x,y,w,d,autumn=False):
    with section('planted-beds'):
        mat(x,y,w,d,'#bc9b69',k='#88704c',t=.029)
        groups=[]
        n=int(w/.63)
        for row in range(n):
            u=x+(row+.48)*w/n
            path([(u,y),(u,y+d)],'#866844',.335,.68)
            path([(u-.08,y),(u-.08,y+d)],'#e0bd82',.105,.64)
            for k in range(int(d/.36)):
                groups.append((u+U(-.067,.055),y+d-.27-k*.36))
        for u,v in sorted(groups,key=lambda pt:-pt[1]):
            p=P(u,v);v0=.62 if autumn else .32
            for i in range(4):
                h=U(.42,.96)*v0
                a=U(-.23,.21)
                tip=add(p,a,-h)
                line([p,add(p,a*.49,-h*.76),tip],C(['#778041','#879243','#72683a','#a69d4a']),.042)
                if autumn and i<2:line([tip,add(tip,.044,-.15)],C(['#eac676','#d1af50','#ded174']),.082)


def estate():
    start('estate',40,25,.135)
    ground()
    with section('garden',True):
        mat(26.68,2,11.4,21.6,'#728353',a=.34)
        mat(1.32,1.51,4.2,21.52,'#758849',a=.22)
        flagstones(13.96,0,2.62,16.82,4,26)
        flagstones(8.2,15.58,14.13,1.21,21,2)
        flagstones(5.26,6.12,9.03,1.14,13,2)
        flagstones(16.6,6.12,7.22,1.14,11,2)
        for i in range(18):
            irregular(P(29.16+.63*sin(i*.58),1.94+1.22*i),.77,.31,C(['#b89e75','#ccba90','#b3a683']),0,8,k='#836e51')
        pond(34.54,11.39,3.94,6.06)
        for _ in range(26):grass(U(30.1,31.27),U(6.3,17.63),U(.09,.39))
    with section('enclosure',True):
        wall(1.24,23.9,38.9,23.9,2.45,.43,True)
        wall(38.87,1.31,38.87,23.90,2.22,.41,True)
        wall(1.28,1.31,1.28,23.9,2,.36,True)
        for a,b,h in [(4.62,21.69,6.04),(2.97,19.97,5.11),(25.36,22.10,5.86),(26.91,21.09,4.87),(36.88,22.23,6.8),(33.45,22.1,6.24),(31.45,22.09,5.29)]:
            tree(a,b,h,.18 if a<28 else .28,False,a<28)
        for i in range(7):bush(27+i*1.73,20.38+U(-.96,.93),U(.64,1.38))
    with section('inner-court',True):
        structure(7.15,16.86,16.25,5.32,3.79,5,'estate','hall',False,.71,2.24)
        structure(30.61,18.22,4.42,2.68,2.73,1,'estate','gallery',False,.27,1.46,.51)
        for j in range(2):box(32.06,17.92-j*.26,1.55,.26,.21-.105*j,'#b8a27a')
        # Irregular stone group near the pond.
        for a,b,l in [(31.78,15.14,.65),(31.20,15.62,1.10),(30.49,15.61,.67)]:
            t=P(a,b)
            irregular(add(t,.3,0),l*.66,.25*l,'#574829',0,9,.35)
            p=[add(t,l*x,l*y)for x,y in [(-.45,.04),(-.49,-.38),(-.22,-.83),(.18,-.73),(.51,-.23),(.28,.06)]]
            poly(p,'#958973','#645944',.028);poly(p[:3]+[add(t,-.22*l,-.29*l)],'#b7a78e',None)
            poly([p[2],p[3],add(t,-.21*l,-.47*l)],'#e8d4af',None)
        structure(6.33,11.56,7.24,3.85,3.04,3,'estate','wing',True,.36,0,.48)
        structure(24.53,11.93,6.27,2.15,2.67,3,'estate','gallery',True,.21,0,.48)
        for e in [(22.83,14.21,.72),(20.52,14.51,.99),(7.61,14.49,.86),(10.9,14.36,1.17),(8.8,13.65,.64),(20.15,13.32,.66)]:bush(*e)
        for e in [(36.64,17.64,4.8),(37.13,5.38,3.64),(27.94,12.37,5.52)]:tree(*e,.27,True)
        for i in range(9):bush(U(31.44,37.76),U(3.16,5.26),U(.61,1.36))
        person(19.60,13.81,.97,True,'#925e38')
        person(18.21,13.69,1.01,False,'#596e72',True)
    with section('main-court',True):
        wall(1.26,10.49,12.88,10.49,1.86,.31,True)
        wall(17.62,10.49,26.65,10.49,1.86,.31,True)
        structure(12.89,9.41,4.78,2.15,2.81,1,'estate','gate',False,.13,0,.53)
        structure(6.4,2.99,5.88,3.43,2.57,2,'old','wing',True,.21)
        structure(23.19,2.96,5.85,2.99,2.67,2,'tile','wing',True,.22)
        tree(8.13,7.84,3.97,.31,True)
        tree(28.43,4.46,5.13,.18,False,True)
        tree(31.86,3.32,4.17,.26,True)
        for a in [8.78,9.61,18.73,33.73,31.26,36.49]:bush(a,3.04,U(.83,1.22))
        for i in range(6):bush(U(28.48,30.32),U(7,12.8),U(.6,1.14))
        for i in (5.91,16.7,17.9,16.14):bush(U(32.94,36.10),i,U(.63,1.06))
        person(8.83,5.59,1.01,False,'#77755d',True)
        person(10.07,5.59,.92,True,'#9e5738')
    with section('main-entrance',True):
        wall(1.25,1.29,12.21,1.29,2.09,.40,True)
        wall(18.35,1.29,38.87,1.29,2.09,.40,True)
        structure(12.17,.78,6.20,2.01,3.14,3,'estate','gate',False,.106,1.37,.56)
    end()
def court():
    start('court',20.9,13.86)
    ground()
    with section('yard',True):
        mat(.92,1.23,4.18,10.72,'#92a968',a=.18)
        for j in range(13):irregular(P(10.53+.75*cos(j*.34),.53+j*.565),.66,.244,C(['#a9997c','#c5b68d','#deccad']),0,9,k='#99805f')
        for i in range(12):grass(U(15.89,19.59),U(1.67,11.67))
        wall(.79,13.17,20.09,13.17,1.96,.31)
        wall(20.09,.89,20.09,13.17,1.87,.31)
        wall(.84,.87,.84,13.17,1.78,.33)
        tree(3.16,11.96,5.11,.36)
        tree(17.72,11.49,4.67,.35,True)
        for i in range(5):bush(16.66+i*.63,U(9.75,10.75),U(.59,1.18))
    with section('house',True):
        structure(5.21,7.92,9.85,4.08,3.06,3,'tile','home',False,.33)
        structure(5.03,3.16,6.19,3.37,2.54,2,'old','wing',True,.22)
        box(12.84,6.79,1.45,.58,.24,'#8f6b43')
        for u in range(3):jar(13.07+u*.43,7.06,U(.4,.58),C(['glaze','earth']),.24)
        jar(5.97,6.62,.91,'black');basket(6.55,6.27,.76,'#9c964c')
        firewood(15.76,7.36,1.08)
    with section('household',True):
        well(16.49,4.58,.86);jar(17.56,3.71,.79,'earth')
        person(13.66,4.67,.99,False,'#8f5a3f',True)
        basket(12.86,4.23,.83,'#a77546')
        tree(6.39,3.23,3.15,.29)
        for a in [6.66,7.87,18.72,18.14,15.45]:bush(a,2.37,U(.47,.97))
    with section('gateway',True):
        wall(.84,.89,9.48,.89,1.57,.31)
        wall(12.67,.89,20.09,.89,1.57,.31)
        structure(9.49,.52,3.16,1.32,2.43,1,'old','gate',False,.075,0,.32)
        for a in [2.53,2.66,3.12,6.92,14.83,17.43,17.86]:grass(a,.52,.22)
    end()
def cottage():
    start('cottage',16.1,10.58,.138)
    ground(.61)
    with section('kitchen-garden',True):
        crops(10.22,6.04,4.37,2.91)
        wall(.71,9.94,9.56,9.94,1.48,.33)
        wall(.72,.76,.72,9.94,1.41,.34)
        sticks(9.65,9.93,5.77,0,1.48)
        sticks(15.42,.67,0,9.26,1.19)
        tree(12.83,9.32,3.85,.38,True)
        for a in [1.62,9.28,9.94,14.21,14.69]:bush(a,U(8.92,9.35),U(.54,.96))
        for a in range(11):grass(U(9.64,14.94),U(.95,2.09),U(.12,.34))
    with section('dwelling',True):
        structure(1.85,4.91,6.45,3.64,2.47,3,'straw','home',False,.206,0,.465)
        stack(9.51,6.82,.7);firewood(9.37,4.67,.97)
        jar(2.54,4.15,1.13,'black');jar(3.15,3.99,.74)
        basket(7.39,4.11,.76,'#927838');basket(6.47,4.04,.68)
    with section('chores',True):
        person(9.81,2.56,.97,True,'#83725b')
        basket(8.94,2.41,.63,'#919650')
        # Rope strung between timber uprights; lengths of homespun.
        for a in [11.69,14.25]:
            path([(a,4.02,0),(a,4.02,1.92)],INK,.094)
        path([(11.67,4.02,1.78),(12.9,4.02,1.56),(14.3,4.02,1.76)],'#8f6e45',.045)
        for i,c in enumerate(['#dbc49b','#9f7054','#d4b07f']):
            a=11.94+.722*i
            z=1.59+.115*abs(1-i)
            face([(a,3.99,z),(a+.56,3.99,z),(a+.52,3.93,z-.79),(a+.047,3.92,z-.86)],c,'#72512e',.022)
        for a in [1.45,1.72,2.29,2.87]:bush(a,U(1.06,2.07),U(.51,.87))
    with section('enclosure',True):
        sticks(.73,.73,3.29,0,.96)
        sticks(6.16,.73,9.29,0,.92)
        for a in [2.53,2.66,3.12,6.92,14.83]:grass(a,.40,.20)
    end()


def market():
    start('market',26.1,11.83,.186)
    ground()
    with section('frontage',True):
        for b in [1.03,1.94]:
            c=[P(.24+j*1.02,b+U(-.09,.09)+.24*cos(j*.37))for j in range(26)]
            line(c,'#846748',.107,.39)
            line([add(p,-.05,.059)for p in c],'#fff3d4',.057,.59)
        wall(.79,11.41,25.38,11.41,2,.3)
        tree(23.11,10.36,4.87,.34)
        structure(16.71,6.36,5.43,3.57,2.69,2,'old','stall',False,.21)
        structure(8.64,5.94,7.16,4.41,3.21,3,'tile','rooms',False,.29)
        structure(1.31,6.01,6.21,3.62,2.93,2,'old','stall',False,.22)
    with section('potter',True):
        person(19.68,5.37,1,True,'#8d6549')
        for i in [0,1,2]:
            jar(23.03+i*.74,6.78,U(.94,1.29),C(['earth','glaze','black']))
            jar(22.97+i*.67,5.89,U(.61,.92),C(['earth','glaze','black']))
        marketgoods(17.31,4.17,4.42,'vases')
        for i in range(3):jar(20.52+.79*i,3.63,U(.75,1.18),C(['glaze','black']))
        person(19.57,3.19,.95,True,'#817650',True)
    with section('cloth-merchant',True):
        person(13.11,4.81,1.01,False,'#835349')
        marketgoods(10.01,3.64,5.09,'cloth')
        awning(9.54,4.63,5.91,1.31,'#bb996e',2.49)
        person(11.61,2.89,.98,False,'#7f8978')
        person(12.92,2.59,1.05,True,'#695641')
        basket(15.98,3.72,.98)
        basket(16.66,3.95,.75)
    with section('food-merchant',True):
        person(3.81,4.86,.95,True,'#7e6956')
        marketgoods(1.93,3.87,4.89,'fruits')
        awning(1.68,4.73,5.44,1.36,'#9b5b43',2.42)
        for a in [6.34,7.18,8.06]:basket(a,3.13,.83,C(['#98934c','#a4572c','#73894d']))
        person(4.38,2.96,1.03,True,'#99784d',True)
        person(3.16,2.77,.91,False,'#48636a')
        basket(1.84,3.21,.79,'#97a548')
        basket(2.36,2.56,.73,'#918843')
    with section('passers-by',True):
        person(23.55,1.49,1.03,True,'#7b4a3d')
        person(16.32,1.31,.96,False,'#816046')
        person(17.12,1.16,.74,False,'#7f8562')
        person(9.31,1.34,1.02,True,'#58595b')
        person(1.29,1.42,.87,False,'#8c5740')
    end()
def bundle(x,y,s=1,base=0):
    box(x,y,1.19*s,.81*s,.48*s,'#aa8256',base)
    for t in [.21,.94]:
        path([(x+t*s,y,base),(x+t*s,y,.49*s+base),(x+t*s,y+.81*s,.49*s+base)],'#6f5237',.068)
    path([(x,y,.29*s+base),(x+1.19*s,y,.29*s+base),(x+1.19*s,y+.81*s,.29*s+base)],'#755432',.066)
def inn():
    start('inn',27.32,17.28,.144)
    ground()
    with section('approach',True):
        track(15.64,8.97,1.61,-1.89)
        track(14.61,7.14,1.62,3.75)
        wall(.91,16.51,26.54,16.51,2.16,.34)
        wall(26.54,.89,26.54,16.51,1.97,.3)
        wall(.89,.85,.89,16.51,1.81,.35)
        tree(3.26,15.02,5.28,.31)
        tree(23.48,14.71,4.47,.36)
    with section('buildings',True):
        structure(6.01,10.86,15.95,4.26,3.31,5,'tile','rooms',False,.26)
        structure(5.99,3.39,8.84,3.87,2.97,3,'old','store',True,.26)
        structure(20.27,5.32,4.87,3.52,2.44,2,'straw','barn',False,.16)
        for i in range(4):
            bundle(20.55+i*.98,6.05,.78,.17)
            if i<3:bundle(20.86+i*.98,6.13,.75,.54)
        for a in [11.71,12.31,17.69,18.27]:jar(a,10.11,U(.69,.88),C(['earth','black','glaze']))
        with section('serving-table'):
            sx=13.71;sy=9.48
            for a in [sx+.06,sx+2.27]:
                for b in [sy+.05,sy+.65]:
                    box(a,b,.12,.12,.43,'#815b38')
            box(sx,sy,2.52,.91,.097,'#ad7847',.45)
            jar(sx+.29,sy+.43,.67,'glaze',.57)
            for i in range(3):
                a=sx+.88+i*.62
                p=P(a,sy+.36,.62)
                poly([add(p,-.21,-.11),add(p,-.12,.04),add(p,.11,.04),add(p,.21,-.11)],'#a79069',INK)
                oval(add(p,0,-.11),.214,.104,'#f3dbab','#6e553c')
            person(sx+2.93,sy+.27,1.0,True,'#7c5e3a',True)
    with section('unloading',True):
        for a in range(2):
            for i in range(3):bundle(6.55+i*1.22,8.15-a*.87,1.0)
            bundle(6.74,8.15-a*.87,1.0,.48)
        basket(9.56,6.68,.68);basket(8.65,6.36,.79)
        person(11.43,7.87,.96,False,'#805e41',True)
        person(12.63,7.81,1.05,True,'#677166')
        cart(16.71,7.04,1.09)
        person(19.97,6.13,1.06,True,'#84503c',True)
        for i in range(3):jar(21.23+.84*i,4.63,U(.86,1.22),C(['earth','glaze','black']))
        basket(23.96,4.34,.97,'#968f4a')
        person(14.23,4.82,.98,True,'#856f56')
        cart(8.81,4.36,.924)
        person(8.05,5.58,.93,True,'#74816a',True)
    with section('entry',True):
        wall(.89,.83,13.23,.83,1.71,.32)
        wall(17.85,.83,26.54,.83,1.71,.32)
        structure(13.23,.59,4.62,1.61,2.88,1,'old','gate',False,.064)
        for i in [2.36,2.58,2.75,3.09,23.91,24.52,24.73]:grass(i,.34)
    end()
def drying_shed():
    """Open front, shaded sorting space behind two sunlit drying trays."""
    with section('workshop',True):
        x,y,w,d=1.52,3.52,3.18,2.24
        # The roof, contents and all shadows belong to the same removable layer.
        with section('lean-to'):
            shade(x-.15,y-.09,w+.39,d+.21,2.26,.29)
            mat(x,y,w,d,'#a58b58',a=.49)
            for u in [x,x+w]:
                for a,b in [(y,1.96),(y+d,2.44)]:
                    path([(u,a),(u,a,b)],INK,.133)
                    path([(u-.01,a),(u-.01,a,b)],'#966337',.087)
                    path([(u-.03,a),(u-.03,a,b)],'#cb9b63',.023)
                path([(u,y,1.39),(u,y+.53,2.04)],'#7b5030',.091)
                path([(u,y+d,1.83),(u,y+d-.44,2.28)],'#7d542c',.083)
            for j in range(2):
                v=y+j*d
                path([(x-.13,v,1.86+j*.48),(x+w+.13,v,1.86+j*.48)],INK,.156)
                path([(x-.13,v,1.86+j*.48),(x+w+.13,v,1.86+j*.48)],'#8a5b37',.105)
            def cornice(u,t,dip=0):
                return P(x-.23+(w+.46)*u,y-.31+t*(d+.64),1.95+.64*t-dip)
            for j in range(7):
                t=j/6
                line([cornice(t,0,.084),cornice(t,1,.084)],INK,.127)
                line([cornice(t,0,.084),cornice(t,1,.084)],'#8a5b36',.082)
            poly([cornice(0,0),cornice(0,1),cornice(1,1),cornice(1,0)],'#b58a54',INK,.047)
            poly([cornice(0,0),cornice(1,0)]+[cornice((60-i)/60,0,U(.051,.163))for i in range(61)],'#926733','#604927',.025)
            for j in range(96):
                u=j/96
                line([cornice(u,0),cornice(u+U(-.013,.016),1)],C(['#b69158','#eacf91','#d8b475','#846134']),.031,.88)
            for j in [.06,.49,.91]:
                line([cornice(0,j),cornice(1,j)],'#684523',.066)
                line([cornice(0,j,-.019),cornice(1,j,-.019)],'#d3b374',.022)
            for j in range(5):
                line([cornice(j*.25,0),cornice(j*.25,1)],'#805e39',.048)
        with section('sorting'):
            jar(1.99,4.08,.82,'black')
            basket(2.92,4.19,.76,'#a55e32')
            basket(3.73,4.29,.78)
            jar(4.21,3.77,.56,'earth')
        with section('drying-trays'):
            for a in [1.89,4.19]:
                for v in [2.19,2.98]:box(a,v,.107,.117,.69,'#865832')
            shade(1.68,2.11,2.87,1.09,.76,.29)
            box(1.69,2.11,2.87,1.07,.09,'#b48656',.67)
            for j in range(6):
                path([(1.7,2.18+.18*j,.77),(4.53,2.18+.18*j,.77)],'#664529',.023)
            for j in range(2):
                p=P(2.45+1.30*j,2.61,.81)
                oval(p,.601,.289,'#855834',INK,.022)
                oval(add(p,0,-.055),.597,.284,'#d8b167','#5f4627',.028)
                for row in range(-2,3):
                    n=7-abs(row)*2
                    for i in range(n):
                        cen=add(p,.139*(i-(n-1)*.5)+U(-.025,.025),row*.079-.053+U(-.014,.014))
                        oval(cen,.065,.052,tint(['#c67c2c','#a4582f'][j],U(-.21,.26)),'#653e22',.014)
                        oval(add(cen,-.018,-.015),.022,.012,'#e9bb6d')

def farm():
    start('farm',26.67,15.82,.134)
    ground(.78)
    with section('orchard',True):
        mat(1.1,9.11,24.68,5.22,'#9c9848',a=.26)
        tree(2.38,14.41,4.49,.31,True)
        tree(8.63,14.57,4.09,.37)
        tree(10.51,14.34,3.11,.32,True)
        tree(22.62,13.92,4.39,.36)
        tree(19.31,13.31,3.92,.38)
        for i in range(9):bush(17.94+.91*i,U(11.42,12.85),U(.69,1.22))
    with section('tilled-land',True):
        crops(18.13,6.53,7.69,4.31,True)
        crops(18.12,1.17,3.57,4.71)
        crops(22.04,1.19,3.77,4.68)
        for i in range(12):grass(U(17.58,25.63),U(.29,.93))
        for i in range(10):grass(U(16.92,17.83),U(1.21,11.29),U(.14,.44))
    with section('dwelling',True):
        wall(.93,13.91,10.52,13.91,1.23,.28)
        sticks(.97,1.41,0,12.36,1.13)
        structure(2.03,8.35,7.73,4.33,2.63,3,'straw','home',False,.23,0,.52)
        jar(3.27,7.22,.96,'black')
        firewood(7.75,6.94,1.04)
        basket(6.96,7.15,.73,'#948541')
    with section('sheepfold',True):
        wall(10.51,13.91,16.93,13.91,1.56,.31)
        sticks(16.82,6.34,0,7.47,1.26)
        sticks(10.25,13.47,0,-.92,1.37)
        box(10.32,8.38,5.74,4.96,.15,'#be9e6c')
        structure(11.24,10.57,4.65,2.49,1.95,2,'straw','barn',False,.24,0,.34)
        for a,b,s,f in [(14.8,10.56,1.0,True),(12,10.67,.88,False),(13.34,9.61,.84,False),(15.07,8.73,.92,True),(11.96,8.51,.89,True),(13.56,7.48,.74,False)]:
            sheep(a,b,s,f)
        box(11.01,7.01,1.65,.43,.31,'#917442')
        mat(11.08,7.06,1.49,.33,'#737746',.33,INK)
        sticks(10.15,6.46,0,2.07,1.09)
        sticks(10.15,6.46,1.23,0,1.11)
        sticks(11.38,6.47,.00,1.25,.94)
        sticks(12.67,6.46,4.17,0,1.17)
        person(12.29,5.53,1.02,False,'#856a4c',True)
        basket(13.08,5.74,.83,'#7b8141')
    drying_shed()
    with section('threshing-yard',True):
        well(8.63,4.36,.79)
        jar(9.29,3.44,.91)
        person(6.62,4.33,.89,False,'#946646')
        basket(6.91,3.38,.76,'#b59549')
        stack(14.86,3.18,.95)
        stack(16.07,2.14,.81)
        sticks(.94,1.39,3.93,0,.91)
        sticks(8.07,1.39,4.92,0,.94)
        for a in [1.42,1.85,2.29,3.06,8.92,11.98,12.24]:grass(a,1.01,.29)
    end()

if __name__=='__main__':
    for plate in (estate,court,cottage,market,inn,farm):plate()

