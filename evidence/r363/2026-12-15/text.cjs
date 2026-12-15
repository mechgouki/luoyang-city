const fs = require('fs'), crypto = require('crypto');
const folder=process.env.REPO + '/research/places-r363/';
const audit=JSON.parse(fs.readFileSync(process.env.REPO+'/research/axis-r36/audit.json'));
const field=JSON.parse(fs.readFileSync('qa/results.json'));
const notes=[
['东郭 · 树下作场','旧图里，东郭的一排屋顶连同树影，在西郭又出现了一次。','让大树遮住院角，树下留出作场。两侧屋舍错开，巷子在院前转折。','作场是画面设想，不能据此辨认作坊或住户。'],
['西郭 · 田边小圃','沟南的屋列与城西另一处宅院有相同的瓦面和树影。','沿田边留一块斜畦小圃，侧屋随院落转向。保留北侧原水段和东边的直路。','没有增画由水段通往小圃的灌渠。'],
['西郭 · 果木庭院','这里的树冠、檐角和另一处屋舍成组重复。','把院子分成前后两进，偏转一侧屋脊，让果木从两层屋檐之间露出。','果木的品种和宅院的进数都属推绘。'],
['东郭 · 临路晒场','大路南边的一组屋瓦和墙角，与西边宅院重合。','保留上方横路，把厢房分排在晒场两侧。正屋退后，院门前留一条短巷。','晒物和檐下活动只表现初秋生活。'],
['大市南缘','沿摊棚向南看，旧图前景的屋檐和树梢相互透出，院墙也在半途消失。','从摊棚过横巷，逐排分开院门、瓦顶和树冠。看画面下方，树叶遮住屋檐，屋檐又压住后墙。','卷四记大市在西阳门外、御道之南。图中方位签沿用旧图，摊棚和民院不能用来圈定市界。'],
['东北池岸','两段浅色道路抵到一片均匀的蓝色，容易让人把它们连成一条穿池的路。','水中央留出天光，岸边画树影、苇草与浅滩。南北两段路仍各止于岸边，草丛遮住路端。','道路与池面来自不同方案。是否曾经通行仍待考，图中没有补桥。'],
['洛水沙洲','旧图两片沙洲各有一道近乎等宽的亮边，像浮在水面的白圈。','保留两洲间的水面。沿已有沙色范围分出湿沙、干沙和稀疏草丛，让反光随浅滩断续出现。','两洲是旧画中的景物，不能据其轮廓确定北魏河床或水位。'],
['洛水弯岸','弯道外侧的一条黄边宽窄相近，亮浪到岸边突然中断。','沿原有弯势，把近水的柳影、芦苇和露滩分开。树下水色转暗，亮纹在开阔处渐密。','保留原水道资料，未增加渡口或码头。画出的树影不能说明当时水流速度。'],
['北坡林缘','旧图的树带直压到田边，林木和屋顶之间露出几级方折。','顺坡保留两处开敞的草地，用疏木和矮灌丛接到田畦。远处山脊沿用底图。','林缘的疏密属于景观推绘，不能据图量取古代林地范围。'],
['东南田宅','农田与房前地沿一条长直线叠在一起，部分瓦顶被田垄切断。','把窄埂接到树下空地。田畦起止略有错落，院落收在树丛后面，留下晒物和出入的地方。','田埂与院落表现城乡过渡，不能据此划定外郭边界。']
];
const data={...field, delta_sha256:crypto.createHash('sha256').update(fs.readFileSync(folder+'city.dat')).digest('hex'),
original:'https://zh.wikisource.org/wiki/洛陽伽藍記/卷四',
regions:field.regions.map((r,i)=>{
 const row=audit.items[+r.id.slice(0,2)-1], [name,before,after,limit]=notes[i];
 let focus=r.window ? [r.window[0]+48,r.window[1]+28] : row.pixel;
 return {...r,name,issue:row.title,before,after,limit,focus,grade:row.grade};
})};
fs.writeFileSync(folder+'register.json',JSON.stringify(data,null,2)+'\n');
fs.writeFileSync(folder+'record.js','const edition = '+JSON.stringify(data)+';\n');
