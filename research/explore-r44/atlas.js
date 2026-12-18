import {draw} from './plates.js';

const $=id=>document.getElementById(id);
const escape=s=>String(s).replaceAll('&','&amp;').replaceAll('<','&lt;').replaceAll('>','&gt;').replaceAll('"','&quot;');
const read=async file=>{const r=await fetch('./'+file);if(!r.ok)throw Error(file);return r.json();};
const book='https://zh.wikisource.org/zh-hans/洛陽伽藍記/';
const refs={
  c1:['《洛阳伽蓝记》卷一 · 城内',book+'卷一'],
  c3:['《洛阳伽蓝记》卷三 · 城南',book+'卷三'],
  c4:['《洛阳伽蓝记》卷四 · 城西',book+'卷四'],
  gate:['钱国祥 · 汉魏洛阳城宫城调查中的新发现及其结构','https://iwate-u.repo.nii.ac.jp/record/14433/files/arhs-v5p1-22.pdf#page=14'],
  palace:['洛阳市考古研究院 · 太极殿遗址','https://lykgyjy.museumcloud.com.cn/xueshu/739.html'],
  yong:['奈良国立文化财研究所 · 北魏洛陽城永寧寺址の調査','https://repository.nabunken.go.jp/dspace/bitstream/11177/5227/1/AN00181387_1995_2_3.pdf#page=1'],
  river:['李彦军 · 《洛阳伽蓝记》的园林研究，水系部分','https://ygx.sxu.edu.cn/db/学位/D324520.pdf#page=71'],
  geom:['B 视角 · 项目坐标与院界','scene.json'],
  cam:['B 视角 · 12 个投影参考点','reference.json'],
  axis:['R36 · 宫城与御道','../axis-r36/index.html'],
  near:['R29 · 宫前尺度校核','../core-r29/index.html'],
  water:['R39 · 道路与水系','../crossings-r39/index.html'],
  sites:['R41 · 佛寺分布与原始目录','../temples-r41/index.html#map/T01']
};
const chapters=[
  ['全城尺度',[['scale','全城底图'],['view','北望视角'],['avenue','御道量距'],['heights','塔殿同尺']]],
  ['宫城官署',[['palace','宫城中轴'],['offices','御道两侧']]],
  ['里坊市井',[['homes','里坊'],['market','大市']]],
  ['佛寺形制',[['T01','永宁寺'],['T38','景明寺'],['T34','平等寺']]],
  ['洛水舟桥',[['bridge','永桥'],['cargo','舟货与市肆']]]
];
const pages={
  scale:{
    title:'从洛水到宫城', intro:'顺着洛水上的永桥向北，穿过宣阳门，才能望见宫城。图下可按编号查院界，比较任意两处的间距。',
    stats:[['68 处','模型院址'],['2,278 对','逐对比较'],['9 m','最小净距']],
    claims:[['C','以阊阖门为原点。底稿包含 16 处御道院落、21 处宅里、11 处宫苑、18 处寺院和 2 处市场。图中空白仅表示未纳入这组院界。'],
      ['模型','逐对检查旋转后的院界，未发现叠压。另核对 45 条道路、16 组水线与 3 组墙线，共 285 段。检查范围限于所列图形。'],
      ['D','用图下表单比较任意两处院界。模型中的净距不能直接换算成画面留白，透视会压缩远处的间隔。']],
    refs:['geom','water','sites'],next:[['view','看北望视角'],['heights','比较塔殿'],['avenue','从永桥入城']]
  },
  view:{
    title:'同一座城，换到北望视角',intro:'把相同的院界投到 B 视角。前景的永桥伸向城内，北端的三道宫门被压在很短的一段里。圆点是计算参考点。',
    stats:[['1,500 m','假设视点高度'],['22.82°','俯角'],['35 mm','焦距']],
    claims:[['模型','同一组 12 个参考点经二维投影复算，与存档一致。近处与远处的地面比例各不相同，量距请用全城底图。'],
      ['D','永宁寺塔刹顶按绘图参数 147 米演示。塔高、视点与地平面均为试绘条件。'],
      ['D','《晴岚》是艺术稿，画中标记按画面设置。这张图只核对原绘图模型的视角和相互靠近的程度。']],
    refs:['cam','geom'],next:[['scale','回到地面量距'],['T01','塔院尺度']]
  },
  heights:{
    title:'塔和殿有多高',intro:'将九层木塔和太极殿放在同一地平线上。两者使用同一比例。图上左右间隔专为比较而排，不表示寺院与宫城的实际间距。',
    stats:[['38.2 m','塔座边长约值'],['147 m','刹顶试绘'],['32.8 m','殿顶试绘']],
    claims:[['A','塔座尺度有考古依据，地面以上的木构已不存。不能从台基宽度唯一推算塔高。'],
      ['原文','卷一记九层木塔、金刹、承露盘与檐下金铎。记载中的丈尺、远望效果与模型高度分别处理。'],
      ['D','按 B 稿分层高程，塔顶至 131.8 米，金刹再高 15.2 米。正殿采用台高 7.32 米、柱身约 12.53 米及重檐假设。屋架与开间均为示意。']],
    refs:['c1','yong','palace','geom'],next:[['T01','看永宁寺'],['palace','看太极殿'],['view','比较透视']]
  },
  avenue:{
    title:'沿铜驼街入宫',intro:'从永桥北端至宣阳门，是城南御道。入宣阳门后沿铜驼街北行，直抵阊阖门。两段可分别量读。',
    stats:[['1,259 m','北岸至城门'],['1,845 m','城门至宫门'],['54 m','城内路幅假设']],
    claims:[['原文','卷三从宣阳门外四里写到洛水浮桥。保留原文里数，不由一条记载反推全城通用里长。'],
      ['C','模型把宣阳门与阊阖门放在同一轴上。桥头略向东偏，南段路幅按 35 米演示。'],
      ['D','色块是本次检查的院落外框。铜驼街距两侧院界的余地包含路侧空间，不能据此新增道路。']],
    refs:['c1','c3','axis'],next:[['offices','御道两侧'],['bridge','看永桥'],['scale','比较院距']]
  },
  palace:{
    title:'三道宫门之后',intro:'自阊阖门向北，先过两重宫门，再穿过开阔前庭抵达太极殿。图下可以调出旧参考位置作比较。',
    stats:[['95 m','一门至二门'],['80 m','二门至三门'],['约 460 m','一门至正殿']],
    claims:[['A','考古报告记二号门在阊阖门北 95 米，三号门再北 80 米。二号门台基约 44.5 × 24 米。三号门仅部分保存。'],
      ['B','宫门遗址与文献所述宫前御道相互印证。二、三号门的古名仍有推定成分，图中沿用编号。'],
      ['C','按研究院所记约 460 米布置太极殿，三号门至殿得 285 米，与调查文中约 300 米相差 15 米。另存旧参考点距阊阖门 573.88 米。'],
      ['D','正殿台基在模型中取 100.35 × 60 米。东西堂、配廊、殿顶和庭植沿用试绘尺度。']],
    refs:['palace','gate','axis'],next:[['offices','读官署次序'],['avenue','南望铜驼街']]
  },
  offices:{
    title:'御道东西的官署',intro:'以永宁寺为线索辨认宫前街区。寺东的太尉府与御道东侧的官署隔街相对。两列建筑按文献先后排列。',
    stats:[['西侧','右卫府起'],['东侧','左卫府起'],['无尺','方位关系图']],
    claims:[['原文','卷一写寺东有太尉府，北邻御史台，南界昭玄曹。御道一侧列右卫府、太尉府和将作曹，另一侧由左卫府到司徒府、国子学等。'],
      ['C','把沿街次序与寺旁的三条邻接关系分开表达。图中的横向对齐仅为排版，不能据此认定门对门。'],
      ['D','卫府以双侧院表现，国子学留讲堂，作曹设成组作屋，太社只作坛地。未把官名逐一套给底稿的 16 处院框。']],
    refs:['c1','near'],next:[['palace','看宫城'],['T01','入永宁寺']]
  },
  homes:{
    title:'一坊之内，四种院落',intro:'用同一把尺比较府第、小院、作坊与仓院。观察门朝哪里开、前后院相隔多远，以及货物如何离开街面进入后院。',
    stats:[['三进','府第示意'],['12 户','小院样例'],['4 类','空间比较']],
    claims:[['原文','卷四叙寿丘里王公园宅，又记市东工巧与商贩。两类记载分别提供园宅、营生的线索。'],
      ['D','府第把池园置于正院侧边。普通小院改变面宽、偏门、厢房与树木。南侧一排是前铺后作，另一排留出装卸场。'],
      ['D','此处为同尺度样例拼排，户数、院宽和同坊并置只作比较，不能据此给画面中的里坊定名或估算人口。']],
    refs:['c4','geom'],next:[['market','去大市'],['cargo','看舟货转运']]
  },
  market:{
    title:'大市与市东诸里',intro:'城西大市把交易、储货、手工业组织在一张试绘图上。市东和市南的不同生计，来自卷四对周边里坊的描述。',
    stats:[['320 m','底稿框宽'],['251 m','底稿框深'],['约 8 ha','模型面积']],
    claims:[['原文','通商、达货二里在市东，记工巧和屠贩。调音、乐律二里在市南，记丝竹与歌乐。'],
      ['C','项目以 M01 表示大市。原文另有周回八里的记载。图框仅为模型选区，不能充当整座市场的真实边界。'],
      ['D','上部排库，下部安排作坊，中部设棚，留出十字通道。市内分区与摊位数量均为场景推演。']],
    refs:['c4','geom'],next:[['homes','比较坊院'],['cargo','洛南四通市']]
  },
  bridge:{
    title:'永桥的两岸',intro:'北面通往宣阳门，南面通往洛南。关掉桥面，可看到承托木板的舟列，以及它与两侧行舟的区别。',
    stats:[['368.81 m','底稿桥头间距'],['44 艘','承桥舟假设'],['10.51 m','桥面宽假设']],
    claims:[['原文','卷三记永桥为洛水上的浮桥，两岸立有华表，过桥南行可至四夷馆一带。'],
      ['C','两端落在 B 稿的两条假设岸线上。岸线时段、渡口位置和过水关系待考，未补接水路。'],
      ['D','承桥舟长取 20.4 米，两端各内收 7.5 米。木板覆盖与行舟避让为结构示意，不能据图推出通航孔或桥梁承载力。']],
    refs:['c3','water','geom'],next:[['cargo','看货运'],['avenue','由桥北上']]
  },
  cargo:{
    title:'从船舷到市肆',intro:'分开看沿水行舟、岸边转运和入市交易。虚线仅示意陆上搬运，水运史料没有给出图中装卸点的精确位置。',
    stats:[['水上','行舟'],['岸边','卸货与仓储'],['市内','分售']],
    claims:[['原文','卷三记洛南四馆、四里与四通市，民间又称永桥市。这里售卖伊、洛两水出产的鱼。卷四的城西大市另画。'],
      ['文献','关于洛水、阳渠和都城供给的水系研究可说明漕运背景。它不能证明官粮在永桥旁卸载，亦不能确定商船与漕船共用同一泊位。'],
      ['D','图中货船、木台、短途车运、仓院和摊肆构成一种转运场景。没有将这一过程写入全城路水网络。']],
    refs:['c3','c4','river','water'],next:[['bridge','永桥结构'],['market','城西大市']]
  }
};
function monastery(r) {
  const p=data.plots.find(a=>a.id===r.id);
  const yong=r.id==='T01';
  const claims=[[yong?'A':'原文',r.fact],['年代',r.phaseText]];
  if(yong)claims.push(['B','文献记九层木塔，勘探与发掘给出了南门、塔址和北侧建筑的次序。北侧夯土的功用仍需辨析。'],
    ['C','1963 年勘探范围约 215 × 305 米。底稿为 212 × 301 米，宽差 3 米、深差 4 米。图按底稿，北向沿寺轴。']);
  else if(p)claims.push(['C','院框只承接既有方位候选。图上的米数来自 B 稿，不能作为寺墙的发掘尺寸。']);
  if(p)claims.push(['D',r.choice]);
  if(r.note)claims.push(['校记',r.note]);
  return {title:r.name, intro:r.focus+'。'+(p?r.towerStatus+'。'+(r.tower==='0'?'图中未设塔符，保留有无塔的讨论空间。':'可对照下方目录，逐寺查看形制与年代。'):'本条保留文献记录，不在盛时底图补置院址。'),
    stats:p?[[r.id,r.zone],[p.box[2]+' × '+p.box[3]+' m','底稿宽 × 深'],[r.kind,'院落类型']]:[[r.id,r.zone],[r.phase,'时段'],['未落位','院址']],
    claims,refs:[[ '《洛阳伽蓝记》卷'+r.juan+' · 底本',r.url],...(yong?['yong']:[]),
      ['R41 · 本寺旧档','../temples-r41/index.html#'+r.id]],
    note:r.ref,next:[['scale','回全城'],[yong?'T38':'T01',yong?'对照景明寺':'对照永宁寺']]};
}


let scene,data,records,id,entry;
const settings={water:true,roads:true,sites:true,old:true,deck:true};
const display={water:'水系',roads:'道路',sites:'院址与市场',old:'对照旧参考点',deck:'覆盖桥面'};
const flags={scale:['water','roads','sites'],avenue:['water','roads','sites'],view:['water','roads','sites'],palace:['old'],bridge:['deck']};
let zoom=1,marked=true,chosen=[];
const tabs=rows=>rows.map(([key,title])=>'<a href="#'+key+'"'+(id===key?' aria-current="page"':'')+'>'+escape(title)+'</a>').join('');
const tint={'御道院落':'#b88c5a','宅里':'#819973','宫苑':'#bc6b50','市':'#c28a33','寺院':'#386760'};
function paint(){
  $('drawing').innerHTML=draw(id,scene,data,entry,chosen,settings);
  $('drawing').classList.toggle('mute',!marked);
}
function resize(target) {
  const box=$('pan'),ratio=(box.scrollLeft+box.clientWidth/2)/box.scrollWidth;
  const center=(box.scrollTop+box.clientHeight/2)/box.scrollHeight;
  zoom=Math.max(1,Math.min(5,target));
  $('drawing').style.width=(zoom*100)+'%';
  const full=document.body.classList.contains('expanded');
  const svg=$('drawing').querySelector('svg');
  if(svg)svg.style.width=full?'min(100%, '+(zoom*box.clientHeight*960/692)+'px)':'100%';
  box.scrollLeft=ratio*box.scrollWidth-box.clientWidth/2;
  box.scrollTop=center*box.scrollHeight-box.clientHeight/2;
  $('size').textContent=Math.round(zoom*100)+'%';
  $('more').disabled=zoom===5;
  $('less').disabled=zoom===1;
}
function full(on){
  document.body.classList.toggle('expanded',on);
  $('big').setAttribute('aria-pressed',String(on));
  $('big').textContent=on?'退出':'大图';
  document.querySelectorAll('header,#intro,#chapters,aside,#list,.guide,.downloads,footer,#options,#legend,#measure').forEach(node=>node.inert=on);
  resize(1);
  if(on)$('big').focus();
}
$('big').onclick=()=>full(!document.body.classList.contains('expanded'));
document.addEventListener('keydown',e=>{if(e.key==='Escape' && document.body.classList.contains('expanded'))full(false);});
window.addEventListener('resize',()=>resize(zoom));
$('names').onclick=()=>{
  marked=!marked;$('names').setAttribute('aria-pressed',String(marked));$('drawing').classList.toggle('mute',!marked);
};
$('more').onclick=()=>resize(zoom+.5);
$('less').onclick=()=>resize(zoom-.5);
$('size').onclick=()=>resize(1);
$('save').onclick=()=>{
  const copy=$('drawing').querySelector('svg').cloneNode(true);
  copy.setAttribute('width','1920');copy.setAttribute('height','1384');copy.removeAttribute('style');
  if(!marked)copy.querySelector('[data-annotations]').remove();
  copy.querySelectorAll('a').forEach(a=>a.replaceWith(...a.childNodes));
  const link=document.createElement('a');
  link.href=URL.createObjectURL(new Blob([new XMLSerializer().serializeToString(copy)],{type:'image/svg+xml;charset=utf-8'}));
  link.download='Luoyang-R44-'+id+'.svg';
  document.body.append(link);link.click();link.remove();setTimeout(()=>URL.revokeObjectURL(link.href),30000);
};
function measure(){
  const court=id==='scale';
  const items=court?data.plots.map(p=>[p.id,p.id+'　'+p.name]):Object.keys(data.controls).filter(k=>k!=='塔刹顶').map(k=>[k,k]);
  const options=items.map(([k,v])=>'<option value="'+k+'">'+escape(v)+'</option>').join('');
  $('measure').innerHTML='<div class="pair">'+(court?['院界甲','院界乙']:['起点','终点']).map((t,i)=>'<label>'+t+'<select id="point'+i+'">'+options+'</select></label>').join('')+'</div><div role="status" id="answer"></div>';
  const [one,two]=[$('point0'),$('point1')];
  one.value=court?'T01':'永桥北端';two.value=court?'C03':'阊阖门';
  function update(){
    const a=one.value,b=two.value;
    if(court){
      chosen=[...new Set([a,b])].map(id=>data.plots.find(p=>p.id===id));
      const d=chosen.length===1?0:data.pairs.find(([i,j])=>i===a&&j===b||i===b&&j===a)[2];
      $('answer').textContent='院界最短净距　'+d.toFixed(2)+' m　·　'+a+' 最近的是 '+chosen[0].near+'（'+chosen[0].gap.toFixed(2)+' m）';
      paint();
    }else{
      const [x,y]=data.controls[a],[u,v]=data.controls[b];
      $('answer').textContent='地面直线距离　'+Math.hypot(x-u,y-v).toFixed(2)+' m　·　不计绕行与起伏';
    }
  }
  one.onchange=two.onchange=update;
  update();
}
function filter(){
  const q=$('search').value.trim().toLowerCase(),p=$('period').value,status=$('mode').value;
  const filtered=data.temples.filter(r=>
    (!q||(r.id+r.name+r.display+r.zone).toLowerCase().includes(q))&&
    (!p||String(r.period)===p)&&
    (!status||(status==='works'?r.mapped&&r.tower.startsWith('工'):r.mapped===(status==='yes'))));
  $('entries').innerHTML=filtered.map(r=>'<a href="#'+r.id+'" class="'+(r.mapped?'mapped':'')+'"'+(id===r.id?' aria-current="page"':'')+'>'+r.id+' '+escape(r.name)+'<small>'+r.phase+' · '+(r.mapped?'有院图':'未落位')+'</small></a>').join('')||'<p>没有符合条件的记录。</p>';
  $('result').textContent=filtered.length+' / 86 条';
}
$('search').oninput=filter;$('mode').onchange=$('period').onchange=filter;
$('reset').onclick=()=>{$('period').value=$('mode').value=$('search').value='';filter();};
function route(){
  if(document.body.classList.contains('expanded'))full(false);
  const key=location.hash.slice(1);
  id=records.has(key)||Object.hasOwn(pages,key)?key:'scale';
  entry=records.get(id);
  const sheet=entry?monastery(entry):pages[id];
  const chapter=entry?3:chapters.findIndex(([,tabs])=>tabs.some(([k])=>k===id));
  document.title=sheet.title+' · 盛时洛阳图集';
  $('chapters').innerHTML=chapters.map(([title,list],i)=>'<a href="#'+list[0][0]+'"'+(i===chapter?' aria-current="page"':'')+'><i>0'+(i+1)+'</i>'+title+'</a>').join('');
  $('detail').innerHTML=tabs(chapters[chapter][1])+(entry?'<a href="#list" id="catalog">查 86 条</a>':'');
  if(entry)$('catalog').onclick=e=>{e.preventDefault();$('list').scrollIntoView();$('search').focus({preventScroll:true});};
  $('eyebrow').textContent='盛时洛阳　/　图 '+['一','二','三','四','五'][chapter]+'　'+chapters[chapter][0]+(entry?'　'+id:'');
  $('title').textContent=sheet.title;
  $('summary').textContent=sheet.intro;
  $('facts').innerHTML=sheet.stats.map(([n,t])=>'<div><strong>'+escape(n)+'</strong>'+escape(t)+'</div>').join('');
  $('claims').innerHTML='<h3>读图依据</h3>'+sheet.claims.map(([k,v])=>'<div class="claim"><b class="'+(k.length>1?'text':k.toLowerCase())+'">'+k+'</b><span>'+escape(v)+'</span></div>').join('');
  $('sources').innerHTML='<h3>查阅出处</h3>'+sheet.refs.map(ref=>{
    const [t,url]=typeof ref==='string'?refs[ref]:ref;
    return '<a href="'+escape(url)+'" target="_blank" rel="noopener">'+escape(t)+' ↗</a>';
  }).join('')+(sheet.note?'<small>'+escape(sheet.note)+'</small>':'');
  $('further').innerHTML=tabs(sheet.next);
  $('layout').hidden=false;$('loading').hidden=true;
  $('list').hidden=!entry;
  if(entry)filter();
  const dossier=entry&&!entry.mapped;
  $('pan').classList.toggle('archive',!!dossier);
  $('tools').hidden=!!dossier;
  $('options').innerHTML=(flags[id]||[]).map(k=>'<label><input type="checkbox" name="'+k+'" '+(settings[k]?'checked':'')+'>'+display[k]+'</label>').join('');
  $('options').onchange=e=>{settings[e.target.name]=e.target.checked;paint();};
  $('legend').innerHTML=['scale','avenue','view'].includes(id)?Object.entries(tint).map(([t,c])=>'<span><i style="background:'+c+'"></i>'+t+'</span>').join(''):'';
  if(id==='scale')$('legend').innerHTML+='<span><i style="border:2px solid #b32f19"></i>所选两处</span>';
  if(!dossier)$('legend').innerHTML+='<span>A 考古 · B 互证 · C 方位推定 · D 类比推绘</span>';
  $('measure').innerHTML='';chosen=[];
  if(dossier){
    $('drawing').innerHTML='<article class="dossier"><b>仅录文献　/　'+escape(entry.zone)+'</b><h2>'+escape(entry.decision)+'</h2><p>'+escape(entry.choice)+'</p><p>'+escape(entry.ref)+'</p><a href="#T01">查看已有院图 →</a></article>';
  }else{
    paint();
    if(['scale','avenue'].includes(id))measure();
  }
  resize(1);
  $('layout').dataset.sheet=id;
  window.scrollTo(0,0);
}
async function init(){
  [scene,data]=await Promise.all([read('scene.json'),read('study.json')]);
  records=new Map(data.temples.map(r=>[r.id,r]));
  window.addEventListener('hashchange',route);
  $('entries').onclick=e=>{if(e.target.closest('a')?.hash===location.hash)window.scrollTo(0,0);};
  route();
}
init().catch(err=>{$('loading').hidden=false;$('loading').textContent='图版未能载入。请刷新，或使用下方的图表下载。';console.error(err);});
