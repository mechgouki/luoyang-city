"""R35.5–R35.6. Produce a linked Chinese landscape atlas from a frozen set of plates.

Run in a full checkout with matching R35.1 / R35.4 sources and a copy of the
published master. The PDF uses ReportLab for the print plate, Chromium for the
bilingual fonts and SVGs, and pypdf for the linked final imposition.
Requires Python 3.11+, Playwright Chromium, pypdf 6, ReportLab 4, PyMuPDF 1.26, ImageMagick 7
and Noto Sans CJK SC / Noto Serif CJK SC.

python print_atlas.py --master /path/to/master.jpg [--chromium /path/to/chromium]
"""
import argparse
from collections import defaultdict
from html import escape
from io import BytesIO
import json
from pathlib import Path
import subprocess
import tempfile
import fitz
from urllib.parse import quote

from playwright.sync_api import sync_playwright
from pypdf import PdfReader, PdfWriter
from reportlab import rl_config
from reportlab.pdfgen import canvas
from reportlab.lib.colors import HexColor

rl_config.useA85 = False
HERE = Path(__file__).resolve().parent
ROOT = 'https://mechgouki.github.io/luoyang-city/'
HOME = ROOT + 'light-r356/'
SITE = HOME + 'index.html'
OLDER = ROOT + 'study-r35/'
OLD = ROOT + 'seasons-r354/'
W, H = 1680, 1104
MW, MH = 15360, 8640
PAPER = '#faf7ef'
INK = '#123c35'
INK2 = '#173831'
Q = .75  # CSS px to PDF point
GROUND = ('geo-taiji-hall-reference', 'geo-changhe-palace-gate',
          'geo-yongning-pagoda-reference', 'R01-P02/2', 'w_dashi',
          'xuan-corridor', 'bridge-N', 'bridge-S')


def read(path):
    return json.loads(path.read_bytes())


def hyperlink(url, label):
    return f'<a href="{escape(quote(url, safe=":/#=%?&+~"), quote=True)}">{escape(label)} ↗</a>'


def num(n):
    return f'{int(n):02d}'


def at(x, y, w, h, html, style='', cls=''):
    return (f'<div class="box {cls}" style="left:{x}px;top:{y}px;width:{w}px;height:{h}px;'
            f'{style}">{html}</div>')


def line(x, y, w, color='#afbbab', h=1):
    return at(x, y, w, h, '', f'background:{color}')


def header(title, part):
    return (at(56, 30, 1190, 72, f'<h2>{title}</h2>') +
            at(1206, 54, 418, 38, part, 'text-align:right', 'tag') +
            line(56, 112, 1568, INK, 2))


def note(x, y, w, h, title, body, link=''):
    return at(x, y, w, h,
              f'<h3>{title}</h3><p>{body}</p><div class="refs">{link}</div>')


def inline_ref(code, title):
    return hyperlink(SOURCES[code]['url'], title)


def foil(src, target):
    return f'<a href="{target}"><img src="{src}" alt=""></a>'


def master_crop(center, width, ratio):
    height = round(width / ratio)
    x, y = (round(v) for v in center)
    return (x - width // 2, y - height // 2, width, height)


SOURCES = {r['id']: r for r in read(HERE.parent / 'study-r35/evidence/sources.json')}
for group in ('flora', 'weather'):
    for record in read(HERE.parent / 'seasons-r354/sources' / (group + '.json'))['records']:
        SOURCES[record['id']] = record

CSS = """
@page{size:1680px 1104px;margin:0}
*{box-sizing:border-box;-webkit-print-color-adjust:exact;print-color-adjust:exact}
html,body{margin:0;padding:0;background:transparent}
body{font:23px/1.6 "Noto Sans CJK SC",sans-serif;color:#183931}
section{position:relative;width:1680px;height:1104px;break-after:page}
section:last-child{break-after:auto}
.box{position:absolute}
h1,h2,h3,h4,p{margin:0}
h1,h2,h3,h4,.serif{font-family:"Noto Serif CJK SC",serif;font-weight:700;line-height:1.42}
h1{font-size:61px;letter-spacing:.075em}
h2{font-size:44px;letter-spacing:.025em}
h3{font-size:29px}
h4{font-size:23px}
p{margin-top:10px;line-height:1.64}
em,a{font-style:normal;color:#994425;text-decoration:none;font-weight:400}
a{white-space:nowrap}
img,svg{width:100%;height:100%;display:block}
.tag,.mini,.refs{font-size:19px;line-height:1.57}
.tag{letter-spacing:.1em;color:#8c4328}
.mini{color:#496356}
.refs{margin-top:9px;color:#994425}
.dark{color:#faf6e8}
.dark a,.dark em,.dark .tag{color:#f3ca91}
.dark .mini{color:#dbdecf}
.dark h1,.dark h2{color:#fff9e9}
.pageno,.digit{font-family:"Liberation Serif",serif;font-variant-numeric:tabular-nums}
.pageno{font-size:23px;letter-spacing:.05em;text-align:right}
.digit{font-size:37px;color:#934528;line-height:1.35}
.fr{float:right}
.links{display:flex;justify-content:space-between;font-size:20px}
.src h4{margin:0 0 6px}
.src p{font-size:20px;margin:0;line-height:1.56}
.src .refs{font-size:18px;margin-top:6px}
.hanging{padding-left:24px;border-left:4px solid #9e4b2a}
"""


class Book:
    def __init__(self, inputs, master, tmp):
        self.src = inputs
        self.master = master
        self.tmp = tmp
        meta = read(self.src / 'geometry/anchors.json')
        self.p = {k: v['pixel'] for k, v in meta['anchors'].items()}
        self.loc = [self.p[k] for k in GROUND]
        self.day = read(self.src / 'light/daylight.json')['reference']
        self.job = defaultdict(list)
        self.pages = []
        self.links = defaultdict(list)

    def old(self, name):
        return HERE.parent / 'seasons-r354' / 'art' / (name + '.jpg')

    def picture(self, path, rect, link, crop=None, maximum=1100, quality=78):
        page = len(self.pages)
        self.job[path].append((page, rect, crop, maximum, quality))
        if link:
            self.links[page].append((link, rect))

    def cut(self, center, crop_width, rect, link=HOME+'master.jpg', **opts):
        x, y, w, h = rect
        self.picture(self.master, rect, link, master_crop(center, crop_width, w/h), **opts)

    def page(self, title, html, dark=False):
        self.pages.append((title, html, dark))

    def openings(self):
        self.picture(self.src / 'dawn.jpg', (56, 138, 1568, 882),
                     HOME + 'dawn.jpg', maximum=1700, quality=79)
        self.page('北魏洛阳　初秋全景',
                  at(56, 22, 1050, 99, '<h1>北魏洛阳 <em class="serif">· 初秋全景</em></h1>') +
                  at(962, 38, 662, 78, '516 至 528 年间的综合复原　 /　 旧历七月前后<br>'
                     '地方真太阳时九时　　R35.5　·　R35.6', 'text-align:right', 'tag'), True)
        self.picture(self.src / 'preview.jpg', (56, 138, 1568, 882),
                     HOME + 'master.jpg', maximum=2200, quality=78)
        self.page('从洛南望北邙',
                  at(56, 31, 720, 78, '<h2>从洛南望北邙</h2>') +
                  at(735, 35, 889, 77, '下方为南岸，左西右东。从永桥往北，塔在御道左侧，宫门在前方。<br>' +
                     hyperlink(HOME+'master.jpg', '打开 15,360 × 8,640 原图') + '　　 ' +
                     hyperlink(HOME+'preview.jpg', '轻量预览'), 'text-align:right', 'mini'))

    def frame(self):
        # The rectangle marks the old registration canvas, not a historic wall.
        p, q = self.loc[6:]
        old_x, old_y = (0-760)*7.5+7680, (0-443)*7.5+3570
        old_w, old_h = 1672*7.5, 941*7.5
        frame = (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {MW} {MH}">'
                 f'<rect x="{old_x}" y="{old_y}" width="{old_w}" height="{old_h}" '
                 'fill="none" stroke="#fff9df" stroke-width="28" stroke-dasharray="112 74"/>'
                 f'<circle cx="{q[0]}" cy="{q[1]}" r="108" fill="none" stroke="#fff9df" stroke-width="19"/>'
                 '</svg>')
        table = ''
        for i, (key, name) in enumerate(zip(GROUND, ('太极殿台基','阊阖门中门','永宁寺塔基','铜驼街参照',
                                                       '西郭大市方位','宣阳门方向','永桥北端候选','永桥南端候选'))):
            a, b = self.p[key]
            table += at(1128, 228+i*62, 496, 48, name +
                        f'<span class="fr">{a:,.0f}　　{b:,.0f}</span>', cls='coord')
            table += line(1128, 277+i*62, 496)
        self.page('永桥的两端如何入画', header('永桥的两端如何入画','R35.6　 /　 画框与地面参照') +
                  at(56, 152, 1024, 576, frame, 'background:#706f5d') +
                  at(56, 152, 1024, 576, foil('geometry/control.svg', HOME+'geometry/control.svg')) +
                  at(56, 744, 1024, 80, '浅色虚线为原首页画框，白圈是框外的桥南端候选点。24 组断口仍然保留。　'+
                     hyperlink(HOME+'geometry/anchors.json','查坐标'), cls='mini') +
                  at(1128, 154, 496, 56, '母图位置　<span class="fr">横坐标　　纵坐标</span>', cls='tag') +
                  line(1128, 210, 496, INK, 2) + table +
                  at(1128, 744, 496, 78, '单位为像素，从左上角向右、向下计。建筑以台基或门道为准，不取屋顶。', cls='mini') +
                  line(56, 825, 1568) +
                  note(56, 849, 749, 179, '桥南为何露出更多田地',
                       '按原透视投影，桥南端纵坐标约 969，已越出原图第 941 行。保持原来的观察方向，扩出南岸和两翼，两个桥头便都能落在画内。') +
                  note(860, 849, 764, 179, '图中殿门相距多远',
                       '按原图尺度，太极殿与阊阖门的纵距从约 187 像素缩至约 77 像素。等比转入新画幅后约为 575 像素。实际距离仍有疑问，详见末页。'))

    def lighting(self):
        elev, az = self.day['altitude_deg'], self.day['azimuth_deg']
        self.picture(self.old('03'), (1112, 152, 512, 288),
                     OLD+'art/03.jpg', maximum=765)
        self.page('瓦面、树冠和一根标杆',
                  header('瓦面、树冠和一根标杆','R35.5　 /　 孟秋的上午') +
                  at(56, 151, 1016, 635, foil('light/daylight.svg', HOME+'light/daylight.svg')) +
                  at(1112, 450, 512, 42, '永宁寺　 /　 R35.4 独立近景', cls='mini') +
                  note(1112, 505, 512, 223, '瓦色随光而变',
                       '永宁寺出土的磨研平瓦，凸面呈青灰，凹面黑灰而有光泽。画中让瓦垄受光一侧稍亮，檐下保留深色。',
                       inline_ref('S10','出土瓦研究')) +
                  line(1112, 751, 512) +
                  note(1112, 778, 512, 248, '墙脚留下的颜色',
                       '西垣夯土外曾抹白土，局部留有红彩。画中寺墙和少量木构以暖色相衬，这处遗迹不足以确定全城墙色。',
                       inline_ref('S09','永宁寺址调查')) +
                  line(56, 801, 1016) +
                  note(56, 827, 1016, 201, '光从画面右前方来',
                       f'以北纬 34.73°、太阳赤纬正 12°、地方真太阳时九时为例，太阳高度约 {elev:.2f}°，方位约 {az:.2f}°。'
                       '地面阴影向左后方伸展。洛水近岸的明暗较强，北邙远处的屋瓦与树色渐趋相近。'
                       '这组数值用于绘图，不能指定北魏某一天的天气。'))


    def palace(self):
        t, g = self.loc[:2]
        self.cut((7690, 3260), 937, (56, 146, 763, 787), SITE+'#palace')
        self.cut(t, 506, (858, 146, 766, 238), SITE+'#palace')
        self.cut(g, 473, (858, 583, 766, 238), SITE+'#gate')
        self.page('沿宫道向北看',
                  header('沿宫道向北看','R35.6　 /　 太极殿与阊阖门') +
                  at(56, 944, 763, 80, '从下往上，过宫前横街、双阙和阊阖门，再经二号门、三号门到正殿。'
                     '右侧两幅分别放大上端殿庭与下端门阙。', cls='mini') +
                  note(858, 397, 766, 173, '三殿横列',
                       '主殿台基北边宽约 102.3 米，东堂台基宽约 47.9 米。'
                       '图中以正殿统领东西两堂，西堂的接合细节仍待核实。',
                       inline_ref('S02','太极殿发掘报道')+'　　 '+hyperlink(OLDER+'draw/taiji.svg','三殿图')) +
                  note(858, 838, 766, 181, '前阙后门',
                       '先看前方两侧的阙台，再看后退的门楼。门基约 44.5 米宽，'
                       '柱础及础坑支持三门道的解释。门楼层高、瓦檐和设色均取一种方案。',
                       inline_ref('S03','钱国祥，宫城制度考')+'　　 '+hyperlink(OLDER+'draw/changhe.svg','门阙图')))

    def tower(self):
        from drawing import monuments
        tx, ty = self.loc[2]
        self.cut((tx + 134, ty-87), 881, (56, 146, 757, 611), SITE+'#tower')
        z = 612
        cent, base = 192, 661
        tower = monuments.tower(cent, base, z)
        assert tower.count('data-eave=') == tower.count('data-storey=') == 9
        lettering = []
        for i, (u,v) in enumerate(monuments.eaves(cent,base,z), 1):
            lettering.append(
                f'<path d="M{u+8},{v}H318" stroke="#fffae7" stroke-width="3.2"/>'
                f'<path d="M{u+8},{v}H318" stroke="#924724" stroke-width="1.15"/>'
                f'<circle cx="{u+8}" cy="{v}" r="2.5" fill="#ac4f2c" stroke="#fff4dc" stroke-width="1"/>'
                f'<text x="337" y="{v+7}" fill="#863b20" font-family="Liberation Serif" '
                f'font-size="23" text-anchor="middle">{i}</text>')
        drawing = ('<svg xmlns="http://www.w3.org/2000/svg" width="378" height="750" viewBox="0 0 378 750">'
                   '<rect width="378" height="750" fill="#efe9d9"/>'+tower+''.join(lettering)+'</svg>')
        self.page('御道西侧的九层木塔',
                  header('御道西侧的九层木塔','R35.6　 /　 永宁寺') +
                  at(56, 779, 757, 240,
                     '<h3>先辨塔基，再辨屋檐</h3><p>从南门向北，先过木塔，再到佛殿。图中塔身遮住了佛殿。'
                     '从塔基向东，量到铜驼街图线约 352 米。'
                     '向上读塔时，底层起每道瓦檐算一层，塔刹的金盘另计。</p>'
                     f'<div class="refs">{inline_ref("S05","《洛阳伽蓝记》卷一")}　　 '
                     f'{hyperlink(OLD+"index.html#03","寺院近景")}</div>') +
                  at(845, 146, 378, 750, drawing) +
                  at(845, 913, 378, 90, '单列塔身，标出九道南檐。', cls='mini') +
                  note(1254, 160, 370, 245, '一座台基',
                       '台基边长约 38.2 米，初层五圈共有 124 处柱础或础痕。地上各层如何构造，还要结合文献推断。') +
                  line(1254, 426, 370) +
                  note(1254, 454, 370, 230, '九道瓦檐',
                       '首层南面取三户六窗。楼身逐层收分，塔刹绘十一重金盘，另有三十重一说。') +
                  line(1254, 688, 370) +
                  note(1254, 718, 370, 290, '高度仍有异说',
                       '全景采用'+hyperlink(ROOT+'yongning-v6/design-parameters.json','147 米方案')+
                       '，另放大立面以便辨认。不能从图上比例反求塔高。',
                       inline_ref('S08','木塔研究')+'　'+hyperlink(OLDER+'draw/tower.svg','首层柱网')))

    def market(self):
        u, v = self.loc[3]
        self.cut((u+26, v-33), 1190, (56, 194, 774, 296), SITE+'#road')
        self.cut(self.loc[4], 1060, (56, 615, 774, 296), SITE+'#market')
        self.picture(self.old('04'), (850, 194, 774, 296), OLD+'index.html#04',
                     (0, 218, 1671, 639), maximum=945)
        self.picture(self.old('05'), (850, 615, 774, 296), OLD+'index.html#05',
                     (0, 229, 1672, 639), maximum=945)
        self.page('沿御道入坊，向西去大市',
                  header('沿御道入坊，向西去大市','R35.6　 /　 铜驼街与西郭') +
                  at(56, 137, 774, 40, '全城图局部　 /　 判读道路与院落', cls='tag') +
                  at(850, 137, 774, 40, 'R35.4 独立近景　 /　 观察日常活动', cls='tag') +
                  at(56, 506, 1568, 90, '<em>铜驼街　</em>宽阔的南北干道把宫门前的横街与城南联系起来。'
                     '近景将挑担、骑行和驮运安排在侧道，井台、菜畦留在小院内。'
                     '《水经注》记有夹路水道，具体街沟和小桥仍按局部设想处理。') +
                  at(56, 928, 1568, 90, '<em>洛阳大市　</em>《洛阳伽蓝记》将大市置于西阳门外御道以南，又记商人庭院聚货。'
                     '图中由铺面转到货院，说明交易与储运可能怎样衔接。全图只标大市候选方位，不能据院墙划出市界。'))

    def river(self):
        a,b = self.loc[6:]
        self.cut(((a[0]+b[0])/2, (a[1]+b[1])/2), 1068, (56, 148, 848, 720), SITE+'#bridge')
        self.picture(self.old('06'), (941, 148, 683, 382), OLD+'index.html#06', maximum=949)
        self.picture(self.old('field'), (941, 575, 683, 382), OLD+'index.html#field', maximum=949)
        self.page('桥头、河滩与洛南田地',
                  header('桥头、河滩与洛南田地','R35.6　 /　 永桥与洛水') +
                  at(941, 536, 683, 37, '浮桥与舟运　 /　 R35.4 独立近景', cls='mini') +
                  at(941, 966, 683, 46, '城郊田畴　 /　 R35.4 附图，未定址', cls='mini') +
                  at(56, 888, 848, 144, '木板下的船列示意浮桥做法。桥头与水岸分别按候选位置绘制，'
                     '两者间的一线水色只说明图上未能密合。右下粟田示意收获早晚，'
                     '《齐民要术》所记洛阳宅田尚无确切地块。'))

    def ecology(self):
        blocks = [
            ('林木与殿庭', '华林园按果类分林，园池还可调水。将林木留在苑囿和两侧，正殿前让出朝会庭院。'
             '文献写到霜后才熟的果实，初秋不必画成满树红果。',
             '华林园与百果园', 'F01', '01', (0, 0, 1672, 461)),
            ('槐荫与檐下', '永宁寺四门外植青槐，过路人可在树下停留。庭内檐际见栝、柏、椿、松，阶前另有竹与香草。'
             '树种随地点安排，单株位置和冠幅仍由画者推想。',
             '永宁寺门外', 'F07', '03', (0, 475, 1672, 461)),
            ('新苗与熟穗', '北方农书倡议分种早熟粟和晚熟粟，也记近市田地到了七月仍能播菜。'
             '低苗、熟穗和露土的空畦可以并见。洛阳宅田的记述没有给出当地种植面积。',
             '近市园田与农时', 'F23', 'field', (0, 362, 1672, 461))]
        page = header('同在初秋，青黄有别','R35.5　 /　 旧历七月前后')
        for i,(name,body,title,key,art,area) in enumerate(blocks):
            y = 155+265*i
            self.picture(self.old(art), (56,y,835,230), OLD+'index.html#'+art, area, maximum=1030)
            page += note(933,y+4,691,232,name,body,inline_ref(key, title))
            if i < 2:
                page += line(933,y+245,691)
        page += line(56,946,1568)
        page += at(56,962,1568,78,'以上三幅为 R35.4 场景节选。正光三年的风雨与孝昌三年的京师大水分属不同年份。'
                   '绘图以常态初秋为背景，未把历年灾害叠入同一天。　'+hyperlink(OLD+'study.html#weather','查风雨记录'),cls='mini')
        self.page('同在初秋，青黄有别', page)


    def layers(self):
        labels = [
            ('01　地色、田畴与院地', '先看地块和留白。田色与院地均为试排。'),
            ('02　加上道路与水系', '看纵道和横街怎样相遇。底图断口另查定位图。'),
            ('03　再看院落与高低树冠', '同一处路口，树荫与门巷改变了街道的开合。'),
            ('04　殿门、木塔与晨光', '木塔在路西，远处的建筑随晨雾逐渐变淡。')]
        page = header('同一片街区，分四步读','R35.6　 /　 分层对读')
        for i,(title, desc) in enumerate(labels):
            x, y = 56+(i%2)*798, 147+(i//2)*398
            self.picture(self.tmp / f'layers{i}.jpg', (x,y,770,285), SITE+'#all', maximum=960, quality=80)
            page += at(x, y+296, 770, 85, f'<h4>{title}</h4>{desc}', cls='mini')
        page += line(56,947,1568)
        page += at(56,962,1568,70,'四幅均取自全图分层预览，观察范围相同。匿名建筑、植被、候选门桥皆可单独隐去。'
                   '画面中的连续水色不代表原来中断的岸线已补齐。　'+hyperlink(SITE+'#register','查地面参照'),cls='mini')
        self.page('同一片街区，分四步读',page)

    def sources(self):
        groups = [
            ('太极殿与阊阖门','底图两参照点相距约 574 米，考古介绍记两遗址相距约 460 米。量距端点有待核对，图上沿用底图位置。',
             [('S02','太极殿发掘报道'),('S03','钱国祥，宫城制度考'),
              ('https://lykgyjy.museumcloud.com.cn/xueshu/739.html','洛阳市考古研究院')]),
            ('永宁寺与木塔','《洛阳伽蓝记》记寺在御道西。《魏书》另有方位说法，图中院落次序以寺址发掘为据。',
             [('S05','《洛阳伽蓝记》卷一'),('S07','《魏书》卷一一四'),('S08','木塔比较研究')]),
            ('水道与洛南','按宫门与御道读水道方位。桥南馆舍与里巷各有用途，不给每一座馆分别确定地址。',
             [('S06','《水经注》卷十六'),('S20','《洛阳伽蓝记》卷三')]),
            ('西郭大市与里坊','西阳门外道路、沟槽和坊墙开口可与街市记载对读。大市的范围和各户门向仍需另证。',
             [('S15','《洛阳伽蓝记》卷四'),('S17','白马寺北魏里坊发掘纪要')]),
            ('风雨与年成','正光二年七月失雨伤禾的诏令，未给出洛阳城内受旱边界。各条灾情须分别核对地点和月份。',
             [('W15','《魏书》卷九'),('W03','《魏书》卷一一二上')]),
            ('园圃、旱田与河坎','《齐民要术》卷一记洛阳宅田试粟。近市种菜、田间整地、河坎植柳等农法可作类比。',
             [('https://zh.wikisource.org/zh-hant/齊民要術/卷第一','《齐民要术》卷一'),('F24','卷二'),('F23','卷三'),('F26','卷五')])]
        page = header('证据可以用到哪一步','研究索引　 /　 原文和图件可点击')
        page += at(56, 142, 1568, 93,
                   '本册综合 516 年至 528 年河阴之变前的材料，取永宁寺木塔落成后的城市景象。'
                   '卷首写实意景由生成式绘画辅助完成，位置和尺度请核对第二页的全城图与第三页的地面参照。', cls='hanging')
        for i,(title,body,items) in enumerate(groups):
            x,y=56+(i%2)*808,256+(i//2)*189
            refs='　　 '.join(inline_ref(k,name) if k in SOURCES else hyperlink(k,name) for k,name in items)
            page += line(x,y,760)
            page += at(x,y+11,760,169,f'<h4>{title}</h4><p>{body}</p><div class="refs">{refs}</div>', cls='src')
        page += line(56,830,1568, INK, 2)
        for i,(tag,label,body) in enumerate([('A','图源与遗迹','台基、遗存或原图参照'),('B','文献与解释','有记录的关系与研究判断'),
                                             ('C','候选方案','存在异说的方位与形制'),('D','画面补充','匿名院落、树位和日常活动')]):
            page += at(56+398*i,849,372,100,f'<span class="digit">{tag}</span>　<span class="serif">{label}</span>'
                       f'<div class="mini">{body}</div>')
        page += line(56,958,1568)
        page += at(56,978,1568,59,''.join(hyperlink(url,text) for url,text in [
            (ROOT+'plan-r339/index.html','全城平面'),(OLDER+'index.html#map','透视叠合'),
            (OLDER+'index.html#types/taiji','建筑图谱'),(OLD+'map/vegetation.svg','植被分区'),
            (OLD+'study.html','风雨与农时'), (SITE+'#light','光照'),(SITE+'#all','全景'),
            (HOME+'offline.zip','离线包')]),cls='links')
        self.page('证据可以用到哪一步',page)

    def compose(self):
        self.openings()
        self.frame()
        self.lighting()
        self.palace()
        self.tower()
        self.market()
        self.river()
        self.ecology()
        self.layers()
        self.sources()
        html = ('<!doctype html><html lang="zh-Hans"><meta charset="utf-8"><title>北魏洛阳 · 初秋全景'
                '</title><base href="' + self.src.as_uri() + '/"><style>'+CSS+'</style><body>')
        tags = ['#dawn','#all','#register','#light','#palace','#tower','#market','#bridge','#light','#all','#all']
        for j, (title, body, dark) in enumerate(self.pages):
            extra = f'北魏洛阳　 /　 初秋全景　　R35.5 · R35.6'
            if j==0:
                extra='写实意景　　·　　地面位置见第二、三页　　　　打开在线图'
            if j==1:
                extra='全城图　　·　　按统一地面投影绘制，立面依画面可读性调整'
            foot = line(56,1040,1568,'#8c998c') + at(56,1053,1350,42,
                    hyperlink(SITE+tags[j],extra),cls='mini')
            foot += at(1430,1050,194,44,f'{num(j+1)}　/　{num(len(self.pages))}',cls='pageno')
            html += f'<section class="{"dark" if dark else "plain"}">{body+foot}</section>'
        return html+'</body></html>'

    def proof_layers(self, browser):
        # Four print selections of the same stacked, independently supplied plate.
        group = ('earth','lots','water','roads','groves','houses','trees','buildings','guess','tower','light')
        # Clip the lower palace, transverse road and monastery before stacking.
        # 11 full 4K decodes can exceed Chromium's image cache on modest hardware.
        paths = [self.tmp / (name+'.png') for name in group]
        for name, clip in zip(group, paths, strict=True):
            src = self.src / 'layers' / (name+'.webp')
            subprocess.run(['magick','-limit','thread','2',str(src),
                            '-crop','1154x428+1320+698','+repage',str(clip)], check=True)
        path = self.tmp / 'layers.html'
        path.write_text('<!doctype html><style>body{margin:0;overflow:hidden}'
            'img{position:absolute;inset:0;width:924px;height:auto}</style><body>'+
            ''.join(f'<img src="{p.as_uri()}">' for p in paths), encoding='utf8')
        page = browser.new_page(viewport={'width':924,'height':342})
        page.goto(path.as_uri())
        page.evaluate('async()=>Promise.all([...document.images].map(im=>im.decode()))')
        for j, count in enumerate((2,4,7,len(group))):
            page.evaluate('(n)=>[...document.images].forEach((im,i)=>im.style.visibility=i<n?"visible":"hidden")',count)
            page.screenshot(path=self.tmp / f'layers{j}.jpg',quality=85)
        page.close()

    def typeset(self, html, executable):
        with sync_playwright() as pw:
            browser = pw.chromium.launch(executable_path=executable, args=['--no-sandbox'])
            self.proof_layers(browser)
            path = self.tmp / 'atlas.html'
            path.write_text(html, encoding='utf8')
            page = browser.new_page(viewport={'width':W,'height':H})
            page.emulate_media(media='print')
            page.goto(path.as_uri())
            page.evaluate('async()=>{for(const i of document.images){try{await i.decode()}catch(e){throw new Error(i.src+e)}}}')
            page.evaluate('document.fonts.ready')
            checks = page.evaluate("""[...document.querySelectorAll('section')].map((s,n)=>
               [...s.querySelectorAll('.box')].map(el=>[el.innerText.slice(0,28),
                  el.scrollWidth-el.clientWidth,el.scrollHeight-el.clientHeight])
                 .filter(([text,w,h])=>w>1||h>1))""")
            bad = [(i+1,x) for i,x in enumerate(checks) if x]
            print('Overset text',bad)
            assert len(checks)==len(self.pages) and not bad
            raw = page.pdf(print_background=True,
                           prefer_css_page_size=True,tagged=False,outline=False)
            browser.close()
        print('Typesetting and vector sheets',len(raw),'bytes')
        return raw

    def prepare(self):
        # No colour edits to the original drawings. ImageMagick only prepares
        # the print scale, clips and JPEG encoding in a temporary directory.
        plates = defaultdict(list)
        for i,(filename,requests) in enumerate(self.job.items()):
            args = ['magick','-limit','thread','3',str(filename)]
            for j,(page,rect,crop,w,q) in enumerate(requests):
                target = self.tmp / f'p{i}-{j}.jpg'
                args.extend(['(', '+clone'])
                if crop:
                    x,y,cw,ch = crop
                    args.extend(['-crop', f'{cw}x{ch}+{x}+{y}', '+repage'])
                args.extend(['-resize',f'{w}x>', '-sampling-factor','4:2:0',
                             '-quality',str(q),'-strip','-write',str(target),'+delete',')'])
                plates[page].append((target,rect))
            subprocess.run(args+['null:'],check=True)
        return plates

    def print_book(self, chromium, out):
        size = subprocess.check_output(['magick','identify','-ping','-format','%w %h',str(self.master)],text=True)
        assert size.strip() == f'{MW} {MH}', f'Unexpected master size {size!r}'
        raw = self.typeset(self.compose(), chromium)
        document = PdfReader(BytesIO(raw))
        assert len(document.pages) == len(self.pages)
        plates = self.prepare()
        buf = BytesIO()
        paper = canvas.Canvas(buf,pagesize=(W*Q,H*Q),pageCompression=1,invariant=1)
        for i,(title,body,dark) in enumerate(self.pages):
            paper.setFillColor(HexColor(INK2 if dark else PAPER))
            paper.rect(0,0,W*Q,H*Q,stroke=0,fill=1)
            for src,(x,y,w,h) in plates[i]:
                paper.drawImage(str(src),x*Q,(H-y-h)*Q,w*Q,h*Q)
            for url,(x,y,w,h) in self.links[i]:
                paper.linkURL(url,(x*Q,(H-y-h)*Q,(x+w)*Q,(H-y)*Q),relative=0,thickness=0)
            paper.showPage()
        paper.save()
        print('Print plates', len(buf.getvalue()),'bytes')
        backdrop = PdfReader(buf)
        writer=PdfWriter()
        writer.add_metadata({'/Title':'北魏洛阳 · 初秋全景','/Subject':'R35.5 与 R35.6，晨光与全城鸟瞰',
                             '/Author':'北魏洛阳文献地图'})
        for i,(title,body,dark) in enumerate(self.pages):
            p=writer.add_page(document.pages[i])
            p.merge_page(backdrop.pages[i],over=False)
            p.compress_content_streams(level=9)
            writer.add_outline_item(title,i)
        writer.compress_identical_objects()
        final=BytesIO()
        writer.write(final)
        # Group repeated PDF objects without re-encoding the JPEGs or font data.
        with fitz.open(stream=final.getvalue(), filetype='pdf') as pdf:
            packed=pdf.tobytes(garbage=4,deflate=True,use_objstms=1,compression_effort=92)
            with fitz.open(stream=packed, filetype='pdf') as check:
                for old, new in zip(pdf,check,strict=True):
                    assert old.get_text()==new.get_text()
                    assert new.get_pixmap(matrix=fitz.Matrix(.25,.25)).width>=300
        d=PdfReader(BytesIO(packed))
        links=[]
        assert len(d.pages)==len(self.pages) and len(d.outline)==len(d.pages)
        for i,p in enumerate(d.pages):
            assert abs(p.mediabox.width-W*Q)<1 and abs(p.mediabox.height-H*Q)<1
            targets=[a.get_object().get('/A',{}).get('/URI') for a in p.get('/Annots',[])]
            assert targets and all(u.startswith('https://') for u in targets), (i, targets)
            links+=targets
        assert {HOME+'master.jpg',HOME+'dawn.jpg',HOME+'geometry/control.svg',
                HOME+'light/daylight.svg',HOME+'offline.zip'}<=set(links)
        out.write_bytes(packed)
        print(len(d.pages),'pages,',len(links),'links,',out.stat().st_size,'bytes')


if __name__ == '__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--master',type=Path,default=HERE/'master.jpg')
    parser.add_argument('--inputs',type=Path,default=HERE)
    parser.add_argument('--out',type=Path,default=HERE/'atlas.pdf')
    parser.add_argument('--chromium')
    opts=parser.parse_args()
    with tempfile.TemporaryDirectory() as tmp:
        Book(opts.inputs.resolve(), opts.master.resolve(), Path(tmp)).print_book(opts.chromium,opts.out)
