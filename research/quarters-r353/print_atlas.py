"""Print the ten landscape sheets from the published data and full JPEGs."""
import argparse, json
from pathlib import Path
from playwright.sync_api import sync_playwright

HERE=Path(__file__).resolve().parent
ROOT='https://mechgouki.github.io/luoyang-city/'
HOME=ROOT+'quarters-r353/'
p=argparse.ArgumentParser()
p.add_argument('--chromium')
args=p.parse_args()
d=json.loads((HERE/'scenes.json').read_text())
rows=d['scenes']
style="""
@page {size:1440px 960px;margin:0}
*{box-sizing:border-box;-webkit-print-color-adjust:exact}
body{margin:0;background:#faf8ef;color:#193f3c;font:21px/1.6 "Noto Sans CJK SC",sans-serif}
section{width:1440px;height:960px;position:relative;padding:37px 52px;break-after:page}
section:last-child{break-after:auto}
a{color:inherit;text-decoration:none}
h1,h2,h3{font-family:"Noto Serif CJK SC",serif;margin:0;line-height:1.25}
h1{font-size:54px;letter-spacing:4px}
h2{font-size:37px}
h3{font-size:26px}
p{margin:11px 0}
header,footer{display:flex;align-items:center;justify-content:space-between}
header{height:70px;border-bottom:1px solid #70827a;margin-bottom:24px;padding-bottom:16px}
header p{font-size:17px;letter-spacing:.12em}
b,.rubric{color:#9e422c}
.rubric{font-size:17px;letter-spacing:3px}
footer{position:absolute;bottom:23px;left:52px;right:52px;line-height:40px;border-top:1px solid #74857e;padding-top:6px;font-size:17px}
footer span{letter-spacing:.16em}
.gallery{display:grid;grid-template-columns:repeat(3,1fr);gap:30px 21px;margin-top:38px}
.gallery a{display:block;border-bottom:1px solid #bdb9aa;padding-bottom:10px}
.gallery img{width:100%;display:block;margin-bottom:12px}
.gallery b{font-size:23px;margin-right:13px}
.cover header{height:112px;margin-bottom:21px;align-items:end}
.cover .intro{font-size:22px;margin:0;color:#485a51}
.map{margin:auto;display:block;width:1324px;height:807px;object-fit:contain}
.plate{display:grid;grid-template-columns:1014px 1fr;gap:27px}
.plate img{width:1014px;display:block}
.point{border-bottom:1px solid #d3cebf;padding:12px 0 16px;font-size:18.5px;line-height:1.6}
.point h3{font-size:22px;margin:4px 0 9px}
.point b{font:20px Georgia;margin-left:9px;color:#9e422c}
.band{display:grid;grid-template-columns:1fr 1fr;gap:32px;margin-top:10px}
.band p{font-size:18px;line-height:1.45;margin-bottom:0;margin-top:3px;color:#354842}
.band article{padding-top:8px;border-top:1px solid #b4b5a4}
.band b{font-weight:500;font-size:17px;letter-spacing:3px}
.plate .intro{margin:10px 0 0;font:600 20px/1.45 "Noto Serif CJK SC",serif}
.plate aside a{margin-top:17px;display:block;font-size:18px}
.tower{display:grid;grid-template-columns:675px 1fr;gap:42px}
.tower svg{display:block;width:675px;height:734px}
.tower article{padding:22px 0;border-bottom:1px solid #c6c6b3}
.tower h3{color:#9e422c}
.tower p{font-size:21px;margin-bottom:0}
table{width:100%;border-collapse:collapse;font-size:18.5px}
td,th{padding:11px;text-align:left;border-bottom:1px solid #c6c6b7}
th{font-size:18px;font-weight:500;color:#9e422c}
td:nth-child(1){width:160px;font-weight:600}td:nth-child(2){width:610px}
.ledger{display:grid;grid-template-columns:1fr 1fr;gap:45px;margin-top:30px}
.ledger p{font-size:19px;color:#354842}
"""
def footer(n):
    return f'<footer><a href="{HOME}index.html">盛时洛阳　 / 　R35.3　　六区鸟瞰　↗</a><span>516 — 528 年　　　{n:02} / 10</span></footer></section>'
def head(t,k):
    return f'<section><header><h2>{t}</h2><p>{k}</p></header>'
base=HERE.as_uri()+'/'
out=f'<!doctype html><html lang="zh-Hans"><meta charset="utf-8"><title>北魏洛阳六区鸟瞰　R35.3</title><base href="{base}"><style>{style}</style><body>'
out+='<section class="cover"><header><h1>北魏洛阳　六区鸟瞰</h1><p class="rubric">北魏盛时　 /　 分区复原画　　R35.3</p></header>'
out+='<p class="intro">从殿庭到河岸，沿着城里的路辨认六处空间。画面由南望北，每幅独立取景，点击图片可看高清原图。</p><div class="gallery">'
for s in rows:
    out+=f'<a href="{HOME}{s["image"]}"><img src="{s["image"]}"><h3><b>{s["id"]}</b>{s["title"]}</h3></a>'
out+='</div>'+footer(1)
out+='<section><a href="'+HOME+'map/index353.svg"><img class="map" src="map/index353.svg"></a><p style="font-size:17px;margin:3px 0">本页两个点位系统均取自上一阶段的全城对照。六幅新画只借其判读方向，各幅中的细节不向全城平面反推坐标。</p>'+footer(2)
for j,s in enumerate(rows):
    out+=head('<b>'+s['id']+'　</b>'+s['title'],'分区画　 /　 南近北远　 ·　 左西右东')
    out+=f'<div class="plate"><div><a href="{HOME}{s["image"]}"><img src="{s["image"]}"></a><p class="intro">{s["intro"]}</p></div><aside>'
    for x,y,n,g,t in s['points']:
        out+=f'<div class="point"><h3>{n}<b>{g}</b></h3>{t}</div>'
    out+=f'<a href="{HOME}index.html#{s["id"]}">分层与读图标记 ↗</a><a href="{s["plan"]}">全城平面位置 ↗</a></aside></div>'
    out+='<div class="band"><article><b>画面依据</b><p>'+s['basis']+'</p></article><article><b>仍待考证</b><p>'+s['limit']+'</p></article></div>'
    out+=footer(j+3)
out+=head('永宁寺木塔　逐檐核读','建筑细读　 /　 03')
out+='<div class="tower"><svg xmlns="http://www.w3.org/2000/svg" viewBox="437 0 602 651"><image href="art/03.jpg" width="1672" height="941"/>'
for i,(x,y) in enumerate(rows[2]['eaves'],1):
    out+=f'<g transform="translate({x},{y})" stroke="#fff5dd" stroke-width="1.7"><path d="M-112 0H0"/><circle fill="#963c26" r="5"/><circle fill="#164944" cx="-130" r="16"/><text x="-130" y="7" fill="#fff5dd" font-size="21" text-anchor="middle" stroke="none">{i}</text></g>'
out+='</svg><div><article><h3>从台基上方向上数</h3><p>每层朱褐色柱窗之上各有一道灰瓦檐。第九檐是塔顶的四面坡屋盖，檐上金刹、承露盘及牵链均另计。</p></article>'
out+='<article><h3>辨清楼层与开间</h3><p>木塔九层有文献依据。初层柱网、内外础石和土坯塔心须另查发掘资料。鸟瞰画中的窗格没有完整表现三户六窗，不能用来反推开间。</p></article>'
out+='<article><h3>复核塔与佛殿的位置</h3><p>初稿佛殿偏大、偏东。复绘后将其收小、左移。把门槛与佛殿入口相连，塔下缘中点距此线从约 51 像素减至数像素以内。这个数值只描述画面关系。</p></article>'
out+=f'<p class="rubric" style="margin-top:25px"><a href="{ROOT}study-r35/index.html#types/tower">R35.2 柱网与立面 ↗</a>　　 <a href="{HOME}index.html#03">完整寺院 ↗</a></p></div></div>'+footer(9)
out+=head('怎样使用这六幅画','史料与图层　 /　 研究边界')
out+='<table><tr><th>图幅</th><th>可对照的关系</th><th>材料选目　·　点击查阅</th></tr>'
keys=[['S02','S24'],['S03','S06'],['S05','S08','S09'],['S06','S15','S16'],['S15','S17','S20'],['S20','S04','S22']]
labels={'S02':'太极殿发掘报道','S24':'宫城格局复原','S03':'居中宫城制度考','S06':'《水经注》卷十六','S05':'《伽蓝记》卷一','S08':'北朝木塔研究','S09':'寺址调查','S15':'《伽蓝记》卷四','S16':'住宅石刻','S17':'里坊发掘','S20':'《伽蓝记》卷三','S04':'城门研究','S22':'《魏书》食货志'}
for i,s in enumerate(rows):
    refs='　'.join('<a href="'+d['sources'][key]['url']+'">'+labels[key]+' ↗</a>' for key in keys[i])
    out+=f'<tr><td>{s["id"]}　{s["short"]}</td><td>{s["qa"][2]}</td><td>{refs}</td></tr>'
out+='''</table><div class="ledger"><div><h3>分级看待同一座建筑</h3>
<p>A 指遗迹和原图能约束的部分，B 指文献及研究解释。C 指待核的形制或位置，D 指匿名建筑和生活补景。遗迹能约束台基，未必能确定地上屋盖。</p>
<p>各图的成画位置不作为地理控制点。R33.9 平面上的 24 处断口照旧保留。</p></div>
<div><h3>读图与重用</h3><p>网页可单独关闭六个画面分区。分层原稿将同幅图像按可见范围裁出，关闭后留白。树枝、衣纹和投影不逐件拆分。</p>
<p>六图按项目图谱和史料约束生成并复绘。各图视距不同，合绘前须回到共同投影，重新控制人、门、殿和街道的相对尺度。</p></div></div>'''+footer(10)+'</body></html>'
with sync_playwright() as pw:
    browser=pw.chromium.launch(executable_path=args.chromium)
    page=browser.new_page(viewport={'width':1440,'height':960})
    # local file base is needed for embedded SVG image resources
    import tempfile
    with tempfile.TemporaryDirectory() as tmp:
        path=Path(tmp)/'atlas.html'
        path.write_text(out)
        page.goto(path.as_uri())
        page.evaluate('document.fonts.ready')
        page.evaluate('Promise.all([...document.images].map(i=>i.decode()))')
        gaps=page.locator('section').evaluate_all("""ss=>ss.map(s=>Math.round(s.lastElementChild.getBoundingClientRect().top-s.lastElementChild.previousElementSibling.getBoundingClientRect().bottom))""")
        print('clearance',gaps)
        assert min(gaps)>0
        page.pdf(path=str(HERE/'atlas.pdf'),prefer_css_page_size=True,print_background=True,tagged=True,outline=True)
    browser.close()
