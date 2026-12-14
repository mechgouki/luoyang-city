"""R35.4 atlas. Print from repository data using Playwright 1.57 / Chromium 143 and Noto CJK.

From research/seasons-r354 run python print_atlas.py [--chromium /path/to/chromium].
The comparison sheets use the archived R35.3 JPEG files in prior/.
"""
import argparse
from html import escape
from io import BytesIO
import json
from pathlib import Path
import tempfile

from playwright.sync_api import sync_playwright
from pypdf import PdfReader

HERE = Path(__file__).resolve().parent
ROOT = 'https://mechgouki.github.io/luoyang-city/'
HOME = ROOT + 'seasons-r354/'
SITE = HOME + 'index.html'
OLD = ROOT + 'quarters-r353/'
WIDTH, HEIGHT = 1680, 1080


def load(name):
    return json.loads((HERE / name).read_text(encoding='utf8'))


def link(url, label):
    return f'<a href="{escape(url, quote=True)}">{escape(label)} ↗</a>'


styles = """
@page{size:1680px 1080px;margin:0}
*{box-sizing:border-box;-webkit-print-color-adjust:exact;print-color-adjust:exact}
:root{--pine:#143c33;--rust:#994725;--muted:#4e6254;--line:#b9bfae;--paper:#f9f6ec}
body{padding:0;margin:0;background:var(--paper);color:var(--pine);font:23px/1.6 "Noto Sans CJK SC",sans-serif}
section{width:1680px;height:1080px;position:relative;padding:38px 58px 0;break-after:page}
section:last-child{break-after:auto}
a{color:inherit;text-decoration:none}
h1,h2,h3,h4,p{margin:0}
h1,h2,h3,h4,.serif{font-family:"Noto Serif CJK SC",serif;font-weight:bold}
h1{font-size:65px;line-height:1.3;letter-spacing:7px}
h2{font-size:43px;line-height:1.3}
h3{font-size:27px;line-height:1.45}
em,b{font-style:normal;color:var(--rust)}
b{font-weight:500}
.kicker,.spaced{letter-spacing:.14em;font-size:19px}
header,footer,.line{display:flex;justify-content:space-between;align-items:baseline}
header{padding-bottom:18px;border-bottom:2px solid var(--pine);margin-bottom:24px}
header .kicker{color:var(--rust)}
footer{position:absolute;bottom:26px;left:58px;right:58px;border-top:1px solid #6c8376;padding-top:9px;line-height:32px;font-size:17px;letter-spacing:.09em;color:#314f42}
footer span{font-family:Georgia,serif;font-size:20px;letter-spacing:.14em}
img{display:block;width:100%;height:auto}
.cap{font-size:20px;color:var(--muted)}
.cover{padding-top:38px}
.cover header{align-items:flex-end;padding-bottom:15px;margin-bottom:18px}
.cover p{font-size:22px}
.contact{display:grid;grid-template-columns:repeat(3,1fr);gap:18px 22px;margin-top:23px}
.contact a{display:block}
.contact h3{padding:10px 0 14px;border-bottom:1px solid var(--line);font-size:26px}
.contact h3 em,header h2 em{font:italic 1.05em Georgia,serif;margin-right:20px}
.cover .line:last-of-type{margin-top:19px}
.map{padding-top:9px}
.map img{display:block;margin:auto;height:987px;width:100%;object-fit:contain}
.plate header{margin-bottom:25px}
.plate .frame{display:grid;grid-template-columns:1216px 1fr;gap:31px}
.scene{display:block;width:1216px;height:685px}
.scene img{width:100%;height:100%;object-fit:contain}
.plate .intro{font-size:23px;line-height:1.55;margin-top:19px}
.plate aside article{padding-bottom:21px;margin-bottom:21px;border-bottom:1px solid var(--line)}
.plate aside article p{margin-top:8px;font-size:21px;line-height:1.63;color:#35493d}
.plate aside h3{font-size:25px}
.plate aside h3 small{float:right;font:17px/2.1 "Noto Sans CJK SC",sans-serif;color:var(--muted)}
.plate aside h3 em{font-family:Georgia,serif;font-size:23px;margin-right:15px}
.plate aside{display:flex;flex-direction:column;min-height:685px;justify-content:space-between}
.plate aside .links{display:flex;justify-content:space-between;font-size:18px;color:var(--rust)}
.plate .band{display:grid;grid-template-columns:1fr 317px;gap:31px;margin-top:20px;border-top:1px solid var(--line);padding-top:15px;font-size:20px;line-height:1.5}
.band .caution{display:grid;grid-template-columns:120px 1fr}
.band .codes{display:flex;flex-wrap:wrap;align-content:start;font:18px/1.7 "Noto Sans CJK SC",sans-serif;font-variant-numeric:tabular-nums}
.codes a{display:inline-block;color:var(--rust);white-space:nowrap;margin-right:14px}
.code{font:21px/1.5 Georgia,serif;color:var(--rust)}
.lead{font:600 26px/1.55 "Noto Serif CJK SC",serif;max-width:1490px;margin:0 0 22px}
.twocol{display:grid;grid-template-columns:1fr 1fr;gap:48px;margin-top:26px}
.twocol p{font-size:21px;line-height:1.65;color:#334b3f;margin-top:9px}
.twocol h3{color:var(--rust)}
table{border-collapse:collapse;width:100%;table-layout:fixed}
td,th{padding:16px 20px 16px 0;text-align:left;border-bottom:1px solid var(--line);line-height:1.5;vertical-align:top}
td:last-child,th:last-child{padding-right:0}
th{font-weight:500;color:var(--rust);font-size:18px;letter-spacing:.16em}
td{font-size:21px;color:#2b4336}
td:first-child{font-weight:600;color:var(--pine)}
td a{color:var(--rust)}
.weather{display:grid;grid-template-columns:1fr 1fr;gap:53px;margin-top:30px}
.weather article{display:grid;grid-template-columns:132px 1fr;gap:18px;align-items:start;border-top:1px solid var(--line);padding:20px 0 21px}
.weather .year{font:italic 54px/1 Georgia,serif;color:var(--rust)}
.weather .year a{font:18px/1.4 "Noto Sans CJK SC",sans-serif;display:block;margin-top:18px}
.weather .year a+a{margin-top:3px}
.weather p{color:#31483d;font-size:21px;line-height:1.61;margin-top:7px}
.weather h3{font-size:24px}
.rowrule{border-top:2px solid var(--pine);padding-top:18px}
.dual header{margin-bottom:21px}
.comparison{display:grid;grid-template-columns:1fr 1fr;gap:20px;margin-top:7px}
.detail{display:block;position:relative;overflow:hidden;height:350px}
.detail img{position:absolute;max-width:none}
.comparison h3{font-size:21px;letter-spacing:.06em;font-weight:600}
.under{margin-top:10px;margin-bottom:20px;font-size:20px;line-height:1.46;color:#364d3e}
.final .twocol article{margin-bottom:24px}
.final .links{border-top:1px solid var(--line);padding-top:16px;display:flex;justify-content:space-between;font-size:20px;color:var(--rust)}
.final td{padding-top:12px;padding-bottom:12px}
"""


def head(title, mark):
    return f'<header><h2>{title}</h2><div class="kicker">{mark}</div></header>'


def table(widths, names, data):
    cols = ''.join(f'<col style="width:{w}px">' for w in widths)
    heads = ''.join('<th>'+t+'</th>' for t in names)
    rows = ''.join('<tr>'+''.join(f'<td>{value}</td>' for value in row)+'</tr>' for row in data)
    return f'<table><colgroup>{cols}</colgroup><thead><tr>{heads}</tr></thead><tbody>{rows}</tbody></table>'


def cover(rows):
    panel = ''
    for r in rows[:6]:
        art = 'art/' + r['id'] + '.jpg'
        panel += (f'<a href="{HOME}{art}"><img src="{art}"><h3><em>{r["id"]}</em>'
                  f'{escape(r["title"])}</h3></a>')
    return f"""
    <header><h1>北魏洛阳<em>　初秋城事</em></h1><b class="kicker">盛时洛阳　　 516 — 528 年　　 / 　　R35.4</b></header>
    <div class="line"><p>从殿庭树影到桥南人家，循着草木和生计读一座城。</p><span class="cap">点击各幅可打开原图</span></div>
    <div class="contact">{panel}</div>
    <div class="line"><span class="cap">风雨记录　02　　　全城植被索引　03　　　七幅画稿　05 — 11　　　局部对读　12 — 13　　　资料　14</span>
    <b>{link(HOME+'art/field.jpg','附图　'+rows[6]['title'])}</b></div>"""


def weather(evidence):
    items = [
        ('W01','神龟二年八月　风尘蔽日','崔光谏太后登永宁寺塔，提到前一日京城的风尘。九月另一封谏表又说秋末久旱。两次上表有各自缘由，不能把整个秋天都涂成土黄色。'),
        ('W15','正光二年七月　禾稼受损','诏书说应时之雨未到，作物受损。诏令没有划出受旱边界，不能把一处城郊粟田指认为当年受灾地。'),
        ('W03','正光三年四月　风雨损树','《灵征志》在京师同记大风、雨、屋损与树木倒拔。可以单画风后的林冠缺口，原文没有说明街名和树种。'),
        ('W16','正光三年六月　晚种未下','四月有京师暴雨，六月诏书又提连年炎旱和迟播。两条材料的地点范围和时间长短不同，一场雨不足以判定全年田况。'),
        ('W05','孝昌二年　屋瓦与塔刹','五月京师风损涉及城门。《洛阳伽蓝记》另记同年塔刹宝瓶坠落，未注明月日。两书合参，画中保留常态塔顶。'),
        ('W07','孝昌三年秋　京师大水','《灵征志》没有点明河道。同年另一记文涉及建春门外阳渠石桥，不能借它推定永桥受损，或抬高整条洛水的常水位。'),
    ]
    def column(choices):
        html = '<div>'
        for code, title, content in choices:
            r = evidence[code]
            more = {"W01":"W02","W05":"W06","W07":"W08"}.get(code)
            cross = link(evidence[more]["url"], more) if more else ""
            html += f'<article><div class="year">{r["year"]}{link(r["url"],code)}{cross}</div>'
            html += f'<div><h3>{title}</h3><p>{content}</p></div></article>'
        return html + '</div>'
    return head('初秋画面中的风雨痕迹','历史天气　 /　 原书旧历') + f"""
    <p class="lead">旧历七月前后，庭树仍留浓荫，田边已有黄穗。本册选取一个初秋上午，把不同年份的记录分开核读。风灾、久旱与洪水各有发生的时间和地点，画面没有把它们叠在同一天。</p>
    <div class="weather">{column(items[:3])}{column(items[3:])}</div>
    <div class="twocol rowrule"><article><h3>草木响应有先后</h3><p>宫苑池水有进有出，河坎与高处的土垄也不一样。画上低地留绿、路面露土，田间青黄相间。林木的色阶和湿痕都属初秋推绘。</p></article>
    <article><h3>月份和地点要对上</h3><p>旧历七月不直接折算成公历七月。柔玄镇的大雪和永宁寺失火时的霰雪，一条远在外地，一条晚于本册时段，均不用于本景。</p></article></div>"""


def plants(evidence):
    items = [
        ('宫后苑囿','华林园分植果木，园池能补水、泄水。','保留殿前开阔的庭院。果木林只用来理解后苑的栽植层次。',['F01','F03']),
        ('阊阖门外','水道与宫门南面、御道两侧有方位关系。','街树留出横街和门道。水道走向不能证明这里种了成行的柳。',['F04']),
        ('永宁寺','檐边有栝、柏、椿、松，阶前有竹与香草，门外有青槐。','乔木高过屋面，阶边留低丛，路人可在门外荫下停步。树距和冠幅按画面安排。',['F05','F06','F07']),
        ('坊巷与宅园','义井里有桑荫，永和里有楸槐，寿丘里记桃李、竹柏。','大宅用疏林和小园，普通小院留菜圃与作业面。不把有名的宅院迁至铜驼街。',['F08','F09','F10']),
        ('西郭大市','大市西北有土山鱼池，货物亦进出商宅。','市中给车马和摊铺留地。树冠退到院落边，树种没有定论。',['F14']),
        ('洛水两岸','景明寺池中有菱藕，临水寺院有林，桥南巷里有槐。','静水池塘与通航河面分开。桥旁画疏林、草滩和裸岸，留出上岸的路。',['F16','F17','F18']),
        ('近市农田','农书分别写到近市种菜、准备秋播和河坎种柳。','菜畦见空行，熟穗与青苗错开，耕地露土。岸柳间断，农书不能证明具体田界。',['F23','F24','F26']),
    ]
    rows = [(name, src, use, '　'.join(link(evidence[k]['url'], k) for k in keys)) for name,src,use,keys in items]
    return head('从树名回到栽植地点','植被考证　 /　 地点与生境') + (
        '<p class="lead">同一种树，在院墙内外可以有不同用途。古籍记下了哪些地方有树、人在树下做什么。每一株树在画中的高度、间距和阴影，还需依照周围的道路、院落和水面推绘。</p>'
        + table([207,463,591,303],['地点','材料中能读到的关系','本册的处理','点编号查原文'],rows)
        + '<p class="cap" style="margin-top:19px">古籍中的栝、柽等名称按原书保留。没有可靠鉴定的植物不落实到现代种。附图另据农书讨论粟、豆与近市菜地。</p>')


def plate(row, evidence):
    key = row['id']
    art = 'art/'+key+'.jpg'
    points = ''
    for i, (x, y, name, desc) in enumerate(row['points'], 1):
        loc = (('左上','上方','右上'),('左侧','中央','右侧'),('左下','下方','右下'))[int(y*3/941)][int(x*3/1672)]
        points += f'<article><h3><small>{loc}</small><em>0{i}</em>{escape(name)}</h3><p>{escape(desc)}</p></article>'
    ids = ''.join(link(evidence[k]['url'], k) for k in row['refs'])
    if key=='field':
        ids += link('https://zh.wikisource.org/zh-hant/齊民要術/卷第一','《齐民要术》卷一')
    label = '附' if key=='field' else key
    return head(f'<em>{label}</em>'+escape(row['title']),escape(row['subtitle'])) + f"""
    <div class="frame"><div>
    <a class="scene" href="{HOME+art}"><img src="{art}"></a>
    <p class="intro">{escape(row['intro'])}</p></div>
    <aside>{points}<div class="links">{link(SITE+'#'+key,'读图标记与分层')}{link(HOME+art,'原幅')}</div></aside></div>
    <div class="band"><div class="caution"><b>判读限度</b><p>{escape(row['limit'])}</p></div>
    <div class="codes">{ids}</div></div>"""



def clip(key, x, y, old):
    # x and y are upper-left artwork pixels in the shared 1672 × 941 frame.
    src = ('prior/' if old else 'art/') + key + '.jpg'
    target = (OLD if old else HOME) + 'art/' + key + '.jpg'
    return (f'<a class="detail" href="{target}"><img src="{src}" '
            f'style="width:1672px;height:941px;left:-{x}px;top:-{y}px"></a>')


def comparison(title, items, mark):
    out = head(title, mark)
    out += '<div class="comparison"><h3>R35.3　六区鸟瞰</h3><h3><em>R35.4　初秋城事</em></h3></div>'
    for key,x,y,topic,note in items:
        out += '<div class="comparison">' + clip(key,x,y,True) + clip(key,x,y,False) + '</div>'
        out += f'<p class="under"><b>{key}　{topic}　</b>{note}</p>'
    return out


def sources(evidence):
    def ref(k, label):
        return link(evidence[k]['url'],label)
    rows = [
        ('宫苑和寺院',ref('F01','《洛阳伽蓝记》卷一')+'　'+ref('F16','卷三'),
         '区分园池、佛殿檐际、台阶与门外道路。景明寺的池生草木不能移到永桥的船列中。'),
        ('街市与道路',ref('F14','《洛阳伽蓝记》卷四')+'　'+ref('F04','《水经注》卷十六'),
         '以宅园与商铺的记述区分树荫和院落用途。水道可约束大方向，保留宫门前原有断口。'),
        ('风雨与灾害',ref('W15','《魏书》卷九')+'　'+ref('W01','卷六七')+'　'+ref('W03','卷一一二上'),
         '诏令、谏表和灾异志所述范围不同。每段先核年月和地点，再判断能否用于一个院落或一段道路。'),
        ('田间劳作',link('https://zh.wikisource.org/zh-hant/齊民要術/卷第一','《齐民要术》卷一')+'　'+ref('F24','卷二')+'　'+ref('F23','卷三')+'　'+ref('F26','卷五'),
         '刘仁之追述洛阳宅田试种粟，未给出确切年代和地块。北方的播种、采收与间作方法只供比照。'),
        ('气候与孢粉',link('https://www.geog.com.cn/article/2014/0375-5444/0375-5444-69-9-1248.html','葛全胜等，2014')+'　'+ref('F29','孙雄伟、夏正楷，2005'),
         '区域冷暖和长时段孢粉可供检验背景。两者都不足以给出洛阳某个清晨的气温、降水量或树冠覆盖率。'),
    ]
    out = head('怎样复核一幅画','史料索引　 /　 研究边界')
    out += table([205,548,811],['研究对象','选读材料　·　点击查阅','可以用到哪一步'],rows)
    out += """
    <div class="twocol">
    <div><article><h3>先核对植物与地点</h3><p>W 为天气，P 为物候与环境，X 为异地或时段外的对照，F 为植物与场所。找到条目后应连同原文上下文阅读，不能把另一处庭院的栽植照搬到本图。</p></article>
    <article><h3>再看画面怎样补足</h3><p>树木疏密、农作进度、人物、车船、烟尘和屋瓦风化采用画面推演。图层按可见范围划分，关掉后留白，无法显示被遮住的东西。</p></article></div>
    <div><article><h3>将位置与形态分开</h3><p>全城索引使用项目原有参照和图签，沿用 24 处断口。初秋图依照此前图稿生成并校读，各幅视距独立。两组改绘对照按图像同一范围裁切，仅比较构图和环境。</p></article>
    <article><h3>查阅分层原稿</h3><p>在线图廊提供读图标记和画面分区。原图可独立打开。下载离线包后先解压，再打开 index.html。原典网页、旧版专题和外部论文需联网查阅。</p></article></div>
    </div>"""
    out += '<div class="links">'+''.join(link(url,title) for url,title in [
        (HOME+'sources/weather.md','天气核读'),(HOME+'sources/flora.md','植被档案'),
        (HOME+'sources/ecology.md','农时与气候'),(HOME+'map/vegetation.svg','方位索引'),
        (ROOT+'plan-r339/index.html','全城平面'),(OLD+'index.html','前版六区'),(HOME+'offline.zip','离线包')
    ])+'</div>'
    return out


def compose():
    rows = load('notes.json')
    assert [r['id'] for r in rows] == ['01','02','03','04','05','06','field']
    evidence = {x['id']:x for source in ['weather','flora']
                for x in load(f'sources/{source}.json')['records']}
    pages = [
        ('cover', cover(rows)), ('',weather(evidence)),
        ('map', f'<a href="{HOME}map/vegetation.svg"><img src="map/vegetation.svg"></a>'),
        ('plants', plants(evidence)),
        *(('plate',plate(r,evidence)) for r in rows),
        ('dual', comparison('寺门外与坊墙内', [
            ('03',382,586,'门外的树荫','看三道门与两侧的树冠。枝叶向墙外展开，遮住部分墙脚，路人仍能沿着开阔的门道进出。'),
            ('04',38,551,'菜畦与巷路','看墙内的短畦、井边空地和墙外横巷。小圃留出人能下脚的窄路，宅院的生计与街上的往来各有空间。'),
        ],'改绘对照　 /　 一')),
        ('dual', comparison('市井与河岸', [
            ('05',150,246,'货摊与棚架','看檐下的货物、布棚边的明暗和铺前空地。棚下遮阳，车马在路上错身，树荫只占局部。'),
            ('06',25,588,'柳丛与田边','看南岸的树冠下缘与地表。岸边留出露土处，田地的纹理到河坎就中断，不把行道树画成连续的堤线。'),
        ],'改绘对照　 /　 二')),
        ('final', sources(evidence))
    ]
    out = f'<!doctype html><html lang="zh-Hans"><meta charset="utf-8"><title>北魏洛阳　初秋城事　R35.4</title><base href="{HERE.as_uri()}/"><style>{styles}</style><body>'
    for i,(kind,body) in enumerate(pages,1):
        foot = (f'<footer><a href="{SITE}">北魏洛阳　 /　 初秋城事　　R35.4　↗</a>'
                f'<span>{i:02d}　 /　 {len(pages):02d}</span></footer>')
        out += f'<section class="{kind}"><main>{body}</main>{foot}</section>'
    return out + '</body></html>', len(pages)


def print_book(chromium=None):
    out, total = compose()
    with tempfile.TemporaryDirectory() as tmp, sync_playwright() as pw:
        path = Path(tmp)/'atlas.html'
        path.write_text(out, encoding='utf8')
        browser = pw.chromium.launch(executable_path=chromium)
        page = browser.new_page(viewport={'width':WIDTH,'height':HEIGHT})
        page.emulate_media(media='print')
        page.goto(path.as_uri())
        page.evaluate('document.fonts.ready')
        page.evaluate("Promise.all([...document.images].map(i=>i.decode()))")
        gaps = page.locator('section').evaluate_all("""ss=>ss.map(s=>{
            const box = s.querySelector('main'), foot = s.querySelector('footer');
            if (box.scrollWidth>box.clientWidth+1) return -999;
            return Math.floor(foot.getBoundingClientRect().top-box.getBoundingClientRect().bottom);
        })""")
        print('Footer clearance (pixels)',gaps)
        assert len(gaps)==total and min(gaps)>=6, gaps
        raw = page.pdf(print_background=True, prefer_css_page_size=True, tagged=True, outline=True)
        browser.close()
    doc = PdfReader(BytesIO(raw))
    assert len(doc.pages)==total
    links = []
    for p in doc.pages:
        targets = []
        for ann in p.get('/Annots', []):
            uri = ann.get_object().get('/A', {}).get('/URI')
            if uri:
                assert uri.startswith('https://'), uri
                targets.append(uri)
        links.append(targets)
    for i,k in enumerate(['01','02','03','04','05','06','field']):
        images = [obj.get_object().get_data() for obj in doc.pages[i+4]['/Resources']['/XObject'].values()
                  if obj.get_object().get('/Subtype')=='/Image']
        assert images==[(HERE/'art'/(k+'.jpg')).read_bytes()], k
        assert HOME+'art/'+k+'.jpg' in links[0], k
        assert HOME+'art/'+k+'.jpg' in links[i+4] and SITE+'#'+k in links[i+4], k
    assert HOME+'map/vegetation.svg' in links[2]
    (HERE/'atlas.pdf').write_bytes(raw)
    print(f'{total} pages · {len(raw)} bytes · {sum(map(len, links))} links')


if __name__ == '__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--chromium')
    print_book(parser.parse_args().chromium)
