"""District sheets share R33.3's projection. Local diagrams never use a city transform."""
import json,math
from r33_map import (Sheet,W,H,rect,path,text,dot,diamond,wrap,FAMILIES,
                     ROAD,WATER,DARK,INK,MUTED,RED,PAPER,GREEN,PURPLE,YN)
from r338_model import SRC

VIEWS=json.loads((SRC/'views.json').read_bytes())
COLORS={**FAMILIES,'市里馆舍':'#905816','山川与水工':WATER,'门桥与道路':DARK}
MARKET='w_dashi w_tongshang w_tiaoyin w_yangu w_cixiao w_huangnv w_heyang w_hougang w_tushan_yuchi w_shouqiu'
VILLAS='w_chongjue w_xuanzhong w_wangdianyu w_baima_xiyang w_baoguang w_fayun w_linhuaizhai w_rongjue w_dajue w_yongming w_yinian w_shouqiu'
SPRING='li_jianyang li_suimin li_chongyi v2_mingxuan v2_longhua v2_changmancang v2_yingluo v2_weichang'
EAST='li_dongan v2_zhuangyan li_huiwen v2_qintaishangjun li_jingyi v2_zhengshi li_zhaode'
SMALL='v2_pingdeng li_xiaojing li_xiaoyi li_zhihuo market_small v2_jingning li_jingning'
RITES='v3_jingming v3_datong v3_zhaofu v3_qintaigong_w v3_qintaigong_e'
NORTH='n_chanxu n_guangfeng n_ningxuan'
PICKS={
 'overview':'w_dashi w_shouqiu w_baima_xiyang w_rongjue w_chongjue li_jianyang li_chongyi li_huiwen market_small v2_jingning v3_jingming guan_jinling li_guizheng ic_hualin ic_jingle '+NORTH,
 'xiguo':MARKET+' '+VILLAS+' gate_changhe_west gate_chengming',
 'dashi':MARKET+' w_chongjue w_baima_xiyang',
 'estates':VILLAS+' gate_changhe_west w_cixiao w_tushan_yuchi',
 'dongguo':SPRING+' '+EAST+' '+SMALL,
 'jianchun':SPRING+' v2_zhuangyan li_dongan',
 'xiaoshi':SMALL+' '+EAST,
 'ritual':RITES,
 'luonan':RITES+' guan_jinling li_guizheng',
 'north':NORTH+' ic_hualin ic_xiyou_garden ic_diquan gate_chengming',
 'jinyong':'gate_chengming gate_changhe_west ic_yaoguang ic_xiyou_garden ic_lingyun_platform ic_jingyang_hill ic_hualin ic_tianyuan ic_xuanwu_pool ic_diquan ic_xihe ic_henge',
 'network':''}
CUSTOM={'w_tongshang':'通商、达货','w_yangu':'延酤、治觞','w_tiaoyin':'调音、乐律','w_cixiao':'慈孝、奉终',
 'w_heyang':'河阳县','w_linhuaizhai':'临淮王彧宅','w_xuanzhong':'城阳王徽宅','w_baima_xiyang':'白马寺','gate_changhe_west':'西城阊阖门',
 'n_ningxuan':'永平里 · 凝玄寺','v3_zhaofu':'高显宅 · 招福寺','guan_jinling':'四馆 · 道东','li_guizheng':'四里 · 道西',
 'v2_changmancang':'租场 · 常满仓旧址','ic_jingyang_hill':'景阳山待辨','v3_qintaigong_w':'秦太上公西寺','v3_qintaigong_e':'秦太上公东寺',
 'ic_xihe':'羲和','ic_henge':'姮娥','li_zhihuo':'殖货里','market_small':'小市'}
PLACES={'geo-changhe-palace-gate':'宫城阊阖门','geo-taiji-hall-reference':'太极殿','geo-jinyong-bing-reference':'金墉丙城',
 'geo-yongning-pagoda-reference':'永宁寺','geo-qianqiu-gate':'千秋门','geo-yunlong-gate':'云龙门'}
LABELS={
 'overview':'LR01 西明门道|LR02 西阳门道|LR07a 建春门道|LR09 青阳门道|LW02 长分沟|LW10 阳渠|S26-YONG-CROSS 永桥候选段|S26-LUO-NW 洛水|S26-YI-N 伊水北缘',
 'xiguo':'LR01 西明门道|LR02 西阳门道|LR03 城西阊阖门道|LW02 长分沟|LW04 千金渠标注区|S26-LABEL-B05 长分桥题签|D11 D11|D12 D12',
 'dashi':'LR01 西明门道|LW11e 西壕',
 'estates':'LR02 西阳门外御道|LR03 城西阊阖门道|LW11d 西壕',
 'dongguo':'LR07a 建春门道|LR08 东阳门道|LR09 青阳门道|LW10 阳渠|D22 D22|S26-LABEL-B03 七里桥题签',
 'jianchun':'LR07a 建春门外御道|LW09 阳渠西笔|LW10 阳渠东笔|LW12a 东壕|D01 D01|D02 D02|D23 D23|D24 D24|TX26-T22 石桥南道',
 'xiaoshi':'LR08 东阳门外御道|LR09 青阳门外御道|LW12b 东壕|D04 D04',
 'ritual':'S26-XUAN-APP 宣阳门外道|LR10 开阳门道|LR11 平昌门道|R26-O25-W-3 西组五笔|R26-O25-E-2 东组四笔|D14 D14|D15 桥北断口|S26-LUO-NE 洛水北岸',
 'luonan':'S26-XUAN-APP 宣阳门外道|S26-YONG-CROSS 永桥候选段|S26-SIYI-APP 桥南御道|D14 D14|D15 D15|D16 D16|S26-LUO-NW 洛水北岸|S26-LUO-SE 洛水南岸|S26-YI-N 伊水北缘',
 'north':'LR05a 大夏门道|LR06a 广莫门道|D09 D09|D10 D10|D20 D20|D21 D21|LW06 金墉城北水笔|LW08 北垣东侧水笔',
 'jinyong':'TX26-T23 金墉城前大道|LW06 北面水笔|LW07 北垣水笔|D05 D05|D09 D09|D10 D10|R05-P02 北横道',
 'network':'D13 D13|D17 D17|D14 D14|D09 D09|D10 D10|D20 D20|R03-P02 南横道|R02-P02 宫前横街|R04-P02 中横道|R01-P02 铜驼街'}
LEFT=set('w_baima_xiyang w_chongjue w_linhuaizhai w_fayun w_yangu w_xuanzhong w_dajue li_guizheng n_chanxu v2_mingxuan v2_zhuangyan v2_pingdeng v2_zhengshi v2_yingluo ic_xiyou_garden ic_henge v3_datong v3_qintaigong_w'.split())

class District(Sheet):
    def __init__(self,d,v):
        super().__init__(d,v)
        self.show.update(['places','gaps'])
        if self.id=='network':self.show.add('aux')
        if self.id in ('overview','estates','dashi'):self.show.discard('gaps')
        if self.id=='overview':self.show.discard('grid')
    def apply_names(self):
        # R33.3 draws the source geometry. Replace only its inner-city sign selection.
        v=self.id;cat=self.d['catalog'];s=self.d['segments']
        self.tags=[];self.g['places']=[];self.g['placenames']=[]
        self.marks=[self.px(p['geometry']['coordinates']) for p in self.d['features'].values() if p['layer']!='candidate' and p['geometry']['type']=='Point']
        gaps={q['id']:q for q in self.d['gaps']}
        def name(k,xy,label,color=INK,side=1,dy=-17,layer='names',size=20):
            self.nameat(k,xy,label,side*15,dy,size,color,layer)
        if 'gaps' in self.show:
            self.marks.extend(self.px(p) for q in gaps.values() for p in q['points'])
        for k,label in PLACES.items():
            if k in ('geo-qianqiu-gate','geo-yunlong-gate') and v!='jinyong':continue
            if v in ('ritual','luonan','jianchun','xiaoshi','network','dashi','estates','xiguo'):continue
            name(k,self.d['features'][k]['geometry']['coordinates'],label,INK,-1 if 'jinyong' in k or 'yongning' in k else 1)
        for q in self.d['gates']:
            if q['grade']!='图源参照' or v=='overview' and q['face']!='北':continue
            name(q['id'],cat[q['key']]['label_xy'],q['name'],INK,-1 if q['face']=='东' else 1,23)
        for k in dict.fromkeys(PICKS[v].split()):
            row=cat[k];p=row['label_xy'];assert p
            x,y=self.px(p)
            if not (7<x<W-7 and 7<y<H-7):continue
            phase=row['phase']
            col=COLORS.get(row['family'],DARK)
            t=CUSTOM.get(k,row['name'].split('〔')[0].split('（')[0])
            if phase=='年代未定':t+='﹡'
            self.marks.append((x,y))
            self.add('places',diamond(x,y,col,7),k)
            name(k,p,t,col,-1 if k in LEFT else 1,-13,'placenames',19 if v in ('overview','xiguo','dongguo') else 22)
        # Certain comparison strokes are a main subject here, shown once in the roads layer.
        for k,q in s.items():
            if (v=='ritual' and k.startswith('R26-O25')) or (v=='jianchun' and k.startswith(('TX26-T10','TX26-T22'))) or (v=='jinyong' and k=='TX26-T23'):
                pts=[self.px(p) for p in q['world']]
                self.add('road',path(pts,RED,3),k)
            if (v=='xiguo' and k=='S26-LABEL-B05' or v=='dongguo' and k=='S26-LABEL-B03'):
                self.add('road',dot(*self.px(q['world'][0]),PURPLE,6),k)
        for code in LABELS[v].split('|'):
            k,t=code.split(' ',1)
            col=RED
            if k in gaps:
                p=[sum(q)/2 for q in zip(*gaps[k]['points'])]
                if 'gaps' not in self.show:continue
            else:
                line=s[k]['world']
                pts=[p for p in line if 24<self.px(p)[0]<W-24 and 34<self.px(p)[1]<H-35]
                p=pts[len(pts)//2] if pts else [(a+b)/2 for a,b in zip(line[0],line[-1])]
                if v=='dashi' and k=='LR01':p=line[1]
                if v=='estates' and k=='LR02':p=line[2]
                if v=='jianchun' and k=='LR07a':p=line[1]
                if v=='overview' and k=='S26-LUO-NW':p=line[1]
                if v=='luonan' and k=='S26-LUO-SE':p=line[4]
                if v=='ritual' and k=='S26-XUAN-APP':p=line[0]
                if k=='S26-YONG-CROSS':p=line[1]
                col=WATER if s[k]['domain']=='water' else PURPLE if 'LABEL-' in k else ROAD
            name(k,p,t,col,-1 if k in ('LW02','D11','D12','D01','D15','D16','LR11','LW09','R26-O25-W-3','S26-XUAN-APP') else 1,20 if k in gaps else -18,'names',18 if k in gaps else 19)
        if v=='network':
            for hit in self.d['network']['contacts']:
                k=hit['id'];x,y=self.px(hit['point']);self.marks.append((x,y))
                self.add('gaps',dot(x,y,PURPLE,6.1,PAPER,2.4)+dot(x,y,PURPLE,1.6,PURPLE),k)
                if k in ('C001','C002','C004','C009','C012','C017','C021','C023'):name(k,hit['point'],k,PURPLE,-1,19,size=16)
        if v=='overview':
            for x,y,t in [(-3450,-1540,'西　郭'),(4620,-1560,'东　郭'),(1700,-6230,'洛　南'),(1070,2100,'北　郭'),(1130,-1780,'内　城')]:
                self.nameat('',(x,y),t,0,0,26,MUTED,'names',False)
        super().apply_names()

class Detail:
    def __init__(self,d,v):
        self.id,self.part,self.tab,self.name=v[:4]
        self.d=d;self.missing=[];self.body=[]
        getattr(self,self.id)()
    def add(self,a,key=''):
        self.body.append(wrap(key,a))
    def title(self,x,y,t):self.add(rect(x,y-23,6,25,RED)+text(x+19,y,t,25,INK,bold=True))
    def line(self,x,y,l=1120):self.add(path([(x,y),(x+l,y)],'#b6c7ba',1.4))
    def label(self,x,y,t,key='',col=INK,fs=21,anchor='start'):
        self.add(text(x,y,t,fs,col,anchor,True),key)
    def card(self,x,y,w,h,caption,key='',col=INK):
        self.add(rect(x,y,w,h,'#edf0e6','rx="4" stroke="#b7c6b6" stroke-width="1.3"')+text(x+w/2,y+h*.5+7,caption,21,col,'middle',True),key)
    def svg(self,web=False):
        return (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" width="{W}" height="{H}" data-view="{self.id}" role="img" aria-label="{self.name}">'
            +f'<title>{self.name}</title>'+rect(0,0,W,H,PAPER)+'<g id="pan">'+''.join(self.body)
            +'<g id="halo"></g></g>'+rect(0,0,W,H,'none','stroke="#aebeb4" pointer-events="none"')+'</svg>')
    def block(self):
        self.title(44,54,'坊内六街　/　仅取横纵间距')
        self.label(1150,53,'北向上　·　不与全城套合',col=MUTED,fs=19,anchor='end')
        self.line(42,81)
        for i,(x,k,label) in enumerate([(109,'F02','西次街'),(367,'F01','居中纵街'),(625,'F03','东次街')]):
            self.add(path([(x,173),(x,514)],ROAD,8 if i==1 else 4),k)
            self.label(x,137,label,k,ROAD,20,'middle')
        for y,k,t in [(225,'F05','北次街'),(345,'F04','居中横街'),(465,'F06','南次街')]:
            self.add(path([(66,y),(662,y)],ROAD,8 if k=='F04' else 4),k)
            self.label(686,y+7,t,k,ROAD)
        self.add(dot(367,345,RED,11,PAPER,3),'F01')
        for a,b in [(109,367),(367,625)]:
            self.add(path([(a,527),(a,542),(b,542),(b,527)],MUTED))
            self.label((a+b)/2,573,'约 86 米',col=MUTED,anchor='middle')
        for y in [225,345]:
            self.add(path([(190,y+6),(201,y+6),(201,y+114),(190,y+114)],MUTED))
            self.label(219,y+67,'约 40 米',col=MUTED,fs=19)
        self.title(836,176,'读图边界')
        for i,t in enumerate(['纵横线表示方向和间距。','线宽、街长只供辨识。','坊心到南口的距离未明。','两图间留白，未画接线。']):
            self.label(840,236+44*i,t,col=MUTED,fs=20)
        self.card(830,453,298,65,'查坊间道路　F07','F07',ROAD)
        self.line(42,613);self.title(44,668,'坊南口　/　大道北侧的缺口')
        self.add(path([(70,787),(318,787)],ROAD,6)+path([(418,787),(756,787)],ROAD,6)+path([(70,866),(756,866)],ROAD,6),'O02')
        self.add(path([(334,698),(334,772)],ROAD,4)+path([(402,698),(402,772)],ROAD,4),'F01')
        for x in (351,380):self.add(path([(x,706),(x,782)],DARK,2,'3 5'),'J26-BAIMA-SOUTH')
        self.add(dot(318,787,RED,6)+dot(418,787,RED,6),'G11')
        self.label(370,839,'西阳门外大道','O02',ROAD,23,'middle')
        self.label(450,745,'约 7.5 米缺口','G11',RED)
        self.add(path([(418,776),(440,741)],RED,1.5))
        self.label(830,740,'路口经发掘确认','X02',GREEN)
        self.label(830,790,'坊门位置据缺口等推测','G11',INK)
        self.label(830,841,'道南另有白马寺的记载','w_baima_xiyang',PURPLE,20)

    def bridges(self):
        self.title(42,52,'建春门道东段　/　原图分笔')
        self.label(1150,52,'黄图 4　·　上北下南　·　图框比例各异',col=MUTED,fs=18,anchor='end')
        def scene(tag,bx,by,width,height,x0,y0,scale):
            self.add(f'<defs><clipPath id="{tag}">{rect(bx,by,width,height,PAPER)}</clipPath></defs>')
            self.add(rect(bx,by,width,height,'#f3f3e9')+f'<g clip-path="url(#{tag})">')
            def pt(p):return bx+(p[0]-x0)*scale,by+(p[1]-y0)*scale
            markers=[]
            for k,q in self.d['local'].items():
                if k.startswith('R24-F'):continue
                xy=[pt(p) for p in q['raw']]
                if len(xy)==1:markers.append((k,xy[0]));continue
                wet=k.startswith('R24-W');early=k=='R24-WH24-01-2'
                self.add(path(xy,PURPLE if early else WATER if wet else ROAD,2.8 if wet else 2,'6 6' if early else ''),k)
            for k,p in markers:self.add(dot(*p,RED,5 if scale<2 else 7,PAPER,2.5),k)
            self.add('</g>');return pt
        top=scene('corridor',42,82,1116,290,42,0,1.22)
        for k,t in [('S26-H4-B01','建春门外石桥'),('S26-H4-B02','马市石桥'),('S26-H4-B03','七里桥')]:
            x,y=top(self.d['local'][k]['raw'][0])
            dx={'S26-H4-B01':0,'S26-H4-B02':102,'S26-H4-B03':-95}[k]
            self.add(path([(x,y-9),(x+dx,165)],RED,1.4),k)
            self.label(x+dx,151,t,k,RED,20,'middle')
        self.label(555,243,'建春门外御道','LR07a',ROAD)
        self.label(560,320,'东流阳渠','water_yangqu',WATER)
        self.label(990,159,'七里涧','JW26-QL',WATER)
        self.title(42,425,'西段　/　路口和桥')
        self.title(706,425,'东段　/　桥和涧口')
        west=scene('westDetail',42,450,636,338,85,122,3.5)
        east=scene('eastDetail',706,450,452,338,709,147,4.25)
        for pt,k,label,x,y in [(west,'S26-H4-B01','门外石桥',76,516),(west,'S26-H4-MKT-CROSS','桥北路口',475,526),
                       (west,'S26-H4-B02','马市石桥',475,763),(east,'S26-H4-B03','过御道',998,536),(east,'S26-H4-QILI-OUT','入阳渠',740,762)]:
            xx,yy=pt(self.d['local'][k]['raw'][0])
            self.add(path([(xx,yy),(x+18,y+6)],RED,1.25),k)
            self.label(x,y,label,k,RED,20)
        self.label(251,487,'建阳里','li_jianyang',GREEN,18)
        self.label(553,485,'绥民里','li_suimin',GREEN,18)
        self.label(330,765,'马市旧记','v2_horsemarket',DARK,19)
        self.line(42,816)
        for i,(t,col) in enumerate([('道路两缘',ROAD),('渠与涧',WATER),('东汉渠对读',PURPLE),('原图点符',RED)]):
            x=50+i*278
            self.add(dot(x+12,858,RED,6) if i==3 else path([(x,858),(x+32,858)],col,3,'6 5' if i==2 else ''))
            self.label(x+48,865,t,col=col,fs=20)

    def southkey(self):
        self.title(44,56,'礼制区　/　由西向东的相对次序')
        self.label(1152,55,'仅表关系　·　无比例',col=MUTED,fs=20,anchor='end')
        for i,(k,t) in enumerate([('v3_lingtai','灵台'),('O11','平昌方向'),('v3_mingtang','明堂'),('O10','开阳方向'),('v3_biyong','辟雍')]):
            self.card(44+i*226,96,204,72,t,k,ROAD if i%2 else INK)
        self.label(49,217,'灵台上另记砖浮图','v3_lingtai_stupa',MUTED,19)
        self.label(434,217,'明堂北曾设募征格','v3_muzheng',MUTED,19)
        self.label(831,217,'开阳道东有汉学堂旧址','v3_hanguozixue',MUTED,19)
        self.line(42,253);self.title(44,305,'桥南御道　/　两侧馆里对应')
        self.label(1150,301,'按名称对读　·　行序不表远近',col=MUTED,fs=19,anchor='end')
        for x,t in [(206,'道西 · 四里'),(588,'制度记载'),(980,'道东 · 四馆')]:self.label(x,364,t,col=GREEN,anchor='middle')
        for i,(k,t) in enumerate(zip('li_guizheng li_guide li_muhua li_muyi'.split(),'guan_jinling guan_yanran guan_fusang guan_yanzi'.split())):
            y=392+i*76
            self.card(44,y,325,59,self.d['catalog'][k]['name'],k)
            self.card(817,y,325,59,self.d['catalog'][t]['name'],t)
            self.add(path([(373,y+30),(430,y+30)],MUTED)+path([(760,y+30),(813,y+30)],MUTED))
            self.label(593,y+37,'三年以后再入里' if i<2 else '对应，期限未载',col=DARK if i<2 else MUTED,fs=21,anchor='middle')
        self.line(42,720);self.title(44,775,'洛水以南　/　两处市场分列')
        self.card(45,811,504,68,'四通市 · 又称永桥市','market_sitong',DARK)
        self.card(602,811,542,68,'鱼鳖市 · 归正里居民自立的巷市','market_fish',DARK)

    def fringe(self):
        self.title(42,56,'郭外寺名　/　随山川与关口分组')
        for i,(k,t,names) in enumerate([('mangshan','北邙','冯王寺、齐献武王寺（记名）'),('e_shiguan','京东石关','元领军寺、刘长秋寺'),
           ('r_songgao','嵩高一带','闲居、栖禅、嵩阳、道场，另记中顶、升道'),('r_guankou','京南关口','石窟寺、灵岩寺'),
           ('r_chanjian','京西瀍涧','白马寺、照乐寺')]):
            y=83+i*54
            self.card(45,y,190,46,t,k)
            self.label(274,y+31,names,k,MUTED)
        self.line(42,377)
        self.title(42,425,'现代地表　/　三条南北剖面')
        self.label(1150,426,'北 → 南　·　横轴为取样距离，纵轴为高程',col=MUTED,fs=19,anchor='end')
        for i,q in enumerate(self.d['terrain']['profiles']):
            col=(WATER,RED,GREEN)[i]
            self.label(110+i*331,482,'第 '+q['id'][3:]+' 列　约 '+str(round(q['points'][60]['lon'],2))+'° E',col=col,fs=18)
        for y in (100,150,200,250,300):
            r=792-(y-100)*1.2
            self.line(120,r,990);self.label(104,r+7,str(y)+' m',col=MUTED,fs=17,anchor='end')
        for km in (0,5,10,15,20,21.6):
            self.label(120+km*45,828,str(km),col=MUTED,fs=17,anchor='middle')
        self.label(1145,828,'km',col=MUTED,fs=17,anchor='middle')
        for q,col in zip(self.d['terrain']['profiles'],[WATER,RED,GREEN]):
            self.add(path([(120+p['km']*45,792-(p['height']-100)*1.2) for p in q['points']],col,3))
        self.label(48,884,'Copernicus GLO-30   /   EGM2008   ·   当代地表含植被与建筑，采样线未与古城配准。',col=MUTED,fs=18)

    def bounds(self):
        self.title(42,54,'宫城阊阖门　/　门道在主门基内')
        self.title(659,54,'永宁寺　/　地基与基座')
        for x,y,w,h,cx,cy,sc in [(42,92,562,454,503,-859,10),(655,92,500,454,138,-1595,3.85)]:
            self.add(rect(x,y,w,h,'#edf1e9'))
            def pt(p):return (x+w/2+(p[0]-cx)*sc,y+h/2+(cy-p[1])*sc)
            for a in self.d['areas']:
                k=a['id']
                if a['site']!=('阊阖门' if x==42 else '永宁寺塔'):continue
                color='#bad2c0' if k.endswith(('main-base','FOUNDATION')) else PAPER if 'passage' in k else '#d6a883'
                self.add(path([pt(p) for p in self.d['features'][k]['geometry']['coordinates'][0]],INK,2.5,'',color),k)
            self.add(path([(x+28,y+h-26),(x+28+sc*10,y+h-26)],INK,5))
            self.label(x+40+sc*10,y+h-20,'10 图面米',col=MUTED,fs=17)
        self.label(316,188,'主门基','r11-changhe-gate-main-base',GREEN,22,'middle')
        for i,t in enumerate(['西','中','东']):
            self.label([178,315,438][i],405,t+'门道','r11-changhe-gate-passage-'+['west','central','east'][i],INK,20,'middle')
        self.label(902,185,'地下基础','r11-yongning-YN11-TOWER-FOUNDATION',GREEN,22,'middle')
        self.label(903,325,'塔基座','r11-yongning-YN11-TOWER-PLINTH',DARK,22,'middle')
        self.line(42,584)
        self.title(44,634,'平面图示面积　/　图面平方米')
        for i,a in enumerate([self.d['areas'][j] for j in (0,2,4,5,8,9,14,15)]):
            x=47+i//4*580;y=692+(i%4)*55
            name=a['name'].replace('太极殿遗址约100×60米尺度片','太极殿尺度片').replace('二号宫门约44.5×24米尺度片','二号宫门尺度片')
            self.label(x,y,name,a['id'],INK,20)
            self.label(x+505,y,f'{a["area"]:,.2f}',a['id'],RED,21,'end')
    def phases(self):
        self.title(42,55,'七处宅第　/　先后身份分开')
        self.label(1146,55,'516—528 年河阴之变前',col=MUTED,fs=19,anchor='end')
        for x,t in [(57,'所在篇区'),(245,'本期读法'),(550,'后出寺名'),(769,'时间依据与限制')]:self.label(x,122,t,col=GREEN)
        rows=[('ic_jianzhong','刘腾旧宅','建中寺','530 或 531 年均在本期以后'),
              ('v2_jianzhong','杨氏宅','建中寺','普泰中杨氏遇害后改寺'),
              ('v2_guijue','刘胡兄弟宅','归觉寺','河阴以后改寺'),
              ('v3_gaoyang','高阳王雍宅','高阳王寺','遇害年不充作建成时间'),
              ('w_xuanzhong','城阳王徽宅','宣忠寺','529 年事后舍宅'),
              ('w_zhuixian','东平王略宅','追先寺','河阴后由嗣王舍宅'),
              ('w_hejian','河间王琛宅','河间寺','据段落推定，确年未明')]
        for i,(k,t,later,u) in enumerate(rows):
            y=178+i*76
            if not i%2:self.add(rect(40,y-41,1110,68,'#eaf0e7'))
            for x,txt,col in [(57,self.d['catalog'][k]['region'],MUTED),(245,t,PURPLE),(550,later,RED),(769,u,INK)]:
                self.label(x,y,txt,k,col,21 if x<700 else 19)
        self.line(42,693);self.title(44,749,'目录分期　/　共 339 条')
        for i,(k,count) in enumerate(self.d['summary']['phase'].items()):
            x=48+(i%4)*277;y=809+(i//4)*61
            self.label(x,y,k,col=MUTED,fs=20)
            self.label(x+230,y,str(count),col=INK,fs=24,anchor='end')

def charts(d):
    return [District(d,v).draw() if v[6] else Detail(d,v) for v in VIEWS]
