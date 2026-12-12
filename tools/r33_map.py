"""Plan plates. All source vertices stay in their original common east/north frame."""
from collections import defaultdict
from html import escape
from math import ceil, floor, hypot
import json
from r33_model import SRC, YN, WEST, EAST, center

VIEWS=json.loads((SRC/'views.json').read_text(encoding='utf8'))
W,H=1200,920
INK='#173f3e'
MUTED='#536e69'
LINE='#314f48'
PAPER='#fcfaf2'
WATER='#167993'
ROAD='#ab651d'
RED='#af3d28'
GREEN='#366949'
PURPLE='#774671'
DARK='#713c23'
FAMILIES={'官署与礼制':DARK,'宅第':PURPLE,'寺院':'#a23828','里坊':'#785c16','宫苑与园林':GREEN,'池泉井':WATER}
FONT='Noto Sans CJK SC'
def fmt(a):return '%.2f'%a
def text(x,y,s,size=18,color=INK,anchor='start',bold=False):
    return (f'<text x="{fmt(x)}" y="{fmt(y)}" font-family="{FONT}, PingFang SC, Microsoft YaHei, sans-serif" font-size="{size}" '
            f'text-anchor="{anchor}" fill="{color}" font-weight="{700 if bold else 400}">{escape(str(s))}</text>')
def rect(x,y,w,h,c,extra=''):
    return f'<rect x="{x:.2f}" y="{y:.2f}" width="{w:.2f}" height="{h:.2f}" fill="{c}" {extra}/>'
def path(pts,c=LINE,w=1.5,dash='',fill='none',extra=''):
    coord=' '.join(f'{x:.2f},{y:.2f}' for x,y in pts)
    style=f' stroke-dasharray="{dash}"' if dash else ''
    return f'<polyline points="{coord}" fill="{fill}" stroke="{c}" stroke-width="{w}"{style} {extra}/>'
def dot(x,y,c,r=4,fill=PAPER,w=2,dash=''):
    style=f' stroke-dasharray="{dash}"' if dash else ''
    return f'<circle cx="{x:.2f}" cy="{y:.2f}" r="{r:.2f}" fill="{fill}" stroke="{c}" stroke-width="{w}"{style}/>'
def diamond(x,y,c,r=6):
    return path([(x-r,y),(x,y-r),(x+r,y),(x,y+r),(x-r,y)],c,2.2,'',PAPER)
def wrap(k,a):
    return f'<g data-key="{escape(k)}">{a}</g>' if k else a

def category(k,v):
    if v['domain']=='water':
        return 'aux' if k.startswith(('SLW','R25-SH1-S','R26-SH1-W6','R26-SH1-ZF','R26-SH1-N','R26-SH1-E')) else 'water'
    if k.startswith(('R0','YN11','PC-','S26-','Q26-')) or (k.startswith('LR') and k not in ('LR12','LR13','LR16','LR17')) or k=='TX26-T16':
        return 'road'
    return 'aux'

# All exclusions are for text layout. No collision rule clips a source feature.
class Sheet:
    def __init__(self,d,view):
        self.d=d
        self.id,self.part,self.tab,self.name,self.cx,self.cy,self.width,self.step=view[:8]
        self.z=W/self.width
        self.g=defaultdict(list)
        self.blocks=[(0,H-66,251,H),(W-95,0,W,118)]
        self.tags=[]
        self.marks=[]
        self.missing=[]
        self.show={'road','water','remains','sites','grid','names'}
        if self.id in ('streets',):self.show.add('aux')
        if self.id in ('gates','front','south','city','streets'):self.show.add('gaps')
        if self.id in ('south','gates','streets') or self.part=='33.3':self.show.add('places')
    def px(self,p):
        return (W/2+(p[0]-self.cx)*self.z,H/2+(self.cy-p[1])*self.z)
    def add(self,layer,txt,k=''):
        self.g[layer].append(wrap(k,txt))
    def nameat(self,k,p,t,dx=13,dy=-13,size=20,col=INK,layer='names',weight=True):
        x,y=self.px(p)
        if not 2<=x<=W-2 or not 2<=y<=H-2:return
        self.tags.append((k,x,y,t,dx,dy,size,col,layer,weight))
    def apply_names(self):
        for k,x,y,t,dx,dy,size,col,layer,weight in self.tags:
            ww=sum((1 if ord(c)>255 else .61) for c in t)*size+8
            hh=size*1.27
            sign=1 if dx>=0 else -1
            def place(u,v):
                left=x+u-(ww if u<0 else 0)
                top=y+v-hh/2
                right=left+ww
                bottom=top+hh
                if not (left>7 and right<W-7 and top>8 and bottom<H-7):return
                if any(left<r+4 and right>l-4 and top<b+3 and bottom>a-3 for l,a,r,b in self.blocks):return
                if any(left-3<xx<right+3 and top-3<yy<bottom+3 for xx,yy in self.marks):return
                return left,top,right,bottom
            options=[(dx,dy),(-dx,dy),(dx,-dy),(-dx,-dy)]
            for h in [0,-20,20,-36,36,-54,54,-76,76,-94,94]:
                for w in [13,32,60,95,133]:
                    options.extend([(sign*w,h),(-sign*w,h)])
            for u,v in options:
                pt=place(u,v)
                if pt:break
            else:
                self.missing.append(t)
                continue
            l,a,r,b=pt
            self.blocks.append(pt)
            leader=''
            if hypot(u,v)>23 and k:
                ex=l if u>0 else r
                dist=hypot(ex-x,v)
                leader=path([(x+6*(ex-x)/dist,y+6*v/dist),(ex,y+v)],col,1.05)
            self.add(layer,leader+rect(l,a,ww,hh,PAPER,'opacity=".94" rx="2"')+text(l+4,(a+b)/2+.34*size,t,size,col,bold=weight),k)
    def draw(self):
        v=self.id
        fine=self.width<1900
        landmark=self.d['features']
        def feature(k):return center(landmark[k]['geometry'])
        # The full scene is available for panning on every plate.
        h=self.step
        for i in range(floor((self.cx-self.width*.5)/h),ceil((self.cx+self.width*.5)/h)+1):
            x,_=self.px((i*h,0))
            self.add('grid',path([(x,0),(x,H)],'#dce3d9',1))
        for i in range(floor((self.cy-H/(2*self.z))/h),ceil((self.cy+H/(2*self.z))/h)+1):
            _,y=self.px((0,i*h))
            self.add('grid',path([(0,y),(W,y)],'#dce3d9',1))
        def mark(k,xy,tag,txt):
            self.add(tag,txt,k)
            if tag in self.show:self.marks.append(xy)
        for k,q in self.d['segments'].items():
            xy=[self.px(p) for p in q['world']]
            wet=q['domain']=='water'
            layer=category(k,q)
            col=WATER if wet else ROAD
            w=3.2 if wet else 2.5
            dash=''
            if layer=='aux':
                col='#548ba0' if wet else '#7d6b8d'
                w=1.8
                dash='8 5'
                if v=='streets' and k.startswith(('LR12','LR16','LR17','R26-P73-H')):
                    col='#705292' if k.startswith('LR') else '#b34b37'
                    w,dash=2.5,('11 4' if k.startswith('LR') else '3 3')
                elif v=='streets' and not wet:
                    w=1.15
                    col='#ad9e90'
            elif k=='S26-YONG-CROSS':w,col,dash=4,RED,'8 5'
            elif k.startswith(('R01-','R02-')):w=3.9 if not fine else 3
            elif k.startswith('PC-') or k.startswith('Q26-') or k.startswith('YN11'):
                w=1.8 if fine else 1.1
            elif k in ('LR10','LR11','LR14','LR15','TX26-T16'):dash='10 4'
            if len(xy)==1:
                mark(k,xy[0],layer,dot(*xy[0],col,4 if fine else 2.7,PAPER,1.6))
            else:
                self.add(layer,path(xy,col,w,dash),k)
        for k,q in landmark.items():
            geo=q['geometry']
            typ=geo['type']
            c=geo['coordinates']
            if q['layer']=='candidate':
                x,y=self.px(c)
                self.add('old',dot(x,y,'#795882',5,'none',1.8)+path([(x-3,y-3),(x+3,y+3)],PURPLE,1.3),k)
                continue
            layer='remains' if k.startswith('geo-') and typ!='Point' else 'sites'
            if typ=='Point':
                x,y=self.px(c)
                r=5 if fine else 4.6
                mark(k,(x,y),layer,rect(x-r,y-r,2*r,2*r,INK,'stroke="#fcfaf2" stroke-width="1.4"'))
                continue
            col,w,dash,fill=LINE,4.3,'','none'
            if 'outer-city' in k:col,w,dash='#748878',2.5,'13 6'
            elif 'underground' in k:w,dash=2.8,'5 4'
            elif k=='geo-yongning-temple-walls':col,w,dash='#778e7c',2,'6 4'
            elif k.startswith('r11-'):
                w=2.4 if fine else 1.55
                if typ=='Polygon':
                    fill='#bccfc0' if 'passage' not in k else PAPER
                    if 'scale' in k:dash,fill='5 3','#dfdfcb'
                    if 'FOUNDATION' in k:dash,fill='5 3','#e6e9dc'
                    if 'PLINTH' in k:fill='#93b59d'
                if 'DITCH' in k:col,w=WATER,1.4
                if 'ROAD' in k:col,w=ROAD,1.6
            self.add(layer,''.join(path([self.px(p) for p in line],col,w,dash,fill) for line in ([c] if typ=='LineString' else c)),k)
        for gap in self.d['gaps']:
            k=gap['id']
            p,q=[self.px(p) for p in gap['points']]
            x,y=(p[0]+q[0])/2,(p[1]+q[1])/2
            rad=max(8,hypot(p[0]-q[0],p[1]-q[1])/2+4)
            if rad>300:continue
            self.add('gaps',dot(x,y,RED,rad,'none',1.75,'5 4')+dot(*p,RED,2.8)+dot(*q,RED,2.8),k)
        # Identify the gates by the strongest available evidence, never by a made-up midpoint.
        if v in ('gates','streets','places','west','east','city','south','garden'):
            for row in self.d['gates']:
                key=row['key']
                pos=self.d['catalog'][key]['original']
                n=int(row['id'][1:])
                title=row['name']
                if not pos:
                    if v not in ('gates','south'):continue
                    pos=self.d['segments'][row['outside']]['world'][0]
                    title=title+'道'
                    self.nameat(row['outside'],pos,title,-18 if n==7 else 14,45,18,ROAD)
                    continue
                if n==8:
                    if v in ('city','south','gates','places'):
                        self.nameat('D14',(470,-2690),'宣阳门内外',17,10,19,RED)
                    continue
                if n in (12,13):
                    if v=='city':continue
                    x,y=self.px(pos)
                    mark(row['id'],(x,y),'places',diamond(x,y,DARK,7))

                if v=='south' and n in (1,2,3,4,11,12,13):continue
                side=-1 if row['face']=='西' or n==1 else 1
                self.nameat(row['id'],pos,title,side*(60 if v in ('gates','streets') else 17),-28 if n!=2 else -34,
                            20 if v!='city' else 18,INK if n not in (12,13) else DARK,'placenames' if n in (12,13) else 'names')
        if v in ('city','gates','streets','places','palace','offices','west','east','garden'):
            for k,t,dx,dy in [('geo-changhe-palace-gate','宫城阊阖门',23,-25),('geo-taiji-hall-reference','太极殿',24,-20),
                               ('geo-yongning-pagoda-reference','永宁寺',-28,-14),('geo-jinyong-bing-reference','金墉城',-14,-15),
                               ('geo-qianqiu-gate','千秋门',-22,-27),('geo-yunlong-gate','云龙门',23,-24)]:
                if v=='city' and t in ('千秋门','云龙门','金墉城'):continue
                self.nameat(k,feature(k),t,dx,dy,20 if fine else 18)
        if v in ('palace','front'):
            for k,t,dx,dy in [('r11-gate3-surviving-scale','三号宫门 · 端门',-42,-26),('r11-gate2-scale','二号宫门 · 止车门',-42,4),
                            ('PC-Q20-EW-S-1','宫内横街',15,25),('PC-SIMA-3','司马门内道',22,-45),
                            ('PC-YX-N','永巷',-21,-25),('PC-Q20-G04','神虎门',-13,-10),('PC-Q20-G05','东掖门',20,12)]:
                xy=feature(k) if k in landmark else self.d['segments'][k]['world'][-1]
                self.nameat(k,xy,t,dx,dy,18,INK)
        if v=='front':
            for k,t,dx,dy in [('main-base','宫城阊阖门基',95,28),('passage-west','西门道',-90,-60),('passage-central','中门道',-13,-110),
                              ('passage-east','东门道',67,-74),('west-que','西阙基',-41,-19),('east-que','东阙基',41,-19),
                              ('west-underground','地下基础',-24,55),('east-underground','地下基础',33,60)]:
                k='r11-changhe-gate-'+k
                self.nameat(k,(519,-866) if k.endswith('main-base') else feature(k),t,dx,dy,20)
            self.nameat('D13',(504,-891),'纵道断口',55,3,19,RED)
            self.nameat('R02-P02',(416,-902),'宫前横街',-15,31,20,ROAD)
            self.nameat('R01-P02',(503,-937),'铜驼街',19,4,20,ROAD)
        if v=='temple':
            for suffix,t,dx,dy in [('TOWER-PLINTH','塔基座',-70,-10),('TOWER-FOUNDATION','木塔地基',100,83),('BUDDHA-HALL','佛殿基址',75,0),
                   ('GATE-S','寺南门',34,62),('GATE-W','西门',-41,-14),('GATE-E-MARK','东门标位',93,-56),
                   ('WALL-N','北墙残段',-11,-40),('ROAD-JINYANG-W','津阳门大道',-29,-80),('DITCH-E-E','寺东沟',67,-15),
                   ('ROAD-LANE-E','坊间路东缘',46,91),('CORNER-SW','西南角楼',-63,42)]:
                self.nameat(YN+suffix,feature(YN+suffix),t,dx,dy,19)
            self.nameat('R01-P02',(490,-1550),'铜驼街',-22,0,20,ROAD)
        if v in ('city','south'):
            self.nameat('S26-YONG-CROSS',(464,-4140),'永桥候选段',20,-4,20,RED)
            if v=='south':
                self.nameat('S26-LUO-NE',(958,-4014),'洛水北岸',55,-32,19,WATER)
                self.nameat('S26-LUO-SW',(-755,-4435),'洛水南岸',-33,44,19,WATER)
                for suffix,t,dx in [('wards','四里 · 组签',-20),('lodgings','四馆 · 组签',20)]:
                    k='r11-candidate-group-four-foreign-'+suffix
                    xy=feature(k)
                    self.add('places',diamond(*self.px(xy),DARK),k)
                    self.nameat(k,xy,t,dx,0,20,DARK,'placenames')
            else:
                self.nameat('LW10',(4240,-244),'城东阳渠',15,-16,19,WATER)
                self.nameat('LW02',(-4406,-1435),'长分沟',-17,5,19,WATER)
                self.nameat('S26-YI-N',(2520,-6760),'伊水北缘',19,25,19,WATER)
        if v in ('gates','city','places','streets','west','east'):
            for k,x,y,t,dx,dy in [('LW11d',-515,-1231,'西壕',-34,14),('LW12b',2223,-1424,'东壕',39,-5),('R02-P02',1090,-915,'宫前横街',16,28),
             ('R04-P02',1254,-114,'中横道',20,-24),('R03-P02',1110,-2270,'南横道',12,-26),('R05-P02',670,544,'北横道',12,26),
             ('R01-P02',488,-1595,'铜驼街',17,0)]:
                if v=='city' and t!='铜驼街' or v=='west' and t=='北横道':continue
                self.nameat(k,(x,y),t,dx,dy,18 if v!='city' else 17,WATER if k.startswith('LW') else ROAD)
        if v=='offices':
            self.nameat('R01-P02',(489,-1670),'铜驼街',17,0,21,ROAD)
            self.nameat('R02-P02',(877,-910),'宫前横街',19,-28,19,ROAD)
        people=self.d['catalog']
        names={'jianzhong':'延年里 · 刘腾旧宅','yuanhui':'愿会寺 / 王翊宅','goudun':'勾盾等三署','donggong_reserved':'拟建东宫空地','yijing_well':'甘井',
               'jingyang_hill':'景阳山待辨','zhaoyi_pool':'寺池','yonghe_pool_north':'里北池','yonghe_pool_south':'里南池','tianyuan':'天渊池','diquan':'翟泉'}
        hide={'yannian','liuteng_house','wangyi_house','diannong','jitian','taicang_jin'}
        important=set('jingle yaoguang hutong jianzhong changqiu taiwei situ taipu zhaoyi yuanhui taicang_wei goudun yijing yonghe xiufan hualin xiyou_garden taishe taimiao yongkang gaozhao_house diquan'.split())
        chosen={'offices':set(EAST+WEST+'yongkang yushi zhaoxuan jingle yijing gaozhao_house hutong'.split()),
                'west':set('changqiu mengfan_pool yaoguang jianzhong taipu chenghuang wuku yongkang yushi hutong'.split()),
                'east':set('jingle yijing yijing_well gaozhao_house taicang_wei daoguan zhaoyi zhaoyi_pool yuanhui yishou xiufan songming yonghe yonghe_pool_north yonghe_pool_south goudun sinong donggong_reserved diquan situ'.split()),
                'garden':set('xiyou_garden lingyun_platform bajiao_well liangfeng_guan xuanci lingzhi xuanguang jiafu jiulong hualin tianyuan hualin_ice jingyang_hill xihe henge xuanwu_pool qingshu baiguo linjian linwei diquan henan_yin'.split()),
                'places':important}
        for k,q in people.items():
            if not k.startswith('ic_') or q['placement_group']!='candidate' or not q['label_xy']:continue
            short=k[3:]
            if short in hide:continue
            t=names.get(short,q['name'].split('〔')[0].split('（')[0])
            if q['temporal_state']=='undated':t+='﹡'
            x,y=self.px(q['label_xy'])
            color=FAMILIES.get(q['family'],DARK)
            shape=diamond(x,y,color,6 if v!='places' else 5)
            if short in chosen.get(v,set()) or v=='places' or v not in ('west','east','offices','garden','south','gates','streets'):
                mark(k,(x,y),'places',shape)
            if short not in chosen.get(v,set()):continue
            side=-1 if short in WEST or short in ('yongkang','yushi','hutong','changqiu','mengfan_pool','yaoguang','jianzhong','xiyou_garden','hualin_ice','henge','linwei','daoguan','xuanwu_pool','qingshu') else 1
            u,vv=side*12,-13 if short not in WEST+EAST else 0
            if v=='west' and short in ('taipu','chenghuang','wuku'):
                u,vv={'taipu':(-16,-39),'chenghuang':(13,23),'wuku':(21,-39)}[short]
            self.nameat(k,q['label_xy'],t,u,vv,18 if v=='places' else 20,color,'placenames')
        if v in ('city','gates','south','places'):
            for x,y,t in [(-2350,-1505,'西 郭'),(3650,-1464,'东 郭'),(1388,-5740,'洛 南'),(731,248,'宫 城'),(1311,-1880,'内 城'),(-1812,-3950,'洛　水')]:
                if v=='places':continue
                self.nameat('',(x,y),t,0,0,26,WATER if '水' in t else MUTED,'names',False)
        self.apply_names()
        return self
    def svg(self,web=False):
        out=[f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" width="{W}" height="{H}" font-family="{FONT}" stroke-linejoin="round" data-view="{self.id}" role="img" aria-label="{self.name}">',
             f'<title>{self.name} · 北魏洛阳 516—528</title>',rect(0,0,W,H,PAPER)]
        if web:out.append('<g id="pan">')
        for layer in ['grid','aux','water','road','remains','sites','gaps','old','places','names','placenames']:
            shown=(layer in self.show or layer=='placenames' and 'places' in self.show)
            if not shown and not web:continue
            attr='' if shown else ' display="none"'
            out.append(f'<g data-layer="{layer}"{attr}>'+''.join(self.g[layer])+'</g>')
        if web:out.append('<g id="halo"/></g>')
        out.append('<g pointer-events="none">'+rect(W-78,16,60,90,PAPER,'opacity=".92"')+text(W-48,42,'北',18,INK,'middle',True)+
                   path([(W-48,52),(W-61,94),(W-48,85),(W-35,94),(W-48,52)],INK,1.5,'',PAPER)+
                   path([(W-48,52),(W-61,94),(W-48,85),(W-48,52)],INK,1,'',INK)+'</g>')
        x,y=31,H-29
        w=self.step*self.z
        out.append(f'<g id="scale" pointer-events="none">'+rect(14,H-78,max(w+40,178),64,PAPER,'opacity=".95"')+
                   text(x,y-14,str(self.step)+' 图面米',17,INK)+rect(x,y,w,6,PAPER,'stroke="#244e47" stroke-width="1"')+
                   rect(x,y,w/2,6,INK)+'</g>'+rect(0,0,W,H,'none','stroke="#abbcb2" stroke-width="2" pointer-events="none"')+'</svg>')
        return ''.join(out).replace('id="halo"/>','id="halo"></g>')

def maps(d):return [Sheet(d,v).draw() for v in VIEWS]
