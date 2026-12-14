"""Luoyang R35.6, domestic branches of R34. Original 2D roof and facade vignettes for the oblique city map.

Coordinates in the image plane, width normalised to 100. Origins mark the centre
of each schematic base. No building position, historical height or site extent
is asserted by this module. See houses.md for the archaeological limits.
"""
from functools import lru_cache
from random import Random
from math import isfinite

# The steepness of a roof in these sketches includes the apparent depth seen
# when looking down across the eaves. It is not a measurement of roof pitch.
N = dict(hall=1, sidehall=3, changhe=1, gate=4, gate_side=4, que=1, que_e=1, que_w=1,
         temple_gate=1, temple_west=1, temple=5, wealthy=9, common=32,
         shop=14, shed=9, granary=6, wing=16)
LANDMARKS = frozenset('hall sidehall changhe gate gate_side que que_e que_w temple_gate temple_west temple'.split())
PREFIX = 'ly34bd'
# Dry and aged tile, earthen render and timber. These choices are editorial.
TILE = ('#575d60','#555862','#6b6b63','#6b6f71','#535761','#424b4e',
        '#655f59','#525956','#70655a','#786f63','#827056','#9e855e')
GREY = ('#515d5a','#515d60','#596561','#52615f','#616c69','#62675f')
EARTH = ('#d4bb90','#d8c29c','#c4ae89','#cfb187','#bfa681','#c6af8e','#cda981')
BEAM = ('#6e5340','#68513e','#825742','#705844','#675344')
RED = ('#9e523b','#904831','#994932','#a45138')
DARK = '#453c32'


def _num(v):
    return ('%.2f' % v).rstrip('0').rstrip('.') or '0'


def _pt(p):
    return _num(p[0])+','+_num(p[1])


def _pts(*p):
    return ' '.join(map(_pt,p))


def _line(*p):
    return 'M'+_pts(*p)


def _poly(*p):
    return _line(*p)+'z'


def _box(x,y,w,h):
    return 'M'+_pt((x,y))+'h'+_num(w)+'v'+_num(h)+'h'+_num(-w)+'z'


def _mix(a,b,amount=.5):
    return '#'+''.join('%02x'%max(0,min(255,round(int(a[i:i+2],16)*(1-amount)+int(b[i:i+2],16)*amount))) for i in (1,3,5))


def _light(c,t=.23):
    return _mix(c,'#fbe1ad',t)


def _shade(c,t=.32):
    return _mix(c,'#212729',t)


def _gradient(c):
    return PREFIX+'g'+c[1:]


@lru_cache(maxsize=None)
def _gradients():
    pieces=[]
    for c in sorted(set(TILE+GREY)):
        pieces.append('<linearGradient id="'+_gradient(c)+'" x1="0%" y1="0%" x2="25%" y2="100%">'
                      '<stop stop-color="'+_light(c,.19)+'"/><stop offset=".56" stop-color="'+c+'"/>'
                      '<stop offset=".93" stop-color="'+_shade(c,.22)+'"/><stop offset="1" stop-color="'+_shade(c,.32)+'"/></linearGradient>')
    return ''.join(pieces)


class _Sketch:
    def __init__(self,kind,i,small=False):
        self.g=[]
        self.kind=kind
        self.i=i
        self.r=Random('luoyang-356/'+kind+'/'+str(i))
        self.small=small
        self.civic=kind in LANDMARKS
        self.fine=not small and (self.civic or kind in ('wealthy','shop'))
        self.ink='#433b31' if not self.civic else '#353b37'
        self.wood=self.r.choice(RED if self.civic else BEAM)
        self.wall=self.r.choice(EARTH)
        self.tile=self.r.choice(GREY if self.civic else TILE)
        if kind=='shop':self.tile=TILE[(i*5+1)%len(TILE)]
        if kind=='wealthy':self.tile=(GREY+TILE[:4])[i]
        if kind=='common':self.tile=TILE[(i*7+i//8)%len(TILE)]
        if kind in ('hall','changhe'):self.tile='#515d60'
        if kind=='temple':self.wall='#d8c59f'
        if self.civic:self.wall=_light(self.wall,.31)
        if kind in ('que','que_e','que_w'):
            self.tile='#596561'
            self.wood='#974c36'
            self.wall='#cdb891'

    def path(self,d,colour,opacity=1,width=0):
        if not d:return
        attr=' fill="none" stroke="'+colour+'" stroke-width="'+_num(width)+'"' if width else ' fill="'+colour+'"'
        if opacity!=1:attr+=(' stroke-opacity="' if width else ' fill-opacity="')+_num(opacity)+'"'
        self.g.append('<path d="'+d+'"'+attr+'/>')

    def sketch_shadow(self,w,d,h,dx):
        a=w*.44;b=d*.43
        push=h*.82
        self.path(_poly((-a,b),(-a-push,b-push*.24),(-a+dx-push,-b-push*.24),
                        (a+dx-push,-b-push*.24),(a+dx,-b),(a,b)), '#202c32',.5)
        if not self.small:
            self.path(_poly((-a,b),(-a-3,b-2),(-a+dx-4,-b-2),(a+dx,-b),(a,b)), '#392b25',.32)

    def base(self,w,y,d,h,dx,steps=False):
        x=-w/2-dx/2
        b=x+w
        top=y-h
        self.path(_poly((x,top),(b,top),(b+dx,top-d),(b+dx,y-d),(b,y),(x,y)), '#a08c6c')
        self.path(_poly((b,top),(b+dx,top-d),(b+dx,y-d),(b,y)), '#786e59')
        self.path(_poly((x,top),(b,top),(b+dx,top-d),(x+dx,top-d)), '#d6bd92')
        if steps:
            p=[];edges=[]
            for u,f in [(-.295,.075),(0,.145),(.295,.075)]:
                c=u*w-dx/2;a=f*w*.5
                p.append(_poly((c-a,top),(c+a,top),(c+a+1,y+3),(c-a-2,y+3)))
                for n in range(1,5):
                    yy=top+n*(3+h)/5
                    edges.append(_line((c-a-2*n/5,yy),(c+a+n/5,yy)))
            self.path(''.join(p),'#d7c5a3')
            self.path(''.join(edges),'#796e59',.85,.46)
            self.path(_line((x,top),(b,top),(b+dx,top-d)),'#ffebc4',.9,.72)

    def roof(self,c,y,w,d,h,skew,hip=True,lip=1.0,crest=False,detail=1):
        """One eave. The left ridge catches morning light, right hip is shaded."""
        span=w-skew
        L=c-w/2;R=L+span
        x0=L+skew;x1=R+skew
        ry=y-d*.5-h
        # wudian, plain two-slope roofs and shallow projecting ridgelines
        taper=min(.34*span, d*1.06) if hip else 0
        rl=L+taper+skew/2;rr=R-taper+skew/2
        corner=y-lip
        ty=y+lip*.35
        arch='M'+_pt((L,corner))+' Q'+_pts(((L+R)/2,ty),(R,corner))
        gable=_line((rl,ry),(rr,ry))
        tile=self.tile
        self.path(_poly((L,corner),(x0,corner-d),(x1,corner-d),(R,corner)),_shade(tile,.47))
        if hip:
            self.path(_poly((L,corner),(x0,corner-d),(rl,ry)),_shade(tile,.31))
            self.path(_poly((R,corner),(x1,corner-d),(rr,ry)),_light(tile,.35))
        else:
            self.path(_poly((R,corner),(x1,corner-d),(rr,ry)),_shade(self.wall,.32))
        self.path(arch+'L'+_pts((rr,ry),(rl,ry))+'z',tile if self.small else 'url(#'+_gradient(tile)+')')
        if self.small:
            self.path(_line((L,corner),(rl,ry),(rr,ry)),_light(tile,.48),.86,1.95)
            self.path(arch,_shade(tile,.58),1,2.35)
            return
        ridge=_line((L,corner),(rl,ry),(rr,ry),(R,corner))
        # Broad bands suggest irregular service age, fine lines tile rolls.
        light=[];dark=[];patch=[]
        n=round((46 if self.fine and detail else 17)*w/100)
        n=max(n,9)
        for j in range(1,n):
            t=j/n
            a=rl+(rr-rl)*t
            b=L+(R-L)*t
            yy=corner+2*(ty-corner)*t*(1-t)
            line=_line((a,ry+.6),(b,yy-.5))
            (light if self.r.random()<.47 else dark).append(line)
            if self.fine and self.r.random()<.23:
                k=self.r.uniform(.12,.83)
                patch.append(_line((a+(b-a)*k-.45,ry+(yy-ry)*k),(a+(b-a)*k+.45,ry+(yy-ry)*k)))
        self.path(''.join(light),_light(tile,.38),.66,.6 if self.fine else .83)
        self.path(''.join(dark),_shade(tile,.47),.62,.56 if self.fine else .85)
        self.path(''.join(patch),_shade(tile,.4),.71,.4)
        self.path(arch,self.ink,1,1.58 if w>62 else 1.16)
        if self.fine:
            self.path(arch,'#b19e74',.7,.38)
            self.path(_line((x0,corner-d),(rl,ry)) + _line((x1,corner-d),(rr,ry),(R,corner)),
                      _shade(tile,.57),.92,.74)
        self.path(ridge,_shade(tile,.57),.96,1.35 if w>62 else 1)
        self.path(gable+_line((L,corner),(rl,ry)),_light(tile,.47),.88,.7)
        self.path(_line((rl,ry-.74),(rr,ry-.74)),_light(tile,.44),.92,.6)
        if crest:
            # restrained raised terminal caps, no imperial yellow or animal file
            for xx,s in [(rl,-1),(rr,1)]:
                u=min(1,w/65)
                self.path(_poly((xx-s*2,ry+u*.4),(xx-s*1.2,ry-1.3*u),(xx+s*2.1*u,ry-3.3*u),
                                (xx+s*1.65*u,ry-.4*u),(xx+s*.3*u,ry+u*.4)),_shade(tile,.68))
                self.path(_line((xx-s*.8,ry-u),(xx+s*1.8*u,ry-2.9*u)),_light(tile,.6),.88,.55)

    def face(self,c,y,w,h,d,skew,bays=5,passages=0,brackets=False,raised=False,retail=False):
        x=c-w/2-skew/2
        right=x+w;top=y-h
        gap=w/bays
        door=_shade(self.wood,.41)
        self.path(_box(x,top,w,h),self.wall)
        self.path(_poly((right,top),(right+skew,top-d),(right+skew,y-d),(right,y)),_shade(self.wall,.49))
        shadow=_shade(self.wood,.7)
        if self.small:
            self.path(_box(x,top,w,.35*h),shadow,.86)
            self.path(_box(x+gap*(bays//2)+gap*.12,top+.24*h,gap*.78,h*.76),door)
            return
        panels=[];passage=[];board=[];doors=[];columns=[];bases=[];laths=[];feet=[];dougong=[];stiles=[]
        if passages==3: open_idx=[1,3,5] if bays==7 else [0,2,4]
        elif passages==1:open_idx=[bays//2]
        else:open_idx=[]
        for i in range(bays):
            l=x+gap*i;cx=l+gap*.5
            if i in open_idx:
                a=gap*(.455 if i==bays//2 else .405)
                passage.append(_box(cx-a,top+.23*h,2*a,.79*h))
                feet.append(_poly((cx-a,y),(cx-a+1.3,y-.95),(cx+a-1,y-.95),(cx+a,y)))
                stiles.append(_box(cx+a-1,top+.235*h,1,h*.765))
            elif self.civic:
                if passages:continue
                if i in (0,bays-1) and self.kind!='temple':continue
                panels.append(_box(l+.12*gap,top+.25*h,gap*.76,.75*h))
                for f in [.27,.5,.73]:
                    laths.append(_line((l+f*gap,top+.28*h),(l+f*gap,y)))
                board.append(_box(l+gap*.15,top+.62*h,gap*.7,h*.29))
            elif retail:
                panels.append(_box(l+.065*gap,top+.16*h,gap*.87,.84*h))
                if self.r.random()<.6:
                    board.append(_box(l+.09*gap,top+.83*h,gap*.82,.17*h))
                    stiles.append(_box(l+.18*gap,top+.69*h,gap*.24,.14*h))
            elif self.kind=='shed' and self.r.random()<.72:
                panels.append(_box(l+.03*gap,top+.1*h,gap*.94,.9*h))
            elif i==bays//2 and self.kind!='granary':
                doors.append(_box(l+.145*gap,top+.24*h,gap*.71,.76*h))
                if self.r.random()<.62:panels.append(_box(l+.15*gap,top+.27*h,gap*.32,.73*h))
            elif self.kind=='granary':
                panels.append(_box(l+.29*gap,top+.37*h,gap*.42,.15*h))
            elif self.r.random()<.64:
                panels.append(_box(l+.2*gap,top+.35*h,gap*.6,.33*h))
                laths.append(_line((cx,top+.35*h),(cx,top+.68*h)))
        col=min(2.25,.145*gap)
        for j in range(bays+1):
            xx=x+gap*j
            columns.append(_box(xx-col*.5,top,col,h))
            if self.civic:
                bases.append(_box(xx-col*.7,y-.9,col*1.4,.95))
                stiles.append(_box(xx-col*.45,top+.17*h,col*.24,.72*h))
            if brackets:
                d0=min(2.2,gap*.255);yy=top+.19*h
                dougong.append(_poly((xx-d0,yy-1.48),(xx+d0,yy-1.48),(xx+d0*.51,yy),
                                      (xx+d0*.27,yy+.41),(xx-d0*.27,yy+.41),(xx-d0*.51,yy)))
                if j<bays:stiles.append(_poly((xx+.22*gap,yy+.6),(xx+.5*gap,yy-1.45),(xx+.78*gap,yy+.6),(xx+.5*gap,yy-.48)))
        self.path(''.join(doors),door)
        self.path(''.join(panels),_shade(door,.57))
        self.path(''.join(passage),'#2d2c27')
        self.path(''.join(feet),'#7a6951')
        self.path(''.join(board),_shade(self.wood,.15))
        self.path(''.join(laths),_light(self.wood,.31),.72,.4)
        self.path(''.join(columns),self.wood)
        self.path(''.join(stiles),_light(self.wood,.49),.95)
        self.path(''.join(bases),'#c5b89a')
        self.path(_box(x,top,w,h*.26),shadow,.63)
        self.path(_box(x-1,top,w+2,max(h*.075,1)),self.wood)
        self.path(''.join(dougong),_light(self.wood,.39))
        if raised:
            self.path(_box(x-1,y-1.5,w+2,1.6),self.wood)
            self.path(_line((x-1,y-1.5),(right+1,y-1.5)),_light(self.wall,.37),.85,.6)

    def tier(self,c,y,w,h,d,skew,bays,passages=0):
        """Overhanging floor eave with an open gallery above."""
        self.face(c,y,w*.81,h,d*.8,skew*.8,bays,passages,True,True)
        me=y-h
        left=c-w/2;right=c+w/2-skew
        front=me+1
        self.path(_poly((left,front-1),(left+skew,front-d),(right+skew,front-d),(right,front-1)),_shade(self.tile,.37))
        self.path(_poly((left,front-1),(left+.11*w,me-.068*w),(right-.075*w,me-.068*w),(right,front-1)),_light(self.tile,.03))
        self.path(_line((left,front-1),(left+1.3,front),(right-1.3,front),(right,front-1)),self.ink,1,1.6)
        self.path(''.join(_line((left+.11*w+(w*.8-skew)*j/24,me-.058*w),(left+(w-skew)*j/24,me-.5))
                         for j in range(1,24)),_shade(self.tile,.65),.73,.45)


    def hall(self):
        main=self.kind=='hall'
        d=24 if main else 19 if self.kind=='sidehall' else 24
        h=19 if main else 18 if self.kind=='sidehall' else 21
        dx=d*.242
        self.sketch_shadow(100,d,h+19,dx)
        self.base(91,d*.46,d*.89,4.9 if main else 3.85,dx*.9,True)
        y=d*.46-(5.8 if main else 4.8)
        self.face(0,y,80,h,d*.72,dx*.72,11 if main else 7 if self.kind=='sidehall' else 9,brackets=True)
        self.roof(0,y-h,100,d,13.1 if main else 12,dx,True,1.1 if main else 1.34,True)

    def gate(self):
        state=self.kind
        palace=state=='changhe'
        height=19 if palace else 20
        d=22 if palace else 19
        dx=5.4
        y=8
        self.sketch_shadow(100,d,53 if state!='gate' else 28,dx)
        if state=='gate':
            # Separate straight lintels, never imposing a seven-bay palace grid.
            self.face(0,y,83,20,d*.8,dx*.8,5,3)
            self.path(_box(-45,-13,85,2.6),'#5b4335')
            self.roof(0,-12,100,d,11,dx,self.i%2==0,.6,False)
            return
        # Both the palace and the temple south portal read seven bays across.
        # They differ in depth, colour, and the treatment of subsidiary towers.
        self.tier(0,y,100,height,d,dx,7,3)
        y-=height+5.8
        self.tier(0,y,86,12.7,17,4.4,5)
        y-=17.3
        W=76
        self.face(0,y,W*.795,13.6,14.3,3.8,5,brackets=True,raised=True)
        self.roof(0,y-13.4,W,17.2,10.7,4.3,True,.91,True)

    def side_gate(self):
        """Outside the central axis, a N-S ridge and a view along the portal."""
        west=self.kind=='temple_west'
        d=64 if west else (69,75,72,71)[self.i]
        dx=d*.244
        self.sketch_shadow(98,d,77 if west else 46,dx)

        def gallery(width,depth,y,h,lower):
            inset=depth*.244
            x=-(inset+width)/2
            r=x+width
            self.path(_box(x,y-h,width,h),self.wall)
            self.path(_poly((r,y-h),(r+inset,y-h-depth),(r+inset,y-depth),(r,y)),_shade(self.wood,.49))
            if lower:
                # The three passages are seen edge on, at screen right.
                for j in (1,3,5):
                    a=j/7;b=(j+1)/7
                    self.path(_poly((r+a*inset,y-a*depth),(r+b*inset,y-b*depth),
                                    (r+b*inset,y-b*depth-.81*h),(r+a*inset,y-a*depth-.81*h)),'#29251f')
            else:
                for j in (0,1):
                    self.path(_box(x+width*(.08+.5*j),y-.79*h,.34*width,.65*h),_shade(self.wood,.54))
            for j in (0,.5,1):
                self.path(_box(x+width*j-1.65,y-h,3.3,h),self.wood)
                self.path(_box(x+width*j-2.1,y-1.65,4.2,1.7),'#beac91')
            self.path(_box(x-2,y-h,width+4,.22*h),_shade(self.wood,.25))
            self.path(_line((x-2,y-h*.77),(r+1,y-h*.77)),_light(self.wood,.44),.92,1.15)

        gallery(67,d*.81,d*.405,34 if west else 31,True)
        y=d*.405-(34 if west else 31)
        if west:
            self.path(_poly((-50,y),(50-dx,y),(50,y-d),(-50+dx,y-d)),_shade(self.tile,.52))
            self.path(_poly((-50,y),(50-dx,y),(42-dx,y-11),(-40,y-11)),self.tile)
            self.path(_line((-50,y),(50-dx,y),(50,y-d)),self.ink,1,2.1)
            self.path(_line((-50,y-1.9),(50-dx,y-1.9)),_light(self.tile,.45),.95,.91)
            y-=12
            gallery(56,d*.69,y,22,False)
            y-=22
        f=.83 if west else 1
        width=100*f
        dp=d*f
        a=dp*.244
        l=-width/2;r=width/2-a
        s=(l+r)*.5
        lip=(l,y-1),(r,y-1),(r+a,y-dp-1),(l+a,y-dp-1)
        ridge0=(s+a*.19,y-dp*.19-20*f)
        ridge1=(s+a*.81,y-dp*.81-20*f)
        self.path(_poly(*lip),_shade(self.tile,.33))
        self.path(_poly(lip[0],lip[3],ridge1,ridge0),_light(self.tile,.18))
        self.path(_poly(lip[1],lip[2],ridge1,ridge0),_shade(self.tile,.33))
        self.path(_poly(lip[0],lip[1],ridge0),'url(#'+_gradient(self.tile)+')')
        self.path(''.join(_line((l+a*t,y-1-dp*t),(ridge0[0]+a*.62*t,ridge0[1]-dp*.62*t),
                              (r+a*t,y-1-dp*t)) for t in (i/25 for i in range(1,25))),self.ink,.55,.68)
        self.path(_line(lip[3],lip[0],lip[1],lip[2])+_line(lip[0],ridge0,lip[1])+_line(ridge0,ridge1),
                  self.ink,1,1.9)
        self.path(_line(lip[0],ridge0,ridge1)+_line(lip[3],ridge1),_light(self.tile,.71),.95,1.21)

    def que(self):
        """A curved-square ensemble: one parent plus two subsidiary roofs."""
        side=1 if self.kind in ('que_w','que') else -1
        self.sketch_shadow(98,33,57,7)
        self.base(92,13.5,33,7,7)
        def block(cx,y,w,main):
            dx=w*.08
            h=w*(.69 if main else .6)
            ll=cx-w*.37;rr=cx+w*.32
            self.path(_poly((ll,y),(ll+.048*w,y-h),(rr-.03*w,y-h),(rr,y)),self.wall)
            self.path(_poly((rr,y),(rr-.03*w,y-h),(rr+dx-.03*w,y-h-w*.22),(rr+dx,y-w*.22)),_shade(self.wall,.42))
            self.path(_box(ll,y-2,rr-ll,2),'#82705b')
            self.path(_box(ll+1,y-h-.3,rr-ll-1.4,h*.115),'#8a6445')
            cap=y-h
            self.face(cx,cap,w*.72,w*.24,w*.265,dx*.82,3,brackets=True,raised=True)
            self.roof(cx,cap-w*.24,w,w*.321,w*.19,dx,True,.78,True)
        block(28*side,-8,34,False)
        block(-29*side,4,38,False)
        block(15*side,9,61,True)

    def wing(self):
        # A foreshortened view along the ridge of a side building.
        depth=self.r.uniform(52,78)
        dx=depth*.245
        y=depth*.48
        l=-50;r=50-dx;c=(l+r)/2
        h=self.r.uniform(25,34)
        ry=y-h-26
        self.sketch_shadow(90,depth,47,dx)
        self.path(_poly((l+8,y),(r-6,y),(r+dx-6,y-depth),(r+dx-6,y-depth-h),
                        (r-6,y-h),(c,ry),(l+8,y-h)),self.wall)
        self.path(_poly((r-6,y),(r+dx-6,y-depth),(r+dx-6,y-depth-h),(r-6,y-h)),_shade(self.wall,.44))
        self.path(_box(c-8,y-20,16,20),_shade(self.wood,.29))
        self.path(_poly((c,ry),(r,y-h),(r+dx,y-h-depth),(c+dx,ry-depth)),_light(self.tile,.22))
        self.path(_poly((c,ry),(l,y-h),(l+dx,y-h-depth),(c+dx,ry-depth)),_shade(self.tile,.29))
        self.path(_line((l,y-h),(c,ry),(r,y-h),(r+dx,y-h-depth)),self.ink,1,2.75)
        self.path(_line((c,ry),(c+dx,ry-depth)),_light(self.tile,.57),1,2.2)
        if not self.small:
            self.path(''.join(_line((l+dx*j/12,y-h-depth*j/12),(c+dx*j/12,ry-depth*j/12),
                                     (r+dx*j/12,y-h-depth*j/12))for j in range(1,12)),_shade(self.tile,.49),.72,.86)

    def domestic(self):
        k=self.kind
        d,h,r,bays={
            'wealthy':(21,20,13,5),'shop':(18,18.8,10,3),'common':(18,19,11,3),
            'shed':(16,15,8.8,3),'granary':(19,19,12,5)
        }[k]
        d+=self.r.uniform(-3.8,3.8)
        h+=self.r.uniform(-2,2.5)
        r+=self.r.uniform(-1.7,1.7)
        if k in ('shop','common','shed') and self.i%3==1:bays+=2
        dx=d*.10
        self.sketch_shadow(99,d,h+9,dx)
        y=d*.4
        if k in ('wealthy','granary'):
            if not self.small:self.base(89,y+1.6,d*.84,3.65,dx*.92,k=='wealthy')
            else:self.path(_box(-44,y-1,88,3),'#796957')
            y-=2.2
        self.face(0,y,81,h,d*.76,dx*.76,bays,brackets=k=='wealthy',retail=k=='shop')
        if k=='shop':
            # The portable awning is a conjectural activity marker.
            left=self.r.uniform(-42,-26)
            wid=self.r.uniform(38,73)
            cloth=('#ba9262','#bfab87','#a87554','#879078','#d5b37f','#948473')[self.i%6]
            sy=y-10.5
            self.path(_poly((left,sy),(left+wid,sy),(left+wid-2,sy+7),(left-2,sy+7)),cloth)
            self.path(_box(left-2,sy+7,wid,1.4),_shade(cloth,.4))
            if not self.small:
                self.path(_line((left+1,sy+7),(left+1,y+3))+_line((left+wid-4,sy+7),(left+wid-4,y+3)),self.wood,1,1.13)
                self.path(_box(left+2,y+.5,wid*.39,2.5),'#a57044')
        self.roof(0,y-h,100,d,r,dx,k=='wealthy' or (k=='granary' and self.i%3==1),
                  .28 if k!='wealthy' else .83,False)

    def draw(self):
        k=self.kind
        if k in ('hall','sidehall','temple'):self.hall()
        elif k in ('gate','changhe','temple_gate'):self.gate()
        elif k in ('gate_side','temple_west'):self.side_gate()
        elif k.startswith('que'):self.que()
        elif k=='wing':self.wing()
        else:self.domestic()
        tilt=.015 if self.civic else self.r.uniform(-.067,.069)
        return '<g id="'+_key(k,self.i,self.small)+'" stroke-linecap="round" stroke-linejoin="round" transform="matrix(1 '+_num(tilt)+' 0 1 0 0)">'+''.join(self.g)+'</g>'


def _key(kind,i,small=False):
    return PREFIX+kind+str(i)+('s' if small else '')


@lru_cache(maxsize=1)
def defs():
    """Insert these reusable designs into the parent SVG defs element."""
    return _gradients()+''.join(_Sketch(kind,j,small).draw() for kind,count in N.items()
                              for j in range(count) for small in ([False] if kind in LANDMARKS else [False,True]))


def house(x,y,w,kind,seed):
    """One roof or gate complex as a 2D symbol. xlink:href is declared on the SVG."""
    if kind not in N:raise ValueError('Unknown house category '+str(kind))
    if not all(isfinite(t) for t in (x,y,w)) or w<=0:raise ValueError('Positive finite width required')
    seed=int(seed)
    small=kind not in LANDMARKS and w<20
    # Integer mix reduces visible regularity in sequential rows of lot numbers.
    z=seed&0xffffffff
    z=((z^(z>>16))*0x45d9f3b)&0xffffffff
    z=((z^(z>>16))*0x45d9f3b)&0xffffffff
    u=z^(z>>16)
    key=_key(kind,u%N[kind],small)
    sx=w*.01
    sy=sx*(1 if kind in LANDMARKS else .934+((u>>8)&255)*.00052)
    return (f'<use xlink:href="#{key}" transform="matrix({sx:.6g} 0 0 {sy:.6g} {_num(x)} {_num(y)})"/>')
