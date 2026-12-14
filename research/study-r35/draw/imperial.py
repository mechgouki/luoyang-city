"""R35.2 | 洛阳宫与内城门，正斜投影的平面图元。运行 python3 imperial.py。
各图的局部坐标只用于线描，绝对高度和已佚构件均按图示处理。"""
from pathlib import Path
from random import Random
from contextlib import contextmanager
from math import sin, cos, pi
DIR = Path(__file__).resolve().parent
INK = '#433930'
TILE = '#4b5454'
IVORY = '#eee0c4'
RED = '#894634'
BEAM = '#66382c'
DEEP = '#322824'
HI = '#c9815b'
GOLD = '#ceae73'
rng = Random()
def n(v):
    return ('%.2f' % v).rstrip('0').rstrip('.') if v else '0'
def pair(v):
    return n(v[0])+','+n(v[1])
def col(c):
    return 'url(#'+name+'_shade_'+c[1:]+')' if c.startswith('@') else c
def emit(t): out.append(t)
def start(fn,s,skew,rise,base,center=0):
    global name, out, scale, p, t, oy, ox, ids
    name, out, scale, p, t, oy, ox, ids = fn, [], s, skew, rise, base, 600-center*s*skew, set()
    rng.seed(26809)
    emit('<svg xmlns="http://www.w3.org/2000/svg" xmlns:inkscape="http://www.inkscape.org/namespaces/inkscape" version="1.1" width="1200" height="640" viewBox="0 0 1200 640" stroke-linejoin="round" stroke-linecap="round" stroke="'+INK+'">')
    emit('<defs>')
    for key,colors in {
      'tile':['#677272','#526064','#798483','#85908b','#5a6361'],
      'end':['#4a5556','#424c50','#606b6a','#535b5b','#454b4b'],
      'plaster':['#c1ae8d','#eee2c9','#e6d6b6','#d2be9f'],
      'sun':['#ebd8b4','#f2e5cc','#dfcbac'],
      'plinth':['#ad9274','#e0cfae','#e2d0ad','#c6af90'],
      'earth':['#a68763','#d2b389','#d6b991','#c09c72'],
      'shutter':['#372725','#64362a','#824634','#5b332b'],
      'inner':['#251f1e','#3b2d28','#544032'],
      'light':['#ada18a','#c3af8f','#eee1c4'],
      'road':['#ccb38b','#ddc59e','#eee0c0'],
    }.items():
        ids.add('shade_'+key)
        emit(f'<linearGradient id="{name}_shade_{key}" x1="0" y1="0" x2="0" y2="1">')
        for i,c in enumerate(colors):
            emit('<stop offset="'+n(i/(len(colors)-1))+'" stop-color="'+c+'"/>')
        emit('</linearGradient>')
    emit('</defs>')
def finish():
    emit('</svg>')
    (DIR/(name+'.svg')).write_text('\n'.join(out)+'\n',encoding='utf-8')
@contextmanager
def group(key,label=None):
    assert key not in ids
    ids.add(key)
    extra=f' inkscape:groupmode="layer" inkscape:label="{label}"' if label else ''
    emit(f'<g id="{name}_{key}"{extra}>')
    yield
    emit('</g>')
def proj(x,y,z=0):
    return ox+scale*(x+p*y),oy+scale*(t*p*x-t*y-z)
def path2(points,fill='none',width=.65,stroke=INK,opacity=1,close=None):
    if close is None: close=fill!='none'
    attrs = 'fill="'+col(fill)+'"'
    if width<=0: attrs+=' stroke="none"'
    else:
        attrs+=' stroke-width="'+n(width)+'"'
        if stroke!=INK: attrs+=' stroke="'+stroke+'"'
    if opacity!=1: attrs+=' opacity="'+n(opacity)+'"'
    emit('<path d="M'+' '.join(pair(v) for v in points)+('Z' if close else '')+'" '+attrs+'/>')
def shape(points,*args,**kwargs):
    path2([proj(*v) for v in points],*args,**kwargs)
def line(points,stroke=INK,width=.52,opacity=1):
    shape(points,'none',width,stroke,opacity)
def multi(segments,stroke=INK,width=.52,opacity=1):
    atoms=[[pair(proj(*v)) for v in seg] for seg in segments]
    d=''.join('M'+' '.join(seg) for seg in atoms if len(set(seg))>1)
    if d:
        emit(f'<path d="{d}" fill="none" stroke-width="{n(width)}" stroke="{stroke}" opacity="{n(opacity)}"/>')
def ellipse(pt,rx,ry,fill,opacity=1,stroke='none',width=.45):
    x,y=proj(*pt)
    emit(f'<ellipse cx="{n(x)}" cy="{n(y)}" rx="{n(rx*scale)}" ry="{n(ry*scale)}" fill="{fill}" stroke="{stroke}" stroke-width="{n(width)}" opacity="{n(opacity)}"/>')
def rect(a,b,y,z,h,fill,w=.65,stroke=INK,opacity=1):
    shape([(a,y,z),(b,y,z),(b,y,z+h),(a,y,z+h)],fill,w,stroke,opacity)
def top(a,b,y,Y,z,fill,w=.62,stroke=INK,opacity=1):
    shape([(a,y,z),(b,y,z),(b,Y,z),(a,Y,z)],fill,w,stroke,opacity)
def side(x,y,Y,z,h,fill,w=.62,stroke=INK,opacity=1):
    shape([(x,y,z),(x,Y,z),(x,Y,z+h),(x,y,z+h)],fill,w,stroke,opacity)
def box(a,b,y,Y,z,h,front=IVORY,right='#b5a489',roof='#f0e2c7',w=.6):
    side(b,y,Y,z,h,right,w)
    rect(a,b,y,z,h,front,w)
    top(a,b,y,Y,z+h,roof,w)
def mix(a,b,u): return tuple(i+(j-i)*u for i,j in zip(a,b))
def pad(a,b,y,Y,color='#b9a077',opacity=.18):
    shape([(a,y),(b,y),(b+1.9,y-1.4),(b+2.1,Y-1.6),(a+1.6,Y-1.2)],color,0,opacity=opacity)
def wear(a,b,y,z,h,count,dark='#8f6348'):
    lines=[]
    for i in range(count):
        x=rng.uniform(a,b)
        v=z+rng.uniform(.02,.99)*h
        q=rng.uniform(.004,.08)*h
        lines.append([(x,y,v),(min(b,x+q),y,v+.015*h),(min(b,x+q*1.6),y,v+.005*h)])
    multi(lines,dark,.68,.42)
def stone(a,b,y,Y,z,h,unit=1.6):
    box(a,b,y,Y,z,h,'@plinth','#ba9f7e','#ded0b4',.8)
    band=min(h*.14,.25)
    rect(a,b,y,z,band,'#a89375',.45)
    rect(a,b,y,z+h-band*1.5,band*.6,'#735d46',.4)
    side(b,y,Y,z+h-band*1.5,band*.6,'#715b46',.3)
    box(a-.08,b+.08,y-.09,Y+.04,z+h-band,band,'#e7d5b5','#b7a88f','#f0e4ce',.55)
    for i in range(2):
        step=(b-a)/max(1,round((b-a)/unit))
        multi([[(x,y-.09,z+v),(x,y-.09,z+v+band)] for x in [a+step*(j+.05+.4*i) for j in range(round((b-a)/step))] for v in ([0] if i==0 else [h-band])],INK,.42,.75)
    wear(a,b,y,z,h,int((b-a)*2))
def stairs(x,y,w,L,h,count):
    a,b=x-w*.5,x+w*.5
    step=h/count
    run=L/count
    edge=min(.35,w*.095)
    shape([(b,y,h),(b,y,0),(b,y-L,0)],'#a78f70')
    for i in range(count):
        yi=y-L+i*run
        rect(a,b,yi,i*step,step,'#b89f80',.37)
        top(a,b,yi,yi+run,(i+1)*step,'#f0e4ca',.39)
    for l in (a,b-edge):
        shape([(l+edge,y,h+.16),(l+edge,y-L,step+.16),(l+edge,y-L,0),(l+edge,y,h-.32)],'#a49276',.56)
        shape([(l,y,h+.16),(l+edge,y,h+.16),(l+edge,y-L,step+.16),(l,y-L,step+.16)],'#f1e7d4',.65)
def runnel(a,b,y,z,tile=.8):
    top(a,b,y,y+tile,z,'#bda98a',.4)
    multi([[(a+i*tile,y,z),(a+i*tile,y+tile,z)] for i in range(1,int((b-a)/tile)+1)],INK,.38,.62)
def chips(a,b,y,Y,count,c='#9f8664',alpha=.45):
    groups=[[],[],[]]
    for i in range(count):
        x=rng.uniform(a,b)
        q=rng.uniform(y,Y)
        f=min(rng.uniform(.03,.36), (b-a)*.06)
        groups[i%3].append([(x,q),(x+f,q+.04),(x+f*1.6,q+.015)])
    for g,u in zip(groups,[.47,.74,1.04]):
        multi(g,c,u,alpha)
def ground(a,b,y,Y):
    points=[(a,y+2),(a+1,y+1),(a+.7,y+.6),(a+4,y+.85),(a+4.8,y)]
    for i in range(25):
        x=a+5+(b-a-10)*i/24
        points.append((x,y+rng.uniform(-.45,.9)))
    points.extend([(b-1.4,y+.55),(b,y+1.7),(b-.45,Y-2),(b-3,Y-.65),(a+3,Y),(a,Y-2)])
    shape(points,'#e6d6b5',0,opacity=.55)
    chips(a+1,b-1,y+.3,Y,round((b-a)*(Y-y)*scale/90))
def horn(pos,s,q):
    x,y,z=pos
    def pt(u,v): return x+s*q*u,y,z+q*v
    shape([pt(-.95,0),pt(-.82,.44),pt(-.55,.52),pt(-.19,1.17),pt(.36,1.44),pt(.25,1.16),pt(.19,.86),pt(.32,.35),pt(.64,.22),pt(.65,0)],'#5b6564',.88)
    line([pt(-.7,.23),pt(-.22,.64),pt(-.05,.99),pt(.12,1.18)],'#b4b4a0',.77)
    line([pt(-.62,.09),pt(.21,.15),pt(.14,.54),pt(.14,.87)],'#353e40',.65)
    for i in range(2):
        line([pt(-.42+.12*i,.4+.22*i),pt(.14,.43+.2*i)],INK,.44)
def roof(cx,y,z,w,d,h,hip=True,cap=1,light=0):
    """Hips have a gently lifted tip. Courses and roll tiles follow each roof plane."""
    a,b=cx-w/2,cx+w/2
    Y=y+d
    k=min(d*.5,w*.32) if hip else 0
    tip=min(.06*h,.56) if hip else 0
    R=(a+k,y+d*.5,z+h)
    S=(b-k,y+d*.5,z+h)
    lf=(a,y,z+tip)
    rf=(b,y,z+tip)
    rb=(b,Y,z+tip)
    edge=min(.28,.056*h+.04)
    def F(x): return x,y,z+tip*abs(2*(x-cx)/w)**7
    def G(v): return b,v,z+tip*abs(2*(v-y)/d-1)**7
    def lift(A,B,u):
        x1,y1,z1=mix(A,B,u)
        return x1,y1,z1-h*.065*sin(pi*u)
    def segment(A,B):return [lift(A,B,i/6) for i in range(7)]
    def split(B,n): return [B(i/n) for i in range(n+1)]
    rim=split(lambda u:F(a+w*u),30)
    east=split(lambda u:G(y+d*u),20)
    def skirt(ps):
        shape(ps+[(x,y1,v-edge*2.4) for x,y1,v in ps[::-1]],'#573b31',.72)
        line([(x,y1,v-edge*1.6) for x,y1,v in ps],HI,.8,.9)
    if (not hip) and t*d*.5>h:
        left=(a,Y,z+tip)
        shape([R,S,rb,left],'#515d5f',.76)
        multi([[(x,Y,z+tip),mix((x,Y,z+tip),(x,Y-.5*d,z+h),u)] for i in range(1,int(w*scale/4)) for x in [a+i*4/scale] for u in [min(1,(x-a)/k,(b-x)/k) if k else 1]],'#87928d',.47)
        line([left,rb],'#303a37',1.1)
    skirt(east)
    skirt(rim)
    if not hip:
        shape([rf,rb,S],'#d7c4a2',.83)
        line([rf,S,rb],BEAM,max(1.25,edge*scale))
        line([(b,y+.5*d,z),S],RED,max(1,edge*scale))
        line([(b,y+d*.19,z+h*.33),(b,y+d*.81,z+h*.33)],BEAM,max(.95,edge*scale))
    else:
        shape(east+segment(rb,S)[1:]+segment(S,rf)[1:],'@end',.88)
        def flank(v,u):
            f=1-abs((v-y)*2/d-1)
            X,Y1,H=lift(G(v),S,u*f)
            return (X,v,H)
        count=max(9,int(d*scale*t/3.5))
        for j in range(2):
            multi([[flank(y+d*(i+j*.35)/count,u) for u in [0,.3,.65,1]] for i in range(1,count)],('#263335','#9da8a2')[j],(.74,.57)[j],(.92,.82)[j])
        multi([[lift(rf,S,j/10),lift(rb,S,j/10)] for j in range(1,10)],'#303736',.51,.72)
    shape(rim+segment(rf,S)[1:]+[R]+segment(R,lf)[1:],'@tile',.87)
    def tile(x,u):
        extent=min(1,(x-a)/k,(b-x)/k) if k else 1
        return lift(F(x),(x,y+d*.5,z+h),extent*u)
    def course(frac):
        return [lift(F(x),(x,y+d*.5,z+h),frac) for i in range(13) for x in [a+k*frac+i*(w-2*k*frac)/12]]
    nb=max(8,int(w*scale/3.92))
    # Slightly different tones in the weathered bands of a tiled surface.
    for i in range(0,nb-1,3):
        x=a+w*i/nb
        m=min(x+w*(.5+rng.uniform(0,2.5))/nb,b)
        end=rng.uniform(.42,.98)
        shape([tile(x,.04),tile(m,.04),tile(m,end),tile(x,end)],rng.choice(['#d6d6b6','#262f2e']),0,opacity=rng.uniform(.045,.14))
    rows=max(5,round((t*d*.5+h)*scale/6.2))
    multi([course(j/rows) for j in range(1,rows)],'#303837',.46,.64)
    multi([course((j+.12)/rows) for j in range(1,rows)],'#d9dcc0',.34,.52)
    for j in range(2):
        multi([[tile(a+w*(i+.31*j)/nb,u) for u in [0,.24,.54,.8,1]] for i in range(1,nb)],('#293436','#c2c9b9')[j],(.8,.6)[j],(.89,.94)[j])
    line(rim,'#343837',max(1,edge*scale))
    line([(x,y1,v+edge*.28) for x,y1,v in rim], '#afbaae',.65)
    multi([[(x,y1,v+.03),(x,y1,v-edge*.85)] for x,y1,v in (F(a+w*i/nb) for i in range(nb+1))],'#d3c9a9',1,.95)
    for A,B in ([(lf,R),(rf,S),(rb,S)] if hip else [(lf,R),(rf,S),(rb,S)]):
        l=segment(A,B)
        line(l,'#313a38',max(1.6,edge*scale*1.2))
        line([(x,y1,v+edge*.25) for x,y1,v in l],'#9aa69a',max(.73,edge*scale*.55))
    ridge=max(.135,.07*h)
    rect(a+k-.11,b-k+.11,y+.5*d,z+h-.05*ridge,ridge,'#525d5a',.75)
    line([(a+k-.17,y+.5*d,z+h+ridge),(b-k+.17,y+.5*d,z+h+ridge)],'#333937',1.3)
    line([(a+k-.12,y+.5*d,z+h+ridge*.8),(b-k+.12,y+.5*d,z+h+ridge*.8)],'#bdc1ac',.85)
    if cap:
        for A,s in [(R,-1),(S,1)]:
            horn(A,s,cap)
def bracket(x,y,z,q):
    def at(i,j):return x+i*q,y,z+j*q
    shape([at(-.6,-.12),at(-.82,.28),at(-.82,.55),at(.82,.55),at(.82,.28),at(.6,-.12)],'#9e563c',.55)
    shape([at(-.82,.47),at(-1.6,.65),at(-1.95,1.2),at(1.95,1.2),at(1.6,.65),at(.82,.47)],'#844432',.61)
    line([at(-1.7,1.11),at(1.7,1.11)],'#c98455',.81)
    for i in (-1.54,0,1.54):
        shape([at(i-.3,1.14),at(i-.43,1.8),at(i+.43,1.8),at(i+.3,1.14)],'#ac704a',.55)
    shape([at(-2.5,1.65),at(-2.68,2.12),at(2.68,2.12),at(2.5,1.65)],'#87432c',.65)
    line([at(-2.48,2),at(2.48,2)],'#dba371',.79)
    shape([at(-.53,.5),at(-.48,2.36),at(.48,2.36),at(.53,.5)],'#bb7953',.62)
    line([at(-.4,1.7),at(.39,1.7)],INK,.54)
def post(x,y,z,h,r,bright=1):
    stoneh=min(.15,h*.04)
    ellipse((x,y,z+stoneh*.25),r*1.7,r*.58,'#918369',1,INK)
    ellipse((x,y,z+stoneh),r*1.38,r*.5,'#dbccb1',1,INK)
    shape([(x-r,y,z+stoneh),(x+r,y,z+stoneh),(x+.83*r,y,z+h),(x-.83*r,y,z+h)],RED if bright else BEAM,.65)
    shape([(x+.3*r,y,z+stoneh),(x+r,y,z+stoneh),(x+.83*r,y,z+h),(x+.2*r,y,z+h)],'#482723',0,opacity=.82)
    line([(x-r*.59,y,z+stoneh*1.5),(x-r*.52,y,z+h*.93)],'#d28c65',max(.72,r*scale*.41),.85 if bright else .5)
    rect(x-r*.98,x+r*.98,y,z+stoneh,r*.5,'#6e3927',.46)
    rect(x-r*.92,x+r*.92,y,z+h-r*.82,r*.76,'#82412c',.57)
def facade(cx,y,z,w,d,h,bays,depth,pattern,over,mode='palace',rail=False):
    a,b=cx-w*.5,cx+w*.5
    Y=y+d
    e=z+h
    bay=w/bays
    r=min(bay*.066,h*.055)
    q=min(r*1.58,h*.086)
    cz=e-t*over-q*2.38-min(.41,h*.073)
    clear=cz-z
    # Occlusion just under the eaves and on the terrace along the return.
    sh=min(over*.92,.92)
    top(a,b,y-sh,y+.08,z,'#4a3928',0,opacity=.22)
    top(b,b+sh,y,Y,z,'#4e402e',0,opacity=.32)
    side(b,y,Y,z,h,'#81705a',.86)
    for j in range(depth,0,-1):
        V=y+d*j/depth
        side(b,V-d/depth,V,z+.17,clear*.68,'#ac9677' if mode!='open' else '#503d31',.46)
        side(b,V-d/depth+.36,V-.36,z+.29*clear,.41*clear,'#564437',.42)
        multi([[(b,U,z+.29*clear),(b,U,z+.7*clear)] for U in [V-.36-(d/depth-.72)*i/12 for i in range(1,12)]],'#947558',.7)
        post(b,V,z,clear,r,0)
    side(b,y,Y,cz,h-clear,'#51352b',.61)
    side(b,y,Y,cz-clear*.23,.24*clear,'#30201d',0,opacity=.22)
    for j in range(depth+1):
        Yj=y+d*j/depth
        line([(b,Yj,cz),(b+over*.8,Yj,e-.14)],'#643427',2.2)
        line([(b,Yj,cz+.08),(b+over*.8,Yj,e-.06)],'#c1845c',.76)
    rect(a,b,y,z,h,'@inner',.88)
    def panel(l,u,m):
        c=(l+u)/2
        bw=u-l
        inset=bw*.11
        H=clear*.88
        if m=='_':
            rect(l,u,y,z,clear,'@plaster',.59)
            rect(l,u,y,z,H*.12,'#b4906b',.42)
        elif m=='o':
            rect(l,u,y,z,.08*H,'#a18361',.48)
            rect(l,u,y,z+H*.05,H*.033,'#dcb18a',.5)
            rect(l+bw*.16,l+bw*.84,y,z+H*.09,H*.82,'#271f1e',.65)
            for x in (l+.11*bw,u-.17*bw):
                rect(x,x+.075*bw,y,z+H*.05,H*.89,'#6d3929',.54)
                line([(x,y,z+.1*H),(x,y,z+.92*H)],'#c07850',.65)
        elif m=='x':
            rect(l,u,y,z,clear,'@shutter',.68)
            for j in range(8):
                X=l+(j+1)*bw/9
                line([(X,y,z+.05*H),(X,y,z+H*.95)],'#3c2b23',.48)
            for j in range(1,4):
                rect(l,u,y,z+j*H/4,.045*H,'#663a2f',.48)
                for k in range(1,7):
                    ellipse((l+bw*k/7,y,z+j*H/4+.021*H),.022*H,.019*H,'#bb9158')
            rect(c-.035*bw,c+.035*bw,y,z,H,'#5f3326',.45)
            line([(c,y,z),(c,y,z+H)],'#231a18',.73)
        elif m=='l':
            rect(l,u,y,z,clear,'#aa8c6a',.65)
            rect(l+inset,u-inset,y,z+H*.25,H*.65,'#352925',.73)
            count=max(6,round(bw*scale/4))
            for j in range(2):
                multi([[(X,y,z+.25*H),(X,y,z+.89*H)] for X in [l+inset+(bw-2*inset)*(k+j*.15)/count for k in range(1,count)]],['#8a563c','#c18a60'][j],[1.5,.59][j])
            for u1 in (.22,.83):
                rect(l+inset*.6,u-inset*.6,y,z+u1*H,.06*H,'#7d432d',.52)
            for v in (.17,.83):
                rect(l+bw*v-.035*bw,l+bw*v+.035*bw,y,z,H*.21,'#75402e',.5)
        else:
            rect(l,u,y,z,clear,'#382b24',.43)
            rect(l,u,y,z,.08*H,'#917a5b',.42)
        shape([(l,y,z),(l+1.2*r,y,z),(l+3.2*r,y,z+clear),(l,y,z+clear)],'#2b1c15',0,opacity=.29)
        rect(l,u,y,z+clear*.87,clear*.13,'#492a22',.65)
        line([(l,y,z+clear*.89),(u,y,z+clear*.89)],'#c48a62',.76)
        shape([(l,y,z+clear),(u,y,z+clear),(u,y,z+clear*.59),(l,y,z+clear*.78)],'#30221c',0,opacity=.35)
    for j,m in enumerate(pattern):
        panel(a+bay*j,a+bay*(j+1),m)
    beam_y=y-.04
    rect(a-r,b+r,beam_y,cz-r*.67,r*.8,'#8a4530',.65)
    line([(a,beam_y,cz-r*.58),(b,beam_y,cz-r*.58)],'#ce8654',.7)
    for j in range(bays+1):
        x=a+j*bay
        post(x,y,z,clear,r)
        bracket(x,beam_y,cz,q)
        if j<bays:
            c=x+.5*bay
            line([(c-q*1.88,y,cz+.08),(c,y,cz+q*1.75),(c+q*1.88,y,cz+.08)],'#af7150',max(q*.31*scale,.72))
            rect(c-q*.48,c+q*.48,y,cz+1.22*q,.91*q,RED,.5)
    band=e-t*over
    rect(a-.56*over,b+.56*over,beam_y,cz+q*2.12,band-(cz+q*2.12)+.21,'#613427',.51)
    line([(a-.51*over,y,cz+q*2.12),(b+.51*over,y,cz+q*2.12)],'#d18a5d',.78)
    if rail:
        balustrade(a,b,y-.3,z,min(1.09,h*.21),bays*2)
def balustrade(a,b,y,z,h,count):
    step=(b-a)/count
    for i in range(count+1):
        X=a+i*step
        rect(X-.07*h,X+.07*h,y,z,h*1.06,'#a45939',.5)
        if i<count:
            for j in range(1,4):
                x=X+j*step/4
                line([(x,y,z+.18*h),(x,y,z+.74*h)],'#a16040',max(.91,.082*h*scale))
    for v in [.09,.56,.85]:
        rect(a-.07*h,b+.07*h,y,z+v*h,h*.09,'#b56e4e',.52)
def house(cx,y,z,w,d,h,bays,depth,pattern,over,rh,cap,hip=True,rail=False):
    assert bays==len(pattern)
    facade(cx,y,z,w,d,h,bays,depth,pattern,over,rail=rail)
    roof(cx,y-over,z+h,w+2*over,d+2*over,rh,hip,cap)
def figure(x,y,h=1.65,c='#966343'):
    ellipse((x+h*.19,y-.07,0),h*.27,h*.06,'#746145',.3)
    shape([(x-h*.16,y,.04),(x-h*.06,y,h*.56),(x-h*.12,y,h*.7),(x-h*.06,y,h*.82),(x+h*.08,y,h*.78),(x+h*.145,y,h*.53),(x+h*.092,y,h*.39),(x+h*.16,y,h*.03)],c,.45)
    line([(x-h*.12,y,h*.52),(x+h*.09,y,h*.5)],INK,.59)
    line([(x-h*.09,y,h*.68),(x+h*.02,y,h*.58),(x+h*.11,y,h*.67)],IVORY,.5)
    ellipse((x,y,h*.88),h*.079,h*.094,'#c29668',1,INK)
    ellipse((x+.01,y,h*.948),h*.08,h*.059,'#302926')
    ellipse((x+.038,y,h),h*.045,h*.04,'#302926')
def tree(x,y,h,seed):
    R=Random(seed)
    ellipse((x+.15*h,y-.1*h),h*.45,h*.095,'#494730',.14)
    branches=[]
    for j in range(12):
        v=R.uniform(.5,.94)
        m=x+h*R.uniform(-.33,.33)*(1.5-v)
        branches.append((m,v))
        line([(x,y,h*.15),(x+(m-x)*.2,y,h*(v-.25)),(m,y,h*v)],'#624b32',.015*h*scale)
    shape([(x-h*.025,y),(x+.02*h,y),(x-.015*h,y,h*.44),(x+.028*h,y,h*.73),(x-.02*h,y,.67*h),(x-.04*h,y,.45*h)],'#786042',.57)
    for m,v in sorted(branches,key=lambda r:-r[1]):
        rad=h*R.uniform(.115,.193)
        for k,c in enumerate(['#515336','#646a41','#82804c','#a5a260']):
            r=rad*(1-.156*k)
            pts=[]
            for i in range(28):
                angle=2*pi*i/28
                f=R.uniform(.77,1.13)
                pts.append((m+r*cos(angle)*f-.08*k*rad,y,h*v+.62*r*sin(angle)*f+.11*k*rad))
            shape(pts,c,.42 if k==0 else 0,'#4e4d36')
        for j in range(12):
            X=m+R.uniform(-.9,.68)*rad
            Z=v*h+R.uniform(-.3,.5)*rad
            line([(X,y,Z),(X+rad*.11,y,Z+.045*rad)],R.choice(['#4d5036','#bdad74','#d1c781']),.8)
def tuft(x,y,h):
    for i in range(11):
        a=rng.uniform(-.55,.55)
        v=h*rng.uniform(.37,1)
        w=h*rng.uniform(-.32,.32)
        line([(x+w,y,.01),(x+w+.22*a,y,.76*v),(x+w+.43*a,y,v)],rng.choice(['#777144','#696436','#b7a16c','#948643']),.87)
def rock(x,y,h):
    ellipse((x+.27*h,y),h*.92,h*.22,'#4c4025',.22)
    shape([(x-.74*h,y,.05),(x-.48*h,y,.59*h),(x-.06*h,y,.73*h),(x+.41*h,y,.62*h),(x+.63*h,y,.16*h),(x+.35*h,y,.03)],'#968263',.52)
    shape([(x-.74*h,y,.05),(x-.48*h,y,.59*h),(x-.06*h,y,.73*h),(x+.41*h,y,.62*h),(x+.11*h,y,.44*h),(x-.4*h,y,.35*h)],'#c6b393',.43)
    line([(x-.11*h,y,.42*h),(x+.04*h,y,.33*h),(x+.08*h,y,.06*h)],'#614e35',.54)
def shrub(x,y,h):
    ellipse((x+.17*h,y),h*.89,h*.2,'#4e4c31',.17)
    for i in range(28):
        theta=2*pi*i/28
        u=h*rng.uniform(.1,.77)
        v=h*rng.uniform(.14,.53)
        X=x+cos(theta)*u
        z=.52*h+sin(theta)*v*.69
        c=rng.choice(['#67663c','#82804c','#696d48']) if i>13 else rng.choice(['#8e8c52','#9e995e','#9a9455'])
        ellipse((X,y,z),h*.24,h*.21,c,1,'#5e5a35',.44)
        line([(X-.06*h,y,z+.07*h),(X,y,z+.1*h),(X+.07*h,y,z+.09*h)],'#d1c78a',.61)
def avenue(x,y,Y,w,ruts=True):
    a,b=x-w*.5,x+w*.5
    top(a,b,y,Y,0,'@road',0,opacity=.88)
    chips(a,b,y,Y,round(w*(Y-y)*scale/32))
    if ruts:
        for j in (-1,1):
            for k in range(3):
                l=x+j*.8+rng.uniform(-.12,.12)
                line([(l+.07*sin(i/2),y+i*(Y-y)/11) for i in range(12)],'#9a7f5b',[1.25,.94,.67][k],.37)
        for j in (-1,1):
            for k in range(9):
                s=rng.uniform(y,Y-.3)
                l=x+j*.8
                line([(l-.09,s),(l-.08,s+.28)],'#f4e6cb',.79,.8)
def pier(a,b,y,Y,h,wall=False):
    u=min(.48,.04*(b-a)) if wall else 0
    shape([(b,y),(b,Y),(b-u,Y,h),(b-u,y,h)],'#967859',.74)
    if wall:
        for j in range(1,int(h/.29)):
            z=j*.29
            xx=b-u*z/h
            line([(xx,y,z),(xx,Y,z)],rng.choice(['#665845','#a9906b','#705c42']),.53,.71)
    shape([(a,y),(b,y),(b-u,y,h),(a+u,y,h)],'@earth' if wall else '@plaster',.9)
    top(a+u,b-u,y,Y,h,'#e0c59d',.76)
    if wall:
        for j in range(1,round(h/.29)):
            z=j*.29
            if z>=h:break
            l=a+u*z/h
            r=b-u*z/h
            row=[(l+(r-l)*i/20,y,z+rng.uniform(-.045,.045)) for i in range(21)]
            line(row,rng.choice(['#a88961','#846d53','#fff1d7']),rng.uniform(.4,1),.68)
        for j in range(int((b-a)*.8)):
            x=rng.uniform(a+u,b-u)
            z=rng.uniform(.25,.79)*h
            line([(x,y,z),(x-.11,y,z-.12),(x+.02,y,z-.33),(x-.17,y,z-.6)],'#80634b',.65,.64)
    else:
        for l in (a+u,b-u-.16):
            rect(l,l+.16,y,.02,.98*h,'#b36846',.47)
        rect(a,b,y,0,.34,'#ad8d68',.56)
    wear(a+.3,b-.3,y,0,h,int((b-a)*h*2.2))
def passage(x,y,w,d,h,rows=8):
    a,b=x-w/2,x+w/2
    Y=y+d
    rect(a,b,y,0,h,'@inner',.64)
    dz=min(.831*h,t*d*(1+p*p))
    dx=dz*p/(t*(1+p*p))
    shape([(a,y,0),(b,y,0),(b,y,dz),(a+dx,y,dz)],'@inner',.48)
    shape([(a,y,0),(a+dx,y,dz),(a+dx,y,.84*h),(a,y,.84*h)],'#493229',.43)
    shape([(a,y,.01),(b,y,.01),(b,y,.11*h),(a+.12*w,y,.18*h)],'#997453',0,opacity=.37)
    for i in range(2 if name=='gate' and x else 0):
        x0=x+(i-.5)*1.56
        line([(x0,y,.02),(min(b,x0+dx*.9),y,dz*.9)],'#90785d',.68,.48)
    # Far opening is visible only below the outer lintel.
    if p*d<w-.25 and t*d<.8*h:
        U=a+p*d
        H=t*d*(1+p*p)
        shape([(U,y,H),(b,y,H),(b,y,.84*h),(U,y,.84*h)],'@light',.62)
        shape([(U,y,H),(b,y,H),(b,y,H+.32),(U,y,H+.32)],'#d9c59e',.4)
    for i in range(rows-1,-1,-1):
        u=y+d*i/(rows-1)
        if t*(u-y)*(1+p*p)<.84*h:
            x0=a+p*(u-y)+.12
            z0=t*(u-y)*(1+p*p)
            if x0<b-.2:
                rect(x0-.15,x0+.15,y,z0,h*.88-z0,'#71432f',.6)
                line([(x0-.08,y,z0),(x0-.08,y,h*.85)],'#bb8558',.82)
                rect(x0-.21,x0+.21,y,z0,.17,'#a58b68',.43)
    if name=='gate':
        for s in (a,b):
            post(s,y,0,h*.875,.225)
            bracket(s,y,h*.87,.26)
    for j in range(3):
        rect(a-.3,b+.3,y,h*(.832+.056*j),h*.059,BEAM if j!=1 else '#75442f',.66)
        line([(a-.21,y,h*(.846+.056*j)),(b+.21,y,h*(.846+.056*j))],HI,.76)
def taiji():
    start('taiji',4.445,.19,.548,414,25)
    with group('court','D · 素土庭院与人物'):
        ground(-113,110,-23,55)
        for side_ in (-1,1):
            for xi in (73,101):
                avenue(xi*side_,-3,23,4.2,False)
            for i in range(2):
                figure(side_*(44+i*1.1),-6-i*1.3,1.74,['#745442','#515851'][i])
        for xi in (-31,31):
            avenue(xi,-19,-10,5.4,False)
    with group('trees','D · 远树点景'):
        for i,(x,h) in enumerate([(-107,10),(-100,13),(-70,10),(-63,9),(-59,13),(55,12),(60,11),(90,8),(100,11)]):
            tree(x,52,h,i+2)
    for s,which in ((-1,'west'),(1,'east')):
        m=87.7*s
        y=24
        with group(which+'_foot','C · 西堂拟形' if s<0 else 'A/B · 东堂台基与两踏道'):
            pad(m-24,m+24,y,y+21)
            stone(m-23.95,m+23.95,y,y+21.3,0,3)
            runnel(m-24,m+24,y-.95,0)
            for x in (m-14.2,m+14.2): stairs(x,y,4.1,12,3,13)
        with group(which+'_hall','C · '+('西' if s<0 else '东')+'堂木构与灰瓦顶'):
            house(m,y+3,3,40,15,7.52,7,3,'_loxol_' if s<0 else '_lxoxl_',2.42,5.65,1.35)
        xx=57.3*s
        with group(which+'_passage','C · 西侧通行方案' if s<0 else 'B/C · 东侧一门道及推定阁道'):
            pier(xx-6.5,xx-2,y+5,y+10,4.7)
            pier(xx+2,xx+6.5,y+5,y+10,4.7)
            passage(xx,y+5,4,5,4.7,3)
            house(xx,y+4.7,4.7,11.2,4.6,4.5,3,2,'lol',1.14,1.85,.46,False,True)
    with group('base','A/B · 主台、双踏道及散水示意'):
        pad(-50.8,51,0,59)
        stone(-50.8,50.8,0,59,0,5)
        runnel(-51.1,51.1,-1.3,0,1.2)
        for xx in [-31,31]:
            stairs(xx,0,5.3,11.6,5,22)
        for u,v in [(-50,-34.2),(-27.9,27.9),(34.2,50)]:
            balustrade(u,v,.68,5,1.16,round((v-u)/3.2))
        # Indicate scattered surface joints on the laterally exposed terrace.
        for a,b in [(-50.48,-42.47),(42.47,50.48)]:
            for j in range(1,25):
                line([(a,2*j,5),(b,2*j,5)],'#897859',.42,.58)
            for j in range(1,4):
                x=a+(b-a)*j/4
                line([(x,1.2,5),(x,51,5)],'#8f8062',.45,.6)
    with group('columns','B/C · 正殿面阔十二间方案、直棂与承托'):
        facade(0,5.3,5,84.5,45,12.6,12,7,'_llxooooxll_',4.25)
    with group('canopy','C · 正殿屋盖与脊饰'):
        roof(0,1.05,17.6,93,53.5,15.6,True,2.26)
    with group('attendants','D · 主台人物比例'):
        for i in (-34.5,-27.8,27.9,34.6):
            figure(i,1.4,1.74,'#7a392b')
    finish()
def hall():
    start('hall',19.45,.38,.39,420,2)
    with group('garden','D · 宫院地表与步道'):
        ground(-23,22.4,-10,12.7)
        for x in (-.43,10.75):
            avenue(x,-9.8,-2,3.5,False)
        for j in range(7):
            for i in range(17):
                a=-14+i*.82
                b=-2.7+.52*j
                top(a,a+.805,b,b+.49,.015,rng.choice(['#d7c7ab','#c8bba1','#e2d1b8']),.43,'#8d7c62')
    with group('foliage','D · 庭树推拟'):
        for j,(x,y,h) in enumerate([(-21,10,7.5),(-18,11,9),(-13,10,7),(-7,11,8),(16,10,8.3),(19,11,6.6)]):
            tree(x,y,h,j+12)
    with group('walk','B/D · 通廊与中隔墙'):
        stone(-22.3,21.9,3.55,10.85,0,.55)
        for x,w,N,pat in [(-13.3,16,4,'__o_'),(17.4,7.8,2,'__')]:
            house(x,4,.55,w,6.1,3.85,N,2,pat,1.12,1.94,.49,False)
    with group('base','D · 匿名次殿基座与踏道'):
        pad(-7,16.8,.15,11.75)
        stone(-7.35,17.75,.18,12.35,0,1.35)
        runnel(-7.5,17.78,-.54,.02,.69)
        for x in (-.43,10.75):stairs(x,.18,3.32,3,1.35,8)
        for l,u in [(-7,-2.5),(1.64,8.71),(12.86,17.44)]:balustrade(l,u,.42,1.35,.72,round((u-l)/1.55))
    with group('hall','D · 五间次殿木构与屋盖'):
        house(5.2,1.49,1.35,21,9.52,5.45,5,3,'lxool',1.79,4.17,.93)
    with group('foreground','D · 近庭树木与人物'):
        tree(-18.4,-1.66,7.31,9)
        tree(-14.6,-4.1,4.4,7)
        for i,x in enumerate([-19.5,-18.1,-16.68,-15.64]):
            shrub(x,-3.67-.17*i,1.2-i*.085)
        for j in range(3):
            rock(-15+j*.65,-4.75+.3*j,.91-j*.14)
        for i in range(7):
            tuft(-19.7+1.03*i,-4.7+.34*sin(i*2.3),.48+.16*sin(i*1.7))
        for i in range(5):
            tuft(19.6+.39*i,-.82+.36*sin(i*2),.42)
        rock(18.9,-.89,.66)
        shrub(20.15,.36,1.04)
        for x,y,c in [(-6.2,-4.2,'#697267'),(-5.08,-4.8,'#965635'),(12.9,-5.39,'#7b4839')]:
            figure(x,y,1.66,c)
    finish()
def que_base(x,y,w,d,h,k):
    a,b=x-.5*w,x+.5*w
    stone(a,b,y,y+d,0,.91)
    shape([(b,y,.91),(b,y+d,.91),(b-k,y+d-k,h),(b-k,y+k,h)],'#aa9271',.82)
    shape([(a,y,.91),(b,y,.91),(b-k,y+k,h),(a+k,y+k,h)],'@plaster',.88)
    for u in (0,.19,.81,1):
        A=mix((a,y,.91),(b,y,.91),u)
        B=mix((a+k,y+k,h),(b-k,y+k,h),u)
        line([A,B],'#b47350',1.9,.7)
    wear(a+k+.32,b-k,y,1,h-1.45,int(w*2.2))
    rect(a+k,b-k,y+k,h-.45,.45,'#a77c5c',.55)
    box(a+k-.27,b-k+.27,y+k-.25,y+d-k+.25,h-.13,.35,'#eee0c0','#b69b79','#dfceac',.71)
def child(x,y,w,d,h):
    que_base(x,y,w,d,h,.66)
    house(x,y+1.14,h+.22,w-2.3,d-2.28,4.4,3,2,'lol',1.18,2.23,.66)
def que(s):
    x=s*32.25
    label='西阙' if s<0 else '东阙'
    tag='west' if s<0 else 'east'
    with group(tag+'_rear',label+' · 北子阙上部推定'):
        child(x,23,11.2,6.3,11.44)
    def flank():
        with group(tag+'_outer',label+' · 外子阙上部推定'):
            child(s*46.9,4.9,6.3,11.2,8.72)
    if s<0:flank()
    with group(tag+'_core',label+' · 母阙台体示意'):
        que_base(x,0,23,23,8.52,1.29)
    with group(tag+'_building',label+' · 母阙木构推定'):
        house(x,2.6,8.74,16.2,14.35,5.52,5,4,'lolol',1.72,3.54,.7,True,True)
        stone(x-5.7,x+5.7,5.42,14.27,16.05,.47)
        house(x,5.7,16.52,10.64,7.95,4.31,3,2,'ooo',1.57,3.1,.83,True,True)
    if s>0:flank()
def changhe():
    start('changhe',8.42,.138,.457,519,16)
    with group('forecourt','D · 宫门外地表、阴影与行道'):
        ground(-57.6,57,-12,37)
        for x in [-11.34,0,11.34]:
            avenue(x,-12,34,6.2,False)
        for s in [-1,1]:
            pad(s*32.25-11.5,s*32.25+11.5,0,23)
    y=31.4
    with group('lower','A/B · 七间四进深、隔墙及三门道'):
        pier(-22.25,-13.96,y,y+24.4,8.5)
        pier(13.96,22.25,y,y+24.4,8.5)
        pier(-8.62,-2.89,y,y+24.4,8.5)
        pier(2.89,8.62,y,y+24.4,8.5)
        for x in (-11.29,0,11.29):
            passage(x,y,5.34 if x else 5.78,24.4,7.91,5)
        for j in range(5):
            post(22.25,y+1.2+5.5*j,0,8.3,.27,0)
        rect(-22.25,22.25,y,7.82,1.72,'#573427',.62)
        for j in range(8):
            x=(j-3.5)*5.65
            post(x,y,0,8.12,.32)
            bracket(x,y-.11,8.12,.49)
        rect(-22.5,22.5,y,9.16,.42,RED,.57)
        line([(-22.5,y,9.32),(22.5,y,9.32)],HI,.69)
    with group('storeys','B/C · 三重门楼推演'):
        roof(0,29.26,10.42,47.45,28.72,5.68,True,.88)
        stone(-18.83,18.83,33,53.2,12.88,.61)
        house(0,33.5,13.49,36.12,18.9,6.44,7,4,'lololol',1.97,4.92,1.11,True,True)
        stone(-15.3,15.3,35,51.2,22.1,.62)
        house(0,35.8,22.72,28.86,14.68,5.89,5,3,'lloll',2.17,5.24,1.35,True,True)
    with group('palace_wall','B/C · 宫墙缺口两端及退距'):
        for a,b in [(-60.4,-41),(41,60.5)]:
            pier(a,b,7,14.2,6.62)
            roof(.5*(a+b),6.4,6.64,b-a+.7,8.4,1.52,False,0)
    with group('returns','B/C · 阙与宫门墩台之间的短墙'):
        for a,b in [(-22.42,-20.67),(20.67,22.42)]:
            pier(a,b,21.95,31.43,5.72)
            box(a-.15,b+.15,21.91,31.43,5.72,.26,'#636863','#485353','#7b8582',.68)
            multi([[(a-.15,j,5.98),(b+.15,j,5.98)] for j in range(22,32)],'#485252',.56)
    for s in (-1,1):que(s)
    with group('attendants','D · 人物尺度与站位'):
        for i in (-17,17):
            for j in (0,1):
                figure(i+j*1.43,1.62,1.76,'#71392c')
        figure(-6.1,-6,1.66,'#685043')
        figure(-5,-5.4,1.69,'#7a3c2b')
    finish()
def gate():
    start('gate',16.2,.249,.241,491,4)
    with group('road','B/D · 两侧车辙与门前道路'):
        ground(-28.6,28.8,-15.81,12.6)
        for x in (-11.5,0,11.5):
            avenue(x,-15.63,.5,6.2 if x else 7.84,bool(x))
    with group('wall','B/C · 夯土城垣、两隔墙与墙顶示意'):
        for a,b in [(-29.7,-14.51),(-8.49,-4.01),(4.01,8.49),(14.51,29.7)]:
            pier(a,b,0,12.5,7.41,True)
        for a,b in [(-29.44,-17),(17,29.4)]:
            box(a,b,.54,1.46,7.41,1.13,'@earth','#9e7f59','#d8c197',.82)
            box(a,b,11,12.06,7.41,1.12,'@earth','#9e7f59','#d8c197',.82)
            wear(a,b,.54,7.41,1.12,30)
            # Upper walkway stays clear of the outer parapet.
    with group('openings','A/B · 三门道与排叉柱大过梁'):
        for x in (-11.5,0,11.5):
            passage(x,0,6 if x else 8,12.5,6.72,8)
        rect(-16,16,0,6.66,.75,'#7a513c',.63)
        rect(-15.2,15.2,0,6.33,1.06,'#38261e',0,opacity=.23)
        for j in range(-15,16,2):
            rect(j-.27,j+.27,0,6.77,.45,'#a8724c',.5)
            ellipse((j,0,7),.11,.11,'#5a3b2b')
        for j in [-15.03,-7.94,-4.53,4.53,7.94,15.03]:
            post(j,0,0,6.72,.281)
            bracket(j,-.03,6.43,.32)
    with group('upper','B/C · 两重城门楼上部推演'):
        shape([(-16.78,0,7.41),(16.78,0,7.41),(18.23,0,6.35),(-15.24,0,6.35)],'#483019',0,opacity=.22)
        stone(-16.78,16.78,-.18,12.68,7.41,.69)
        house(0,.64,8.1,31.85,10.81,5.6,7,3,'lololol',1.88,3.29,.74,True,True)
        stone(-12.16,12.16,1.88,10.47,15.45,.53)
        house(0,2.48,15.98,22.71,7.36,4.49,5,2,'loool',1.67,3.38,.89,True,True)
    with group('people','D · 行人与尺度'):
        for x,y,c in [(-18.12,-5.34,'#776949'),(-16.78,-5.48,'#785036'),(7.11,-8.7,'#5b5540'),(17.27,-4.86,'#754330')]:
            figure(x,y,1.68,c)
    finish()
if __name__=='__main__':
    taiji()
    hall()
    changhe()
    gate()
