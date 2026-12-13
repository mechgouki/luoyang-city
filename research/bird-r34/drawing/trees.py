"""Northern Wei Luoyang. Scalable pen-and-colour foliage symbols, drawn in 2D.

The seven zones describe visual communities for the panorama. They are neither
observations of individual trees nor botanical identifications. The D-layer
artist can switch all of these off. A height is a screen-space height.
"""
from math import cos, sin, tau
from functools import lru_cache
from random import Random

# Shades descend from the deep shaded underside to the highest lit foliage.
# Use cooler darks, warmer tops; avoid pure white blossom in early summer.
_SCHEMES = {
    "ever": ("213c35 345345 4d6d53 709064 9fae77",
             "233f3c 38574b 53705a 768f6a a6b880",
             "1d403b 334e43 4b6951 6a865f 97a771"),
    "elm": ("2d4637 465e40 647a48 87984d b2b967",
            "264339 415e48 5e7e51 89a05e bac278",
            "2b4a3d 485e3c 667b43 8f9e51 c0bd73",
            "274137 3b5744 52734f 76935a aeba74"),
    "field": ("3d513b 596b3e 778648 99a555 c2c675",
              "394d33 4e663e 6e7d4a 93a05b bcc474",
              "354f39 4f6842 67834b 8da356 b9c876"),
    "willow": ("334d3b 4d6d4e 688a57 90a965 b9c87a",
               "345344 517256 6b915f 91af73 bccf84",
               "40583e 576f42 73914b 98ad5e c0ca74"),
    "bamboo": ("334833 48653e 628247 87a54d b5c46d",
               "244137 3d5e3d 588047 819e54 aaba6b"),
}
# All of these spellings are accepted as an explicit form as well as a
# zone. 'pine', 'broad', 'herb' and 'bamboo' match the R32 placement ledger.
_FORMS = {"broad":8, "locust":5, "pine":4, "cypress":4, "fruit":5,
          "willow":5, "bamboo":3, "herb":3, "reed":3}
_ZONES = {
    "palace": ("pine","broad","cypress","locust","broad","fruit","fruit","broad"),
    "temple": ("pine","pine","pine","cypress","cypress","broad","broad","locust"),
    "villa": ("fruit","fruit","fruit","broad","broad","cypress","locust","pine"),
    "ward": ("broad","locust","broad","locust","broad","fruit"),
    "bank": ("willow","willow","broad","willow","broad","willow","locust"),
    "field": ("fruit","fruit","broad","fruit","locust","broad"),
    "forest": ("pine","broad","broad","broad","cypress","broad","locust","broad"),
}

def _fill(c,path,alpha=''):
    if not path:return ''
    a=(' fill-opacity="'+alpha+'"') if alpha else ''
    return f'<path fill="#{c}"{a} d="{path}"/>'

def _p(x,y):
    return f'{round(x)} {round(y)}'

def _crown(r,x,y,rx,ry,n=9,rag=.17):
    # Radial arclets break the outer contour. Each leaf mass is itself a
    # small asymmetric cloud, which works at both map scale and large zoom.
    a=r.random()*tau
    pts=[]
    for i in range(n):
        aa=a+tau*(i+r.uniform(-.13,.13))/n
        dev=r.uniform(1-rag,1+rag)
        pts.append(_p(x+rx*cos(aa)*dev,y+ry*sin(aa)*dev))
    s='M'+pts[0]+'Q'
    for j in range(n):
        t=a+tau*(j+.5)/n
        k=r.uniform(1.12,1.35)
        s+=_p(x+rx*k*cos(t),y+ry*k*sin(t))+' '+pts[(j+1)%n]+' '
    return s.rstrip()+'Z'

def _shade(r,w,h):
    # Warm translucent ground shadow and darker contact at the trunk.
    a=r.uniform(.90,1.09)
    return (_fill('273629','M-2 -1L45 10 52 19 3 2Z'+
                  _crown(r,50*a,16*a,w*.84,h*.52,9,.14),'.26')+
            _fill('343328',_crown(r,1,1,w*.53,5,6),'.26'))

def _trunk(r,s):
    lean=r.randint(-5,5)
    return (_fill('56402b',f'M-3 1Q{lean} -13 -4 -27L-17 -48 -2 -34 -3 -64 4 -60 3 -28 23 -47 4 -18 3 -5 5 1Z')+
            _fill('ab8757',f'M-3 0Q{lean} -13 -4 -27L-18 -48 -2 -26 -1 -3Z', '.83'))

def _leaves(r,p,x,y,rx,ry,level,extra):
    p[level]+=_crown(r,x,y,rx,ry,6,.21)
    p[min(level+1,4)]+=_crown(r,x-rx*.19,y-ry*.34,rx*.83,ry*.69,6)
    if extra:
        p[min(level+2,4)]+=_crown(r,x-rx*.44,y-ry*.64,rx*.44,ry*.33,5)

def _deciduous(r,kind):
    fruit=kind=='fruit'
    locust=kind=='locust'
    w=r.uniform(35,43) if not fruit else r.uniform(44,53)
    if locust:w+=8
    cy=-61 if not locust else -64
    rx=w*.77;ry=r.uniform(27,32) if not locust else r.uniform(24,28)
    ox=r.uniform(-5,5)
    paths=['']*5
    paths[0]=_crown(r,ox,cy+5,rx,ry*.96,12)
    n=10 if not fruit else 9
    for i in range(n):
        a=tau*(i+r.uniform(-.18,.18))/n
        xx=cos(a);yy=sin(a)
        x=ox+w*.69*xx;y=cy+ry*.71*yy
        level=2 if xx+yy<-.61 else 1 if xx+yy<.24 else 0
        _leaves(r,paths,x,y,w*r.uniform(.28,.45),ry*r.uniform(.36,.61),level,level>=2)
    _leaves(r,paths,ox+rx*.17,cy+3,rx*.64,ry*.68,1,True)
    _leaves(r,paths,ox-rx*.22,cy-ry*.39,rx*.57,ry*.42,2,True)
    for i in range(7):
        x=ox+w*r.uniform(-.8,.19);y=cy+ry*r.uniform(-.88,.21)
        paths[4]+=f'M{_p(x,y)}l4 -3 4 1 -4 3Z'
    return w,_shade(r,w,27)+_trunk(r,kind),paths

def _pine(r):
    w=r.uniform(28,37)
    paths=['']*5
    paths[0]='M-2 -32L0 -90 8 -50 3 -28Z'
    for i in range(4):
        yy=-31-17*i
        ww=w*(1.02-.17*i)
        xx=(i%2*2-1)*r.uniform(0,6)
        paths[0]+='M'+_p(xx-.9*ww,yy-2)+'q'+_p(ww*.75,18)+' '+_p(ww*1.8,-2)+'L'+_p(xx,yy-23)+'Z'
        for j in (1,-1,0):
            x=xx+j*.58*ww
            y=yy+r.uniform(-4,3)-(4 if j==0 else 0)
            _leaves(r,paths,x,y,ww*r.uniform(.39,.59),r.uniform(6,10),1 if j<=0 else 0,j==-1)
        paths[3]+=_crown(r,xx-.15*ww,yy-10,ww*.52,5,5,.28)
        paths[4]+=_crown(r,xx-.26*ww,yy-11,ww*.31,3,5,.3)
    return w,_shade(r,w,29)+_trunk(r,'pine'),paths

def _cypress(r):
    w=r.uniform(16,22)
    p=['']*5
    tip=r.randint(-5,4)
    p[0]=f'M{tip} -100Q{round(w*1.4)} -54 {round(w*.88)} -32Q0 -8 {-round(w*.88)} -34Q{-round(w*1.1)} -58 {tip} -100Z'
    for i in range(8):
        y=-28-i*8.4;q=(1-(i/9)**1.8);x=r.uniform(-.17,.17)*w+tip*(i/9)
        p[1]+=_crown(r,x+w*.05,y,w*q,9,7,.31)
        p[2]+=_crown(r,x-w*.31*q,y-3,w*q*.59,9,6,.23)
        p[3]+=_crown(r,x-w*.51*q,y-6,w*q*.3,6,5,.19)
        if i%2:p[4]+=_crown(r,x-w*.52*q,y-8,w*q*.23,3,5,.18)
    return w,_shade(r,w,23)+_trunk(r,'cypress'),p

def _willow(r):
    w=r.uniform(34,44)
    p=['']*5
    p[0]=_crown(r,1,-61,w*.91,27,11)
    for i in range(9):
        f=(i-4)/4
        xx=f*w*.88
        yy=-74+16*abs(f)+r.uniform(-3,4)
        l=yy+r.uniform(26,43)+14*abs(f)
        j=0 if f>.45 else 1
        bend=r.uniform(-4,4)+6*f
        p[j]+=f'M{_p(xx-8,yy)}Q{_p(xx-11,yy+16)} {_p(xx+bend-2,l)}L{_p(xx+bend+2,l-6)}Q{_p(xx+12,yy+27)} {_p(xx+7,yy-1)}Z'
        for q in range(2):
            u=xx+r.uniform(-7,5);a=l+r.uniform(-4,8)
            p[min(3,j+q+1)]+=f'M{_p(u,yy)}Q{_p(u-9,yy+16)} {_p(u+bend-5,a)}Q{_p(u-3,yy+15)} {_p(u+5,yy)}Z'
        _leaves(r,p,xx,yy,10,14,j+1,i<5)
    p[4]+=_crown(r,-8,-90,13,7,8)
    return w,_shade(r,w,32)+_trunk(r,'willow'),p

def _bush(r,kind):
    bamboo=kind=='bamboo';reed=kind=='reed'
    w=44 if bamboo else 71 if reed else 114
    p=['']*5
    for i in range(15 if bamboo else 22):
        tip=w*r.uniform(-1,1)
        x=tip*.41+r.uniform(-5,5)
        y=-r.uniform(58,101)+abs(tip)/w*29
        j=r.choice([0,1,2,3]) if tip>0 else r.choice([1,2,3,4])
        p[j]+=f'M{_p(x,1)}Q{_p(.58*tip,-45)} {_p(tip,y)}Q{_p(.62*tip+5,-40)} {_p(x+4,0)}Z'
        if bamboo:
            for step in range(3):
                t=.59+.16*step
                dx=r.choice([-1,1])*r.uniform(9,23)
                p[j]+=f'M{_p(x+(tip-x)*t,y*t)}q{_p(dx*.54,-8)} {_p(dx,6)}q{_p(-dx*.78,-3)} {_p(-dx,-6)}Z'
    return w,_shade(r,w*.6,18),p

def _symbol(kind,n):
    r=Random(2117+431*n+sum((1+i)*ord(c) for i,c in enumerate(kind)))
    if kind=='pine':res=_pine(r)
    elif kind=='cypress':res=_cypress(r)
    elif kind=='willow':res=_willow(r)
    elif kind in ('bamboo','herb','reed'):res=_bush(r,kind)
    else:res=_deciduous(r,kind)
    w,start,paths=res
    shade={'pine':'ever','cypress':'ever','willow':'willow','fruit':'field','reed':'willow','bamboo':'bamboo','herb':'field'}.get(kind,'elm')
    a=_SCHEMES[shade];palette=a[n%len(a)].split()
    return '<g id="lyveg-'+kind+'-'+str(n)+'">'+start+''.join(_fill(c,p)for c,p in zip(palette,paths))+'</g>'

@lru_cache(maxsize=1)
def defs():
    """Return the symbol groups to place inside the SVG root's defs tag."""
    return ''.join(_symbol(k,n)for k,total in _FORMS.items() for n in range(total))

def tree(x,y,h,zone,seed):
    """A single use. x/y denotes trunk foot, h approximate painted height in px."""
    if h<=0:return ''
    i=(int(seed)^0x9e3779b9)&0xffffffff
    i=((i^(i>>16))*0x7feb352d)&0xffffffff
    i=((i^(i>>15))*0x846ca68b)&0xffffffff
    i=i^(i>>16)
    if zone in _FORMS:k=zone
    else:
        options=_ZONES.get(zone,_ZONES['ward'])
        k=options[i%len(options)]
    n=(i>>9)%_FORMS[k]
    f=h*.01
    width=f*(.87+.26*((i>>18)&255)/255)
    return f'<use xlink:href="#lyveg-{k}-{n}" transform="translate({x:.2f} {y:.2f}) scale({width:.5f} {f:.5f})"/>'
