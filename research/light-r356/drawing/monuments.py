"""Northern Wei architecture for the R35.6 bird's-eye plate, Python 3 only.

landmark(kind, x, y, w): ground centre in plate coordinates, nominal roof span w.
tower(x, y, height): ground centre and distance on paper to the finial tip.
Each returns one self-contained SVG group. No fonts, IDs or external resources.
The local drawing axes are foreshortened guidelines for a 2-D illustration.
"""
from math import isfinite
from random import Random

KINDS = frozenset('hall sidehall temple changhe temple_gate gate gate_side temple_west que que_w que_e'.split())
WIDTHS = (29.4, 28.5, 27.5, 26.4, 25.2, 24., 22.8, 21.6, 20.4)
LEVELS = (2.2, 21.2, 38.2, 53.7, 67.7, 80.5, 92.3, 103.1, 112.9, 131.8)


def _n(z):
    return ('%.3f' % z).rstrip('0').rstrip('.') if abs(z) >= .0005 else '0'


def _pair(p):
    return _n(p[0])+','+_n(p[1])


def _mix(a, b, t):
    return a[0]+(b[0]-a[0])*t, a[1]+(b[1]-a[1])*t


def _hull(points):
    def cross(p, q, r):
        return (q[0]-p[0])*(r[1]-p[1])-(q[1]-p[1])*(r[0]-p[0])

    def chain(seq):
        result = []
        for p in seq:
            while len(result)>1 and cross(result[-2],result[-1],p)<=0:
                result.pop()
            result.append(p)
        return result[:-1]
    pts = sorted(set(points))
    return chain(pts)+chain(reversed(pts))


class _Plate:
    def __init__(self, x, y, scale, kind, turn, unit=1, depth=.71):
        if not all(isfinite(t) for t in (x, y, scale)) or scale<=0:
            raise ValueError('Coordinates must be finite and size positive')
        self.scale = scale
        self.turn = turn
        self.unit = unit
        self.depth = depth
        self.kind = kind
        self.pagoda = kind == 'yongning'
        self.temple = kind.startswith('temple')
        self.rng = Random(f'{kind}/{x:.2f}/{y:.2f}')
        self.parts = [f'<g data-symbol="{kind}" stroke-linecap="round" stroke-linejoin="round" '
                      f'transform="translate({_pair((x,y))}) scale({scale:.9g})">']

    def pt(self, east, north, rise=0):
        return (self.unit*(east+self.turn*north),
                self.unit*self.depth*(east*self.turn-north)-rise)

    def begin(self, attr):
        self.parts.append('<g '+attr+'>')

    def end(self):
        self.parts.append('</g>')

    def path(self, d, col, width=0, alpha=1):
        style = f'fill="none" stroke="{col}" stroke-width="{_n(width)}"' if width else f'fill="{col}"'
        opacity = f' opacity="{_n(alpha)}"' if alpha<1 else ''
        self.parts.append(f'<path d="{d}" {style}{opacity}/>')

    def strokes(self, lines, col, width=0, alpha=1):
        paths = ['M'+' '.join(map(_pair,p))+('' if width else 'Z') for p in lines]
        if paths:
            self.path(''.join(paths), col, width, alpha)

    def ink(self, pts, col, width=0, alpha=1):
        self.strokes([pts], col, width, alpha)

    def oval(self, x, y, rx, ry, fill):
        self.parts.append(f'<ellipse cx="{_n(x)}" cy="{_n(y)}" rx="{_n(rx)}" ry="{_n(ry)}" fill="{fill}"/>')

    def rect(self, x, y, w, h, fill, alpha=1):
        self.path('M'+_pair((x,y))+'h'+_n(w)+'v'+_n(h)+'h'+_n(-w)+'Z',fill,0,alpha)

    def ground(self, w, d, h, color):
        p = self.pt
        self.ink([p(-w/2,-d/2,h),p(w/2,-d/2,h),p(w/2,d/2,h),p(-w/2,d/2,h)],color)

    def shadow(self, profiles, finial=False):
        # Surface offsets per metre at true solar 09:00. The tower's height
        # on the drawing is exaggerated; its ground shadow remains at plan scale.
        def cast(e,n,z):
            x,y = self.pt(e,n)
            v = self.unit * z
            return x-1.007*v, y-.24*v
        self.begin('data-part="shadow"')
        def section(s):
            w,d,z = s
            return [cast(a*w/2,b*d/2,z) for a in (-1,1) for b in (-1,1)]
        if finial:
            # A single silhouette, not a stack of translucent shadows. The
            # narrow necks are the walls directly above each tiled skirt.
            seq = [profiles[0]]
            for i,profile in enumerate(profiles[1:-1]):
                seq.extend(((WIDTHS[i],WIDTHS[i],profile[2]-.48),profile))
                neck = WIDTHS[i+1] if i+1<len(WIDTHS) else 1
                seq.append((neck,neck,LEVELS[i+1]))
            hulls = [_hull(section(a)+section(b)) for a,b in zip(seq,seq[1:])]
        else:
            hulls = [_hull([p for s in profiles for p in section(s)])]
        for radius,alpha in ((2.05,.036),(.96,.067),(.4,.099),(0,.219)):
            self.strokes([[(x-radius,y-radius*.24) for x,y in hull]
                          for hull in hulls],'#19212c',0,alpha)
        w,d,_ = profiles[0]
        self.ink(_hull([cast(a*w*.52,b*d*.5,z) for a in (-1,1) for b in (-1,1)
                       for z in (0,min(8,profiles[1][2]))]),'#302724',0,.17)
        if finial:
            self.ink([cast(0,0,130),cast(0,0,147)],'#403934',.7,.49)
            self.ink([cast(0,0,134),cast(0,0,141)],'#403934',2.7,.35)
        self.end()

    def footing(self, w, d, h, stairs=(), rail=False):
        p = self.pt
        self.begin('data-part="plinth"')
        # Tamped core, stone edging and a paved surface. Individual seams are
        # intermittent, so a reduced image does not turn into a checkerboard.
        for side in (True,False):
            def v(t,z):
                return p(w/2,t*d,z) if side else p(t*w,-d/2,z)
            self.ink([v(-.5,0),v(.5,0),v(.5,h),v(-.5,h)],'#cfb78f' if side else '#99765a')
            for t,c in ((0,'#634933'),(.2,'#c7af85'),(.88,'#675440')):
                self.ink([v(-.5,t*h),v(.5,t*h)],c,h*.09,.86)
            long = d if side else w
            n = round(long/max(h*.7,.6))
            for f in (.28,.54):
                self.ink([v(-.5,f*h),v(.5,f*h)],'#5b4b3e',h*.029,.6)
                self.strokes([[v((i+f*1.5)/n-.5,f*h),v((i+f*1.5)/n-.5,(f+.25)*h)]
                              for i in range(n) if self.rng.random()<.85],'#563e2c',h*.032,.65)
        self.ground(w,d,h,'#e1ccaa')
        self.ink([p(-w/2,-d/2,h),p(w/2,-d/2,h),p(w/2,d/2,h)],'#ffedc4',h*.14)
        self.ink([p(-w*.48,d*.4,h),p(w*.4,d*.4,h),p(w*.32,-d*.42,h),
                  p(-w*.48,-d*.43,h)],'#8c795f',0,.6)
        for c,a,l in stairs:
            def s(u,f):
                return p(c+u*a,-d/2-l*f,h*(1-f))
            self.ink([s(-.5,0),s(-.5,1),s(.5,1),s(.5,0)],'#d7c099')
            self.ink([s(-.5,1),s(-.5,0),p(c-a*.64,-d*.5,0)],'#69553d')
            self.strokes([[s(-.45,i/11),s(.45,i/11)] for i in range(1,12)],'#785943',h*.06)
            for i in (-.5,.5):
                self.ink([s(i,0),s(i,1)],'#fff1cb',h*.18)
        if rail:
            self.railing(w*.988,-d*.494,h,1.47,16,True)
        self.end()

    def railing(self, w, n, z, h, bays, stone=False):
        p = self.pt
        def v(u,a):
            return p((u-.5)*w,n,z+a*h)
        lines = [[v(i/bays,0),v(i/bays,1.12)] for i in range(bays+1)
                 if not stone or abs(i/bays-.5)>.065]
        col = '#ad9470' if stone else '#793620'
        edges = ((0,.421),(.579,1)) if stone else ((0,1),)
        for a,b in edges:
            lines.extend([[v(a,k),v(b,k)] for k in (.36,.93)])
            self.ink([v(a,1.03),v(b,1.03)],'#ffe8b4',h*.10)
        self.strokes(lines,col,h*.14)

    def facade(self, w, d, z, h, bays, style, upper=False, side_bays=3):
        """A south screen with an east return. Draw the return first."""
        for side in (True,False):
            count = side_bays if side else bays
            extent = d if side else w
            if side:
                origin = self.pt(w/2,-d/2,z)
                ax,ay = self.unit*self.turn,-self.depth*self.unit
            else:
                origin = self.pt(-w/2,-d/2,z)
                ax,ay = self.unit,self.depth*self.unit*self.turn
            bay = extent/count
            self.begin(f'data-face="{"east" if side else "south"}" data-bays="{count}" '
                       f'transform="matrix({_n(ax)} {_n(ay)} 0 -1 {_pair(origin)})"')
            base = ('#c56b3b' if style=='tower' and not upper else
                    '#ddad76' if style in ('tower','que') or upper else '#cfb085')
            self.rect(0,0,extent,h,base)
            gates = (style=='gate' and not side) or (style=='cross' and side)
            if not side and not gates and style!='tower':
                self.rect(0,0,extent,h,'#874a36',.66)
            self.rect(0,.62*h,extent,.38*h,'#402420',.70)
            self.rect(0,.86*h,extent,.14*h,'#332323')
            self.rect(0,0,extent,.075*h,'#482720')
            self.rect(0,.061*h,extent,.037*h,'#f4c186')
            lights, bars, frames, columns, caps, blocks, feet = [],[],[],[],[],[],[]
            middle = count//2
            for j in range(count):
                x = bay*(j+.5)
                passage = gates and j in (middle-2,middle,middle+2)
                door = (style=='tower' and abs(j-middle)<=1)
                if passage:
                    self.begin('data-passage="true"')
                    r = bay*(.454 if j==middle else .405)
                    self.rect(x-r,0,r*2,.789*h,'#211f20')
                    self.rect(x-r,.68*h,r*2,.09*h,'#4b2d24')
                    self.ink([(x-r,0),(x-r*.72,.105*h),(x+r*.74,.105*h),(x+r,0)],'#c8ac80')
                    self.ink([(x+r,0),(x+r*.74,.105*h),(x+r*.74,.64*h),(x+r,.68*h)],'#72422d')
                    self.ink([(x+r*.79,.07*h),(x+r*.79,.645*h)],'#e8a35b',.05*bay)
                    self.end()
                elif not gates:
                    r = bay*(.39 if door else .355)
                    bottom = .09*h if door or style=='hall' else .235*h
                    top = .68*h
                    self.rect(x-r,bottom,r*2,top-bottom,'#2c2320' if door else '#302823')
                    if door:
                        self.rect(x-r*.88,bottom+.035*h,r*1.76,.49*h,'#9a3921')
                        bars.append([(x,bottom),(x,top)])
                        for u in (-.65,-.18,.18,.65):
                            lights.append([(x+r*u,.31*h),(x+r*u,.333*h)])
                    else:
                        if style=='hall' and not side and abs(j+.5-count/2)<2.1:
                            self.rect(x-r,bottom,r*.7,top-bottom,'#783622')
                        else:
                            for f in (-.56,0,.56):
                                bars.append([(x+r*f,bottom),(x+r*f,top)])
                            bars.append([(x-r,.495*h),(x+r,.495*h)])
                    frames.append([(x-r,bottom),(x-r,top),(x+r,top),(x+r,bottom)])
                    lights.append([(x-r,bottom),(x+r,bottom)])
            # Post caps, three bearing blocks and shadowed lintels share the
            # same subdivision as the windows and portals.
            for i in range(count+1):
                x = i*bay
                columns.append([(x,.038*h),(x,.86*h)])
                feet.append([(x-.115*bay,.023*h),(x+.115*bay,.023*h)])
                r = bay*.32
                caps.append([(x-.28*r,.783*h),(x-.87*r,.817*h),(x-r,.864*h),
                             (x+r,.864*h),(x+.87*r,.817*h),(x+.28*r,.783*h)])
                for t in (-.75,0,.75):
                    blocks.append([(x+r*t,.861*h),(x+r*t,.916*h)])
                lights.append([(x+.056*bay,.121*h),(x+.056*bay,.702*h)])
            self.strokes(frames,'#5e2c21',bay*.077)
            self.strokes(bars,'#a7673b' if style!='tower' else '#b46b36',.055*bay)
            self.strokes(columns,'#682b22',.21*bay)
            self.strokes(columns,'#ad4526',.127*bay)
            self.strokes(lights,'#f6b473',.054*bay)
            self.strokes(feet,'#e5c79e',.054*h)
            self.rect(-.11*bay,.741*h,extent+.22*bay,.062*h,'#62301e')
            self.rect(-.11*bay,.731*h,extent+.22*bay,.024*h,'#cf7745')
            self.strokes(caps,'#aa502e')
            self.strokes(blocks,'#e29957',.102*bay)
            self.rect(-.1*bay,.925*h,extent+.2*bay,.075*h,'#321f1d')
            self.end()

    def roof(self, w, d, h, inner_w, inner_d, peak, *, cap=False, number=None):
        """Four faces of a tiled hip, square skirt, or pyramidal ninth cap."""
        p = self.pt
        self.begin(f'data-eave="{number}"' if number is not None else 'data-part="roof"')
        lift = .007*w if self.pagoda else .012*w
        def at(face,t,u):
            a = (inner_w+(w-inner_w)*u)/2
            b = (inner_d+(d-inner_d)*u)/2
            east,north = ((a*t,-b),(a,b*t),(-a*t,b),(-a,-b*t))[face]
            z = peak+(h-peak)*u + u*lift*(abs(t)**6) - .038*(peak-h)*4*u*(1-u)
            return p(east,north,z)
        edges = [[at(j,k/10,1) for k in range(-10,11)] for j in range(4)]
        dark = ('#273034','#675f4e','#323e44','#252e32')
        mid = ('#586164','#888b81','#444e53','#353d41')
        sun = ('#9ca09c','#cec4a8','#818b86','#666d6d')
        thick = min(w,d)*(.018 if self.pagoda else .027)
        if not self.pagoda:
            thick = max(.68,thick)
        # The line above the shadow is a row of eave tiles. There is only
        # one roof at each storey, including the pyramidal uppermost one.
        for f in (2,3,1,0):
            edge = edges[f]
            u,v = at(f,-1,0), at(f,1,0)
            self.ink([u,v]+edge[::-1],mid[f])
            # Roof aging and diffuse light, layered as broad and fine strokes.
            for a,b,col,opacity in ((0,.28,dark[f],.4),(.28,.63,dark[f],.14),
                                     (.65,.90,sun[f],.15),(.90,1,sun[f],.25)):
                self.ink([at(f,i/8,a) for i in range(-8,9)]+
                         [at(f,i/8,b) for i in range(8,-9,-1)],col,0,opacity)
            count = max(16,round((w if f%2==0 else d)*(1.85 if self.pagoda else 1.4)))
            size = (w if f%2==0 else d)/count
            ribs = [[],[],[]]
            chips = []
            span,neck = (w,inner_w) if f%2==0 else (d,inner_d)
            for k in range(1,count):
                t = -1+2*k/count
                # A row of tubular tiles follows the fall line. Rows near
                # a hip terminate early rather than fanning into the ridge.
                h0 = max(0,(abs(t)*span-neck)/(span-neck))
                def track(u):
                    band = neck+(span-neck)*u
                    return at(f,t*span/band if band else 0,u)
                start = h0+self.rng.uniform(0,.034)*(1-h0)
                ribs[k%3].append([track(start),track(start+(1-start)*.44),track(1)])
                if self.rng.random()<.45:
                    s = h0+(1-h0)*self.rng.uniform(.09,.96)
                    chips.append([track(s),track(min(1,s+.035))])
            self.strokes(ribs[0]+ribs[1],dark[f],size*.35,.76)
            self.strokes(ribs[2],sun[f],size*.37,.56)
            self.strokes(chips,sun[f],size*.65,.64)
            if f in (1,0):
                self.ink(edge+[(x,y+thick) for x,y in edge[::-1]],'#272321')
                self.ink(edge,'#172124',thick*.84)
                self.ink([(x,y-.22*thick) for x,y in edge],sun[f],thick*.27,.92)
                ends = [[at(f,k/count*2-1,1),_mix(at(f,k/count*2-1,1),
                         at(f,k/count*2-1,.96),.27)] for k in range(1,count,2)]
                self.strokes(ends,'#c9b681',size*.69,.60)
        for f in (3,0,1):
            rib = [at(f,-1,u/6) for u in range(7)]
            self.ink(rib,'#333a39',thick*1.09)
            self.ink([(x+.13*thick,y-.12*thick) for x,y in rib],
                     '#c9be9d' if f==1 else '#888c7c',thick*.49)
        if cap:
            # A short ridge with restrained chiwei, deliberately without
            # the yellow glaze and animal files of later imperial roofs.
            a,b = at(0,-1,0),at(0,1,0)
            self.ink([a,b],'#2f3432',2.05*thick)
            self.ink([(x,y-.63*thick) for x,y in (a,b)],'#bbb492',thick*.61)
            for (x,y),s in ((a,-1),(b,1)):
                self.begin(f'transform="translate({_pair((x,y))}) scale({_n(s*thick)} {_n(thick)})"')
                self.path('M-1 .7Q-1 -1.2 2.1 -3.5Q2.1 -.8 .55 .55Z','#333533')
                self.path('M-.34 -.57Q-.06 -1.6 1.68 -2.9','#d2c198',.4)
                self.end()
        if self.pagoda:
            for j in (0,1,3):
                x,y=at(j,-1,1)
                self.bell(x,y+thick*.58,1 if j!=3 else .73)
        self.end()

    def bell(self,x,y,s):
        self.begin(f'transform="translate({_pair((x,y))}) scale({_n(s)})"')
        self.path('M0 0V1.9','#523826',.13)
        self.path('M0 .42Q-.4 .46 -.4 1.27L-.52 1.55H.52L.4 1.27Q.4 .46 0 .42Z','#b27a38')
        self.path('M-.49 1.46H.5M.21 .67L.28 1.14','#fbe290',.17)
        self.end()

    def finish(self):
        self.end()
        return ''.join(self.parts)


def _hall(a):
    # One central platform with twin south flights. Side halls and temple
    # differ in span, front opening count and the approach.
    w,d,foot,rise,pitch,bays,stairs = {
        'hall': (92.2,53.1,4.25,15.6,11,12,(-19,19)),
        'sidehall': (87,40,4.4,18.3,12,7,(-18,18)),
        'temple': (92,43,4.9,18.9,12.5,9,(-29,0,29)),
    }[a.kind]
    eave = foot+rise
    a.shadow(((w,d,0),(100,d+4,eave),(100-d,3,eave+pitch)))
    a.footing(w,d,foot,[(x,11.5 if x else 15,9.5) for x in stairs])
    a.facade(w*.91,d*.85,foot,rise-3.6,bays,'hall')
    a.roof(100,d+4,eave,100-d*.92,0,eave+pitch,cap=True)


def _gate(a):
    # Passage axes in the lower floor remain independent from upper galleries.
    # A recessed palace gate is drawn separately from its flanking que.
    levels = {
        'changhe': ((100,50,23,7),(88,40,16,5),(76,31,14,5)),
        'temple_gate': ((100,43,20.9,7),(86,33,15.2,5),(70,26,14.3,5)),
        'gate': ((100,40,21,7),(82,30,15,5)),
    }[a.kind]
    height = sum(t[2] for t in levels)
    a.shadow(((86,levels[0][1]*.84,0),(100,levels[0][1],levels[0][2]),
              (levels[-1][0],levels[-1][1],height+6),(37,1,height+16)))
    z = 0
    for i,(w,d,h,n) in enumerate(levels):
        a.begin(f'data-level="{i+1}"')
        last = i==len(levels)-1
        a.ground(w*.89,d*.88,z,'#c6a06e')
        a.facade(w*.84,d*.81,z,h-.095*d,n,'upper' if i else 'gate',i>0)
        if i:
            a.railing(w*.89,-d*.44,z,h*.2,n*2)
        z += h
        if last:
            a.roof(w,d,z,w-d*.95,0,z+10.3,cap=True)
        else:
            nw,nd,_,_ = levels[i+1]
            a.roof(w,d,z,nw*.87,nd*.85,z+5)
            z += 5
        a.end()


def _transverse(a):
    # Side gateways are seen nearly end-on, with the ridge running north.
    temple = a.kind=='temple_west'
    first,second = (38,27) if temple else (29,24)
    d = 151 if temple else 139
    a.shadow(((81,d*.83,0),(99,d,first),(84,d*.82,first+second),(3,60,first+second+27)))
    a.facade(79,d*.84,0,first-8,3,'cross',False,7)
    a.roof(100,d,first,71,d*.73,first+8)
    a.ground(71,d*.73,first+8,'#b78758')
    a.facade(65,d*.64,first+8,second-8,3,'upper',True,5)
    a.railing(71,-d*.36,first+8,4.5,6)
    a.roof(84,d*.81,first+second+8,0,d*.81-74,first+second+26)
    u,v = [a.pt(0,s*(d*.81-74)/2,first+second+26) for s in (-1,1)]
    a.ink([u,v],'#383c37',3.4)
    a.ink([(x+1,y-.4) for x,y in (u,v)],'#d7c598',1.3)


def _que(a):
    def block(x,y,w,h):
        a.begin(f'transform="translate({_pair(a.pt(x,y))})"')
        a.shadow(((w,w*.92,0),(w*.91,w*.86,h),(w*.23,.1,h+w*.18)))
        for side in (True,False):
            def edge(t,z):
                f = 1-z*.12
                return (a.pt(.5*w*f,t*w*f*.92,h*.58*z) if side
                        else a.pt(t*w*f,-.46*w*f,h*.58*z))
            a.ink([edge(-.5,0),edge(.5,0),edge(.5,1),edge(-.5,1)],
                  '#d5b37d' if side else '#ac7950')
            a.strokes([[edge(-.5,t/12),edge(.5,t/12)] for t in range(1,12)],
                      '#704533',.57,.38)
            for z,c in ((.074,'#644532'),(.91,'#624330'),(.95,'#f4cca1')):
                a.ink([edge(-.5,z),edge(.5,z)],c,w*.029)
        a.ground(w*.93,w*.85,h*.58,'#e2be89')
        a.facade(w*.75,w*.64,h*.58,h*.42-w*.09,3,'que')
        a.railing(w*.93,-.42*w,h*.58,w*.045,6)
        a.roof(w*1.03,w*.9,h,w*.23,0,h+w*.19,cap=True)
        a.end()
    s = -1 if a.kind=='que_w' else 1
    if a.kind!='que':
        block(-s*7,52,43,48)
        block(s*42,6,44,49.5)
    block(-s*6 if a.kind!='que' else 0,0,71 if a.kind!='que' else 84,64)


def landmark(kind, x, y, w):
    """Return the SVG at a projected ground point. w is the nominal span."""
    if kind not in KINDS:
        raise ValueError('Unknown landmark: '+str(kind))
    turn = (.114 if kind.startswith('temple') else
            .087 if kind in ('changhe','que','que_e','que_w') else
            .053 if kind=='gate_side' else .019)
    a = _Plate(x,y,w/100,kind,turn)
    if kind in ('hall','temple','sidehall'):
        _hall(a)
    elif kind.startswith('que'):
        _que(a)
    elif kind in ('gate_side','temple_west'):
        _transverse(a)
    else:
        _gate(a)
    return a.finish()


def _spire(a):
    p = a.pt
    a.begin('data-part="metal-finial" data-discs="11"')
    def chains(rear):
        for k,(i,j) in enumerate(((-1,1),(1,1),(-1,-1),(1,-1)),1):
            if (j==1)!=rear:
                continue
            u,v = p(0,0,141.75),p(i*14.6,j*14.6,123)
            def chain(t):
                x,y = _mix(u,v,t)
                return x,y+5.6*t*(1-t)
            a.begin(f'data-chain="{k}"')
            a.ink([chain(t/14) for t in range(15)],'#584638' if rear else '#382e26',.217)
            for f in (.35,.66,.88):
                a.bell(*chain(f),.47)
            a.end()
    chains(True)
    a.oval(0,-131.8,1.99,.68,'#584532')
    a.oval(0,-132.2,1.65,.58,'#d19536')
    a.rect(-.44,-144.3,.88,12.5,'#67341c')
    a.rect(.01,-144.3,.33,12.5,'#f8ca66')
    for i in range(11):
        a.begin(f'data-disc="{i+1}"')
        y = -(133.77+i*.895)
        r = 2.94-.133*i
        a.oval(0,y+.19,r,.445,'#7f431f')
        a.oval(0,y-.067,r,.333,'#ce8830')
        a.oval(r*.27,y-.133,r*.65,.193,'#ffda72')
        a.end()
    chains(False)
    a.path('M0 -147L.29 -146.6V-146Q2.04 -144.73 .71 -143.9L1 -143.53H-1L-.71 -143.9Q-2.04 -144.73 -.29 -146V-146.6Z','#995821')
    a.oval(.31,-144.93,.81,.887,'#e3a735')
    a.oval(.5,-145.23,.35,.407,'#fff1a4')
    a.end()


def _porch(k):
    z,zz = LEVELS[k:k+2]
    return zz-(2.47+.041*(zz-z)) if k<8 else z+9.8


def eaves(x, y, height):
    """Centres of the projected south eave lips, ground floor first."""
    return [(x,y+height/147*(.774*.72*(w/2+4.4)-_porch(i))) for i,w in enumerate(WIDTHS)]


def tower(x, y, height):
    """Yongning tower. Both the foot anchor and the finial align to x."""
    a = _Plate(x,y,height/147,'yongning',.114,unit=.774,depth=.72)
    tiers = [(w+8.8,w+8.8,_porch(i)) for i,w in enumerate(WIDTHS)]
    a.shadow([(38.2,38.2,0)]+tiers+[(1,1,131.8)],finial=True)
    a.footing(38.2,38.2,2.2,[(0,4.5,8.3)],True)
    for i,w in enumerate(WIDTHS):
        z,zz = LEVELS[i:i+2]
        lip = _porch(i)
        a.begin(f'data-storey="{i+1}" data-body-width="{w:g}" data-datum="{z:g}"')
        if i:
            a.ground(w+2.42,w+2.42,z,'#ae7344')
        # Exposed front height excludes foreshortened overhang.
        a.facade(w,w,z,lip-z-2.34,9,'tower',i>0,9)
        if i:
            a.railing(w+2.42,-w*.5-1.21,z,1.33,12)
        inner = WIDTHS[i+1]+2.22 if i<8 else 0
        a.roof(w+8.8,w+8.8,lip,inner,inner,zz,number=i+1)
        a.end()
    _spire(a)
    return a.finish()
