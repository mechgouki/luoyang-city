"""Print the Chinese comparison plates. Run after print.sh with Playwright 1.57."""
from pathlib import Path
import json,os
from playwright.sync_api import sync_playwright
pub=Path(os.environ['REPO'])/'research/places-r363'
site='https://mechgouki.github.io/luoyang-city/'
url=site+'places-r363/index.html'
reg=json.loads((pub/'register.json').read_text())
rows=reg['regions']
html='''<!doctype html><html lang="zh-Hans"><meta charset="utf-8"><title>北魏洛阳　街坊与山水　R36.3 同位图册</title><style>
@page{size:1200px 796px;margin:0}
*{box-sizing:border-box}
body{margin:0;color:#152f2a;font:19px/1.6 "Noto Sans CJK SC";-webkit-print-color-adjust:exact}
section{height:796px;width:1200px;position:relative;overflow:hidden;page-break-after:always;background:#faf8f1;padding:36px 48px 28px}
section:last-child{page-break-after:auto}
a{color:inherit;text-decoration:none;border-bottom:1px solid #a1a6a0}
header,footer,.between{display:flex;align-items:center;justify-content:space-between}
header,footer{font-size:15px;letter-spacing:1.2px}
header{border-bottom:1px solid #b4bfb6;padding-bottom:12px}
footer{position:absolute;bottom:23px;left:48px;right:48px;color:#5c675f;border-top:1px solid #b4bfb6;padding-top:9px}
h1,h2,h3,p{margin:0}
h1,h2,h3{font-family:"Noto Serif CJK SC";font-weight:bold}
h1{font-size:48px;letter-spacing:4px}
h2{font-size:37px;letter-spacing:1px;line-height:1.55}
h3{font-size:23px}
i{font:600 18px/1.3 "DejaVu Sans";color:#a24a2e;margin-right:14px;letter-spacing:1px}
small{font-size:15px;color:#54685f}
.cover{background:#102e2b;color:#fcf7e8}
.cover header,.cover footer,.cover small{color:#d1ddcf;border-color:#5d746a}
.cover .between{margin:15px 0 18px}
.map{width:961px;height:541px;position:relative;margin:auto}
.map img{width:100%;height:100%;display:block}
.pin{display:block;position:absolute;background:#fff9e9;border:2px solid #783721;border-radius:30px;transform:translate(-50%,-50%);color:#7b2917;padding:1px 6px;font:700 15px/24px "DejaVu Sans"}
.columns{display:grid;grid-template-columns:1fr 1fr;gap:24px}
.folio{margin:15px 0 12px}
.photo{height:360px;width:540px;display:block;object-fit:cover}
.label{margin:14px 0 3px;font-weight:700;letter-spacing:1.5px;color:#994228;font-size:16px}
.new{color:#11645a}
.desc{font-size:18px;line-height:1.6}
.note{padding:10px 16px;margin-top:17px;font-size:17px;line-height:1.55;background:#eaece2;min-height:68px}
.note strong{margin-right:12px;color:#13594f}
table{border-collapse:collapse;width:100%;font-size:17px;margin:15px 0 16px;text-align:left;font-variant-numeric:tabular-nums}
td,th{padding:7px 14px;border-bottom:1px solid #bfd0c5}
th{background:#18443c;color:white;font-size:16px}
td:last-child{color:#9a432a;font-weight:bold}
.notes p{font-size:17px;margin:7px 0 13px}
.notes h3{margin-top:5px}
</style>'''
def head(page,title,link):
    return f"""<section class="{'cover' if page==1 else ''}"><header><span>北魏洛阳　／　盛时复原　　R36.3</span><a href="{link}">{title}　↗</a></header>"""
def foot(i,caption):
    return f'<footer><span>{caption}</span><span>{i:02}　/　12</span></footer></section>'
html+=head(1,'在线对照',url)+'''<div class="between"><h1>街坊与山水</h1><small>516—528 年河阴之变前　　南望北 · 左西右东　　点击图号查看新旧画面</small></div><div class="map"><img src="cover.jpg">'''
for r in rows:
    x,y=r['focus']
    html+=f"""<a class="pin" style="left:{100*x/15360:.3f}%;top:{100*y/8640:.3f}%" href="{url}#{r['id']}">{r['id'].upper()}</a>"""
html+='</div>'+foot(1,'七项审图记录 · 十幅同位对照　　全城图以 R35.6 为底，R36.2 中轴精绘另页保留。')
for i,r in enumerate(rows,2):
    key=r['id']; x,y,w,h=r['crop']
    html+=head(i,'查看这一处',url+'#'+key)
    html+=f'''<div class="between folio"><h2><i>{key.upper()}</i>{r['name']}</h2><small>原图左上角（{x}，{y}）　画框 {w} × {h} 像素</small></div><div class="columns">
    <div><img class="photo" src="{key}-old.jpg"><p class="label">R35.6　原图</p><p class="desc">{r['before']}</p></div>
    <div><img class="photo" src="{key}-new.jpg"><p class="label new">R36.3　精绘</p><p class="desc">{r['after']}</p></div></div>'''
    extra=''
    if 'window' in r:
        co=r['correlation']
        extra=f"<br>同位样本与另一处的灰度相关系数由 {co['old']:.4f} 变为 {co['new']:.4f}。复测范围见第 12 页。"
    if key=='11':extra=f'<br><a href="{reg["original"]}">杨衒之《洛阳伽蓝记》卷四 · 城西</a>　文中另记市南有调音、乐律二里，本图不标两里的具体边界。'
    if key=='12':extra='<br>同一取样区的灰度标准差由 3.69 变为 13.90，反映树影和天光造成的明暗变化。'
    html+=f'<div class="note"><strong>读图限制</strong>{r["limit"]}{extra}</div>'
    html+=foot(i,f'<a href="{site}axis-r36/index.html#audit-{key[:2]}">R36.1 审图 {key[:2]}　{r["issue"]}</a>　　两幅均为同一画框，方位与取景比例相同。')
html+=head(12,'下载复核数据',site+'places-r363/register.json')
html+='''<div class="folio between"><h2>四对宅院如何复测</h2><small>全城原图 15,360 × 8,640 像素　／　按原比例取样</small></div>
<p class="desc">每对只改一处，另一处保留原样。以图幅左上角为原点，向右、向下为正。下表坐标为取样框的左上角。</p>
<table><tr><th>画框</th><th>重画处</th><th>对照处</th><th>原图相关系数</th><th>精绘后相关系数</th></tr>'''
for r in rows[:4]:
    a,b=r['window'],r['peer'];c=r['correlation']
    html+=f'<tr><td>{r["id"].upper()}</td><td>{a[0]}，{a[1]}</td><td>{b[0]}，{b[1]}</td><td>{c["old"]:.4f}</td><td>{c["new"]:.4f}</td></tr>'
html+='''</table><div class="notes"><p>两版都从全城 JPEG 取 96 × 56 像素的灰度样本，计算皮尔逊相关系数。绝对值下降说明这四对图块的明暗排列不再高度相似。样本是按已知重复位置挑选的，不能用来估计全城重复率或历史准确度。</p><div class="columns">
<div><h3>哪些地方动过笔</h3><p>七项问题分成十幅局部。按原画生成分区画稿，再以遮罩和原图坐标拼合。两版逐像素比较，十个画框外的画面完全相同。屋舍、岸草和行旅均属情景推绘。</p></div>
<div><h3>哪些地方仍待考</h3><p>东阳门外路壕关系、宣阳门方向和永桥两端仍待核。保留原图 28 项地面参照与 24 组断口。没有新增实测点或水系连接，不能从街景推断市墙或古岸位置。</p></div></div></div>'''
html+=foot(12,f'<a href="{site}light-r356/geometry/anchors.json">地面参照与断口</a>　　 <a href="{site}axis-r36/study.html">旧图审查与取样说明</a>　　 <a href="{site}axis-r36/index.html#all">R36.2 宫城与御道</a>')
html=html.replace('南望北','由南望北')
with sync_playwright() as pl:
    b=pl.chromium.launch(args=['--no-sandbox'])
    for size in ['web','large']:
        file=Path(f'work/book-{size}/book.html').resolve()
        file.write_text(html)
        p=b.new_page()
        p.goto(file.as_uri())
        p.evaluate('async()=>{await document.fonts.ready;await Promise.all(Array.from(document.images,i=>i.decode()))}')
        gaps=p.evaluate("Array.from(document.querySelectorAll('footer'),e=>e.getBoundingClientRect().top-e.previousElementSibling.getBoundingClientRect().bottom)")
        print(size,gaps)
        assert min(gaps)>3
        p.pdf(path=pub/'atlas.pdf' if size=='web' else 'work/R36.3-atlas.pdf',prefer_css_page_size=True,print_background=True)
        p.close()
    b.close()
