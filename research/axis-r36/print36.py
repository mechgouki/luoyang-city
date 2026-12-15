"""R36.1 + R36.2, nine-page Chinese atlas with searchable text and live links.

Run next to axis.jpg, before.jpg, street.jpg, register.json, audit.jpg,
audit.json and the adjacent light-r356 directory. Use --new to supply an
external copy of the complete 3960 x 5280 plate, and --old-street to supply a
756 x 2570 R35.6 street crop. Requires Python 3.11+, WeasyPrint 69+,
PyMuPDF 1.26+, ImageMagick 7, Noto Serif CJK SC and Noto Sans CJK SC.

All crops are specified on the R35.6 15360 x 8640 grid, left and top inclusive.
The two views use identical ground windows. Only layout crops and print
resampling are performed. Locator outlines and count marks are PDF vectors.
"""
from __future__ import annotations
import argparse
from dataclasses import dataclass
from hashlib import sha256
from html import escape
import json
import math
from pathlib import Path
import statistics
import subprocess
import tempfile
from urllib.parse import quote
import unicodedata

import fitz
from weasyprint import HTML


HERE = Path(__file__).resolve().parent
SITE = 'https://mechgouki.github.io/luoyang-city/axis-r36/'
DATA = 'https://mechgouki.github.io/luoyang-city/light-r356/geometry/anchors.json'
HALL = 'geo-taiji-hall-reference'
GATE = 'geo-changhe-palace-gate'
FRAME = (6830, 2440, 1650, 2200)
STREET = (7260, 4510, 756, 2570)
# Ratios compare each inter-row mean absolute grey difference against the
# median for its 80 neighbouring rows. Original measurements use the complete
# master, before any crop JPEG compression. See the accompanying study.html.
SEAMS = ((7645,5037,7550,7765,3.04),(7610,6424,7550,7685,3.73))
DIM = (3960, 5280)
SCALE = DIM[0]/FRAME[2]
PAPER = '#faf7f0'
GREEN, INK, SOFT, RED = '#103831', '#123933', '#52655f', '#974628'
GOLD, LINE = '#e4c59b', '#bfc6ba'
GROUPS = {'本轮精绘':RED, '保留疑问':'#244f74','后续处理':GREEN}
# Four typesetting units to a millimetre, with the PDF sheet exactly A3.
W, H, U = 1680, 1188, 72/(25.4*4)
M = 64
CONTENT = W-2*M
COVER = (789, 0, 891, 1188)
MAP = (80, 177, 1520, 855)
LOC = (1514, 31, 102, 136)
LEFT_PIC, RIGHT_PIC = (64, 234, 750, 500), (866, 234, 750, 500)
RULER_PIC = (64, 190, 670, 871)
RULER_CROP = (7310, 2735, 750, 975)
MAX_BYTES = 3_800_000


@dataclass(frozen=True)
class Plate:
    tag: str
    title: str
    dek: str
    crop: tuple[int,int,int,int]
    read: str
    caption: str
    limit: str
    caveat: str
    notes: str


PLATES = (
    Plate('hall', '太极殿与东西堂', '沿南庭向北看，先辨三殿的主次，再看两侧的通道。',
          (7375, 2780, 660, 440),
          '从左右两陛看三殿',
          '居中的是太极殿，左为西堂，右为东堂。顺着正殿南面的两道台阶向上看，主殿的檐口比两堂宽得多。再看右图的殿后和两翼，廊庑把大庭和侧院分开。',
          '东堂与正殿隔多远',
          '主殿台基北边宽 102.3 米，东堂台基宽 47.9 米，两台相隔约 13 米。按平行矩形估算，两台中心横向相距约 88 米。底图试排约 101 米，差值待核。西堂位置按对称关系推定。',
          '考古资料见第 9 页第 1、2 条'),
    Plate('gate', '阊阖门与双阙', '宫前横街东西贯通。由此北入，先过双阙，再到正门。',
          (7395, 3345, 585, 390),
          '门与阙分前后',
          '下方是宫前横街。两座阙台夹住入宫的道路，正门退在其后。从门道向北看，二号门、三号门依次横在通往太极殿的路上。右图把两重门与两侧廊庑连起来。',
          '从地面遗迹辨认门道',
          '阊阖门台基东西长 44.5 米，南北宽 24.4 米。两道隔墙分出三条通道。门前两座阙台各约 29 米见方，平面呈曲尺形。每侧一母二子，阙楼高度与屋顶接法仍属推绘。',
          '殿门距离见第 8 页　·　考古资料见第 9 页第 2、3 条'),
    Plate('road', '铜驼街与寺东里坊', '沿御道向北看，永宁寺在西侧。寺墙与路缘之间还有一片街坊。',
          (6875, 3800, 1260, 840),
          '御道南段的两处断影',
          '旧图相隔约 1386.5 像素的两段街面重复出现同一组行人与树影。按路宽对齐取样，局部灰度相关系数从 0.9819 降至 {correlation:.4f}。',
          '打开御道南段长图',
          '三角标出断影处。下方比值越接近 1，说明两行之间的明暗变化越接近周边。',
          '《洛阳伽蓝记》记寺东有太尉府。图上宅院依场景补绘，未逐户定址。见第 9 页第 4、5 条。'),
    Plate('tower', '永宁寺九层木塔', '在右图自下而上数九道瓦檐。顶上的金盘和塔刹另计。',
          (6830, 4005, 765, 510),
          '九层怎样辨认',
          '从寺院南门向北看，台基之上第一层楼身托起第一道瓦檐。往上逐层收窄，檐影与柱窗相间。数到最上一道瓦檐即为九层。塔后还有佛殿，受塔身遮挡。',
          '塔基可考，层高待定',
          '包石台基边长约 38.2 米。初层五圈共见 124 处柱础及础痕，内三圈包在土坯塔心内。上层柱网、斗栱和收分按方案推绘。为便于辨檐，图中加高了塔身，不能据此量高。',
          '关于木塔层数、高度与柱网，见第 9 页第 4 至 7 条'),
)


SOURCES = (
    ('《汉魏洛阳城太极殿遗址发掘获重要成果》', '吉林大学边疆考古研究中心　·　发掘报道',
     '查主殿台基北边、东堂台基尺寸及殿堂之间的通道。两座台基的宽度不等于屋檐跨度。',
     'https://bjkg.jlu.edu.cn/info/1048/1613.htm'),
    ('《汉魏洛阳故城居中宫城制度考》', '钱国祥　·　全国哲学社会科学工作办公室',
     '查宫城正门、两侧阙台和殿堂的布局。柱础能约束下部柱列，门楼与阙楼上部另据文献推绘。',
     'https://www.nopss.gov.cn/n1/2018/0704/c373410-30125781.html'),
    ('《汉魏洛阳城宫城太极殿遗址》', '洛阳市考古研究院　·　遗址介绍',
     '核对殿门相距约 460 米的表述。原文未列用于量距的两个具体点位，详见第 8 页。',
     'https://www.lykgyjy.cn/xueshu/739.html'),
    ('《洛阳伽蓝记》卷一', '杨衒之　·　城内永宁寺条',
     '查御道西的寺院、九层木塔与塔北佛殿。书中分记塔身九十丈和刹十丈，不能直接按此确定塔高。',
     'https://zh.wikisource.org/wiki/洛陽伽藍記/卷一'),
    ('《水经注》卷十六', '郦道元　·　穀水条',
     '查铜驼街水道及寺址。书中记金露盘下至地面为四十九丈，量取的上端没有包括整座塔刹。',
     'https://zh.wikisource.org/wiki/Page:Sibu_Congkan0294-酈道元-水經注-12-06.djvu/37'),
    ('《魏书》卷一一四', '魏收　·　释老志',
     '同记九级，塔高作四十余丈。三种记载的叙述和量取部位不同，本图只据共同记载定层数。',
     'https://zh.wikisource.org/wiki/魏書/卷114'),
    ('《北朝佛寺木塔的比较研究》', '钱国祥　·　第三节，网络转载',
     '查永宁寺的包石台基、踏道、五圈柱础与土坯塔心。遗址不足以证明有贯穿九层的独柱。',
     'https://www.sohu.com/a/198920371_199807'),
    ('北魏洛阳全景底图', '本项目　·　R35.6 地面参照点表',
     '查坐标系、图上像素与两处图符中心的米制坐标。历次图版沿用的定位点不代表新测成果。',
     DATA),
)


def street_measurements(path):
    """Repeat the R36.1 test on the delivered street JPEG, before print scaling."""
    plane=subprocess.check_output(['magick',str(path),'-depth','8','-colorspace','gray','gray:-'])
    x0,y0,width,height=STREET
    assert len(plane)==width*height

    def sample(x,y):
        i,j=int(x),int(y)
        u,v=x-i,y-j
        k=(j-y0)*width+i-x0
        a=(1-u)*plane[k]+u*plane[k+1]
        b=(1-u)*plane[k+width]+u*plane[k+width+1]
        return (1-v)*a+v*b

    def segment(offset):
        data=[]
        for row in range(4780,5020):
            y=row+offset
            x=7664.32-(y-4311.36)*.026
            t=max(0,min(1,(6390-y)/1640))
            half=53+36*t*t*(3-2*t)
            data.extend(sample(x+half*i/60,y) for i in range(-33,34))
        return data

    def jump(y,left,right):
        base=(y-y0)*width-x0
        return statistics.mean(abs(plane[base+i]-plane[base+i-width]) for i in range(left,right))

    ratios=[]
    for _,row,left,right,_ in SEAMS:
        adjacent=statistics.median(jump(y,left,right) for y in range(row-40,row+41) if y!=row)
        ratios.append(jump(row,left,right)/adjacent)
    return statistics.correlation(segment(0),segment(1130/.815)),ratios


def unit(s):
    return sum(1 if unicodedata.east_asian_width(c) in 'FW' else .56 for c in s)


def box(x,y,w,content,style=''):
    return (f'<div style="position:absolute;left:{x}px;top:{y}px;width:{w}px;'
            f'{style}">{content}</div>')


def txt(x,y,w,s,size=24,c=INK,face='',align='left',lh=1.45,extra=''):
    bold = 'font-weight:700;' if face in ('h','b','n') else ''
    family = {'h':'Noto Serif CJK SC','n':'DejaVu Sans'}.get(face,'Noto Sans CJK SC')
    return box(x,y,w,escape(s),f"font-family:'{family}';font-size:{size}px;{bold}"
               f'color:{c};line-height:{lh};text-align:{align};{extra}')


def bar(x,y,w,color=LINE,h=1):
    return box(x,y,w,'',f'height:{h}px;background:{color}')


def svg(rect, content):
    x,y,w,h=rect
    return box(x,y,w,f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}" '
               f'height="{h}" viewBox="0 0 {w} {h}">{content}</svg>',
               f'height:{h}px;line-height:0')


def locator(crop):
    x,y,w,h=crop
    u=LOC[2]/FRAME[2]
    lx,ly=(x-FRAME[0])*u,(y-FRAME[1])*u
    shape = f'x="{lx:.3f}" y="{ly:.3f}" width="{w*u:.3f}" height="{h*u:.3f}"'
    return svg(LOC,f'<path d="M0 0H102V136H0Z M{lx} {ly}h{w*u}v{h*u}h{-w*u}Z" '
               f'fill-rule="evenodd" fill="#092821" fill-opacity=".50"/>'
               f'<rect {shape} fill="none" stroke="#592514" stroke-width="4.5"/>'
               f'<rect {shape} fill="none" stroke="#fff0bf" stroke-width="2.7"/>')


def counts(rect,crop,marks):
    """Use separate, evenly spaced labels for the near-touching upper roofs."""
    unit_x=rect[2]/(crop[2]*SCALE)
    unit_y=rect[3]/(crop[3]*SCALE)
    x0,y0=(crop[0]-FRAME[0])*SCALE,(crop[1]-FRAME[1])*SCALE
    pts=[((x-x0)*unit_x,(y-y0)*unit_y) for x,y in marks]
    assert len(pts)==9 and all(pts[i][1]>pts[i+1][1] for i in range(8))
    assert all(0<x<rect[2] and 0<y<rect[3] for x,y in pts)
    x1=pts[0][0]-144
    mid=(pts[0][1]+pts[8][1])/2
    shapes=[]
    for i,(x,y) in enumerate(pts):
        cy=mid+36*(4-i)
        end=x
        path=f'M{x1} {cy}L{x-49} {y}H{end}'
        shapes.append(f'<path d="{path}" fill="none" stroke="#113630" stroke-width="4" />'
                      f'<path d="{path}" fill="none" stroke="#fae4b9" stroke-width="1.7"/>'
                      f'<circle cx="{end}" cy="{y}" r="3.2" fill="#fff4d5" stroke="#113630"/>'
                      f'<circle cx="{x1}" cy="{cy}" r="13.5" fill="#113630" stroke="#fff4d5" stroke-width="1.7"/>'
                      f'<text x="{x1}" y="{cy+6.3}" text-anchor="middle" font-family="DejaVu Sans" '
                      f'fill="#fff4d5" font-size="17.5" font-weight="bold">{i+1}</text>')
    return svg(rect,''.join(shapes))


def dist_marks(anchors):
    x,y,w,h=RULER_CROP
    def proj(id):
        xx,yy=anchors[id]['pixel']
        return ((xx-x)*RULER_PIC[2]/w,(yy-y)*RULER_PIC[3]/h)
    a,b=proj(HALL),proj(GATE)
    shapes=[f'<path d="M{a[0]} {a[1]}L{b[0]} {b[1]}" stroke-dasharray="9 7" stroke-width="2.5" stroke="#fff5cd"/>']
    for (cx,cy),lab in zip((a,b),('太极殿参照点','阊阖门参照点')):
        shapes.append(f'<path d="M201 {cy}H{cx}" stroke-width="4" stroke="#173831"/>'
                      f'<path d="M201 {cy}H{cx}" stroke-width="2" stroke="#fff5cd"/>'
                      f'<circle cx="{cx}" cy="{cy}" r="8.5" fill="#9b381f" stroke="#fff5cd" stroke-width="3"/>'
                      f'<rect x="32" y="{cy-25}" width="184" height="50" fill="#123933"/>'
                      f'<text x="124" y="{cy+8}" text-anchor="middle" fill="#fff5cd" '
                      f'font-size="23" font-family="Noto Sans CJK SC">{lab}</text>')
    return svg(RULER_PIC,''.join(shapes))


class Atlas:
    def __init__(self,street):
        self.correlation,self.ratios=street_measurements(street)
        self.pages=[]
        self.titles=[]
        self.images=[]
        self.links=[]

    def page(self,title):
        self.titles.append(title)
        self.pages.append([])

    def add(self,*strings):
        self.pages[-1].extend(strings)

    def link(self,rect,target):
        self.links.append((len(self.pages)-1,rect,target))

    def image(self,rect,key):
        self.images.append((len(self.pages)-1,rect,key))

    def head(self,chapter,title,subtitle='',short=False):
        edge=1475 if short else W-M
        self.add(txt(M,32,520,'北 魏 洛 阳     /     宫 城 与 御 道',19,SOFT,'b'),
                 txt(715,32,edge-715,chapter,19,RED,'b','right'),
                 bar(M,74,edge-M,GREEN,1.65),
                 txt(M,84,850,title,49,INK,'h'))
        if subtitle:
            self.add(txt(680,108,edge-680,subtitle,21,SOFT,'','right'))

    def foot(self,label,url,notes):
        n=len(self.pages)
        self.add(bar(M,1100,CONTENT,GREEN,1.5),
                 txt(M,1117,62,f'{n:02d}',23,INK,'n'),
                 txt(127,1116,145,'回目录',21,RED,'b'),
                 txt(270,1118,1045,notes,20,SOFT),
                 txt(1260,1116,356,label+'  ↗',21,RED,'b','right'))
        self.link((M,1110,161,47),1)
        self.link((1285,1110,330,47),url)

    def cover(self):
        self.page('宫城与御道')
        self.image(COVER,'cover')
        self.link(COVER,SITE)
        gate=('<path fill="#e4c59b" d="M0 0H54V54H0Z"/>'
              '<path d="M6 42H48M10 42V24H44V42M19 42V29H35V42M7 20H47L39 16L35 9H19L15 16Z" '
              'fill="none" stroke="#103831" stroke-linejoin="round" stroke-width="2"/>')
        self.add(svg((68,68,54,54),gate),
                 txt(147,75,470,'北 魏 洛 阳    ·    复 原 图 录',24,GOLD,'b'),
                 bar(66,167,655,'#648477'),
                 txt(67,229,665,'宫城与御道',104,PAPER,'h'),
                 txt(72,397,675,'全城审图  R36.1    /    中轴精绘  R36.2',28,GOLD,'b'),
                 txt(70,515,610,'由城南向北望，御道西侧的木塔高出寺墙。越过横街和双阙，顺着三重宫门望去，太极殿居中，两堂分列东西。',28,PAPER,lh=1.8),
                 txt(71,708,640,'公元 516 年至 528 年河阴之变前　·　初秋设景',22,GOLD))
        for i,(start,label) in enumerate(((2,'全城问题图与分项记录'),(4,'太极殿、阊阖门、铜驼街与永宁寺'),(8,'殿门距离与史料索引'))):
            y=809+i*74
            self.add(bar(68,y,650,'#648477'),
                     txt(70,y+20,160,('02 – 03','04 – 07','08 – 09')[i],22,GOLD,'n'),
                     txt(245,y+16,485,label,24,PAPER))
            self.link((68,y+1,650,73),start)
        self.add(bar(68,1031,650,'#648477'),
                 txt(69,1082,580,'在线放大中轴全图  ↗',23,GOLD,'b'))
        self.link((68,1074,330,60),SITE)

    def overview(self,items):
        self.page('全城问题图')
        self.head('R36.1     /     全城审图','全城问题图',
                  f'由南望北，左西右东。全图共 {len(items)} 处编号，逐项记录见第 3 页。')
        self.image(MAP,'audit')
        self.link(MAP,SITE+'#audit')
        for i,(group,color) in enumerate(GROUPS.items()):
            n=sum(r['group']==group for r in items)
            self.add(txt(80+i*220,1046,216,f'{group}  {n} 处',21,color,'b'))
        self.add(txt(1070,1046,530,'查看分项记录　03  →',21,RED,'b','right'))
        self.link((1180,1037,430,56),3)
        self.foot('放大全城问题图',SITE+'#audit','底图沿用 R35.6 初秋全景。编号指向需要核对的部位，地物边界请结合文字判断。')

    def checklist(self,items):
        self.page('分项记录')
        self.head('R36.1     /     全城审图','分项记录','编号与第 2 页相同。点选有页码的条目，可跳转到相应图版。')
        self.add(bar(M,175,CONTENT,GREEN,51))
        for x,w,t in ((80,66,'号'),(150,215,'部位'),(367,68,'级别'),(450,510,'图中所见与待核问题'),(983,410,'本轮处理'),(1444,167,'进度')):
            self.add(txt(x,184,w,t,20,PAPER,'b'))
        stride=838/len(items)
        indices={p.tag:i+4 for i,p in enumerate(PLATES)}
        for i,r in enumerate(items):
            y=226+i*stride
            if i%2==0:
                self.add(bar(M,y,CONTENT,'#f0efe5',stride))
            pg=6 if r['id']=='06' else indices.get(r.get('view'))
            group=r['group']
            if pg:
                self.link((M,y,CONTENT,stride),pg)
            for x,w,key,bold in ((80,60,'id',True),(150,208,'title',True),(377,68,'grade',False),(450,518,'finding',False),(983,448,'action',False),(1444,164,'group',True)):
                v=str(r[key])
                if key=='group' and pg:
                    v+=f'   {pg:02d}'
                size=min(20.5,(w-6)/max(1,unit(v)))
                lines=1
                if size < 17 and key in ('action','finding'):
                    size=min(18.5,(w-12)*1.90/unit(v))
                    lines=2
                assert size>15, (v,size)
                c=GROUPS[group] if key in ('group','id') else INK
                self.add(txt(x,y+(stride-size*1.27*lines)/2-1,w,v,size,c,'b' if bold else '',lh=1.27))
        self.add(bar(M,1064,CONTENT,LINE))
        self.foot('查阅完整清单',SITE+'audit.json','A 可回查原图　　B 据尺寸或邻接关系试排　　C 方案待核　　D 匿名建筑与景观补绘')

    def compare(self,i,p,marks):
        self.page(p.title)
        self.head(f'R36.2     /     中轴精绘     {i+1:02d}',p.title,p.dek,True)
        self.image(LOC,'cover')
        self.link(LOC,1)
        self.add(locator(p.crop))
        for j,(rect,label,edition) in enumerate(((LEFT_PIC,'初秋全景局部','R35.6'),(RIGHT_PIC,'中轴精绘','R36.2'))):
            x=rect[0]
            self.image(rect,f'{p.tag}{j}')
            self.link(rect,SITE+'#'+p.tag)
            self.add(bar(x,189,5,RED if j else SOFT,30),
                     txt(x+20,185,705,edition+'    /    '+label,23,RED if j else SOFT,'b'))
        if p.tag=='tower':
            self.add(counts(RIGHT_PIC,p.crop,marks))
        if p.tag=='road':
            self.south(p)
        else:
            for x,heading,body in ((M,p.read,p.caption),(866,p.limit,p.caveat)):
                self.add(txt(x,779,744,heading,32,INK,'h'),
                         txt(x,852,734,body,25,INK,lh=1.72))
        self.foot('在线对照新旧两版',SITE+'#'+p.tag,p.notes)
        self.link((270,1110,947,46),8 if p.tag=='gate' else 9)

    def south(self,p):
        for i,(_,row,_,_,before) in enumerate(SEAMS):
            x=M+i*510
            self.add(txt(x,760,461,f'原图第 {row} 行',24,INK,'b'),
                     txt(x,766,460,'左旧　/　右新',18,SOFT,'','right'),
                     txt(x,1047,460,'行差与邻域中位数之比',19,SOFT),
                     txt(x,1045,460,f'{before:.2f}  →  {self.ratios[i]:.2f}',21,RED,'b','right'))
            for j in (0,1):
                rect=(x+j*239,812,220,220)
                self.image(rect,f'street{i}{j}')
                self.add(svg(rect,'<path d="M0 103L12 110L0 117 M220 103L208 110L220 117" '
                                  'fill="#fbefba" stroke="#163730" stroke-width="1.5"/>'))
                self.link(rect,SITE+'street.jpg')
        self.add(txt(1086,753,530,p.read,29,INK,'h'),
                 txt(1086,810,530,p.caption.format(correlation=self.correlation),22,INK,lh=1.55),
                 txt(1086,936,530,p.caveat,21,SOFT,lh=1.56),
                 txt(1086,1040,516,p.limit+'  ↗',21,RED,'b'))
        self.link((1086,1028,510,58),SITE+'street.jpg')

    def distance(self,anchors):
        self.page('太极殿到阊阖门有多远')
        self.head('考证     /     量距起讫点','太极殿到阊阖门有多远？','左图标出项目取点。距离由平面坐标计算，不能沿鸟瞰图量取。')
        self.image(RULER_PIC,'distance')
        self.link(RULER_PIC,SITE+'#gate')
        self.add(dist_marks(anchors))
        e,n=anchors[HALL]['world']
        e2,n2=anchors[GATE]['world']
        dx,dy=abs(e-e2),abs(n-n2)
        d=math.hypot(dx,dy)
        assert 573.8<d<574
        for x,label,num,col in ((806,'项目底图两点直线距离',f'约 {d:.0f} 米',GREEN),(1232,'考古研究院遗址介绍','约 460 米',RED)):
            self.add(bar(x,190,385,col,4),
                     txt(x,215,385,label,23,col,'b'),
                     txt(x,267,385,num,58,col,'h'))
        parts=(
            ('两处图符的中心相距约 574 米',
             f'从阊阖门图符中心至太极殿图符中心，向东 {dx:.2f} 米、向北 {dy:.2f} 米，直线距离 {d:.2f} 米。洛阳市考古研究院介绍的约 460 米，未说明两端取台基中心、边缘还是其他位置。'),
            ('三段门距相加也要核对端点',
             '钱国祥的考察报告列出阊阖门至二号门、三号门、太极殿的三段距离，分别为 95 米、约 80 米和约 300 米，合约 475 米。报告另有五百余米的概述，各段量取的端点仍待核对。'),
            ('改从台基内缘量起，差距仍在',
             '假设两点都在台基中心。按门基进深 24.4 米、殿基进深约 59 至 61 米试算，两端各扣一半，净距约 531 至 532 米，仍解释不了约 460 米的记录。本轮保留原图两处参照点。'))
        for i,(t,s) in enumerate(parts):
            y=416+i*220
            self.add(bar(806,y-20,810),txt(806,y,806,t,30,INK,'h'),
                     txt(806,y+59,808,s,23,INK,lh=1.64))
        self.foot('查阅底图坐标',DATA,'钱国祥《汉魏洛阳城宫城的考察新发现与布局研究》第 13 至 15 页  ↗')
        self.link((270,1110,947,45),'https://iwate-u.repo.nii.ac.jp/record/14433/files/arhs-v5p1-22.pdf#page=14')
        self.link((1232,190,385,176),SOURCES[2][-1])
        self.link((806,190,385,176),DATA)

    def sources(self):
        self.page('史料与复原界限')
        self.head('考证     /     史料索引','史料与复原界限','选取任一条目可打开原文或资料页。古籍与遗迹分别核读。')
        for i,(title,source,body,url) in enumerate(SOURCES):
            x=866 if i>=4 else M
            y=187+225*(i%4)
            self.add(bar(x,y,750,LINE,1.5),
                     txt(x,y+17,62,f'{i+1:02d}',21,RED,'n'),
                     txt(x+68,y+11,633,title,28,INK,'h'),
                     txt(x+705,y+12,42,'↗',25,RED,'b','right'),
                     txt(x+68,y+65,668,source,20,RED),
                     txt(x+68,y+110,666,body,22,INK,lh=1.58))
            self.link((x,y+2,750,220),url)
        self.foot('查阅复原依据',SITE+'study.html','取景年代涵盖多年的建筑与文献记录。画面合并呈现这一时期的城市面貌。')

    def typeset(self):
        body=''.join('<section>'+''.join(p)+'</section>' for p in self.pages)
        source=f"""<!doctype html><html lang="zh-Hans"><head><meta charset="utf-8"><style>
        @page {{size:{W}px {H}px;margin:0}}
        body,html {{margin:0;padding:0}}
        section {{position:relative;width:{W}px;height:{H}px;break-after:page}}
        section:last-child {{break-after:auto}}
        div {{padding:0;margin:0;line-break:strict}}
        </style></head><body>{body}</body></html>"""
        return HTML(string=source,media_type='print').write_pdf(zoom=U/.75)

    def render(self,base,files):
        doc=fitz.open(stream=base,filetype='pdf')
        assert len(doc)==len(self.pages)==9
        def rect(r):
            x,y,w,h=r
            return fitz.Rect(x*U,y*U,(x+w)*U,(y+h)*U)
        cache={}
        for i,r,key in self.images:
            page=doc[i]
            args=dict(xref=cache[key]) if key in cache else dict(filename=str(files[key]))
            cache[key]=page.insert_image(rect(r),overlay=False,keep_proportion=False,**args)
        for i,page in enumerate(doc):
            color=GREEN if i==0 else PAPER
            rgb=tuple(int(color[k:k+2],16)/255 for k in (1,3,5))
            page.draw_rect(page.rect,fill=rgb,color=None,overlay=False)
        for i,r,url in self.links:
            if isinstance(url,int):
                link={'kind':fitz.LINK_GOTO,'page':url-1,'to':fitz.Point(0,0)}
            else:
                link={'kind':fitz.LINK_URI,'uri':quote(url,safe=':/?=&%#.-_')}
            link['from']=rect(r)
            doc[i].insert_link(link)
        doc.set_toc([[1,t,i+1] for i,t in enumerate(self.titles)])
        doc.set_metadata({'title':'北魏洛阳 · 宫城与御道','author':'北魏洛阳复原项目',
                          'subject':'R36.1 全城审图与 R36.2 中轴精绘'})
        result=doc.tobytes(garbage=4,deflate=True,use_objstms=1)
        doc.close()
        return result


def dimensions(src):
    return tuple(map(int,subprocess.check_output(
        ['magick','identify','-ping','-format','%w %h',str(src)],text=True).split()))


def crop_rect(crop,scale,frame):
    x,y,w,h=crop
    u,v=round((x-frame[0])*scale),round((y-frame[1])*scale)
    r,b=round((x+w-frame[0])*scale),round((y+h-frame[1])*scale)
    assert 0<=u<r<=frame[2]*scale and 0<=v<b<=frame[3]*scale
    return f'{r-u}x{b-v}+{u}+{v}'


def images(args,work,quality):
    files={}
    def save(key,src,width,offset=0,crop=None,scale=SCALE,frame=FRAME):
        path=work/f'{key}.jpg'
        cmd=['magick','-limit','thread','2',str(src)]
        if crop:
            cmd+=['-crop',crop_rect(crop,scale,frame),'+repage']
        cmd+=['-resize',f'{width}x>','-strip','-sampling-factor','4:2:0',
              '-quality',str(quality+offset),str(path)]
        subprocess.run(cmd,check=True)
        files[key]=path
    save('cover',args.new,1350)
    save('audit',args.map,2304,3)
    save('distance',args.new,765,-3,RULER_CROP)
    for p in PLATES:
        save(p.tag+'0',args.old,900,1,p.crop,1)
        save(p.tag+'1',args.new,1170,1,p.crop)
    for i,(x,row,*_) in enumerate(SEAMS):
        for j,src in enumerate((args.old_street,args.street)):
            save(f'street{i}{j}',src,220,7,(x-110,row-110,220,220),1,STREET)
    return files


def read(path):
    return json.loads(path.read_text(encoding='utf-8'))


def check(pdf):
    doc=fitz.open(stream=pdf,filetype='pdf')
    assert len(doc)==len(doc.get_toc())==9
    assert [len(p.get_image_info()) for p in doc]==[1,1,0,3,3,7,3,1,0]
    embedded=set()
    for i,page in enumerate(doc):
        assert math.isclose(page.rect.width,420*72/25.4,abs_tol=.01)
        assert math.isclose(page.rect.height,297*72/25.4,abs_tol=.01)
        words=page.get_text()
        assert len(words)>110 and '\ufffd' not in words and page.get_links()
        for block in page.get_text('blocks'):
            assert page.rect.contains(fitz.Rect(block[:4])), (i,block)
        for ref,*_ in page.get_fonts():
            if ref not in embedded:
                assert doc.extract_font(ref)[3], (i,ref)
                embedded.add(ref)
    doc.close()


def build(args,work):
    reg=read(args.register)
    assert tuple(reg['crop'])==FRAME and tuple(reg['dimensions'])==DIM
    assert dimensions(args.new)==DIM and dimensions(args.old)==FRAME[2:]
    assert dimensions(args.map)==(3840,2160)
    if args.old_street is None:
        earlier=HERE.parent/'light-r356'
        old_bytes=b''.join(p.read_bytes() for p in sorted((earlier/'chunks/master.jpg').glob('*.part')))
        assert sha256(old_bytes).hexdigest()==read(earlier/'finish.json')['master_sha256']
        args.old_street=work/'street-before.jpg'
        subprocess.run(['magick','-limit','thread','2','jpeg:-','-crop','756x2570+7260+4510','+repage',
                        '-quality','97',str(args.old_street)],input=old_bytes,check=True)
    assert dimensions(args.street)==dimensions(args.old_street)==STREET[2:]
    items=read(args.audit)['items']
    anchors=read(args.anchors)['anchors']
    for ref in (HALL,GATE):
        new=next(a for a in reg['anchors'] if a['id']==ref)
        old=anchors[ref]['pixel']
        assert math.dist(old,new['source'])<.01
        assert math.dist([(old[i]-FRAME[i])*SCALE for i in (0,1)],new['pixel'])<.1
    book=Atlas(args.street)
    book.cover()
    book.overview(items)
    book.checklist(items)
    for i,p in enumerate(PLATES):
        book.compare(i,p,reg['eaves'])
    book.distance(anchors)
    book.sources()
    shell=book.typeset()
    for q in (76,73,70,65,60):
        files=images(args,work,q)
        result=book.render(shell,files)
        print(f'JPEG quality {q}, {len(result):,} bytes')
        if len(result)<=MAX_BYTES:
            check(result)
            args.out.write_bytes(result)
            print(f'Created {args.out}')
            return
    raise RuntimeError('PDF exceeded the print size budget.')


def main():
    p=argparse.ArgumentParser(description=__doc__)
    for key,path in [('new',HERE/'axis.jpg'),('old',HERE/'before.jpg'),
                     ('street',HERE/'street.jpg'),('old-street',None),
                     ('audit',HERE/'audit.json'),('map',HERE/'audit.jpg'),
                     ('register',HERE/'register.json'),
                     ('anchors',HERE.parent/'light-r356/geometry/anchors.json'),
                     ('out',HERE/'atlas.pdf')]:
        p.add_argument('--'+key,type=Path,default=path)
    p.add_argument('--scratch',type=Path)
    args=p.parse_args()
    if args.scratch:
        args.scratch.mkdir(exist_ok=True,parents=True)
        build(args,args.scratch)
    else:
        with tempfile.TemporaryDirectory() as d:
            build(args,Path(d))


if __name__=='__main__':
    main()
