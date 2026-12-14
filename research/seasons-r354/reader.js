'use strict';
const $=s=>document.querySelector(s), all=s=>[...document.querySelectorAll(s)];
const data=JSON.parse($('#data').textContent), scenes=data.scenes.concat(data.field);
const records=data.records, byId=new Map(records.map(x=>[x.id,x]));
const host='https://mechgouki.github.io/luoyang-city/',offline=location.protocol==='file:';
const link=(id,v)=>$(id).href=v;
for(const a of all('[data-site]'))a.href=(offline?host:'../')+a.dataset.site;
if(offline)link('#zip',host+'seasons-r354/offline.zip');
const dialog=$('dialog'), on=(id,key='aria-pressed')=>$(id).getAttribute(key)==='true';
const press=(id,v,key='aria-pressed')=>$(id).setAttribute(key,String(v));
let row,index=0,selected=-1;
const escapeText=s=>String(s).replaceAll('&','&amp;').replaceAll('<','&lt;').replaceAll('>','&gt;').replaceAll('"','&quot;');
const subject=r=>r.place+(r.topic?' · '+r.topic:'');
function marks(){
 const e=on('#eaves'),p=on('#mark');
 const paths=(p?row.points:[]).map(([x,y,name],i)=>'<g transform="translate('+x+' '+y+')"><title>'+escapeText(name)+'</title><circle r="28" fill="'+(i===selected?'#983f1f':'#153c34')+'" stroke="white" stroke-width="4"/><text y="11" font-size="34">'+(i+1)+'</text></g>');
 if(e)row.eaves.forEach(([x,y],i)=>paths.push('<g transform="translate('+x+' '+y+')"><path d="M-84 0H0" stroke="white" stroke-width="3"/><circle r="5" fill="#943515" stroke="white" stroke-width="2"/><circle cx="-102" r="19" fill="#153c34" stroke="white" stroke-width="2"/><text x="-102" y="9" font-size="27">'+(i+1)+'</text></g>'));
 $('#mount .markers').innerHTML=paths.join('');
 all('#notes button').forEach((x,i)=>x.setAttribute('aria-pressed',String(p&&i===selected)));
}
function compare(v){
 press('#compare',v);
 $('#slider').hidden=$('#mount .prior').hidden=!v;
 if(v){
  $('#mount .prior img').src=row.prior;
  press('#eaves',false);press('#mark',false);marks();resetLayers();
  $('#switches').hidden=true;press('#layers',false,'aria-expanded');
  $('#slider input').value=48;move();
 }
}
const move=()=>$('#mount .prior').style.setProperty('--right',100-Number($('#slider input').value)+'%');
$('#slider input').oninput=move;
$('#compare').onclick=()=>compare(!on('#compare'));
function masks(){
 const disabled=new Set(all('#choices input:not(:checked)').map(x=>x.value));
 if(disabled.has('core')){press('#eaves',false);marks()}
 all('#mount .cut path').forEach(el=>el.style.display=disabled.has(el.dataset.layer)?'inline':'none');
}
function resetLayers(){all('#choices input').forEach(x=>x.checked=true);masks()}
$('#reset').onclick=resetLayers;
$('#layers').onclick=()=>{compare(false);$('#switches').hidden=!$('#switches').hidden;press('#layers',!$('#switches').hidden,'aria-expanded')};
$('#mark').onclick=()=>{compare(false);selected=-1;press('#mark',!on('#mark'));press('#eaves',false);marks()};
$('#eaves').onclick=()=>{compare(false);press('#mark',false);press('#eaves',!on('#eaves'));$('#choices [value=core]').checked=true;masks();marks()};
function display(id){
 index=Math.max(0,scenes.findIndex(x=>x.id===id));row=scenes[index];
 if(dialog.open)dialog.close();
 document.title=row.title+' · 初秋城事';
 all('#entries a').forEach(a=>{if(a.hash==='#'+row.id)a.setAttribute('aria-current','page');else a.removeAttribute('aria-current')});
 $('#index').textContent=(index===6?'附图':row.id)+'　'+row.subtitle;
 $('#title').textContent=row.title;
 $('#intro').textContent=row.intro;
 $('#limit').textContent=row.limit;
 $('#viewer').hidden=false;
 const plate=$('#plate');
 plate.alt=row.title+'。'+row.intro;$('.oops').hidden=true;
 plate.onerror=()=>$('.oops').hidden=false;plate.onload=()=>$('.oops').hidden=true;
 plate.src=row.image;
 for(const a of ['#direct','#orig','#save'])link(a,row.image);
 link('#svg','layers/'+row.id+'.svg');
 for(const [k,ext] of [['save','jpg'],['svg','svg']])$('#'+k).download='Luoyang-R35.4-'+row.id+'.'+ext;
 $('#plan').hidden=!row.plan;
 if(row.plan)link('#plan',offline?row.plan:row.plan.replace(host,'../'));
 link('#prev','#'+scenes[(index+6)%7].id);link('#next','#'+scenes[(index+1)%7].id);
 $('#eaves').hidden=!row.eaves;$('#compare').hidden=!row.prior;
 compare(false);$('#mount .prior img').removeAttribute('src');
 selected=-1;press('#mark',false);press('#eaves',false);press('#layers',false,'aria-expanded');$('#switches').hidden=true;
 $('#notes').innerHTML=row.points.map(([x,y,name,desc],i)=>'<button><i>'+(i+1)+'</i><b>'+escapeText(name)+'</b>'+escapeText(desc)+'</button>').join('');
 all('#notes button').forEach((el,i)=>el.onclick=()=>{
  const show=!on('#mark')||i!==selected;compare(false);press('#eaves',false);
  selected=show?i:-1;press('#mark',show);marks();
  if($('#mount').getBoundingClientRect().top<0)$('#mount').scrollIntoView({block:'center'});
 });
 marks();
 $('#mount .cut').innerHTML=row.layers.map(l=>'<path data-layer="'+l.id+'" d="'+l.path+'" fill-rule="evenodd" fill="#f1eddf" style="display:none"/>').join('');
 $('#choices').innerHTML=row.layers.map(l=>'<label title="'+escapeText(l.reason)+'"><input type="checkbox" checked value="'+l.id+'">'+escapeText(l.name)+' · '+l.grade+'</label>').join('');
 all('#choices input').forEach(el=>el.onchange=masks);
 $('#refs').innerHTML=row.refs.map(k=>'<a href="#'+k+'">'+k+' '+escapeText(byId.get(k).topic||byId.get(k).place)+'</a>').join('');
}
let scale=1;
const scan=$('.scan');
function size(v){
 const el=scan.firstElementChild;if(!el)return;
 const w=scan.clientWidth,h=scan.clientHeight;
 const x=(scan.scrollLeft+w/2)/scan.scrollWidth,y=(scan.scrollTop+h/2)/scan.scrollHeight;
 scale=Math.min(12,Math.max(1,v));el.style.width=Math.floor(Math.min(w,h*1672/941)*scale)+'px';
 scan.scrollTo(x*scan.scrollWidth-w/2,y*scan.scrollHeight-h/2);
}
function zoom(){
 const art=$('#mount').cloneNode(true);art.removeAttribute('id');
 for(const a of art.querySelectorAll('[id]'))a.removeAttribute('id');
 scan.replaceChildren(art);dialog.showModal();size(innerWidth<760?3:1.45);
}
$('#zoom').onclick=$('#plate').onclick=zoom;
$('#close').onclick=()=>dialog.close();dialog.onclose=()=>scan.replaceChildren();
$('#bigger').onclick=()=>size(scale*1.45);$('#smaller').onclick=()=>size(scale/1.45);$('#fit').onclick=()=>size(1);
window.addEventListener('resize',()=>{if(dialog.open)size(scale)});
let origin;
scan.onpointerdown=e=>{if(e.pointerType==='mouse'){e.preventDefault();scan.setPointerCapture(e.pointerId);origin=[e.clientX,e.clientY,scan.scrollLeft,scan.scrollTop]}};
scan.onpointermove=e=>{if(origin)scan.scrollTo(origin[2]+origin[0]-e.clientX,origin[3]+origin[1]-e.clientY)};
scan.onlostpointercapture=()=>origin=null;
window.addEventListener('keydown',e=>{
 if(dialog.open||e.altKey||e.ctrlKey||e.metaKey||/INPUT|SELECT|TEXTAREA/.test(e.target.tagName))return;
 if(e.key==='ArrowRight')$('#next').click();
 if(e.key==='ArrowLeft')$('#prev').click();
});
let expanded=false;
function showCards(one){
 const f=$('#family').value,search=$('#query').value.toLowerCase().trim();
 const items=records.filter(r=>(!f||f===(r.group||'植物与用地'))&&(!search||Object.values(r).join(' ').toLowerCase().includes(search)));
 const visible=one?items.filter(r=>r.id===one):expanded?items:items.slice(0,8);
 $('#total').textContent=(one?1:items.length)+' 条';
 $('#cards').replaceChildren();
 for(const r of visible){
  const d=document.createElement('details');d.id='record-'+r.id;d.open=!!one;
  const intro=r.topic?(r.year?String(r.year)+' 年　':'')+r.date:r.area+'　'+r.grade+'　'+r.plants.join('、');
  const source=r.source+(r.locator?' · '+r.locator:'');
  d.innerHTML='<summary><span>'+r.id+'</span><b>'+escapeText(subject(r))+'</b>'+escapeText(intro)+'</summary>';
  for(const t of [r.reading||r.evidence,r.render||r.use,r.limit].filter(Boolean)){
   const p=document.createElement('p');p.textContent=t;d.append(p)
  }
  const p=document.createElement('p'),a=document.createElement('a');a.textContent=source+' ↗';a.target='_blank';a.rel='noopener';a.href=r.url;
  p.append(a);if(r.quote)p.append('　「'+r.quote+'」');d.append(p);$('#cards').append(d);
 }
 $('#more').hidden=!one&&items.length<=8;
 $('#more').textContent=one?'查看全部线索':expanded?'收起条目':'展开其余条目';
}
const plain=()=>{if(byId.has(location.hash.slice(1)))history.replaceState(null,'','#records')};
function search(){plain();expanded=false;showCards()}
$('#query').oninput=$('#family').onchange=search;
$('#more').onclick=()=>{const one=byId.has(location.hash.slice(1));plain();expanded=!expanded||one;showCards();$('#cards').scrollIntoView({block:'start'})};
function route(first=false){
 let id=location.hash.slice(1);
 if(!row||scenes.some(r=>r.id===id)){
  display(id);
  if(!first&&$('#entries').getBoundingClientRect().top<0)$('#entries').scrollIntoView();
 }
 if(byId.has(id)){
  $('#query').value='';$('#family').value='';showCards(id);
  $('#records .lookup').scrollIntoView({block:'start'});
 }else{
  showCards();
  if(['map','records','download'].includes(id))$('#'+id).scrollIntoView();
 }
}
window.addEventListener('hashchange',()=>route());
route(true);
