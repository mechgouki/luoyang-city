"""Yongning's nine-tier 2-D painted symbol, tied to V6's conditional elevation.
Call tower(cx,cy,height) with the foot centre in drawing space. No external SVG
references or fonts. The image width has a small allowance for distant reading.
"""
from math import cos, sin, radians, isfinite

_WIDTHS = (29.4, 28.5, 27.5, 26.4, 25.2, 24.0, 22.8, 21.6, 20.4)
_LEVELS = (2.2, 21.2, 38.2, 53.7, 67.7, 80.5, 92.3, 103.1, 112.9, 131.8)
# Measured sheet angle of the plinth and pictorial dip of the drawing.
_u, _v = cos(radians(6.54)), sin(radians(6.54))
_s, _c = sin(radians(24)), cos(radians(24))
_X, _Y = 1.09*_u, 1.09*_v
_A, _B = _s*_v, -_s*_u

def _n(v):
    return ('%.3f' % v).rstrip('0').rstrip('.') or '0'

def _pt(x,y,z=0):
    return (_X*x+_Y*y, _A*x+_B*y-_c*z)

def _xy(p):
    return _n(p[0])+','+_n(p[1])

def _way(seq):
    return 'M'+' '.join(_xy(p) for p in seq)

def _face(side, radius, z):
    # Local coordinates: front x across the facade, y upward from this floor.
    a,b=_pt(radius,-radius,z) if side else _pt(-radius,-radius,z)
    return 'matrix('+' '.join(_n(v) for v in (_Y if side else _X, _B if side else _A, 0,-_c,a,b))+')'

def tower(cx,cy,height):
    """Return an isolated, unlabelled SVG g, centred on the base at (cx,cy).
    height is the vertical distance from the centre at grade to the finial tip.
    """
    if not all(isfinite(v) for v in (cx,cy,height)) or height<=0:
        raise ValueError("expected finite coordinates and a positive height")
    o=[]
    add=o.append
    def path(d,fill,stroke='',sw=0):
        if stroke:
            add('<path d="'+d+'" fill="'+fill+'" stroke="'+stroke+'" stroke-width="'+_n(sw)+'"/>')
        else:add('<path d="'+d+'" fill="'+fill+'"/>')
    def line(seq,col,sw):
        path(_way(seq),'none',col,sw)
    def poly(seq,col,ink='',sw=.08):
        path(_way(seq)+'z',col,ink,sw)
    def box(x,y,w,h,col):
        path('M'+_xy((x,y))+'h'+_n(w)+'v'+_n(h)+'h'+_n(-w)+'Z',col)
    def oval(x,y,rx,ry,col):
        add('<ellipse cx="'+_n(x)+'" cy="'+_n(y)+'" rx="'+_n(rx)+'" ry="'+_n(ry)+'" fill="'+col+'"/>')
    def mark(k):
        add('<g '+k+'>')
    def end():add('</g>')
    def tile_band(r1,r2,z1,z2,col):
        for n,face in enumerate((lambda r,z:_pt(r,r,z),lambda r,z:_pt(r,-r,z))):
            def other(r,z):
                return _pt(r,-r,z) if not n else _pt(-r,-r,z)
            poly([face(r1,z1),other(r1,z1),other(r2,z2),face(r2,z2)],col[n])
    def platform(r,z,color):
        poly([_pt(i*r,j*r,z) for i,j in [(-1,-1),(1,-1),(1,1),(-1,1)]],color)
    def ornament(x,y,size):
        mark('transform="translate('+_xy((x,y))+') scale('+_n(size)+')"')
        line([(0,-.15),(0,1.3)],'#4b3625',.12)
        path('M-.13 .54Q-.48 .67 -.38 1.14L-.57 1.48H.57L.39 1.12Q.4 .63 .13 .54Z','#ba8442','#63492e',.09)
        line([(-.46,1.32),(.41,1.32)],'#ffe0a0',.15)
        oval(-.12,.91,.09,.23,'#ffe19f')
        oval(.05,1.58,.12,.16,'#c28d4e')
        end()
    def facade(side,base,w,h,first):
        r=w/2
        mark('transform="'+_face(side,r,base)+'"')
        bay=w/9
        # A red ground-level wall, weathered plaster above, the east side unlit.
        wall=(('#803e2b' if side else '#ad4932') if first else
               ('#876146' if side else '#ddac77'))
        post='#723323' if side else '#a24129'
        box(0,0,w,h,wall)
        box(0,h*.67,w,h*.33,'#633825' if side else '#915137')
        box(0,.06,w,.31,'#5a392a')
        # Three central double doors and six latticed lights. Upper arrays are
        # a typological reconstruction, not measurements above the ground.
        slats=[];glints=[];frames=[];seams=[];rails=[];bosses=[]
        for j in range(9):
            x=bay*(j+.5)
            door=3<=j<=5
            y=.18 if door else h*.28
            t=h*.74
            d=bay*(.38 if door else .337)
            box(x-d,y,2*d,t-y,'#452c26' if door else '#2f2924')
            if door:
                box(x-d+.11,y+.12,2*d-.22,t-y-.3,'#712c1d' if side else '#8d3422')
                seams.append(_way([(x,y),(x,t)]))
                for f in (.22,.65,.9):
                    rails.append(_way([(x-d,y+f*(t-y)),(x+d,y+f*(t-y))]))
                for dx in (-.22,.22):bosses.append(_way([(x+dx,y+.4*(t-y)),(x+dx+.04,y+.4*(t-y))]))
            elif not side:
                for dx in (-.53,0,.53):
                    slats.append(_way([(x+d*dx,y),(x+d*dx,t)]))
                rails.append(_way([(x-d,(2*y+t)/3),(x+d,(2*y+t)/3)]))
            frames.append(_way([(x-d,y),(x-d,t),(x+d,t),(x+d,y),(x-d,y)]))
            if not side:glints.append(_way([(x-d+.06,y+.12),(x+d-.06,y+.12)]))
        for paths,col,n in [(slats,'#a36a41',.135),(rails,'#573321',.12),(seams,'#422a23',.12),
                             (frames,'#663425',.15),(glints,'#f1c592',.12),(bosses,'#e4ad57',.16)]:
            if paths:path(''.join(paths),'none',col,n)
        # Posts and corbels are aligned. A small three-block profile takes
        # inspiration from Northern Wei grotto architecture.
        columns=[];caps=[];edges=[];blocks=[];flashes=[]
        for j in range(10):
            x=bay*j
            columns.append(_way([(x,0),(x,h-.82)]))
            edges.append(_way([(x-.14,.33),(x-.14,h-1.11)]))
            caps.append(_way([(x-.35,h-1.55),(x-.24,h-1.13),(x-.97,h-.87),
                         (x-1.07,h-.6),(x+1.07,h-.6),(x+.97,h-.87),(x+.24,h-1.13),(x+.35,h-1.55)])+'Z')
            for dx in (-.83,0,.83):
                blocks.append(_way([(x+dx-.16,h-.64),(x+dx+.16,h-.64)])+'v.35h-.32Z')
            flashes.append(_way([(x-.85,h-.86),(x-.12,h-1.04)]))
        path(''.join(columns),'none',post,.47)
        if not side:path(''.join(edges),'none','#dc7950',.125)
        box(-.25,h-1.84,w+.5,.37,'#553124')
        box(-.25,h-1.78,w+.5,.095,'#d99156')
        path(''.join(caps),'#773c2b')
        path(''.join(blocks),'#965037')
        if not side:path(''.join(flashes),'none','#ce8d53',.165)
        box(-.3,h-.39,w+.6,.44,'#3b2c25')
        end()
    def railing(r,z,stone):
        for side in (True,False):
            mark('transform="'+_face(side,r,z)+'"')
            n=14 if stone else 12
            w=2*r
            parts=[]
            for j in range(n+1):
                if stone and j==n//2:continue
                x=j*w/n
                parts.append(_way([(x,.01),(x,1.43 if stone else 1.35)]))
            col='#b39b78' if stone else '#933d26'
            path(''.join(parts),'none','#765738' if side else col,.23)
            spans=[(0,w*.43),(w*.57,w)] if stone else [(0,w)]
            for u,v in spans:
                box(u,.45,v-u,.18,col)
                box(u,1.03,v-u,.25,'#805634' if side else col)
                if not side:box(u,1.23,v-u,.1,'#ffe0a7')
            end()
    def roof(k,r,s,z,zz):
        # Shallow straight eave lines with a slight lift only at the tips.
        # The ninth tier carries one pyramidal cap, never a second canopy.
        mark(f'data-eave="{k}"')
        def p(j,r,u,h):
            xy=[(u*r,-r),(r,u*r),(-u*r,r),(-r,-u*r)][j]
            return _pt(*xy,h)
        def v(j,t):return p(j,r,t,z+.39*abs(t)**6)
        def inner(j,t):return p(j,s,t,zz)
        def rim(j,offset=0):
            return [(x,y+offset) for x,y in [v(j,l/8)for l in range(-8,9)]]
        dark=('#273136','#1e282d','#3f4745','#555f5d')
        color=('#586368','#38464b','#777d77','#768281')
        for j in (2,3,1,0):
            edge=rim(j);start=inner(j,-1);stop=inner(j,1)
            # Roof plane and cold shadow across the upper part of each skirt.
            poly([start,stop]+edge[::-1],color[j],dark[j],.11)
            if j in (0,1):
                under=rim(j,.54)
                poly(edge+under[::-1],dark[j])
                if j==0:
                    line(under,'#402d25',.145)
                    line(edge,'#96a195',.15)
                def mix(u,a,b):return tuple(i*(1-u)+l*u for i,l in zip(a,b))
                if s>0:
                    poly([start,stop,mix(.28,stop,edge[-1]),mix(.28,start,edge[0])],dark[j])
                raw=[];lit=[]
                count=68 if not j else 37
                for l in range(1,count):
                    t=-1+2*l/count
                    a1=inner(j,t);b1=v(j,t)
                    raw.append(_way([mix(.29,a1,b1),b1]))
                    if not j and l%3!=1:
                        lit.append(_way([mix(.54 if l%2 else .31,a1,b1),b1]))
                path(''.join(raw),'none',dark[j],.108)
                if lit:path(''.join(lit),'none','#858d86',.079)
        for j in (3,1,0):
            a1=inner(j,-1);b1=v(j,-1)
            line([a1,b1],'#263339',.53)
            line([(a1[0],a1[1]-.11),(b1[0],b1[1]-.11)],'#a7aca0' if j==0 else '#768480',.25)
        for j in (3,0,1):
            x,y=v(j,-1);ornament(x,y+.47,.87 if j!=3 else .67)
        end()
    mark('data-symbol="yongning" data-height-scenario="V6-147" data-evidence="B" transform="translate('+
         _xy((cx,cy))+') scale('+format(height/(147*_c),'.9g')+')" stroke-linejoin="round" stroke-linecap="round"')
    # Above-ground plinth, without a fictitious second podium at the edges of
    # the much larger buried foundation.
    mark('data-part="stone-plinth"')
    platform(19.1,2.2,'#d2c3a4')
    tile_band(19.1,19.1,0,2.2,('#736552','#a69376'))
    tile_band(19.22,19.22,0,.27,('#514837','#776047'))
    tile_band(19.22,19.22,1.96,2.25,('#a39579','#ead7b1'))
    railing(18.95,2.2,True)
    for j in [0,1]:
        def stair(p,d,h):
            if j==0:return _pt(p,-19.1-d,h)
            return _pt(19.1+d,p,h)
        poly([stair(-2.25,0,2.2),stair(2.25,0,2.2),stair(2.25,8.3,0),stair(-2.25,8.3,0)],'#b6a482')
        poly([stair(2.25,0,2.2),stair(2.25,8.3,0),stair(2.25,0,0)],'#695440')
        for a in range(11):
            t=a/11;line([stair(x,8.3*t,2.2*(1-t)) for x in (-2.22,2.22)],'#7b694c',.12)
        for q in [-2.18,2.18]:
            line([stair(q,0,2.2),stair(q,8.3,0)],'#f4e4c5',.25)
    end()
    for i,w in enumerate(_WIDTHS):
        level=i+1
        z,zz=_LEVELS[i:i+2]
        eave=zz-(2.47+.041*(zz-z)) if i<8 else z+9.8
        r=w*.5+4.4
        s=_WIDTHS[i+1]/2+1.11 if i<8 else 0
        mark(f'data-storey="{level}" data-body-width="{w:g}" data-datum="{z:g}"')
        if i:
            rr=w*.5+1.21
            platform(rr,z,'#d4a270')
            tile_band(rr,rr,z-.34,z,('#4e392a','#703523'))
        facade(True,z,w,eave-z,i==0)
        facade(False,z,w,eave-z,i==0)
        if i:railing(rr,z,False)
        roof(level,r,s,eave,zz)
        end()
    mark('data-part="metal-finial" data-discs="11"')
    def cords(far):
        for j,corner in enumerate([(-1,1),(1,1),(-1,-1),(1,-1)],1):
            if (j<3)!=far:continue
            x,y=_pt(corner[0]*14.6,corner[1]*14.6,123.1)
            top=-_c*141.8
            def chain(u):return (x*u,(1-u)*top+u*y+5*u*(1-u))
            mark(f'data-chain="{j}"')
            pts=[chain(h/16) for h in range(17)]
            line(pts,'#3f382f',.115)
            for t in (.32,.62,.87):
                ornament(*chain(t),.44)
            end()
    cords(True)
    q=-_c*131.8
    oval(0,q,2.15,.75,'#534534')
    oval(0,q-.45,1.85,.68,'#d09c48')
    box(-.41,-_c*144.3,.82,_c*12.5,'#644123')
    box(-.32,-_c*144.3,.24,_c*12.5,'#ebbd62')
    for j in range(11):
        y=-_c*(133.77+j*.895);r=3.22-.15*j
        mark(f'data-disc="{j+1}"')
        oval(0,y+.14,r,.37,'#654021')
        oval(0,y-.03,r,.312,'#cd9140')
        oval(-r*.29,y-.087,r*.6,.16,'#ffe291')
        end()
    cords(False)
    # The narrow neck and luminous orb are kept distinct from the eleventh disc.
    mark('transform="translate(0 '+_n(-147*_c)+')"')
    path('M0 0L.32 .6V1.12Q2.33 2.25 .79 3.29L1.07 3.72H-1.07L-.79 3.29Q-2.33 2.25 -.32 1.12V.6Z','#c88b38','#65411f',.11)
    oval(-.56,2,.42,.73,'#ffdd7a')
    oval(-.65,1.72,.14,.23,'#fff2be')
    end();end();end()
    return ''.join(o)

