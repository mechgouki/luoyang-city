"""Package the committed site, local high-resolution plates and the layered view for offline reading."""
from pathlib import Path
from hashlib import sha256
from zipfile import ZipFile, ZIP_STORED, ZIP_DEFLATED
import json,sys
src=Path(sys.argv[1]).resolve()/'axis-r36'
data=Path(sys.argv[2]).resolve()
root=Path('work/R36.1-R36.2')
folder=root/'plates'
folder.mkdir(parents=True,exist_ok=False)
old=root/'light-r356'
site='https://mechgouki.github.io/luoyang-city/'
def put(p,bytes_):
    p.parent.mkdir(exist_ok=True,parents=True); p.write_bytes(bytes_)
def copy(p,src):put(p,src.read_bytes())
def write(p,text):put(p,text.encode('utf-8'))
def edit(s,a,b):
    assert a in s, a[:40]
    return s.replace(a,b)
def own_links(s):
    for link in ['study.html#sun','index.html','master.jpg']:
        s=s.replace('../light-r356/'+link,site+'light-r356/'+link)
    return s.replace('href="../"','href="index.html#audit"').replace('返回北魏洛阳首页','返回全城审图').replace('返回盛时洛阳首页','返回全城审图').replace('复查 R35.6 原幅','在线复查 R35.6 原幅').replace('上一版设定','上一版设定（在线）').replace('上一版全城与图层对照','上一版全城与图层对照（在线）')
for n in ['mobile.jpg','geometry/control.svg','geometry/anchors.json','zoom/drawing.svgz']:
    copy(old/n,src.parent/'light-r356'/n)
for n in ['atlas.pdf','audit.json','register.json','before.jpg','small.jpg','street.jpg','style.css','axis.jpg','audit.jpg']:
    copy(folder/n,src/n)
for n in ['R36.1-全城审图.jpg','R36.2-宫城与御道.jpg']:
    copy(root/n,data/n)
l=(data/'R36.2-分层审图.html').read_text()
l=edit(l,site+'axis-r36/study.html','study.html').replace('在线考证','复原考证')
l=edit(l,site+'axis-r36/#audit','index.html#audit')
l=edit(l,'<h1>宫城与御道</h1>','<h1><a href="index.html#all" style="color:inherit;text-decoration:none" aria-label="返回中轴精绘">‹ 宫城与御道</a></h1>')
write(folder/'layers.html',l)
s=own_links((src/'study.html').read_text())
s=edit(s,'若要隐藏木塔、匿名院落或树木，请到','<a href="layers.html">本地分层审图</a>可关闭木塔，切入底稿还能隐藏匿名宅院和树木。联网后可到')
s=edit(s,'<li><a href="atlas.pdf">','<li><a href="layers.html">独立开关木塔与各区底稿 <span>21 层 ↗</span></a></li><li><a href="atlas.pdf">')
write(folder/'study.html',s)
s=own_links((src/'index.html').read_text())
s=edit(s,'<a href="small.jpg">轻量图 ','<a href="layers.html" id="local-layers">分层审图 ')
s=edit(s,'查看全城及 11 层底稿','在线查看全城及 11 层底稿')
s=edit(s,'<a href="axis.jpg" download>中轴精绘原图','<a href="../R36.1-全城审图.jpg" download>全城审图高清版 <small>7,680 × 4,320　JPG</small></a>\n  <a href="../R36.2-宫城与御道.jpg" download>中轴精绘高清版 <small>3,960 × 5,280　JPG</small></a>\n  <a href="axis.jpg" download>中轴精绘网页版')
s=edit(s,'打开全图 ↗','打开高清全图 ↗').replace('id="mapLink" href="audit.jpg"','id="mapLink" href="../R36.1-全城审图.jpg"')
s=edit(s,'<title>宫城与御道','<title>离线图集 · 宫城与御道')
s=edit(s,'<link rel="stylesheet" href="style.css">','<link rel="stylesheet" href="style.css"><style>dialog{max-height:88dvh;overflow:auto} @media(max-width:365px){#local-layers{font-size:0}#local-layers::after{font-size:12px;content:"分层"}}</style>')
write(folder/'index.html',s)
v=own_links((src/'viewer.js').read_text())
cache={n:json.loads((src/(n+'.json')).read_text()) for n in ['register','audit']}
v=v[:v.index('  async function read(')]+'''  // Local copies intentionally avoid fetch() for file:// and offline use.
  const records = '''+json.dumps(cache,ensure_ascii=False,separators=(',',':'))+''';
  async function read(name, prepare) {
    data[name] = records[name];
    prepare(data[name]);
    return data[name];
  }
'''+v[v.index('  const table = read('):]
write(folder/'viewer.js',v)
write(root/'index.html','''<!doctype html><html lang="zh-Hans"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>北魏洛阳 · 全城审图与中轴精绘</title><style>body{font:18px/2 serif;color:#f5eccc;background:#0d2827;max-width:45em;margin:8vh auto;padding:20px}a{color:inherit;margin-right:1.2em}</style></head><body><h1>北魏洛阳　宫城与御道</h1><p><a href="plates/index.html#audit">全城审图</a><a href="plates/index.html#all">中轴精绘</a><a href="plates/layers.html">分层审图</a><a href="plates/atlas.pdf">研究图册</a></p><script>location.replace('plates/index.html'+(location.hash||'#audit'))</script></body></html>''')
write(root/'读图说明.txt','''北魏洛阳　宫城与御道　｜　R36.1 与 R36.2
取景为公元 516 年至 528 年河阴之变前。由南望北，左西右东。

解压整个文件夹，用浏览器打开 index.html。无需安装软件或启动服务器。

一　全城审图
选取图上编号或清单中的条目，查看旧图问题、依据和处理结果。
01 至 06 已另绘局部，07 至 09 保留疑问，10 至 16 留待后续。
06 可直接打开御道南段长图。全城审图以旧幅为底，保留问题原貌。

二　中轴精绘
依次看太极殿、阊阖门、铜驼街、永宁寺。选「左右对照」可拖动中线。
「标出九檐」从最下层开始编号，刹盘单列。木塔为辨层加高，不能据图量高。

三　分层审图
选「去塔」查看后方佛殿，或切至「底稿」查看道路、建筑与树丛。
共 9 个底稿层、10 个精绘分区、2 个标记层。导出 SVG 保留显隐状态。
精绘以分区蒙版和独立塔图呈现，院中屋宇并非逐栋独立的矢量对象。

四　图版与考证
两张高清 JPG 存在本目录。plates/atlas.pdf 是九页研究图册，plates/study.html 是考证全文。
旧图与精绘的参照表、问题清单、上一版全城底稿和留白索引均可离线查阅。
外部文献、PDF 中的网页链接及标有「在线」的旧版全城浏览器需要联网。

研究版　宫城与御道 1.0　　网站版　axis-r36.1
专题　https://mechgouki.github.io/luoyang-city/axis-r36/index.html
''')
files=sorted(p for p in root.rglob('*') if p.is_file() and p.name!='SHA256SUMS')
write(root/'SHA256SUMS',''.join(sha256(f.read_bytes()).hexdigest()+'  '+str(f.relative_to(root))+'\n' for f in files))
out=Path('北魏洛阳_R36.1-R36.2_离线图集.zip')
with ZipFile(out,'x') as z:
    for f in [root/'index.html']+[p for p in files if p.name!='index.html' or p.parent!=root]+[root/'SHA256SUMS']:
        z.write(f,str(f.relative_to(root.parent)),compress_type=ZIP_STORED if f.suffix in ['.jpg','.svgz'] else ZIP_DEFLATED)
with ZipFile(out) as z:
    assert not z.testzip()
    assert len(z.namelist())==len(files)+1
    print(out,len(files)+1,out.stat().st_size,sha256(out.read_bytes()).hexdigest())
