'use strict';
const $=id=>document.getElementById(id), D=JSON.parse($('study').textContent);
const esc=t=>String(t??'').replaceAll('&','&amp;').replaceAll('<','&lt;').replaceAll('>','&gt;').replaceAll('"','&quot;');
const link=(u,t)=>/^https:\/\//.test(u)?'<a target="_blank" rel="noopener" href="'+esc(u)+'">'+esc(t)+'</a>':esc(t);
const byid=rows=>Object.fromEntries(rows.map(q=>[q.id,q]));
const views=Object.fromEntries(D.views.map(v=>[v[0],v])), gates=byid(D.gates), gaps=byid(D.gaps), axis=byid(D.axis), waters=byid(D.water);
const index=new Map(),crossings=byid(D.network.contacts),relations=byid(D.relations);
const footprints=byid(D.areas),grouped=Object.values(D.catalog).reduce((o,p)=>{
 if(p.label_xy)(o[p.label_xy.join(',')]??=[]).push(p.id);
 return o;
},{});
const districts={'33.4':'西郭','33.5':'东郭','33.6':'城南与洛南','33.7':'城北与外围','33.8':'全城校核'};
const areaOf=v=>v[0]==='overview'?'all':v[1];
const group={candidate:'文献候选',source:'图源参照',unplaced:'未定位'};
const families=[...new Set(Object.values(D.catalog).map(q=>q.family))];
const layers={remains:'墙垣',sites:'遗址与门符',road:'道路',water:'水道',places:'文献候选',old:'R18 旧签',aux:'异图对照',gaps:'断口',names:'地名',grid:'网格'};
const item=(k,t,kind)=>index.set(k,{t,kind});
for(const [k,p] of Object.entries(D.roads))item(k,p.name,'道路目录');
for(const [k,p] of Object.entries(D.junctions))item(k,p.name,'接口');
for(const [k,p] of Object.entries(crossings))item(k,p.a+' × '+p.b,'图笔接触');
D.gates.forEach(q=>item(q.id,q.name,'城门'));
D.axis.forEach(q=>item(q.id,q.name,'中轴'));
D.gaps.forEach(q=>item(q.id,q.label,'断口'));
Object.entries(D.catalog).forEach(([k,q])=>item(k,q.name,q.family));
D.water.forEach(q=>item(q.id,q.name,'水系'));
Object.entries(D.segments).forEach(([k,q])=>item(k,q.name,'路水图元'));
Object.entries(D.features).forEach(([k,q])=>item(k,q.label,q.layer==='candidate'?'旧签':'遗址图元'));
for(const [k,p] of Object.entries(D.local))item(k,p.name,'局部图元');
for(const [k,p] of Object.entries(relations))item(k,p.label,'文献关系');
const name=k=>index.get(k)?.t??k, btn=(k,t)=>'<button data-id="'+esc(k)+'">'+esc(t||name(k))+'</button>';
const links=keys=>keys.filter(k=>index.has(k)).map(k=>btn(k)).join('');
const refs=s=>s.split(' ').map(k=>link(D.sources[k][1],k)).join(' ');
const para=s=>s?'<p>'+esc(s)+'</p>':'', h=s=>'<h3>'+esc(s)+'</h3>';
const plot=$('plot'),catalog=D.catalog;
let current,selected='',z=1,ox=0,oy=0,visible={},svg,down=null,dragged=false,zoomFrom=null;
const params=new URLSearchParams(location.hash.slice(1));
function save(){
 const args=new URLSearchParams({view:current[0]});
 if(selected)args.set('id',selected);
 args.set('layers',Object.keys(layers).filter(k=>visible[k]).join(','));
 if(z!==1||ox||oy)args.set('box',[z,ox,oy].map(x=>x.toFixed(3)).join(','));
 history.replaceState(null,'','#'+args);
}
function position(){
 $('pan').setAttribute('transform','translate('+ox+' '+oy+') scale('+z+')');
 if(!current[6]){$('scaleInfo').textContent='独立图框　'+z.toFixed(1)+' ×';save();return}
 const unit=current[7], target=unit/z, step=10**Math.floor(Math.log10(target));
 const size=[1,2,5,10].map(n=>n*step).sort((a,b)=>Math.abs(a-target)-Math.abs(b-target))[0];
 const w=size*z*1200/current[6],rc=$('scale').querySelectorAll('rect');
 rc[0].setAttribute('width',Math.max(178,w+40));
 rc[1].setAttribute('width',w);rc[2].setAttribute('width',w/2);
 $('scale').querySelector('text').textContent=Number(size.toFixed(3))+' 图面米';
 $('scaleInfo').textContent=z.toFixed(1)+' ×';
 save();
}
function apply(){
 svg.querySelectorAll('[data-layer]').forEach(g=>{
  const id=g.dataset.layer;
  const on=id==='placenames'?visible.names&&visible.places:visible[id];
  g.setAttribute('display',on?'inline':'none');
 });
 $('layers').querySelectorAll('input').forEach(b=>b.checked=visible[b.value]);
 position();
}
function point(p){
 const sc=1200/current[6];
 return [600+(p[0]-current[4])*sc,460+(current[5]-p[1])*sc];
}
function unroll(p){return typeof p[0]==='number'?[p]:p.flatMap(unroll)}
function renderView(id){
 current=views[id]||views.overview;
 const area=areaOf(current);
 for(const b of $('areas').querySelectorAll('button'))b.setAttribute('aria-pressed',b.dataset.area===area);
 for(const b of $('tabs').querySelectorAll('button'))b.hidden=b.dataset.part!==area;
 $('tabs').hidden=area==='all';
 $('layers').hidden=$('key').hidden=!current[6];
 $('special').textContent=({network:'紫圈为同图接触',jianchun:'红线为马市纵道',ritual:'红短线为南郊勘查图笔'})[current[0]]||'';
 z=1;ox=oy=0;selected='';
 $('tit').textContent=current[3];
 plot.innerHTML=D.drawings[current[0]];
 svg=plot.querySelector('svg');
 visible={};for(const k in layers)visible[k]=!!current[6]&&svg.querySelector('[data-layer="'+k+'"]').getAttribute('display')!=='none';
 $('tabs').querySelectorAll('button').forEach(b=>b.setAttribute('aria-pressed',b.dataset.view===current[0]));
 $('phase').value=$('grade').value=$('query').value=$('scope').value='';
 $('status').textContent='';
 results();intro();apply();
}
function intro(){
 const a=current;
 $('card').innerHTML='<div class="kicker">R'+a[1]+'　/　'+a[2]+'</div><h2>'+a[3]+'</h2><p class="lead">'+esc(a[8])+'</p>'+a.slice(9,12).map(r=>h(r[0])+para(r[1])).join('')+h('图上查证')+links(a[13].split(' '))+'<p>依据　'+refs(a[12])+'</p>';
}
function results(){
 const q=$('query').value.trim().toLowerCase(),scope=$('scope').value,grade=$('grade').value,phase=$('phase').value;
 if(!q&&!scope&&!grade&&!phase){$('list').innerHTML='';return}
 const hits=[];
 for(const [k,r] of index){
  const p=catalog[k],g=gates[k];
  if(scope==='全城目录'&&!p)continue;
  if(scope&&scope!=='全城目录'&&scope!==p?.region&&scope!==r.kind)continue;
  if(phase&&p?.phase!==phase)continue;
  if(grade&&(p||catalog[g?.key])?.placement_group!==grade)continue;
  if(q&&![k,r.t,g?catalog[g.key].name:'',p?.source_ref,p?.source_name,p?.region,p?.temporal_note,D.junctions[k]?.description].join(' ').toLowerCase().includes(q))continue;
  if(!scope&&['旧签','文献关系','局部图元'].includes(r.kind)&&!k.toLowerCase().includes(q||' '))continue;
  hits.push(btn(k,r.t).replace('</button>','<small>'+esc(p?group[p.placement_group]:k)+'</small></button>'));
 }
 $('list').innerHTML='<p>'+hits.length+' 项'+(hits.length?'':'　可清空条件重查')+'</p>'+hits.join('');
 $('list').scrollTop=0;
}
function focusKeys(keys,locs,center){
 if(!current[6]){
  const marks=[...svg.querySelectorAll('[data-key]')].filter(el=>el.dataset.key===selected);
  for(const el of svg.querySelectorAll('.selected'))el.classList.remove('selected');
  marks.forEach(el=>el.classList.add('selected'));
  position();return marks.length>0;
 }
 const points=[...locs];
 const paint=[];
 for(const k of keys){
  const s=D.segments[k],f=D.features[k],g=gaps[k];
  const shape=s?.world||f?.geometry.coordinates||g?.points;
  if(!shape)continue;
  const pts=unroll(shape);points.push(...pts);
  if(g||pts.length===1){locs.push(...pts);continue}
  const groups=f?.geometry.type==='MultiLineString'||f?.geometry.type==='Polygon'?shape:[pts];
  groups.forEach(line=>paint.push('<polyline points="'+line.map(p=>point(p).join(',')).join(' ')+'" fill="none" stroke="#c33320" stroke-width="5" opacity=".76"/>'));
 }
 if(center&&points.length){
  let xs=points.map(p=>point(p)[0]),ys=points.map(p=>point(p)[1]);
  const l=Math.min(...xs),r=Math.max(...xs),t=Math.min(...ys),b=Math.max(...ys);
  z=Math.min(40,Math.max(.1,Math.min(865/Math.max(r-l,1),630/Math.max(b-t,1),Math.max(1,current[6]/1400))));
  ox=600-z*(l+r)/2;oy=460-z*(t+b)/2;
 }
 locs.forEach(p=>{const [x,y]=point(p);paint.push('<circle cx="'+x+'" cy="'+y+'" r="'+(13/z)+'" stroke="#bc3827" stroke-width="'+(3/z)+'" fill="none"/><circle cx="'+x+'" cy="'+y+'" r="'+(3/z)+'" fill="#bc3827"/>')});
 $('halo').innerHTML=paint.join('');position();
 return points.length>0;
}
function choose(k,center=true){
 if(!index.has(k))return;
 selected=k;
 const q=catalog[k],gate=gates[k],g=gaps[k],a=axis[k],w=waters[k],s=D.segments[k],f=D.features[k];
 let msg='',keys=[],points=[],extra='';
 const rec=D.roads[k],j=D.junctions[k],hit=crossings[k],loc=D.local[k],rel=relations[k];
 if(rec){
  msg='道路目录　·　'+rec.group;keys=rec.common_segments;
  extra=para(rec.result)+h('还缺什么')+para(rec.missing)+para(rec.period)+links(keys)+links(rec.junctions)+para(rec.locator)+link(rec.source_url,'原始来源');
 }else if(j){
  msg='接口　·　'+j.status;keys=j.refs.filter(t=>D.segments[t]);
  extra=para(j.description)+para(j.period)+para(j.limits)+links(j.record_ids)+links(keys)+para(j.locator)+link(j.source_url,'查来源');
 }else if(hit){
  msg=hit.kind+'　·　'+hit.frame;points=[hit.point];keys=[hit.a,hit.b];
  extra=para('仅指同一来源内两条有限图笔的图面接触。是否同期通行仍需独立证据。')+links(keys);
 }else if(loc){
  msg='独立局部图　·　'+loc.frame;extra=para(loc.locator)+para(loc.limits)+link(loc.url,'查原图');
 }else if(rel){
  msg=rel.status+'　·　'+rel.method;extra=para(rel.kind)+links(rel.a)+links(rel.b)+para(rel.refs.join(' · '));
 }else if(q){
  msg=q.region+'　·　'+q.family+'　·　'+q.phase+'　·　'+group[q.placement_group]+' / '+q.action;
  if(q.carrier)keys=q.carrier.split(' ');
  else if(q.label_xy)points.push(q.label_xy);
  extra=para(q.change||q.unplaced_reason||(q.placement_group==='candidate'?'按文献试排，只看方位。不据此画出院落和边界。':'来源图位置参照，详见原图构件。'))+para(q.temporal_note);
  if(q.label_xy){
   const peers=grouped[q.label_xy.join(',')].filter(key=>key!==k);
   if(peers.length)extra+=h('同签对读')+links(peers);
  }
  if(q.original&&q.change&&current[6])extra+='<button id="compare">叠看 R18 旧签</button>';
  const rel=D.relations.filter(r=>r.a.includes(k)||r.b.includes(k));
  if(rel.length)extra+=h('文献关系')+'<ul>'+rel.map(r=>'<li>'+esc(r.label)+' · '+esc(r.status)+'</li>').join('')+'</ul>'+links([...new Set(rel.flatMap(r=>r.a.concat(r.b)))].filter(x=>x!==k));
  const side=D.sides.concat(D.district_sides).filter(r=>r.id===k);
  if(side.length)extra+=h('旧签与修订签')+side.map(r=>para(r.road+'　'+r.prior+' → '+r.now)).join('');
  if(q.feature_ids.length)extra+=h('底图图元')+links(q.feature_ids);
  const related={w_changfenqiao:'S26-J-CHANG S26-LABEL-B05 w_qianjin',w_qianjin:'w_changfenqiao',bridge_jianchun:'S26-J-JIAN B01',bridge_eaststone:'S26-J-MASHI B02 TX26-T10-N TX26-T22',bridge_qili:'S26-J-QILI B03 gate_sanmen',gate_sanmen:'bridge_qili',market_sitong:'market_fish bridge_yong',v2_horsemarket:'S26-J-MASHI v2_weichang',gate_xuanyang:'D14 M08',w_baima_xiyang:'r_baima_chanjian J26-BAIMA-SOUTH',n_wenyi:'n_guowenyuan n_songyun',a_wangnan:'ic_jinyong gate_chengming',w_hejian:'w_shouqiu w_wenbaitang w_yingfengguan'};
  if(related[k])extra+=h('参照')+links(related[k].split(' '));
  if(q.region==='内城')extra+='<p><a href="'+esc(D.inner)+'index.html#view=places&id='+encodeURIComponent(k)+'">到内城图册查证 ↗</a></p>';
  extra+=para(q.source_ref)+link(q.source_url,'查看原典');
 }else if(gate){
  msg=gate.face+'面　·　'+gate.grade;
  keys=[gate.inside,gate.outside].filter(Boolean);
  const loc=catalog[gate.key].original;
  if(loc&&gate.key!=='gate_xuanyang')points.push(loc);
  extra=para(gate.note)+para(gate.diff===null?'两侧缺同图可比端点。':'同图两路近端相距 '+gate.diff+' 图面米，不作为门洞宽度。')+h('门内、门外与对照')+links([...keys,gate.other,...gate.gaps,gate.key])+'<p>'+refs('序 图11')+'</p>';
 }else if(g){
  msg=g.status;points=g.points.slice();
  extra=para(g.note)+para('两端红标只提示待核位置。')+links([g.one,g.two,g.road]);
 }else if(a){
  msg='宫城与御道　/　'+k;keys=[a.primary];
  extra=para(a.note)+links([a.primary,...a.others])+'<p>'+refs(a.source)+'</p>';
 }else if(w){
  msg=w.group;keys=w.common_segments;
  extra=para(w.result)+h('尚缺证据')+para(w.missing)+para(w.limits)+links(keys)+para(w.locator)+link(w.source_url,'查看出处');
 }else if(s){
  msg=s.role;keys=[k];
  const ci=D.network.components.find(i=>i.lines.includes(k));
  if(ci)extra+=para('同来源图面连通组 '+ci.id+'，共 '+ci.count+' 笔。')+links(ci.lines.filter(t=>t!==k));
  extra+=links(s.records)+para(s.source)+para(s.period)+para(s.limits)+para('来源框　'+s.frame)+para(s.locator)+link(s.url,'查看来源');
 }else if(f){
  msg=f.layer==='candidate'?'R18 旧签 · 仅供对照':'图源参照';keys=[k];
  extra=para(f.period)+para([f.limits].flat().join(' '))+links(Object.keys(catalog).filter(id=>catalog[id].feature_ids.includes(k)));
 }
 if(footprints[k]){
  const a=footprints[k],clash=D.pairs.filter(p=>p.kind!=='分离'&&(p.a===k||p.b===k));
  extra+=h(a.kind+' · '+a.area+' 图面平方米')+para('不与同组轮廓相加。')+links(clash.map(p=>p.a===k?p.b:p.a))+links(D.incursions.filter(p=>p.a===k).map(p=>p.b));
 }
 const pages=D.views.filter(v=>v[0]!==current[0]&&(v[13].split(' ').includes(k)||D.drawings[v[0]].includes('data-key="'+k+'"')&&!D.segments[k]&&!f&&!g));
 if(pages.length)extra+=h('相关分图')+pages.map(v=>'<button data-goto="'+v[0]+'">'+esc(v[2])+'</button>').join('');
 const placed=focusKeys(keys,points,center);
 $('status').textContent=placed?'　已在图上标出。':'　没有本图位置，保留原图。';
 $('card').innerHTML='<button id="back">返回本图说明</button><div class="kicker">'+esc(k)+'</div><h2>'+esc(name(k))+'</h2><p class="lead">'+esc(msg)+(placed?'':'　·　不落图')+'</p>'+extra;
 if($('compare'))$('compare').onclick=()=>{visible.old=true;visible.places=true;apply();focusKeys(keys,[q.original].concat(q.label_xy?[q.label_xy]:[]),true);$('status').textContent='　紫色叉圈为旧签，菱形为本轮候选。'};
 $('card').querySelectorAll('button[data-goto]').forEach(b=>b.onclick=()=>{renderView(b.dataset.goto);choose(k,false);plot.scrollIntoView({block:'nearest'})});
 $('back').onclick=()=>{svg.querySelectorAll('.selected').forEach(el=>el.classList.remove('selected'));selected='';$('halo').replaceChildren();$('status').textContent='';intro();save()};
}
for(const [area,t] of Object.entries({all:'全城总览',...districts})){
 const b=document.createElement('button');
 b.dataset.area=area;b.textContent=t;b.onclick=()=>renderView(D.views.find(v=>areaOf(v)===area)[0]);$('areas').append(b);
}
for(const a of D.views.slice(1)){
 const b=document.createElement('button');b.dataset.part=a[1];b.dataset.view=a[0];b.textContent=a[2];b.onclick=()=>renderView(a[0]);$('tabs').append(b);
}
for(const [k,t] of Object.entries(layers))$('layers').insertAdjacentHTML('beforeend','<label><input type="checkbox" value="'+k+'">'+t+'</label>');
$('layers').onchange=e=>{visible[e.target.value]=e.target.checked;apply()};
$('scope').add(new Option('搜索全图',''));
for(const t of ['全城目录',...Object.keys(D.summary.districts),'城门','中轴','断口','图笔接触','道路目录','接口','水系','文献关系',...families,'路水图元','局部图元','遗址图元','旧签'])$('scope').add(new Option(t,t));
for(const t of Object.keys(D.summary.phase))$('phase').add(new Option(t,t));
$('clear').onclick=()=>{$('phase').value=$('query').value=$('scope').value=$('grade').value='';results()};
$('phase').onchange=$('grade').onchange=$('scope').onchange=$('query').oninput=results;
$('query').onkeydown=e=>{if(e.key==='Enter')$('list').querySelector('button')?.click()};
document.querySelector('aside').onclick=e=>{const b=e.target.closest('[data-id]');if(b){choose(b.dataset.id);if(innerWidth<=920)$('card').scrollIntoView({block:'nearest'})}};
function zoom(r,x=600,y=460){
 const n=Math.max(.1,Math.min(80,z*r));ox=x+(ox-x)*n/z;oy=y+(oy-y)*n/z;z=n;position();
}
$('minus').onclick=()=>zoom(1/1.45);$('plus').onclick=()=>zoom(1.45);
$('reset').onclick=()=>renderView(current[0]);
function local(e){const b=plot.getBoundingClientRect();return [(e.clientX-b.left)*1200/b.width,(e.clientY-b.top)*920/b.height]}
const fingers=new Map();
plot.onwheel=e=>{e.preventDefault();zoom(e.deltaY<0?1.18:1/1.18,...local(e))};
plot.onpointerdown=e=>{
 if(e.button!==0)return;const p=local(e);fingers.set(e.pointerId,p);
 if(fingers.size===1){dragged=false;down=[...p,ox,oy,e.target.closest('[data-key]')?.dataset.key]}
 else {dragged=true;down=null;zoomFrom=null}
 plot.setPointerCapture(e.pointerId);
};
plot.onpointermove=e=>{
 if(!fingers.has(e.pointerId))return;
 const p=local(e);fingers.set(e.pointerId,p);
 if(fingers.size===2){const [a,b]=[...fingers.values()];const r=Math.hypot(a[0]-b[0],a[1]-b[1]);
  if(zoomFrom&&r)zoom(r/zoomFrom,(a[0]+b[0])/2,(a[1]+b[1])/2);zoomFrom=r;return}
 if(!down)return;
 const dx=p[0]-down[0],dy=p[1]-down[1];
 if(Math.hypot(dx,dy)>6)dragged=true;
 if(dragged){ox=down[2]+dx;oy=down[3]+dy;position()}
};
plot.onpointerup=e=>{fingers.delete(e.pointerId);if(!dragged&&down?.[4]){choose(down[4],false);if(innerWidth<=920)$('card').scrollIntoView({block:'start'})}down=null};
plot.onpointercancel=()=>{fingers.clear();down=null};
plot.onkeydown=e=>{
 if(e.key==='+'||e.key==='=')zoom(1.3);
 else if(e.key==='-')zoom(1/1.3);
 else if(e.key==='Home')$('reset').click();
 else if(e.key.startsWith('Arrow')){e.preventDefault();ox+=({ArrowLeft:90,ArrowRight:-90})[e.key]||0;oy+=({ArrowUp:90,ArrowDown:-90})[e.key]||0;position()}
};
function download(blob,file){
 const u=URL.createObjectURL(blob),a=document.createElement('a');a.href=u;a.download=file;a.click();setTimeout(()=>URL.revokeObjectURL(u),60000);
}
function redraw(){return new Blob([new XMLSerializer().serializeToString(svg)],{type:'image/svg+xml;charset=utf-8'})}
$('export').onclick=()=>download(redraw(),'R33-'+current[0]+'.svg');
$('png').onclick=()=>{
 const im=new Image(),url=URL.createObjectURL(redraw()),file='R33-'+current[0]+'.png';
 im.onload=()=>{const c=document.createElement('canvas');c.width=4800;c.height=3680;c.getContext('2d').drawImage(im,0,0,4800,3680);URL.revokeObjectURL(url);c.toBlob(b=>b?download(b,file):$('status').textContent='　请用 SVG 导出。')};
 im.onerror=()=>{$('status').textContent='　请用 SVG 导出。';URL.revokeObjectURL(url)};im.src=url;
};
$('refs').innerHTML=Object.entries(D.sources).map(([key,[label,url]])=>'<li>'+link(url,key)+'　'+esc(label)+'</li>').join('');
$('frame').textContent=D.frame.title+'。东向右、北向上。'+D.frame.note+' '+D.limits;
$('files').innerHTML=Object.entries(D.files).map(([k,t])=>'<a download href="'+esc(D.root+k)+'">'+esc(t)+' ↓</a>').join('');
$('audit').innerHTML=[['339','目录条目','全城目录'],['302','文献关系','文献关系'],['84','道路记录','道路目录'],['72','路水接口','接口'],['24','待核断口','断口'],['31','水系对象','水系']].map(([n,t,f])=>'<button data-filter="'+f+'"><b>'+n+'</b> '+t+'</button>').join('');
$('audit').onclick=e=>{const b=e.target.closest('button');if(!b)return;$('clear').click();$('scope').value=b.dataset.filter;results();$('searchpanel').scrollIntoView({block:'nearest'})};
renderView(Object.hasOwn(views,params.get('view'))?params.get('view'):'overview');
if(params.has('layers')){for(const k in layers)visible[k]=params.get('layers').split(',').includes(k);apply()}
if(params.has('box')){
 const b=params.get('box').split(',').map(Number);
 if(b.length===3&&b.every(Number.isFinite)&&b[0]>=.1&&b[0]<=80){[z,ox,oy]=b;position()}
}
if(index.has(params.get('id')))choose(params.get('id'),!params.has('box'));
