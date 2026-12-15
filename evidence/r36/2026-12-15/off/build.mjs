import fs from 'node:fs'
const data=(n)=>fs.readFileSync('work/layers/'+n).toString('base64')
const doc=JSON.parse(fs.readFileSync('city/research/axis-r36/register.json','utf8'))
const base=[
 ['earth','地表','D','底色和土面按初秋画面设定。'],
 ['lots','田畴与院地','D','地块边界用于组织景物，不能作为里坊四至。'],
 ['water','水线与岸缘','分级','保留本画幅内的水系笔画，未补接断口。'],
 ['roads','道路与城墙','分级','道路、城墙沿用 R35.6 图层，方向和长度分别查证。'],
 ['groves','树丛','D','以树群疏密区分街坊与园地。'],
 ['houses','匿名建筑','D','住宅及附房不定宅主。'],
 ['trees','庭院树','D','按院地与日照分配树冠。'],
 ['buildings','宫殿与门阙','B','母图构筑物示意，不能据此量面阔。'],
 ['light','斜光与远雾','D','初秋早晨的照明设定。']
].filter(([key])=>key!=='water'||!/water \S+ 0\s/.test(fs.readFileSync('work/layers.log','utf8')))
const yard='M189 1695 L522 1718 L476 2059 L353 2051 L341 2071 L259 2066 L251 2044 L132 2034 L150 1917 L153 1837 L170 1814 Z'
const front='M672 894 L1038 894 L1028 1142 L944 1143 L926 1210 L770 1210 L758 1142 L668 1141 Z'
const palace='M634 239 L1528 239 L1494 1143 L610 1140 Z'
const painted=[
 ['north','宫北园地','D','补绘园径与树丛，未据此推定宫城北界。','M639 0 H1537 L1527 240 H633 Z'],
 ['west','西侧街区','D','宫城西面宅院和巷道只表现建筑层次。','M0 0 H640 L634 240 L611 1141 H0Z'],
 ['east','宫东巷陌','D','保留宫东道路方向。巷陌与院墙依画面补足。','M1536 0 H1650 V1144 H1493 L1526 239Z'],
 ['dwellW','寺东及御道西侧','D','沿御道西侧安排不同进深的宅院，不指认宅主。','M0 1196 H786 L775 2200 H0Z '+yard],
 ['dwellE','御道东侧里坊','D','官署、屋宇与树冠的组合属于情景推绘。','M932 1196 H1650 V2200 H905Z'],
 ['terrace','太极殿与宫院','A / B','主殿台基取原图参照。东西堂试排，前庭与侧院布局按层次推绘。',palace+' M671 895 L1037 895 L1027 1141 L669 1139 Z'],
 ['avenue','宫前横街与御道','A / D','道路有原图参照。树列、车辙、行旅均为补绘。','M0 1139 H758 L770 1195 H926 L944 1141 H1650 V1198 H932 L907 2200 H774 L785 1198 H0 Z'],
 ['junction','三重宫门及双阙','A / B','阊阖门取原图参照。二号、三号门及双阙试排，楼身高度推绘。',front],
 ['abbey','永宁寺院','B','塔北佛殿与南门、西门按寺内关系排布。关掉木塔可见方台。',yard],
 ['spire','九层木塔','A / B','塔基承接原图，塔身分九层表现。为读图加高，不可反量。']
]

const guides=[
 ['pins','地面参照','15 点','白底为原图参照，金色为试排。定位点指地面，不指屋脊。'],
 ['edges','木塔九檐','9 道','由台基向上读数。塔顶刹盘不计入九檐。']
]
const uri=(s)=>'data:image/'+(s.endsWith('jpg')?'jpeg':'png')+';base64,'+data(s)
const im=(s,rect='x="0" y="0" width="1650" height="2200"',attrs='')=>'<image '+attrs+' '+rect+' preserveAspectRatio="none" xlink:href="'+uri(s)+'"/>'
const group=(d,inner,show=true)=>'<g id="L-'+d[0]+'" inkscape:groupmode="layer" inkscape:label="'+d[1]+' · '+d[2]+'" style="display:'+(show?'inline':'none')+'"><title>'+d[1]+' · '+d[3]+'</title>'+inner+'</g>'
let svg='<svg id="folio" xmlns="http://www.w3.org/2000/svg" xmlns:xlink="http://www.w3.org/1999/xlink" xmlns:inkscape="http://www.inkscape.org/namespaces/inkscape" viewBox="0 0 1650 2200" width="3960" height="5280" role="img" aria-label="由南望北的北魏洛阳宫城、御道和永宁寺。分区精绘与底稿可分别开关。"><title>北魏洛阳 · 宫城与御道　R36.2</title><desc>取 R35.6 原稿 x 6830，y 2440，宽 1650，高 2200。分区边界只是绘图蒙版。地上形制、植被、民居为情景推绘。底稿分级与来源详见专题研究页。</desc><defs>'+im('under.jpg',undefined,'id="plate"')
for(const [id,,,,d] of painted) if(d) svg+='<clipPath id="C-'+id+'"><path clip-rule="evenodd" fill-rule="evenodd" d="'+d+'"/></clipPath>'
svg+='</defs>'
for(const d of base)svg+=group(d,im(d[0]+'.png'))
for(const d of painted)svg+=group(d,d[0]==='spire'?im('spire.png','x="60" y="1600" width="350" height="350"'):'<use xlink:href="#plate" clip-path="url(#C-'+d[0]+')"/>')
let pts='',edges=''
const dot=(x,y,i,c,r=14)=>'<circle cx="'+x+'" cy="'+y+'" r="'+r+'" stroke="#422216" stroke-width="1.65" fill="'+c+'"/><text x="'+x+'" y="'+(y+5.4)+'" text-anchor="middle" font-size="16" font-family="sans-serif" fill="#132e28" font-weight="700">'+i+'</text>'
doc.anchors.forEach((a,i)=>{let [x,y]=a.pixel.map(n=>n/2.4);pts+='<g><title>'+a.name+' · '+a.grade+'</title>'+dot(x,y,i+1,a.grade==='A'?'#fff8ea':'#fed38a',15)+'</g>'})
doc.eaves.forEach(([u,v],i)=>{let y=v/2.4,x=u/2.4+35-i;for(let [c,w] of [['#3b2b1f',4],['#ffefcb',2]])edges+='<path d="M'+x+' '+y+' H410" fill="none" stroke="'+c+'" stroke-width="'+w+'"/>';edges+=dot(420,y,i+1,'#f9dc9a',10)})
svg+=group(guides[0],pts,false)+group(guides[1],edges,false)+'</svg>'
const selector=(arr,g)=>arr.map(d=>'<label title="'+d[3]+'"><input type="checkbox" data-kind="'+g+'" value="'+d[0]+'" '+(g==='notes'?'':'checked')+'/><span>'+d[1]+'</span><b>'+d[2]+'</b></label>').join('')
const html=fs.readFileSync('off/skin.html','utf8').replace('<!--BASE-->',selector(base,'base')).replace('<!--PAINT-->',selector([...painted].reverse(),'photo')).replace('<!--GUIDES-->',selector(guides,'notes')).replace('<!--LIST-->',doc.anchors.map((a,i)=>'<button type="button" data-pt="'+a.pixel.join(',')+'"><span>'+(i+1)+'</span>'+a.name+'　'+a.grade+'</button>').join('')).replace('<!--SVG-->',()=>svg)
fs.writeFileSync('work/exports/R36.2-分层审图.html',html)
console.log('base',base.length,'photo',painted.length,'notes',guides.length,html.length)
