'use strict';
const $ = id => document.getElementById(id);
const svg = $('map');
const clay = '#965432', blue = '#236b86', ink = '#194839', gold = '#b3331d', paper = '#f7f3e7';
const fields = {
  east: ['三座桥与两处交会','黄学超图 4 · 原图方向｜褐色为路缘，蓝色为水线，虚线是东汉解释。文字随原图标注，不作建筑坐标。',
    '马市石桥跨阳渠，十字路口在桥北。旅人桥跨七里涧，涧渠汇口在桥南。两组上下差分别为 31 和 33 个原图像素，不折算里程。',
    ['S26-J-JIAN','S26-J-MASHI','S26-J-QILI','S26-J-PAIR','JW26-QL']],
  pond: ['鸿池陂 · 西渠、沟口与东岸','塩沢裕仁转载勘察图七 · 按原图方向，未转为北向上｜绿圈标出不同笔画的同一顶点。',
    '西渠靠近池岸，两处自然沟各留两壁。东渠两缘在图上触及东岸线，不能据此判定通水。调查者对于截断关系的解释有分歧，池南与东侧另一池沼均不补画。',['JW26-HC','W30','JW26-QL']],
  corridor: ['从建春门到鸿池陂一带','区域图 · 北在上｜实线为调查汇编的北道，虚线为作者推定的南道。褐线是另一来源的路笔。',
    '北道分四笔保留。建春门至白村北一带，图面追线约 3,182 米，调查记载残长 3,800 米。两次取段起讫不同，不能按差值延长。七里涧、陂岸只在局部图显示。',['W06','JW26-BC','W30','W31']],
  all: ['外郭十一道 · 逐段看起止','共同图面 · 北在上｜褐色为道路，空心圆为两端，蓝色为水笔。浅色细线为内城参照，虚线为推定或旧模型。',
    '道路编号 O01—O11。不同来源对同一路的画法并列，分段、重叠和错位原样保留。点击下方段号查看图框、起止和仍缺的证据。',['S26-J-NINE','JW26-WH','JW26-BC']],
  gaps: ['水线断在哪里','同一底图 · 原图像素｜圆标为水笔端点，褐色为实际可见的路笔。留白处不画连线。',
    '在同一图框内，把 14 笔外郭道路与 19 笔水线逐对检查，266 对均未直接相交。再看 12 组相邻端点，10 组分列路笔两侧，长分沟两处投影超出可见路段。断笔不排除历史上有桥。',['S26-J-PAIR','S26-J-CHANG','JW26-BC']],
  e: ['东郭 · 建阳里至小市','共同图面 · 北在上｜□ 里　△ 寺　◇ 市　蓝线为水，褐线为路。仅比较方位，标记大小无尺度。',
    '马市石桥以北，建阳里在大道西侧，绥民里在东侧。图中寺院和里名按相对关系布置，不推坊界。小市与马市分别读图，不能由名称互换位置。',['B02','JW26-QL','W06']],
  w: ['西郭 · 大市与四邻','共同图面 · 北在上｜□ 里　△ 寺　◇ 市　○ 相对方位组。蓝线为水，褐线为路。',
    '大市四面各有一组里名，每组只示方向，不在组内排序。大觉寺与宜年里在候选图上共用一个点。通商与达货一组保留「大货」异写。',['J26-BAIMA-SOUTH','JW26-WH','S26-J-CHANG']],
  west: ['白马寺里坊 · 六条街','相对关系 · 上北下南｜线段表达纵横方向，不用图中间距换算尺寸。',
    '三纵三横不延长成九处路口。居中纵街南接西阳门外大道的交会有发掘依据，位置还不能精确套回全城。图名指今遗址，不能据此给古坊或寺院定名。',['excavation','J26-BAIMA-SOUTH']],
  canal: ['十三里桥与长分桥','黄学超图 2 · 局部图示｜蓝线示水道，圆点为桥名标注位置。',
    '沿图中来水次序，先见十三里桥，再见长分桥。张方沟另存一笔，不移动支流起点去贴合桥符。古桥比定与分水工况另查原论。',['S26-J-CHANG','JW26-WH','B05']]
};
const windows = {all:[-5000,-5000,6800,3150],e:[1600,-2840,4800,880],w:[-3360,-3300,-180,380],corridor:[1500,-4450,17550,850]};
const symbols = {temple:'△',ward:'□',market:'◇',directional_group:'○'};
let d, area, selected, angle, ids, W, H, project, size;
const esc = s => String(s ?? '').replaceAll('&','&amp;').replaceAll('<','&lt;').replaceAll('>','&gt;').replaceAll('"','&quot;');
function source(url, text) {
  return /^https?:\/\//.test(url) ? '<a href="'+esc(url)+'" target="_blank" rel="noopener">'+esc(text || '查原文')+' ↗</a>' : esc(text);
}
function node(tag, attrs, text, parent=svg) {
  const el = document.createElementNS(svg.namespaceURI,tag);
  for(const [k,v] of Object.entries(attrs)) el.setAttribute(k,v);
  if(text != null) el.textContent=text;
  parent.append(el);
  return el;
}
function dot(p, color, r, k='', fill=paper) {
  const [cx,cy]=project(p);
  node('circle',{cx,cy,r,fill,stroke:color,'stroke-width':2,...(k?{'data-k':k}:{})});
}
function line(points, color, width, k, dash='') {
  node('polyline',{points:points.map(p=>project(p).join(',')).join(' '),fill:'none',stroke:color,
    'stroke-width':width,'stroke-linecap':'round','stroke-linejoin':'round','data-k':k,
    ...(dash?{'stroke-dasharray':dash}:{})});
}
function label(p,text,dy=0,anchor='middle',color=ink,dx=0,factor=1) {
  const [x,y]=project(p);
  node('text',{x:x+dx,y:y+dy,fill:color,'text-anchor':anchor,'font-size':size*factor,
    'font-family':'system-ui,sans-serif','font-weight':600,'paint-order':'stroke',stroke:paper,
    'stroke-width':4,'stroke-linejoin':'round','pointer-events':'none'},text);
}
function setup(bounds, north=false, pad=36) {
  W=svg.clientWidth<540?500:820;
  H= W===500?370:440;
  size=W===500?17:15;
  svg.replaceChildren();
  svg.setAttribute('viewBox','0 0 '+W+' '+H);
  const [x,y,x1,y1]=bounds;
  const factor=north ? -Math.sin(angle*Math.PI/180) : 1;
  const scale=Math.min((W-2*pad)/(x1-x),(H-2*pad)/(Math.abs(factor)*(y1-y)));
  project=([a,b])=>[W/2+(a-(x+x1)/2)*scale,H/2+(b-(y+y1)/2)*scale*factor];
  node('title',{},fields[area][0]);
  node('desc',{},fields[area][1]+' '+fields[area][2]);
  node('rect',{width:W,height:H,fill:paper});
  if(north) node('text',{x:W-42,y:26,fill:ink,'font-size':15},'北 ↑');
}
function gapView(){
  const g=d.gaps[Number(selected)], pts=g.ends, radius=42;
  const [x,y]=[0,1].map(i=>(pts[0][i]+pts[1][i])/2);
  setup([x-radius*1.5,y-radius,x+radius*1.5,y+radius],false,20);
  for(const id of [g.left,g.right,g.road]) line(d.segments[id].raw,id===g.road?clay:blue,3,selected);
  pts.forEach((p,i)=>{dot(p,blue,5);label(p,i?g.right:g.left,i?20:-9,i?'end':'start',ink,i?-12:12);});
}
function localView(){
  const frame={east:[0,0,957,404],pond:[0,0,676,274],west:[0,0,290,235],canal:[500,65,755,225]};
  setup(frame[area],false,area==='east'?18:33);
  const items=ids.map(k=>d.segments[k]);
  for (const s of items.filter(s=>s.raw.length>1)) {
    const road=area==='west'||/^(R24-O|H4-R31)/.test(s.id);
    const early=s.id==='R24-WH24-01-2';
    const color=selected===s.id?gold:road?clay:early?'#827e86':blue;
    line(s.raw,color,selected===s.id?4:area==='east'?1.8:3,s.id,early?'5 5':'');
    if(selected===s.id) for(const p of [s.raw[0],s.raw.at(-1)])dot(p,gold,4,s.id);
  }
  if(area==='pond'){
    d.shared.forEach(s=>dot(s.xy,ink,4));
    label([70,139],'西渠');label([197,0],'沟一',-9);label([313,0],'沟二',-9);
    label([322,180],'陂内',0,'middle',blue);label([552,26],'东渠',-22);
    label([393,242],'南岸未取',0,'middle','#716958');
  }
  if(area==='west'){
    for(const [p,t] of [[[145,21],'北横街'],[[145,181],'南横街'],[[24,77],'西纵街'],[[266,77],'东纵街'],[[145,78],'居中纵街'],[[194,134],'居中横街']]) label(p,t,0,t==='居中横街'?'start':'middle');
    label([145,238],'南接西阳门外大道 ↓');
  }
  if(area==='east'){
    const small=W===500;
    for(const [i,[t,x,y]] of d.readings.figure.labels.entries()){
      if(i>=3)continue;
      label([x,y],t,-66,i===0?'end':i===1?'middle':'start',ink,0,small ? .94 : 1);
    }
    label([117,167],'建春门石桥',-22,'middle',ink,-14,small ? .85 : 1);
    label([198,168],'桥北路口',-25,'start',ink,9);
    label([196,199],'马市石桥',48,'start',ink,6);
    label([760,175],'旅人桥',-15);
    label([747,208],'入渠口',32);
    label([510,203],'阳渠',25,'middle',blue);
    label([805,80],'七里涧',0,'end',blue,-12);
    label([510,174],'御道',-9,'middle',clay);
    label([186,314],'明悬尼寺',-16,'end',ink,-7,.9);
    label([186,314],'龙华寺',4,'end',ink,-7,.9);
    label([235,320],'马市',19,'start',ink,12,.9);
  }
  if(area==='canal'){
    label([636,117],'十三里桥',-12,'end');label([667,94],'长分桥',-18);
    label([692,177],'张方沟',18,'start',blue);
  }
  for(const s of items.filter(s=>s.raw.length===1)) dot(s.raw[0],s.id===selected?gold:ink,s.id===selected?7:4,s.id);
}
function cityView(){
  setup(windows[area],true,28);
  const on=k=>$(k).checked;
  const outer=Object.values(d.roads).flat();
  const marks=[];
  const context=d.groups.context;
  const water=area==='corridor'?d.groups.water.filter(k=>k.startsWith('R25-SH1-')):d.groups.water;
  const strokes=[...(on('roads')?[...context,...outer]:[]),...(on('water')?water:[])];
  function stroke(k){
    const s=d.segments[k], active=k===selected, road=s.domain==='road';
    const color=active?gold:context.includes(k)?'#bbae92':road?clay:blue;
    const dash=/推定|点划/.test(s.role)||s.stage==='前版复原模型'?'6 5':'';
    if(s.world.length>1) line(s.world,color,active?4:context.includes(k)?1.3:2.1,k,dash);
    if(active || (area==='all' && outer.includes(k)) || s.world.length===1 || area==='corridor'&&!road){
      for(const p of [s.world[0],s.world.at(-1)])dot(p,color,active?5:2.6,k);
    }
  }
  strokes.filter(k=>k!==selected).forEach(stroke);
  if(strokes.includes(selected))stroke(selected);
  if(area==='corridor' && on('water')){
    label([2380,0],'建春门外',-13,'start');
    label([6800,-540],'北道',-14,'middle',blue);
    label([10900,-3200],'南道推定',26,'middle',blue);
    label([13200,-1100],'陂区 · 岸线未套入',-22);
  }
  if(area==='all'){
    label([-2690,750],'西郭');label([3800,500],'东郭');label([840,2950],'北郭');label([475,-3400],'洛南方向',31,'end');
  }
  if(on('wards') && ['w','e'].includes(area)){
    for(const id of ids){
      const p=d.places[id];if(!p?.point)continue;
      const [x,y]=project(p.point);
      const r=p.kind==='market'?9:p.kind==='ward'?6:p.kind==='temple'?7:8;
      const color=id===selected?gold:p.kind==='temple'?'#814629':ink;
      const attr={'data-k':id,stroke:color,fill:paper,'stroke-width':2};
      if(p.kind==='ward')node('rect',{x:x-r,y:y-r,width:2*r,height:2*r,...attr});
      if(p.kind==='directional_group')dot(p.point,color,r,id);
      if(['market','temple'].includes(p.kind)){
        const shape=p.kind==='market'?[[0,-1],[1,0],[0,1],[-1,0]]:[[0,-1],[1,1],[-1,1]];
        node('polygon',{points:shape.map(([a,b])=>[x+a*r,y+b*r].join(',')).join(' '),...attr});
      }
      if(id===selected)marks.push(p);
    }
    const names=area==='w'?['洛阳大市','寿丘里范围','法云寺','宜年里']:['洛阳小市','建阳里','绥民里','崇义里','东安里','景宁里'];
    for(const p of Object.values(d.places)){
      if(p.point && names.includes(p.label) && !marks.some(m=>Math.hypot(...m.point.map((v,i)=>v-p.point[i]))<520))
        label(p.point,p.label.replace('范围',''),p.label==='绥民里'?-34:-14);
    }
    for(const p of marks){
      dot(p.point,gold,13,p.id,'none');
      const x=project(p.point)[0];
      label(p.point,p.label.split('〔')[0],-20,x<110?'start':x>W-110?'end':'middle',gold);
    }
  }
}
function draw(){
  if(windows[area])cityView();else if(area==='gaps')gapView();else localView();
  $('flat').setAttribute('aria-pressed',angle===90);
  $('tilt').setAttribute('aria-pressed',angle===55);
}

function name(k){
  if(area==='gaps')return d.gaps[k].label;
  const p=d.places[k], s=d.segments[k];
  if(p)return (p.point?symbols[p.kind]+' ':'只记录 · ')+p.label;
  return (windows[area]?k+' · ':'')+s.name;
}
function detail(){
  let html='';
  const p=d.places[selected],s=d.segments[selected];
  const title=t=>'<h3>'+esc(t)+'</h3>';
  const para=t=>t?'<p>'+esc(t)+'</p>':'';
  const cite=o=>'<p>'+source(o.url||o.source_url,o.locator)+'</p>';
  if(area==='gaps'){
    const g=d.gaps[selected];
    html=title(g.label)+para(g.status)+para('路笔 '+g.road);
    for(const [i,k] of [g.left,g.right].entries()){
      const z=g.offsets[i];
      html+=para(k+(i?' 起端':' 末端')+'（'+g.ends[i].join('，')+'）至路笔 '+z.px+' px'+(z.inside?'':'，最近处为路段端点'));
    }
    html+=para('取各端点到有限折线的最短图面距离。垂足超出线段时不延长。未推定桥址、接通或同期通行。')+cite(d.segments[g.road]);
  } else if(p) {
    const status=p.phase_states.includes('attested_by_528')?'至 528 年已有记载，始建年与连续使用另核。':'本期存续时间未落实。';
    const same=Object.values(d.places).filter(o=>o.id!==p.id&&p.point&&String(o.point)===String(p.point));
    html=title(p.label)+para((p.point?(p.kind==='directional_group'?'仅示群组方向。':'相对位置候选。'):'仅记录，不在图上落点。')+status)+para(p.unplaced_reason);
    if(same.length)html+=para('与'+same.map(x=>x.label).join('、')+'共用候选标记，位置未进一步区分。');
    html+=p.limits.map(para).join('');
    for(const r of p.relations){
      html+=para(r.pair.join(' · ')+'｜'+r.label)+ (r.uncertainty?'<small>'+esc(r.uncertainty)+'</small>':'');
    }
    html+=p.source_refs.filter(r=>r.url).map(cite).join('')+para('对象编号 '+p.id);
    if(!p.source_refs.some(r=>r.url))html+='<a href="../luoyang-homepage-plan-r18.html#view=all">回查全城平面依据</a>';
  } else {
    html=title(s.name)+para(s.id+'　'+s.frame);
    if(s.start && s.end)html+=para(s.start+' → '+s.end);
    html+=para(s.period)+para(s.limits);
    for(const k of s.records||[]){
      const r=d.records[k];
      if(r && k.startsWith('O'))html+=para(r.name+'待核 · '+r.missing);
    }
    html+=cite(s);
  }
  $('details').innerHTML=html;
  $('details').scrollTop=0;
  $('original').href=area==='east'?d.readings.figure.url:area==='west'?d.readings.excavation.url:
    area==='gaps'?d.segments[d.gaps[selected].road].url:p?'../luoyang-homepage-plan-r18.html#view=all':s.url;
}
function refresh(){
  $('pick').value=selected;
  for(const el of $('list').children)el.setAttribute('aria-pressed',el.dataset.k===selected);
  draw();detail();
  for(const el of svg.querySelectorAll('[data-k]')){
    const id=el.dataset.k;
    if(!ids.includes(id) && !(windows[area]&&Object.values(d.roads).flat().includes(id)))el.removeAttribute('data-k');
  }
  const hash=new URLSearchParams({view:area,id:selected,angle});
  for(const k of ['wards','water','roads'])if(!$(k).checked)hash.set(k,'0');
  history.replaceState(null,'','#'+hash);
}
function choose(k){
  if(!ids.includes(k))return;
  selected=k;
  if(windows[area]){
    const tag=d.places[k]?'wards':d.segments[k].domain==='water'?'water':'roads';
    $(tag).checked=true;
  }
  refresh();
}
function openView(view,id){
  area=Object.hasOwn(fields,view)?view:'east';
  const [title,legend,note,refs]=fields[area];
  $('title').textContent=title;
  $('key').textContent=legend;
  $('note').textContent=note;
  const city=Boolean(windows[area]);
  $('tools').hidden=$('layers').hidden=!city;
  $('wards').parentElement.hidden=!['w','e'].includes(area);
  for(const el of $('views').children)el.setAttribute('aria-pressed',el.dataset.view===area);
  const outer=Object.values(d.roads).flat();
  if(area==='gaps')ids=d.gaps.map((_,i)=>String(i));
  else if(area==='all')ids=outer;
  else if(area==='corridor')ids=d.groups.water.filter(k=>k.startsWith('R25-SH1-'));
  else if(city)ids=Object.keys(d.places).filter(k=>d.places[k].region_ids.some(r=>(area==='e'?['R04','R09']:['R02','R05']).includes(r)));
  else ids=d.groups[area];
  const initial={east:'S26-H4-B02',w:'object-w_dashi',e:'object-li_jianyang',pond:'R26-EASTOUT-SH7-BE',all:'LR07a',canal:'S26-H2-CHANG'};
  selected=ids.includes(id)?id:initial[area]||ids[0];
  $('pick').replaceChildren(...ids.map(k=>new Option(name(k),k)));
  $('list').replaceChildren(...ids.map(k=>{
    const b=document.createElement('button');b.dataset.k=k;b.textContent=name(k);return b;
  }));
  $('catalog-title').textContent=({all:'分段',gaps:'断口',w:'西郭对象与留档',e:'东郭对象与留档',east:'图上笔画与节点',pond:'沟壁与渠岸'})[area]||'分项回查';
  $('legend').textContent=city?'可切换平面与俯视投影。俯视只压缩南北方向，不表示高程。':'本图只在原图内对读，不与全城坐标拼接。';
  $('notes').innerHTML=refs.map(k=>{
    const n=d.junctions[k]||d.records[k]||d.readings.excavation;
    return '<details'+(refs[0]===k?' open':'')+'><summary>'+esc(n.name||'2025 年发掘 · 坊门辨认')+'</summary><p>'+
      esc(n.description||n.result||n.finding)+'</p><p>'+esc(n.limits||n.limit)+'</p>'+source(n.source_url||n.url,n.locator)+'</details>';
  }).join('');
  refresh();
}
function restore(){
  const q=new URLSearchParams(location.hash.slice(1));
  angle=q.get('angle')==='55'?55:90;
  for(const k of ['wards','water','roads'])$(k).checked=q.get(k)!=='0';
  openView(q.get('view'),q.get('id'));
}
function init(data){
  d=data;
  $('views').onclick=e=>{
    if(!e.target.dataset.view)return;
    for(const k of ['wards','water','roads'])$(k).checked=true;
    openView(e.target.dataset.view);
  };
  $('pick').onchange=e=>choose(e.target.value);
  svg.onclick=$('list').onclick=e=>{
    const k=e.target.dataset.k;
    if(k && windows[area] && !ids.includes(k) && d.segments[k]?.domain==='road' && Object.values(d.roads).flat().includes(k))openView('all',k);
    else choose(k);
  };
  $('flat').onclick=()=>{angle=90;refresh();};
  $('tilt').onclick=()=>{angle=55;refresh();};
  $('layers').onchange=refresh;
  $('save').onclick=()=>{
    const copy=svg.cloneNode(true);
    copy.setAttribute('width',W);copy.setAttribute('height',H+62);
    copy.setAttribute('viewBox','0 0 '+W+' '+(H+62));
    node('rect',{x:0,y:H,width:W,height:62,fill:paper},null,copy);
    node('text',{x:12,y:H+20,fill:ink,'font-size':15},'北魏洛阳 · '+fields[area][0]+' · '+(windows[area]?angle+'°':'独立图幅'),copy);
    node('text',{x:12,y:H+45,fill:ink,'font-size':13},'R31　图面关系研究　候选位置及断口均非实测复原',copy);
    const a=document.createElement('a');
    a.href=URL.createObjectURL(new Blob([new XMLSerializer().serializeToString(copy)],{type:'image/svg+xml'}));
    a.download='luoyang-'+area+'.svg';a.click();setTimeout(()=>URL.revokeObjectURL(a.href),5000);
  };
  window.addEventListener('resize',draw);
  window.addEventListener('hashchange',restore);
  restore();
}
fetch('study.json').then(r=>{if(!r.ok)throw Error(r.status);return r.json();}).then(init).catch(err=>{
  $('title').textContent='暂时无法展开分图，请刷新或下载下方数据。';throw err;
});
