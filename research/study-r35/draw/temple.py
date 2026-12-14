"""North Wei temple atlas. All drawing is 2-D. Run with Python 3, no extra packages."""
from math import pi,sin,cos,sqrt
from random import Random
from pathlib import Path
import xml.etree.ElementTree as ET
import re

ROOT=Path(__file__).resolve().parent
def n(v):
    v=round(v,2)
    return ('%.2f'%v).rstrip('0').rstrip('.') if v else '0'
def xy(p):return n(p[0])+','+n(p[1])
def mix(a,b,t):return (a[0]+(b[0]-a[0])*t,a[1]+(b[1]-a[1])*t)
def along(count,start=0,end=1):return (start+i*(end-start)/count for i in range(count+1))
def pt(x,y,w,h):return [(x,y),(x+w,y),(x+w,y+h),(x,y+h)]
ink='#433930';rust='#a65639';red='#863f2f';brown='#60342a';dark='#432b24';sill='#bb7851';umber='#925d41'
tawny='#bc9267';pale='#ede2c6';stone='#cdbc99';cream='#fff0ca';gold='#c38c3e';brass='#d9ae5f';steel='#484f51';light='#a0a5a0'
def paint(key):return 'url(#'+prefix+'-'+key+')' if key and key[0]!='#' and key!='none' else key
def sty(fill=None,edge=None,width=0,alpha=1):
    s=' fill="'+paint(fill or 'none')+'"'
    if edge and width:s+=' stroke="'+paint(edge)+'" stroke-width="'+n(width)+'"'
    if alpha<1:s+=' opacity="'+n(alpha)+'"'
    return s
def path(d,*args):add('<path d="'+d+'"'+sty(*args)+'/>')
def curve(pts):return 'M'+' '.join(map(xy,pts))
def poly(pts,*args):path(curve(pts)+'Z',*args)
def box(x,y,w,h,*args):poly(pt(x,y,w,h),*args)
def line(pts,c=ink,w=.7,a=1):path(curve(pts),None,c,w,a)
def circ(x,y,r,*args):add('<circle cx="'+n(x)+'" cy="'+n(y)+'" r="'+n(r)+'"'+sty(*args)+'/>')
def oval(x,y,r,s,*args):add('<ellipse cx="'+n(x)+'" cy="'+n(y)+'" rx="'+n(r)+'" ry="'+n(s)+'"'+sty(*args)+'/>')
# All main groups are Inkscape layers. Removing their display never reflows the composition.
LABELS={
    'foundation':'初层柱网与基础详图',
    'post-grid':'初层柱网 · 北在上',
    'three-slabs':'承础石关系 · 示意',
    'bearing-detail':'柱头与瓦当 · 类比',
    'opening-detail':'朱壁、门窗与铎 · 示意',
    'elevation':'永宁寺塔正立面 · V6 候选',
    'platform':'台基与踏道',
    'upper-storeys':'二至九层 · 推定上部',
    'finial':'塔刹 · 十一盘本、四链及金瓶',
    'court':'佛殿与前庭 · 一种复原方案',
    'paving':'庭地 · 示意',
    'sanctuary':'九间佛殿 · 推定',
    'opening':'佛殿正中门扉',
    'votive':'殿内金像、灯与供案 · 示意',
    'west-gate':'永宁寺西门 · 推定',
    'substructure':'西门台基与踏道',
    'east-shoulders':'台基东侧加宽 · 示意',
    'lower':'门楼下层 · 七间三道',
    'upper-landing':'门楼上部 · 推定',
    'upper':'楼上围廊与门屋',
    'monks':'匿名僧房 · 类型示意',
    'quarters':'僧房与前廊',
    'slab':'僧房台基',
    'porch':'屋前檐廊',
    'walk':'匿名廊屋 · 类型示意',
    'colonnade':'开敞连廊',
    'roof-portico':'连廊瓦顶',
}
for _kind,_label in [('hall','佛殿'),('gate','门屋'),('gallery','上层'),('cell','僧房')]:
    for _part,_caption in [('front','正面'),('flank','侧面'),('roof','屋面')]:
        LABELS[_part+'-'+_kind]=_label+' · '+_caption
for _i in range(1,10):
    LABELS['storey-'+str(_i)]='第'+str(_i)+'层 · 柱梁与门窗'
    LABELS['eave-'+str(_i)]='第'+str(_i)+'檐 · 瓦面与悬铎'
    LABELS['tier-'+str(_i)]='第'+str(_i)+'层'
for _i,_num in enumerate([16,12,20,28,48],1):
    LABELS['ring-'+str(_i)]='第'+str(_i)+'圈 · '+str(_num)+' 处'
def group(name='',attr=''):
    if name in LABELS:
        label='僧房庭地 · 示意' if prefix=='cloister' and name=='court' else LABELS[name]
        attr=(attr+' 'if attr else '')+f'inkscape:groupmode="layer" inkscape:label="{label}"'
    add('<g'+(' id="'+prefix+'-'+name+'"' if name else '')+(' '+attr if attr else '')+'>')
def tr(x,y,s=1,sy=None,name='',attr=''):
    group(name,'transform="translate('+xy((x,y))+') scale('+xy((s,s if sy is None else sy))+')"'+(' '+attr if attr else ''))
def end():add('</g>')
def gradient(key,colors,x=0,y=1):
    add(f'<linearGradient id="{prefix}-{key}" x1="0" y1="0" x2="{x}" y2="{y}">')
    for i,col in enumerate(colors):
        a,b=col if isinstance(col,tuple) else (col,1)
        add('<stop offset="'+n(i/(len(colors)-1))+'" stop-color="'+a+'" stop-opacity="'+n(b)+'"/>')
    add('</linearGradient>')
def begin(s):
    global prefix,output,add,rng
    rng=Random(s);prefix=s;output=[];add=output.append
    add('<svg xmlns="http://www.w3.org/2000/svg" xmlns:inkscape="http://www.inkscape.org/namespaces/inkscape" version="1.1" width="1200" height="640" viewBox="0 0 1200 640" stroke-linejoin="round" stroke-linecap="round">')
    add('<defs>')
    gradient('tiles',['#444c51','#586165','#676e70','#717879','#737876'])
    gradient('tiles-side',['#333c40','#465057','#585f63'])
    gradient('oxide',[sill,'#bf6644','#99482f','#783426','#552a23'],1,0)
    gradient('metal',['#815526','#f4d68c','#daa74f','#b57c30','#805427'],1,0)
    gradient('board',['#613324','#85412d','#a9573a','#a55135'])
    gradient('wall',['#88705a','#c4ae8b','#ecdfbe','#f0e8ce'])
    gradient('earth',['#c3ad86','#dfcca5','#cdba94'])
    gradient('ashlar',['#9e9279','#c8bea4','#baae93'])
    gradient('plaster',['#734134','#995241','#af6347','#bd6948'])
    gradient('ochre',['#885239','#bd8051','#d4a36d','#eec694'])
    gradient('deep',['#221d1b','#433229','#695440'])
    gradient('shade',[('#201e1c',.49),('#211e19',0)])
    gradient('slope',['#c7b692','#e8d9b6','#d4c39e'],1,1)
    gradient('clay',['#bb8e5d','#dcc69e','#d3b17a'],1,1)
    gradient('pine',['#73806a','#4b614f','#34413b'],.7,1)
    add('</defs>')
def save():
    add('</svg>')
    xml='\n'.join(output)+'\n'
    node=ET.fromstring(xml)
    ids=[i.get('id') for i in node.iter()if i.get('id')]
    assert len(set(ids))==len(ids)and all(i.startswith(prefix+'-') for i in ids)
    assert set(re.findall(r'url\(#(.*?)\)',xml))<=set(ids)
    if prefix=='tower':
        for attr,count in [('storey',9),('eave',9),('disc',11),('chain',4),('footing',124)]:
            assert sorted(map(int,re.findall('data-'+attr+'="([0-9]+)"',xml)))==list(range(1,count+1))
    (ROOT/(prefix+'.svg')).write_text(xml)
    print(prefix,len(xml))
def lattice(x,y,w,h,slats=9,rails=1,edge=rust):
    box(x,y,w,h,'deep',brown,w*.06)
    for j in range(1,slats):
        xx=x+j*w/slats
        box(xx-w/slats*.17,y,w/slats*.34,h,edge)
        line([(xx-w/slats*.14,y),(xx-w/slats*.14,y+h)],sill,w/slats*.095)
    for j in range(rails):
        line([(x,y+(j+1)*h/(rails+1)),(x+w,y+(j+1)*h/(rails+1))],red,w/slats*.49)
    box(x,y,w,h*.28,'shade')
def entry(x,y,w,h,detail=0):
    box(x,y,w,h,'board',brown,w*.05)
    for j in range(1,8):
        xx=x+j*w/8
        line([(xx,y),(xx,y+h)],dark if j==4 else red,w*(.022 if j==4 else .007))
    for j in range(5):
        yy=y+(.115+.19*j)*h
        box(x,yy-w*.009,w,w*.018,red)
        for k in range(6 if detail else 4):
            xx=x+w*(k+.55)/(6.1 if detail else 4.1)
            circ(xx,yy,w*.015,brass)
    for dx in [-1,1]:
        xx=x+w*(.5+dx*.112);yy=y+h*.4
        circ(xx,yy,w*.063,'metal',brown,w*.009)
        circ(xx,yy,w*.034,brown)
        circ(xx,yy,w*.014,brass)
        circ(xx,yy+w*.045,w*.044,None,gold,w*.011)
    box(x,y,w,h*.24,'shade')
def dou(x,y,w):
    # The receiving block and three bearings above a shallow bow-shaped timber.
    tr(x,y,w/100)
    poly([(-15,0),(15,0),(22,-10),(22,-21),(-22,-21),(-22,-10)],'board',ink,1.3)
    line([(-22,-10),(22,-10)],tawny,1.5)
    path('M-48 -33L48 -33 48 -29Q44 -19 35 -18L20 -14H-20L-35 -18Q-44 -19 -48 -29Z',rust,ink,1.4)
    path('M-45 -28Q-36 -16 0 -18Q36 -16 45 -28',None,red,2.1)
    line([(-46,-32),(46,-32)],'#da9062',1.3)
    for a in [-37,0,37]:
        poly([(a-7,-33),(a+7,-33),(a+13,-39),(a+13,-48),(a-13,-48),(a-13,-39)],'board',ink,1.3)
        line([(a-13,-40),(a+13,-40)],tawny,1.2)
        box(a-12,-48,24,2,'#a27450')
    end()
def bell(x,y,w):
    tr(x,y,w)
    line([(0,0),(0,1.5)],ink,.1)
    circ(0,1.3,.21,None,gold,.09)
    path('M-.31 1.47L.31 1.47 Q.36 2 .53 2.52H-.53Q-.36 2 -.31 1.47Z','metal',ink,.08)
    line([(-.45,2.29),(.45,2.29)],brown,.09)
    line([(0,2.51),(0,2.82)],ink,.13)
    poly([(0,2.78),(.18,3.16),(0,3.66),(-.18,3.16)],gold,ink,.055)
    end()
def banister(x,y,w,h,bays):
    box(x,y-h*.9,w,h*.73,dark)
    for j in range(bays):
        xx=x+w*j/bays
        line([(xx,y-h*.8),(xx+w/bays,y-h*.25)],sill,h*.09)
        line([(xx,y-h*.25),(xx+w/bays,y-h*.8)],sill,h*.09)
    for t in along(bays):
        a=x+t*w
        box(a-.08*h,y-h*1.12,h*.16,1.12*h,'oxide',ink,h*.025)
        box(a-h*.115,y-h*1.12,h*.23,h*.12,tawny,ink,h*.025)
    for j in [.1,.85]:
        box(x-h*.13,y-h*j,w+.26*h,.128*h,rust,ink,h*.027)
        line([(x-h*.1,y-h*j),(x+w+h*.1,y-h*j)],sill,h*.052)
def ridgeEnd(x,y,w):
    # Low finial silhouette. Surviving pieces do not fix the whole outline.
    tr(x,y,w/40,abs(w)/40)
    path('M-4 1L-4 -9 Q9 -8 13 -39 C14 -31 23 -29 22 -18 Q23 -8 18 1Z','#65716f',ink,1.4)
    path('M0 -8Q14 -16 13 -37L19 -24Q19 -10 11 -7Z','#414e53')
    for i in [0,1,2,3]:
        path(f'M{7+i} -{7+i*4}l{10-i} -5',None,'#8f9990',1)
    box(-4,-5,24,5,steel,ink,1.3);end()
def lotus(x,y,r):
    circ(x,y,r,'tiles-side',ink,r*.055)
    circ(x,y,r*.88,'none',light,r*.025)
    for i in range(8):
        group(attr=f'transform="translate({xy((x,y))}) rotate({i*45}) scale({n(r)})"')
        path('M0 -.21Q-.30 -.44 -.03 -.8Q.27 -.49 0 -.21Z','#738083',ink,.034)
        path('M-.026 -.7L-.042 -.4',None,'#c6c4ac',.03)
        end()
    circ(x,y,r*.24,'#9fa49a',ink,r*.05)
    circ(x,y,r*.083,steel)

def towerplan():
    group('foundation')
    tr(249,258,7.74,name='post-grid')
    # 38.2 m visible platform, schematic access on all four sides.
    box(-19.1,-19.1,38.2,38.2,'#e7ddc3',ink,.15)
    for a in [0,90,180,270]:
        group(attr=f'transform="rotate({a})"')
        box(-2.25,-27.4,4.5,8.3,'#e3d6b7',ink,.14)
        for j in range(13):line([(-1.98,-19.1-j*8.3/13),(1.98,-19.1-j*8.3/13)],'#9f917a',.055)
        for s in [1,-1]:box(s*2.05-.2,-27.4,.4,8.3,stone,ink,.08)
        end()
    for h in [18.76,18.2,17.65,17.4]:
        box(-h,-h,h*2,h*2,None,'#897c65',.06)
    for d in [-10.5,-7.5,-4.5,-1.5,1.5,4.5,7.5,10.5]:
        for a in [0,90,180,270]:
            group(attr=f'transform="rotate({a})"')
            line([(d,15.4),(d,17.4)],'#84755f',.047);end()
    for a in [0,90,180,270]:
        group(attr=f'transform="rotate({a})"')
        for i in range(9):
            if 3<=i<=5:continue
            x1=([-14.8]+[-10.5+3*t for t in range(8)]+[14.8])[i]
            x2=([-14.8]+[-10.5+3*t for t in range(8)]+[14.8])[i+1]
            box(x1,-15.35,x2-x1,1.1,'#b07854',ink,.065)
            line([(x1,-14.8),(x2,-14.8)],pale,.075)
        for d in [-4.5,-1.5,1.5]:
            path('M'+xy((d,-14.8))+f'v1.4 a1.4 1.4 0 0 0 1.4 -1.4h.2a1.4 1.4 0 0 0 1.4 1.4v-1.4',None,'#94543a',.072)
        end()
    box(-9.9,-9.9,19.8,19.8,'clay',ink,.15)
    for d in range(-32,33):
        c=d*.6
        l=max(-9.9,c-9.9);r=min(9.9,c+9.9)
        line([(l,l-c),(r,r-c)],'#8a6a43',.045,.60)
    for a in [0,90,270]:
        group(attr=f'transform="rotate({a})"')
        for t in [-6,-3,0,3,6]:
            path(f'M{t-1.21} 9.98 v-.4 a1.21 1.11 0 0 1 2.42 0 v.4','#dfd0b3','#866446',.1)
        end()
    for d in [-10.5,-7.5,-4.5,-1.5,1.5,4.5,7.5,10.5]:
        for a in [0,90]:
            group(attr=f'transform="rotate({a})"')
            path(f'M{d} -16.4V16.4',None,ink,.042,.75);end()
    # Schematic centre clusters, outer pentads and marked missing sill blocks.
    num=0
    for ring in range(1,6):
        group('ring-'+str(ring),f'data-ring="{ring}"')
        if ring==1:
            positions=[(i*1.5+p*.61,j*1.5+q*.61) for i in [-1,1] for j in [-1,1] for p in [-1,1] for q in [-1,1]]
        elif ring<5:
            h=3*ring-1.5; v=list(along(2*ring-1,-h,h))
            positions=[(x,y)for x in v for y in v if max(abs(x),abs(y))==h]
        else:
            positions=[]
            for s in [-1,1]:
                for k in [-13.15,-10.5,-7.5,-4.5,-1.5,1.5,4.5,7.5,10.5,13.15]:
                    positions.extend([(k,s*14.8),(s*14.8,k)])
            positions+=[(i*k,j*k)for i in [-1,1]for j in [-1,1]for k in [14.8,13.15]]
        assert len(positions)==[16,12,20,28,48][ring-1]
        for i,(x,y) in enumerate(positions):
            num+=1
            group(attr=f'data-footing="{num}"')
            box(x-.47,y-.47,.94,.94,cream,'#584732',.09)
            if ring==5 and i>=40 and i%2==1:circ(x,y,.3,red,ink,.035)
            elif ring==4:
                box(x-.32,y-.32,.64,.64,'#e5d4ac','#614638',.09)
                line([(x-.22,y+.22),(x+.22,y-.22)],'#937859',.08)
            else:box(x-.29,y-.29,.58,.58,red if ring==5 else '#564336',ink,.045)
            end()
        end()
    assert num==124
    end()
    # Comparison underlay: a stylised foundation section at a different scale.
    tr(81,532,name='three-slabs')
    box(0,0,342,56,'#d6c39b')
    for a in range(6):
        y=3+a*9
        path(f'M0 {y}q25 -2 48 0t50 -.2t44 0t57 0t56 0t45 0t42 0',None,'#a08c6b',.65)
        for k in range(22):
            x=rng.uniform(0,339)
            line([(x,y+3+rng.random()*3),(x+rng.uniform(1,3),y+4)],'#a08c6b',.55)
    box(0,-41,214,41,'clay',ink,.6)
    for j in range(5):
        d=j*8
        line([(0,-d),(214,-d)],'#86684d',.42)
        for i in range(8):
            x=i*27+9*(j%2)
            line([(x,-d-8),(x,-d)],'#86684d',.42)
    for i in (42,130,222,317):
        for j in range(3 if i<300 else 1):
            box(i-10,j*13,20,13,'ashlar',ink,.85)
            line([(i-9,j*13+1),(i+9,j*13+1)],pale,.8)
        box(i-5,-44,10,44,'oxide' if i>200 else '#65513c',ink,.65)
    line([(0,0),(342,0)],ink,1.25)
    end();end()

def details():
    group('bearing-detail')
    tr(952,268)
    box(-25,0,50,61,'oxide',ink,1.4)
    for i in range(13):
        x=rng.uniform(-23,23)
        line([(x,1),(x+.3,24),(x-.2,55)],brown,rng.uniform(.4,.84),.52)
    box(-140,2,280,15,'board',ink,1.2)
    box(-140,1,280,4,sill,ink,.5)
    box(-140,17,280,6,'shade')
    box(-29,-3,58,9,'oxide',ink,1.1)
    dou(0,0,165)
    box(-156,-94,312,16,'board',ink,1.65)
    box(-156,-84,312,3,sill)
    for i in range(39):
        x=rng.uniform(-155,112);y=rng.uniform(-92,-85)
        line([(x,y),(x+rng.uniform(15,43),y+.3)],'#d18d63',.6,.6)
    box(-161,-116,322,22,dark,ink,1.4)
    for x in range(-140,141,35):
        box(x-11,-115,22,17,'oxide',ink,.9)
        box(x-9,-112,18,11,tawny,ink,.85)
        oval(x,-106.5,5,3,None,'#95583e',.8)
    box(-163,-126,326,12,'board',ink,1.6)
    box(-163,-120,326,2,sill)
    for x in range(-134,137,30):
        path(f'M{x-16} -129 q14 12 30 0 l0 -52h-30Z','tiles',ink,.95)
        for j in range(4):path(f'M{x-16} {-128-14*j}q15 11 30 0',None,'#30393d',1.2)
    for x in range(-150,151,30):
        box(x-8,-181,16,52,'tiles-side',ink,1.25)
        box(x-5,-181,3,51,'#8e9695')
        for j in range(3):
            path(f'M{x-8} {-178+j*16}q8 5 16 0',None,ink,1.1)
        lotus(x,-129,10)
    end();end()
    # One door, neighbouring windows and a suspended bell. No extra eaves.
    tr(781,392,name='opening-detail')
    box(0,0,258,157,'plaster',ink,1.5)
    box(0,146,258,11,'board',ink,.75)
    for p in [0,169]:
        lattice(p+13,24,63,89,11,2)
        box(p+10,115,69,5,rust,ink,.9)
    box(91,18,76,138,'deep',ink,.65)
    entry(94,21,70,130,1)
    box(0,0,258,13,'board',ink,.75)
    for a in [0,87,171,258]:
        box(a-6,-.5,12,156,'oxide',ink,.85)
        box(a-8,153,16,4,'ashlar',ink,.85)
    box(-7,-4,272,10,rust,ink,.95)
    box(-6,6,270,48,'shade')
    box(-9,157,276,21,'ashlar',ink,1.05)
    box(-11,155,280,4,pale,ink,.96)
    for j in range(6):
        x=-9+46*j
        line([(x,159),(x,178)],ink,.8)
    for j in range(5):
        box(82-j*2,158+4*j,94+4*j,4,'slope',ink,.73)
    tr(329,-24)
    line([(0,0),(0,24)],ink,3)
    for j in range(3):
        oval(0,22+j*12,3.1,7,None,'#70583e',2.25)
    bell(0,43,40)
    line([(-19,143),(19,143)],ink,1.2)
    for a in range(5):
        circ((a-2)*4.65,119,1.35,brass,brown,.45)
    end();end()
def timber_tower():
    begin('tower')
    towerplan()
    details()
    tr(600,598,3.78,name='elevation')
    group('platform')
    box(-19.1,-2.2,38.2,2.2,'ashlar',ink,.19)
    for k in range(3):
        for j in range(20):
            x=-19.1+1.9*j+(k%2)*.79;y=-.67*(k+1)
            line([(x,y),(x,y+.65)],ink,.08)
        line([(-19.1,y),(19.1,y)],ink,.085)
    box(-19.25,-2.35,38.5,.48,pale,ink,.18)
    for j in range(13):
        v=1.87+j*.025
        box(-v,-2.2+j*.243,v*2,.243,pale,ink,.112)
    for s in [1,-1]:
        poly([(s*1.87,-2.24),(s*2.28,-2.24),(s*2.67,.96),(s*2.15,.96)],stone,ink,.13)
    end()
    widths=(29.4,28.5,27.5,26.4,25.2,24.,22.8,21.6,20.4)
    datums=(2.2,21.2,38.2,53.7,67.7,80.5,92.3,103.1,112.9,131.8)
    for i,b in enumerate(widths):
        z0,z1=datums[i:i+2]
        e=z1-(2.47+.041*(z1-z0)) if i<8 else z0+9.8
        h=e-z0
        half=b/2
        over=half+3.25-.055*i
        b2=widths[i+1]/2+.86 if i<8 else .95
        if i==1:group('upper-storeys')
        group('tier-'+str(i+1))
        group('storey-'+str(i+1),f'data-storey="{i+1}"')
        box(-half,-e,b,h,'ochre' if i else 'plaster',ink,.12)
        box(-half,-z0-.7,b,.7,'board',ink,.11)
        xs=[x*b/29.4 for x in ([-14.7]+[-10.5+3*t for t in range(8)]+[14.7])]
        # The tall V6 ground tier need not imply a 13-m-high door.
        # Keep an upper zone of plaster with no extra rows of openings.
        zone=min(h-3.2,6.32*b/29.4+(.5 if i else .2))
        y=-z0-zone
        if y+e>3.75:
            box(-half,y-.49,b,.49,'board',ink,.099)
            line([(-half,y-.49),(half,y-.49)],sill,.087)
            for j,(l,r) in enumerate(zip(xs,xs[1:])):
                a=-e+3.41; height=y-.92-a
                if height>1.04:
                    box(l+.57,a+.1,r-l-1.14,height-.1,None,umber,.12)
                    box(l+.3,a-.19,r-l-.6,height*.27,'shade')
        for j,(l,r) in enumerate(zip(xs,xs[1:])):
            if 3<=j<=5:
                entry(l+.32,y+.05,r-l-.64,zone-.15)
            else:
                lattice(l+.48,y+.21,r-l-.96,(zone-.35)*.75,6 if i<6 else 4)
                box(l+.35,y+(zone-.35)*.75+.19,r-l-.7,.27,rust)
        box(-half,-e+2.37,b,.8,'board',ink,.17)
        box(-half,-e,b,2.47,dark)
        for x in xs:
            p=.76-.026*i
            box(x-p*.5,-e+2.65,p,h-2.65,'oxide',ink,.085)
            box(x-p*.67,-z0-.27,p*1.34,.27,stone,ink,.072)
            dou(x,-e+2.65,3.47-i*.085)
        box(-half,-e,b,min(h,4.6+(h-7)*.39),'shade')
        if not i:
            for s in [1,-1]:
                tr(0,0,s,1)
                box(2.4,-3.18,16.45,.78,'ashlar',ink,.082)
                for px in along(7,2.4,18.85):
                    box(px-.11,-3.43,.22,1.12,stone,ink,.082)
                line([(2.4,-3.18),(18.85,-3.18)],ink,.088)
                end()
        if i:
            banister(-half-.63,-z0,b+1.26,1.15,11)
            box(-half-1.08,-z0,b+2.16,.48,'board',ink,.13)
        end()
        group('eave-'+str(i+1),f'data-eave="{i+1}"')
        def lip(x):return -e-.76*(x/over)**8
        def cap(x):return max(0,min(1,(over-abs(x))/(over-b2)))
        def tile(x,t):
            return (x,lip(x)+(-z1+.30-lip(x))*t**1.25)
        pts=[tile(x,0) for x in along(60,-over,over)]
        poly(pts+[(x,y+.74)for x,y in pts[::-1]],'board',ink,.18)
        for x in along(48,-over+.35,over-.35):
            box(x-.17,lip(x)+.21,.34,.31,tawny)
        poly(pts+[(b2,-z1+.3),(-b2,-z1+.3)],'tiles',ink,.16)
        for t in along(3 if i<8 else 10,.12,1):
            w=over-(over-b2)*t
            line([tile(x,t)for x in along(34,-w,w)],'#343c3f',.06,.8)
        for x in along(68-i*2,-over,over):
            line([tile(x,t)for t in along(5,0,cap(x))],'#394146',.167)
            line([(x-.06,lip(x)),(x-.06,tile(x,cap(x))[1])],'#a9aca3',.052)
            circ(x,lip(x),.147,'#647077',ink,.058)
        for s in [1,-1]:
            p=[tile(s*(over-(over-b2)*t),t)for t in along(10)]
            line(p,ink,.52)
            line([(x,y-.12)for x,y in p],'#858e8b',.21)
            for u in [0,.124,.257]:
                x=s*(over-u*10.8)
                bell(x,lip(x)+.52,.85 if u==0 else .56)
        end();end()
    end()
    group('finial')
    box(-1.65,-132.15,3.3,.85,'board',ink,.12)
    box(-1.04,-133.54,2.08,1.4,'metal',ink,.12)
    for j,(a,s) in enumerate([(-1,1),(1,1),(-1,.92),(1,.92)]):
        group('chain-'+str(j+1),f'data-chain="{j+1}"')
        p=[(a*(.2+13.3*t*s),-144.74+22.02*t+3.7*sin(pi*t)-.79*t)for t in along(22)]
        line(p,ink,.195 if s==1 else .112)
        if s==1:
            for k in [3,10,17]:bell(*p[k],.52)
        end()
    box(-.26,-145.5,.52,12.1,'metal',ink,.11)
    for k in range(11):
        group('disc-'+str(k+1),f'data-disc="{k+1}"')
        w=3.68-k*.184;y=-133.77-.94*k
        oval(0,y,w,.325,'metal',ink,.105)
        line([(-w*.9,y-.13),(.22*w,y-.22)],'#ecd585',.1)
        end()
    path('M-.48 -143.28H.48V-144Q1.4 -144.6 .49 -145.51L.24 -146H.39V-146.24L0 -147L-.39 -146.24V-146H-.24L-.49 -145.51Q-1.4 -144.6 -.48 -144Z','metal',ink,.14)
    end();end();save()


# Two-dimensional oblique views. x along the facade, d towards the rear.
S=.58
T=.096
U=.41
def P(x,d,z):
    return (x+S*d,x*T-U*d-z)
def surface(x,d,w,D,z,*args):
    poly([P(i,j,z)for i,j in pt(x,d,w,D)],*args)
def block(x,d,w,D,z,h,top,face,side,edge=ink,stroke=.73):
    a,b,c,f=[P(i,j,z)for i,j in pt(x,d,w,D)]
    aa,bb,cc,ff=[P(i,j,z+h)for i,j in pt(x,d,w,D)]
    poly([a,b,bb,aa],face,edge,stroke)
    poly([b,c,cc,bb],side,edge,stroke)
    poly([aa,bb,cc,ff],top,edge,stroke)
def matrix(x,d,z,side=False,name=''):
    group(name,'transform="matrix('+('0.58 -0.41'if side else '1 0.096')+' 0 1 '+xy(P(x,d,z))+')"')
def terrace(w,D,q,H,name,stairs):
    group(name)
    surface(-q+8,-q-6,w+2*q+20,D+2*q,0,'#967955',None,0,.41)
    block(-q,-q,w+2*q,D+2*q,0,H*.2,'#cdc5b1','ashlar','#95836a')
    block(-q+3,-q+3,w+2*q-6,D+2*q-6,H*.2,H*.65,'#cdc5b1','ashlar','#8a7961')
    for side,W in [(False,w),(True,D)]:
        matrix(w+q-3 if side else -q+3,-q+3,H*.85,side)
        length=W+2*q-6
        for j in range(3):
            l=H*.65/3
            for i in range(1,int(length/l/3.2)):
                x=i*l*3.2+(j%2)*l*1.6
                line([(x,l*j),(x,l*j+l)],'#85735e',.53)
            line([(0,j*l),(length,j*l)],'#786955',.53)
        end()
    block(-q-1,-q-1,w+2*q+2,D+2*q+2,H*.85,H*.15,'#e8dfc4','slope','#a79378')
    for i in range(1,int((w+2*q)/40)):
        x=-q+i*40
        line([P(x,-q-1,H*.85),P(x,-q-1,H),P(x,D+q,H)],'#a48d6b',.44)
    for i in range(1,int((D+2*q)/30)):
        d=-q+i*30
        line([P(-q,d,H),P(w+q,d,H)],'#a48d6b',.48)
    surface(-10,-q+7,w+q+8,D+q+6,H,'#6e553c',None,0,.25)
    for x,W in stairs:
        nstep=max(3,round(H/4.5))
        h=H/nstep
        run=H*1.7/nstep
        for j in range(nstep):
            block(x-W/2,-q-(1+j)*run,W,run,H-(j+1)*h,h,'#f0e9cf','ashlar','#897660')
        for a in [x-W/2-7,x+W/2]:
            b=-q-nstep*run
            poly([P(a+7,b,0),P(a+7,-q,0),P(a+7,-q,H+3),P(a+7,b,3)],'#9f8867',ink,.8)
            poly([P(a,-q,H+3),P(a+7,-q,H+3),P(a+7,b,3),P(a,b,3)],'slope',ink,.8)
            block(a,b,7,2,0,3,pale,stone,tawny)
    end()

def pavement(w,D,q,H,name):
    group(name)
    y=-q-1.85*H; x=-q-20;W=w+q*2+51
    surface(x,y,W,D+q-y+5,0,'slope')
    for i in range(7):
        d=y+i*(q+1.85*H)/7
        line([P(x,d,0),P(x+W,d,0)],'#a29676',.54)
        for j in range(28):
            l=x+W*(.5*(i%2)+j)/28
            line([P(l,d,0),P(l,d+(q+1.85*H)/7,0)],'#a29676',.56)
    for j in range(65):
        a=rng.uniform(x,x+W-9)
        b=rng.uniform(y,0)
        line([P(a,b,0),P(a+rng.uniform(3,10),b,0)],'#967c58',.55,.65)
    line([P(x,y,0),P(x+W,y,0),P(x+W,D+q,0)],'#938261',.95)
    end()
def roof(w,D,z,p,h,name,cap=1,fancy=True):
    # cap is the fraction remaining on the visible face of a skirt roof.
    group(name)
    a=w/2+p; b=D/2+p
    lift=b*.049 if fancy else b*.026
    def surf(j,x,t):
        k=b if j else a
        zz=z+h*max(0,t)**1.32+lift*(1-t)*(x/k)**7*(1 if x>0 else -1)
        return P(w+p-b*t,D/2+x,zz)if j else P(w/2+x,-p+b*t,zz)
    def stay(j,s):
        k=b if j else a
        return [surf(j,(k-b*t)*s,t)for t in along(24,0,cap)]
    def row(j,t):
        k=(b if j else a)-b*t
        return [surf(j,x,t)for x in along(52,-k,k)]
    under=p*.29
    for j in [1,0]:
        k=b if j else a
        base=row(j,0)
        poly(base+[(x,y+under)for x,y in base[::-1]],dark,ink,1)
        e=round(k/4.8)
        for r in along(e,-k+1,k-1):
            x,y=surf(j,r,0)
            matrix(w+p if j else w/2+r,D/2+r if j else -p,-y +T*(w+p if j else w/2+r)-U*(D/2+r if j else -p),j)
            box(-3,2,6,under*.56,'board',ink,.68)
            box(-2.05,3,4.1,max(1,under*.48-1),tawny,ink,.44)
            end()
        for f,col,width in [(.12,red,2),(.78,rust,1.5),(1,ink,.95)]:
            line([(x,y+under*f)for x,y in base],col,width)
        poly(base+stay(j,1)+row(j,cap)[::-1]+stay(j,-1)[::-1],'tiles-side'if j else 'tiles',ink,1.16)
        courses=max(4,round((h*.7+b*.3)*cap/8))
        for t in along(courses,0,cap):
            line(row(j,t),'#1d272c',.52,.72)
        E=round(k/(3.18 if w>500 else 2.57))
        gap=k/E*2
        for i,x in enumerate(along(E,-k,k)):
            top=max(0,min(cap,(k-abs(x))/b))
            basepts=[surf(j,x,t)for t in along(8,0,top)]
            if i<E:
                t0=max(0,min(cap,(k-abs(x+gap))/b))
                other=[surf(j,x+gap,t)for t in along(8,0,t0)]
                poly(basepts+other[::-1],rng.choice(['#384042','#c0c4ae','#303537','#e3dfc6']),None,0,rng.random()*.105)
            line(basepts,'#283337',gap*.39,.91)
            line([(u-.71,v-.07)for u,v in basepts],('#9ca19c' if not j else '#768281'),gap*.13)
            if not j or x>-k+.01:
                X,Y=basepts[0]
                circ(X,Y,gap*.279,'#566369',ink,.58)
                circ(X-.19,Y-.17,gap*.132,'#959c92')
                circ(X,Y,gap*.046,steel)
        for s in [1,-1]:
            p1=stay(j,s)
            if j and s==-1:continue
            line(p1,'#2c3538',6)
            line([(x,y-1.86) for x,y in p1],'#586362',4.7)
            line([(x,y-3.91) for x,y in p1],'#919995',1.37)
            for i,(x,y)in enumerate(p1[:-1]):
                if i%2==0:line([(x-1.48,y-3.3),(x+1.72,y-1.62)],'#354040',.87)
    if cap==1:
        x1=D/2;x2=w-D/2
        r=9 if fancy else 6
        block(x1-3,D/2-3,x2-x1+6,6,z+h-1,r,'#87918f','tiles-side','#3a4546')
        for t in along(max(4,round((x2-x1)/8)),x1,x2):
            line([P(t,D/2-3,z+h),P(t,D/2-3,z+h+r-1)],'#425052',.78)
        if fancy:
            for x,s in [(x1,-1),(x2,1)]:
                ridgeEnd(*P(x,D/2,z+h+1),s*b*.166)
    end()
def pillar(x,H,R,large=True):
    box(x-R*.75,-R*.3,R*1.5,R*.3,stone,ink,.9)
    box(x-R*.65,-R*.52,R*1.3,R*.22,pale,ink,.74)
    poly([(x-R*.5,-R*.52),(x-R*.47,-H),(x+R*.47,-H),(x+R*.5,-R*.52)],'oxide',ink,.7)
    line([(x-R*.34,-R*.6),(x-R*.31,-H)],'#ce8a5c',R*.044)
    if large:
        for i in range(7):
            v=x+rng.uniform(-.39,.39)*R
            a=rng.uniform(-H,-.42*H)
            line([(v,a),(v+.3,a+rng.random()*.27*H)],red,.48)
    box(x-R*.53,-H-1,R*1.06,R*.32,'oxide',ink,.7)
def sanctuary(x,y,w,h):
    tr(x,y+.02*h,w/100,h/174,name='opening')
    box(0,0,100,170,'deep',ink,1.6)
    for z in [0,78]:
        box(z,2,22,166,'board',ink,1.2)
        for j in range(5):
            for k in [0,1,2]:circ(z+4+k*7,18+33*j,1.05,brass)
    tr(50,135,.86,1.12,name='votive')
    oval(0,-43,27,38,'#765327',dark,1.6)
    oval(0,-64,20,21,'#c69248',dark,1.2)
    oval(0,-65,15,15,'#805521',brass,.86)
    path('M-24 -7Q-2 -46 0 -55Q16 -50 23 -7Z','metal',dark,1.3)
    path('M-8 -50Q-18 -44 -16 -30L-21 -9L7 -13L9 -54Z','#b67e35',dark,1.1)
    for j in range(5):
        path(f'M-13 {-46+4*j}q13 9 21 -4',None,'#d8ad62',.91)
    oval(0,-61,8.3,11,brass,dark,1.1)
    line([(-5,-61),(-2,-60)],brown,.97)
    line([(5,-61),(2,-60)],brown,.97)
    line([(-3,-56),(0,-55),(3,-56)],brown,.94)
    line([(0,-60),(-.5,-57),(1,-57)],brown,.78)
    path('M-9 -63V-69Q-8 -72 -4 -71A4.5 4.5 0 0 1 4 -71Q8 -72 9 -69L9 -63Q0 -71 -9 -63',dark)
    oval(-9,-29,3,5,'metal',dark,.51)
    oval(6,-19,4,2,'metal',dark,.51)
    path('M-23 -6Q-18 -21 0 -13Q21 -21 23 -6L16 -1H-18Z','metal',ink,1)
    for j in range(3):
        box(-26+j*2,-1+j*4,52-j*4,4,'metal',ink,.88)
    box(-23,12,46,4,rust,brown,1.11)
    for k in [-19,19]:
        box(k-2,16,4,14,rust,brown,1)
    for k in [-12,12]:
        line([(k,12),(k,-3)],brass,1.3)
        oval(k,1,4.9,1.6,'metal',dark,1)
        oval(k,-4,1.7,3,cream,gold,.83)
    end()
    end()

def facade(w,count,H,kind,side=False):
    stately=kind!='cell'
    bay=w/count
    pier=min(H*.092,bay*.217)
    spring=.569*H if stately else .69*H
    panel=bay*.685
    passage=kind=='gate'and not side
    box(0,-H,w,H,'wall' if not side else '#cbbb9d',ink,.78)
    for j in range(count):
        l=bay*j;c=l+bay*.5
        # Leave three central, post-and-lintel entrances in the lower west gate.
        if passage and j in [2,3,4]:
            box(l,-spring,bay,spring,'deep',ink,.86)
            for k in [-1,1]:
                X=c+k*.5*bay
                poly([(X,-spring),(X-k*.17*bay,-spring*.91),(X-k*.17*bay,-spring*.11),(X,0)],'board',ink,.75)
                for i in range(5):
                    for b1 in [.055,.12]:
                        circ(X-k*b1*bay,-spring*(.19+i*.16),.72,gold)
            poly([(l,0),(l+.16*bay,-spring*.103),(l+.84*bay,-spring*.103),(l+bay,0)],'#97856b',ink,.73)
            poly([(l+.43*bay,-spring*.11),(l+.43*bay,-spring*.67),(l+.84*bay,-spring*.67),(l+.84*bay,-spring*.11)],'#e8dbbc')
            line([(l+.43*bay,-spring*.11),(l+.66*bay,-.17*spring),(l+.84*bay,-.145*spring)],'#9c8d6e',.55)
            continue
        box(l,-pier*.34,bay,pier*.34,umber,ink,.58)
        if kind=='cell':
            if side:continue
            if j%2:
                lattice(c-.32*bay,-spring*.82,bay*.64,spring*.55,8,1,brown)
            else:
                box(c-.25*bay,-spring*.92,bay*.5,spring*.92,'deep',ink,.5)
                v=.08 if j==2 else .24
                for s in [1,-1]:
                    x=c+s*.25*bay
                    box(min(x,x-s*v*bay),-spring*.89,bay*v,spring*.87,'board',ink,.46)
                    circ(x-s*.18*bay*v,-spring*.36,.78,gold)
        elif kind=='hall' and j==count//2 and not side:
            sanctuary(c-.385*bay,-spring*.99,.77*bay,spring*.98)
        elif kind=='hall' and ((not side and abs(j-count//2)==1)or(side and j==1)):
            entry(c-panel/2,-spring*.98,panel,spring*.96,1)
        elif kind=='gate' and ((j==0 and not side) or (j==6 and not side)):continue
        else:
            y=-spring*.92
            h=spring*.71
            lattice(c-panel/2,y,panel,h,13 if stately else 9,2)
            box(c-panel/2-3,y+h+2,panel+6,3,rust,ink,.71)
    if side:box(0,-H,w,H,'#2b2019',None,0,.19)
    if not stately:
        box(0,-H,w,H*.54,'shade')
        return
    box(0,-H,w,H-spring,'deep',ink,.75)
    bracket=min(bay*.72,H*.43)
    bottom=H*.766-.465*bracket
    box(0,-bottom-3,w,7,rust,ink,.85)
    box(0,-bottom+3,w,3.5,umber,ink,.84)
    for j in range(count):
        x=(j+.5)*bay
        box(x-bay*.33,-H*.795,bay*.66,H*.79-bottom-3,red,ink,.8)
        box(x-bay*.32,-H*.77,bay*.64,H*.75-bottom-3,dark)
        path('M'+xy((x-.16*bay,-bottom-3))+'q'+xy((bay*.16,-bracket*.45))+' '+xy((.32*bay,0))+'Z',rust,ink,.65)
        circ(x,-bottom-.12*bracket,1.15,brass)
    for j,x in enumerate(along(count,0,w)):
        pillar(x,bottom,pier)
        dou(x,-bottom,bracket)
    box(-.35*bay,-H*.85,w+.7*bay,H*.095,'board',ink,1.12)
    box(-.35*bay,-H*.799,w+.7*bay,H*.019,sill,ink,.73)
    box(-pier/2,-H,w+pier,H*.54,'shade')
    for x in along(2*count,-.03*bay,w+.03*bay):
        box(x-pier*.2,-H*.81,pier*.4,pier*.26,'board',ink,.7)
        line([(x-pier*.18,-H*.8),(x+pier*.18,-H*.8)],tawny,.73)
    if kind=='gallery':
        banister(-pier*.5,0,w+pier,H*.222,count*2)
def building(w,D,z,H,count,depth,kind,p,h,name,cap=1):
    group(name)
    # Undersides divided into front and flank. Faces assigned separately.
    for a,b,c,d in [(P(0,0,z+H),P(w,0,z+H),P(w+p,-p,z+H),P(-p,-p,z+H)),
                    (P(w,0,z+H),P(w,D,z+H),P(w+p,D+p,z+H),P(w+p,-p,z+H))]:
        poly([a,b,c,d],dark,ink,.84)
        for t in along(44):
            line([mix(a,b,t),mix(d,c,t)],'#995337',1.4)
    matrix(w,0,z,True,'flank-'+kind)
    facade(D,depth,H,kind,True)
    end()
    matrix(0,0,z,False,'front-'+kind)
    facade(w,count,H,kind)
    end()
    roof(w,D,z+H,p,h,'roof-'+kind,cap,kind!='cell')
    end()
def buddha():
    begin('buddha')
    tr(160,467,name='court')
    w,D,q,H=735,298,39,40
    pavement(w,D,q,H,'paving')
    terrace(w,D,q,H,'platform',[(w*.17,73),(w*.5,184),(w*.83,73)])
    building(w,D,H,159,9,3,'hall',53,145,'sanctuary')
    end()
    save()


def gallery(w,D,H,p,name):
    group(name)
    block(-13,-13,w+26,D+26,0,7,'#d0b895','#b39a75','#8d7859')
    block(-14,-14,w+28,D+28,7,3,'#e3d6b7','slope','#968666')
    for x in along(8):
        line([P(x*(w+28)-14,-14,10),P(x*(w+28)-14,D+14,10)],'#927c60',.61)
    for d in along(4):
        line([P(-14,d*(D+28)-14,10),P(w+14,d*(D+28)-14,10)],'#927c60',.61)
    for x in along(4,0,w):
        surface(x-3,0,6,D,10,'#927c60',None,0,.41)
    for d in [D,0]:
        matrix(0,d,10)
        box(0,-H,w,H*.29,dark,ink,.75)
        for x in along(4,0,w):
            pillar(x,H*.73,10,False)
            dou(x,-H*.73,34)
        box(-10,-H*.73,w+20,H*.044,'board',ink,.85)
        box(-16,-H*.91,w+32,H*.048,'board',ink,.85)
        if d:banister(0,0,w,26,8)
        end()
        if d:
            for x in along(4,0,w):
                matrix(x,0,10,True)
                box(-16,-H*.85,D+32,8,'board',ink,.8)
                box(0,-H*.73,D,4,rust,ink,.76)
                end()
    roof(w,D,10+H,p,50,'roof-portico',1,False)
    end()
def cells(w,D,H,p):
    group('quarters')
    pavement(w,D,19,10,'court')
    terrace(w,D,19,10,'slab',[(w*.5,50)])
    matrix(w,0,10,True,'flank-cell')
    facade(D,2,H,'cell',True)
    end()
    matrix(0,0,10,False,'front-cell')
    facade(w,5,H,'cell')
    box(0,-H,w,H,'#423a2f',None,0,.19)
    end()
    block(-6,-24,w+12,24,10,1,'#dfcdaa','#b8a384','#8d7b61')
    matrix(0,-17,11,False,'porch')
    for x in along(5,0,w):
        pillar(x,H*.81,8,False)
        box(x-6,-H*.88,12,H*.075,'board',ink,.85)
    box(-14,-H*.94,w+28,H*.087,'board',ink,.8)
    end()
    roof(w,D,H+10,p,68,'roof-cell',1,False)
    end()
def cloister():
    begin('cloister')
    tr(110,503,.925,name='west-gate')
    w,D,H,p=386,224,16,42
    h=134;cap=.35;rise=138
    pavement(w,D,23,H,'paving')
    terrace(w,D,23,H,'substructure',[(w*.5,w*.45)])
    # West foreground, east behind. Extend the backing rammed earth on both sides.
    group('east-shoulders')
    for ax in [-77,w+24]:
        block(ax,D*.56,53,D*.44+24,0,H-3,stone,'ashlar','#9f906d')
        block(ax-1,D*.56-1,55,D*.44+25,H-3,3,'#e8dfc4','slope','#a79378')
        for j in range(1,4):
            line([P(ax-1,D*.56+j*30,H),P(ax+54,D*.56+j*30,H)],'#a48d6b',.53)
    end()
    building(w,D,H,h,7,2,'gate',p,rise,'lower',cap)
    core=(D/2+p)*cap-p
    z=H+h+rise*cap**1.32
    block(core-4,core-4,w-2*core+8,D-2*core+8,z-1,5,'#b08561','board',brown)
    group('upper-landing','transform="translate('+xy(P(core,core,z+4))+')"')
    building(w-2*core,D-2*core,0,110,7,2,'gallery',35,103,'upper')
    end();end()
    tr(744,258,.922,name='monks')
    cells(320,104,112,25)
    end()
    tr(733,550,.98,name='walk')
    gallery(313,80,122,27,'colonnade')
    end()
    save()
if __name__=='__main__':
    timber_tower()
    buddha()
    cloister()

