import os,json,sys,html
from pathlib import Path
from playwright.sync_api import sync_playwright
P=Path(os.environ['REPO'])/'_site'/'gates-r364'
d=json.loads((P/'review.json').read_bytes())
base='https://mechgouki.github.io/luoyang-city/'
url=base+'gates-r364/index.html'
refs=['v1','v2','v3','gu','plan','li','zhang','qian','huang','report','river']
def link(uri,text):return f'<a href="{html.escape(uri)}">{text}</a>'
def page(head,t,idx,content):
 return f'''<section><header>北 魏 洛 阳　 /　盛时　516—528 年 <span>R36.4　　　 {head}</span></header>
 <h1>{t}</h1>{content}<footer>{link(url+'#all','北魏洛阳　 /　 R36 全卷索引')}<span>城门与永桥　　　 {idx:02d}　/　07</span></footer></section>'''
style='''
@font-face{font-family:Read;src:url(read.ttf)} *{font-family:Read,sans-serif!important}
@page{size:1200px 844px;margin:0}
*{box-sizing:border-box}
body{font:18px/1.55 "Noto Sans CJK SC",sans-serif;color:#183c36; margin:0;print-color-adjust:exact;-webkit-print-color-adjust:exact}section{position:relative;height:844px;padding:32px 50px;background:#f9f7f0;break-after:page}section:last-child{break-after:auto}a{color:#963f26;text-decoration:none}
h1,h2,h3,p{margin:0;font-weight:400}h1{font-size:38px;letter-spacing:2px;margin:12px 0 16px}h2{font-size:24px;margin:5px 0}.issue{font-size:23px;color:#8a3b23}
header,footer{font-size:16px;display:flex;justify-content:space-between;border-bottom:2px solid #22483d;padding-bottom:10px}footer{border:none;border-top:1px solid #b6bcaf;padding:10px 0 0;position:absolute;bottom:22px;left:50px;right:50px;font-size:15px}
.split{display:grid;grid-template-columns:1fr 1fr;gap:30px}.plate{width:535px;height:374.5px;position:relative;border:1px solid #c4c7b9;overflow:hidden}.plate img,.plate svg{display:block;position:absolute;inset:0;width:100%;height:100%}
.cap,.sub{display:flex;justify-content:space-between;margin-top:8px;font-size:16px}
.sub{font-size:17px;margin-top:0;margin-bottom:8px}
.cols{display:grid;grid-template-columns:repeat(3,1fr);gap:25px;margin-top:16px;border-top:1px solid #c3c4b4;padding-top:13px;font-size:16.5px}
h3{font-size:19px;margin-bottom:5px;color:#913e28}
.band{position:absolute;bottom:80px;left:50px;right:50px;background:#e6eadf;padding:12px 16px;font-size:17px}
table{border-collapse:collapse;width:100%;font-size:18px}td{padding:10px 7px;border-bottom:1px solid #c1c9bf}td:first-child{color:#9c3d26}
.list td{height:51px;padding:9px 3px;font-size:16px}.list td:nth-child(2){width:555px}.list td:first-child{width:48px}
.gaps td{height:70px;font-size:17px}.gaps td:nth-child(5){width:406px}.gaps td:nth-child(4){text-align:right;padding-right:18px}
.gaps tr:first-child td{background:#204238;color:white;height:44px}
.ledger{margin-top:15px;display:grid;grid-template-columns:1fr 1fr;gap:42px}
.cell{display:grid;grid-template-columns:40px 1fr;gap:6px;border-top:1px solid #b6bcaf;height:70px;padding:7px 0}
.cell p{font-size:16px;margin-top:1px;color:#40574c}
.cell span{font-size:15px;color:#4c6255;float:right}
.map{position:relative;width:735px;height:413.44px}
.map img{width:100%}.tag{position:absolute;border:2px solid white;background:#913c24;color:white;font-size:15px;text-align:center;width:36px;height:32px;line-height:26px;transform:translate(-50%,-50%);border-radius:50%}
.open{display:flex;gap:36px;margin-top:30px}.intro{font-size:18px;flex:1}.intro p{margin-bottom:20px}.intro h2{color:#933e24}
.first{font-size:54px;letter-spacing:9px}
small{color:#53645b;font-size:16px}
'''
short=['双陛与侧堂分画，东西堂间距待核。','重门与前庭分层，院深不作门距依据。','分开阙台、子阙、三门道与横街。','留出宽土路，细分树荫与院落。','分层辨读九檐，塔高只为读图调整。','另绘南行长图，保留门影与桥北留白。','辨别渠水、东壕与横街的各自出处。','分开同图断笔与跨图间隔。','区分浮桥记载、过河候选线与两岸接道。','四对相似院落，各保留一处作对照。','分绘摊棚、横巷、屋檐与树冠。','分出水光、苇草与浅滩，保留路端。','把湿沙、干沙与草丛分开，两洲间保留水面。','沿弯岸区分柳影、芦苇与露滩。','保留开敞草地，以疏林过渡到田畦。','顺窄埂收进院落，留出晒场和出入口。']
def plate(k,mode):
 import re
 def trim(match):
  pts=[tuple(map(float,p.split(','))) for p in match[1].split()]
  result=[]
  for (x,y),(a,b) in zip(pts,pts[1:]):
   u,v=0,1
   for start,delta,hi in [(x,a-x,1020),(y,b-y,720)]:
    if delta:
     t1,t2=sorted([(-20-start)/delta,(hi-start)/delta])
     u=max(t1,u);v=min(t2,v)
    elif not -20<=start<=hi:v=-1
   if u<=v:
    for t in (u,v):
     pair=f"{x+(a-x)*t:.2f},{y+(b-y)*t:.2f}"
     if not result or result[-1]!=pair:result.append(pair)
  return 'points="'+' '.join(result)+'"'
 return re.sub('points="([^"]+)"',trim,Path('work/'+k+mode+'.svg').read_text())
def pages(v):
 labels=''
 for k,r in d['cases'].items():
  l,t,w,h=r['crop']; x=(l+w/2)*735/15360;y=(t+h/2)*735/15360
  labels+=f'<a class="tag" href="{url}#{k}" style="left:{x}px;top:{y}px">{k}</a>'
 out=page('图文校读　 /　导读','<span class="first">城门与永桥</span>　 <span class="issue">从东阳门横街到洛水两岸</span>',1,f'''
 <p>一处石桥记载，一段御道残长，一座有名的浮桥。沿着三处留白，逐一对读文献、来源图与复原画。</p>
 <div class="open"><div><div class="map"><img src="work/map-{v}.jpg">{labels}</div>
 <div class="cap">初秋全景　 /　局部编号标示取景范围的中心，不表示遗址位置。</div></div>
 <div class="intro"><h2>{link(url+'#07','07　东阳门与东壕')}</h2><p>石桥之下流过的渠水，能与门外这两段水线对应吗？</p>
 <h2>{link(url+'#08','08　宣阳门方向')}</h2><p>从铜驼街向南看，哪里是同图的断笔，哪里是两张图之间的空处？</p>
 <h2>{link(url+'#09','09　永桥两岸')}</h2><p>由北岸过洛水，桥身与桥南道路之间还缺哪些线索？</p>
 </div></div>
 <div class="band">02—04　叠图与平面　　 /　　 05　六组端点　　 /　　 06　原文与图源　　 /　　 07　全城审图十六处<br>朱色题名可打开原文或线上图版。图中圆圈标示图线的端点，线间留白不表示北魏道路一定中断。</div>''')
 for i,(k,r) in enumerate(d['cases'].items(),2):
  items=''
  for title,text,ids in r['evidence']:
   nums=' '.join(link(d['sources'][a][2],f'[{refs.index(a)+1}]') for a in ids)
   items+=f'<div><h3>{title}　{nums}</h3><p>{text}</p></div>'
  out+=page('审图　 /　'+k,link(url+'#'+k,k+'　'+r['name'])+'　 <span class="issue">'+r['question']+'</span>',i,f'''
   <div class="sub"><span>鸟瞰叠图　 /　画中建筑含推绘</span><span>平面　 /　北向上，标尺随图幅变化</span></div>
   <div class="split"><div class="plate"><img src="work/{k}-{v}.jpg">{plate(k,'layer')}</div>
   <div class="plate">{plate(k,'plan')}</div></div>
   <div class="cap"><span>{['褐为路，蓝为壕，灰为墙。菱形标示来源图的门符中心。','褐线为路。复原画中的门楼不作平面定位。','褐为路，蓝为河岸，紫为过河候选线。'][i-2]}</span><span>红圈为端点　 /　实线取自规划图，虚线取自研究图</span></div>
   <div class="cols">{items}</div>''')
 rows=''
 for k,r in d['cases'].items():
  for g in r['gaps']:
   rows+='<tr>'+''.join('<td>'+s+'</td>' for s in [link(url+'#'+k,g['id']),g['name'],'<br>'.join(g['segments']),str(g['map_distance'])+' 米',g['comment']])+'</tr>'
 out+=page('原始线段　 /　01','六组端点，分开读',5,f'''
 <table class="gaps"><tr><td>编号</td><td>断口</td><td>两端所在线段</td><td>母图直距</td><td>保留的区别</td></tr>{rows}</table>
 <div class="split" style="margin-top:19px"><div><h3>距离怎么读</h3><p>在项目母图上按东、北坐标计算两端直距。小数保留两位便于复算，不表示实测精度。不可将间距读成门宽、桥长或古河宽。</p></div>
 <div><h3>坐标怎么查</h3><p>{link(base+'gates-r364/ends.csv','下载 12 个端点 CSV')}，按编号对读。画幅坐标以左上角为原点，向右、向下为正。母图坐标以东、北为正。两者不可混算。</p></div></div>''')
 entries=''
 for n,a in enumerate(refs,1):
  name,desc,uri=d['sources'][a]
  entries+=f'<tr><td>{n:02d}</td><td>{link(uri,name)}</td><td>{desc}</td></tr>'
 out+=page('原文与图源　 /　02','每条判断从哪里来',6,f'''<table class="list">{entries}</table>
 <p style="margin-top:18px;font-size:16px">图线取自项目存档 {link(base+'study-r35/data/QGIS.zip','QGIS 工程')}，画面投影取自 {link(base+'light-r356/geometry/anchors.json','全景控制表')}。规划图为 A 级，研究图为 C 级。级别说明图线来源。</p>''')
 def entry(i,r):
  h=r['href']
  uri=url+h if h.startswith('#') else base+h[3:]
  return f'<div class="cell"><a href="{base+r["review"][3:]}">{i+1:02d}</a><div><span>R{r["version"]}</span>{link(uri,r["title"])}<p>{short[i]}</p></div></div>'
 l=[entry(i,r) for i,r in enumerate(d['ledger'])]
 out+=page('全卷索引　 /　03','十六处审图记录',7,f'''<p>点编号回看原框，点题名查看成果。01—06 见宫城与御道，07—09 见本册，10—16 见街坊与山水。</p>
 <div class="ledger"><div>{''.join(l[:8])}</div><div>{''.join(l[8:])}</div></div>''')
 return '<!doctype html><html lang="zh-Hans"><meta charset="utf-8"><style>'+style+'</style><body>'+out+'</body></html>'
with sync_playwright() as pw:
 b=pw.chromium.launch(args=['--no-sandbox'])
 page1=b.new_page(viewport=dict(width=1200,height=844))
 for v in sys.argv[1:] or ['lo','hi']:
  file=Path('paper-'+v+'.html');file.write_text(pages(v))
  page1.goto(file.resolve().as_uri())
  page1.evaluate('document.fonts.ready')
  print(page1.evaluate('''[...document.querySelectorAll('section')].map(s=> Math.round(s.querySelector('footer').getBoundingClientRect().top - s.querySelector('footer').previousElementSibling.getBoundingClientRect().bottom))'''))
  print(len(page1.pdf(path='guide-'+v+'.pdf',print_background=True,prefer_css_page_size=True)))
