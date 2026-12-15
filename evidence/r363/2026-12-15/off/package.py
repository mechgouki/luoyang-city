from pathlib import Path
from hashlib import sha256
from html import escape
from zipfile import ZipFile, ZipInfo, ZIP_DEFLATED, ZIP_STORED
import os,shutil,json,xml.etree.ElementTree as ET
repo=Path(os.environ['REPO'])
base=repo/'_site/light-r356'
pub=repo/'research/places-r363'
out=Path('work/R36.3')
deliver=Path('delivery'); deliver.mkdir(exist_ok=True)
out.mkdir(exist_ok=True)
def copy(p,n):
    (out/n).parent.mkdir(parents=True,exist_ok=True)
    shutil.copyfile(p,out/n)
def sha(p): return sha256(p.read_bytes()).hexdigest()
for n in ['style.css','record.js','register.json']:
    copy(pub/n,n)
for p in (pub/'plates').glob('*.webp'):copy(p,'plates/'+p.name)
copy(base/'geometry/anchors.json','anchors.json')
assert (out/'locator.jpg').exists() and (out/'overview.jpg').exists() and len(list((out/'tiles').glob('*.jpg')))==40
copy('work/R36.3-atlas.pdf','atlas.pdf')
copy('work/city.jpg','city.jpg')
edition=json.loads((pub/'register.json').read_text())
assert sha(out/'city.jpg')==edition['new_sha256']
assert sha(out/'anchors.json')==edition['geometry_sha256']
guide=(base/'geometry/control.svg').read_text().strip()
HTML=(pub/'index.html').read_text().replace('<script defer src="city.js"></script>','')
HTML=HTML.replace('href="../" id="home"','href="layers.html" id="home"').replace('href="../axis-r36/index.html#audit">全城审图','href="layers.html" id="layers">分层全城')
HTML=HTML.replace('<button id="city">下载全城图 <span>↓</span></button>','<a id="city" href="layers.html#clean" target="_blank" rel="noopener">全城净图 ↗</a>').replace('download="北魏洛阳_R36.3_同位图册.pdf">图册 PDF','target="_blank" rel="noopener">图册 PDF').replace('id="detail" download>下载局部 ↓','id="detail" target="_blank" rel="noopener">打开局部 ↗')
HTML=HTML.replace('查看原记录 ↗','原记录（在线）↗').replace('../light-r356/mobile.jpg','locator.jpg').replace('../light-r356/geometry/anchors.json','anchors.json')
HTML=HTML.replace('<span>北 ↑　全城位置</span>','<a id="where" href="layers.html">放到全城看 ↗</a>')
HTML=HTML.replace('全城图下载量约 32 MB。浏览器读取原图和局部修订数据，合成后先核对 SHA-256，再保存 JPEG。图册为十二页轻量版。','全城原幅和十二页高清图册随包保存在本机。打开「分层全城」可逐处调回旧貌，也可叠加地面参照。原记录、旧版专题和文献原文需联网。')
HTML=HTML.replace('href="../','href="https://mechgouki.github.io/luoyang-city/').replace('宫城与御道 ↗','宫城与御道（在线）↗')
(out/'index.html').write_text(HTML)
js=(pub/'viewer.js').read_text().replace("location.protocol === 'file:'","true")
js=js[:js.index("function download(href)")].replace("  $('detail').download='R36.3-'+id+'.webp';","")+"render();\n"
js=js.replace("frame.dataset.ready='no';","$('where').href='layers.html#'+id; frame.dataset.ready='no';")
(out/'viewer.js').write_text(js)
template=Path('off/reader.html').read_text().replace('<a href="city.jpg" download="北魏洛阳_R36.3_全城精绘.jpg">全城图 ↓</a>','<a href="layers.html#clean" target="_blank" rel="noopener">净图 ↗</a>').replace('href="atlas.pdf"','href="atlas.pdf" target="_blank" rel="noopener"').replace('<!--GROUND-->',guide.replace('<svg ','<svg id="baseguide" ',1))
(out/'layers.html').write_text(template)
svg=['''<svg xmlns="http://www.w3.org/2000/svg" xmlns:xlink="http://www.w3.org/1999/xlink" xmlns:inkscape="http://www.inkscape.org/namespaces/inkscape" width="15360" height="8640" viewBox="0 0 15360 8640" stroke-linecap="round" stroke-linejoin="round" font-family="Noto Sans CJK SC, PingFang SC, Microsoft YaHei, sans-serif">
<title>北魏洛阳 · 街坊与山水 R36.3</title>
<desc>开启编号图层可恢复相应区域原图。地面参照为项目读图依据，含候选线位。</desc>
<g inkscape:groupmode="layer" inkscape:label="全城原幅 · R36.3" id="city"><image x="0" y="0" width="15360" height="8640" xlink:href="city.jpg"/></g>''']
for r in edition['regions']:
    i=r['id']; x,y,w,h=r['crop']
    copy('work/'+i+'-old.png','original/'+i+'.png')
    svg.append(f'''<g id="old-{i}" style="display:none" inkscape:groupmode="layer" inkscape:label="{i.upper()}　{escape(r['name'])} · 恢复旧图"><image x="{x}" y="{y}" width="{w}" height="{h}" xlink:href="original/{i}.png"/></g>''')
svg.append('<g id="controls" style="display:none" inkscape:groupmode="layer" inkscape:label="地面参照 · R35.6">'+guide.split('>',1)[1].rsplit('</svg>',1)[0]+'</g></svg>')
(out/'全城分层.svg').write_text('\n'.join(svg))
ET.parse(out/'全城分层.svg')
(out/'读图说明.txt').write_text('''北魏洛阳　街坊与山水   R36.3
516—528 年 · 河阴之变前　　上北下南，左西右东

请先解压整个 R36.3 文件夹，保留目录结构。用桌面浏览器打开 index.html 或 layers.html 即可离线看图，无需安装程序。若手机文件预览器不运行网页脚本，请直接打开 atlas.pdf。

一　看十幅对照　index.html
选图号后点「左右对照」，拖动分界线。点「放到全城看」跳转到这一画框。10A 至 10D 是四对重复宅院中各重画的一处，11 至 16 依次为大市南缘、东北池岸、洛水沙洲、洛水弯岸、北坡林缘与东南田宅。局部网页图是预览，原尺寸细节见 city.jpg。「全城净图」可直接缩放查看不带画框的全城画面。「打开局部」会打开对应的本地预览文件。

二　在一张全图上比较　layers.html
点击名称居中看该处。勾选显示精绘，取消勾选将旧图原位覆盖到对应画框。滚轮或双指缩放，拖动移图，点「全城」复位。取消「画框与图号」可看净图。地面参照可以分组开关。视野达到原图的 18% 时，自动按需载入高清图块。40 个图块均保留 JPEG 原始系数。电脑上如需保存完整原图，请直接复制包内的 city.jpg。
原图与精绘切换用于比对画面，不会改写 city.jpg。参照线沿用原有的 28 项地面参照、24 组断口及候选方案。断口两端未补连。07—09 仍存疑。画中建筑、林木、田地、河岸和水色属于情景推绘，不据此新增历史定位或桥路。R36.2 宫城与御道仍为独立画幅。

三　文件
city.jpg　15,360 × 8,640 像素精绘全城图
atlas.pdf　12 页高清同位图册，含取样复核页
全城分层.svg　用 Inkscape 打开，默认显示精绘全城。开启对应编号图层可显露该处的旧图。建筑和树木按画框保存为位图，地面参照是可编辑的矢量图层。请把此文件与 city.jpg、original 文件夹放在同一目录。
register.json　十个画框、四对取样、变更量和精绘说明
anchors.json　沿用的地面参照与断口
SHA256SUMS　以上文件及全部阅读组件的 SHA-256 校验值

网页中指向旧版专题、审图记录和文献原文的链接需要联网。
https://mechgouki.github.io/luoyang-city/places-r363/index.html
''',encoding='utf-8-sig')
ls=sorted(p for p in out.rglob('*') if p.is_file() and p.name!='SHA256SUMS')
(out/'SHA256SUMS').write_text(''.join(sha(p)+'  '+p.relative_to(out).as_posix()+'\n' for p in ls))
zipfile=deliver/'北魏洛阳_R36.3_离线图集.zip'
with ZipFile(zipfile,'w') as z:
    for p in ls+[out/'SHA256SUMS']:
        info=ZipInfo('R36.3/'+p.relative_to(out).as_posix(),date_time=(2026,12,15,20,0,0))
        info.external_attr=0o100644<<16
        z.writestr(info,p.read_bytes(),compress_type=ZIP_STORED if p.suffix in ('.png','.jpg','.pdf','.webp') else ZIP_DEFLATED)
with ZipFile(zipfile) as z:assert z.testzip()==None
report={p.name:{'bytes':p.stat().st_size,'sha256':sha(p)} for p in [zipfile,out/'city.jpg',out/'atlas.pdf',out/'SHA256SUMS']}
report['count']=len(ls)+1
Path('qa/pack.json').write_text(json.dumps(report,ensure_ascii=False,indent=2)+'\n')
print(report)
