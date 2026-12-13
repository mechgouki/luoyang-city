'use strict';
(()=>{
const $=s=>document.querySelector(s),all=s=>Array.from(document.querySelectorAll(s));
const D=JSON.parse($('#dataset').textContent),records=new Map(D.rows.map(p=>[p.id,p]));
const panel=$('#plate'),svg=$('#plate svg'),viewButtons=all('#views button'),boxes=all('#layers input');
const query=$('#query'),scope=$('#scope'),list=$('#list'),card=$('#card'),shapes=new Map();
const halo=document.createElementNS(svg.namespaceURI,'g');halo.id='halo';halo.setAttribute('pointer-events','none');svg.append(halo);
let view='all',box=D.views.all.slice(),id='',matches=[],nodes=[],drag=null,moved=false;
for(const g of all('#plate [data-key]')){
  for(const k of [g.dataset.key,...(g.dataset.also||'').split(' ').filter(Boolean)]){
    if(!shapes.has(k))shapes.set(k,[]);shapes.get(k).push(g);
  }
}
const options=(tag,txt,cls,parent)=>{
  const el=document.createElement(tag);el.textContent=txt;if(cls)el.className=cls;parent.append(el);return el;
};
function store(){
  const h=new URLSearchParams({view});if(id)h.set('id',id);
  h.set('box',box.map(n=>+n.toFixed(3)).join(','));h.set('layers',boxes.filter(b=>b.checked).map(b=>b.value).join(','));
  if(query.value)h.set('q',query.value);if(scope.value)h.set('scope',scope.value);
  try{history.replaceState(null,'','#'+h.toString())}catch(e){/* Local file readers can disallow history changes. */}
}
function paint(sync=true){
  svg.setAttribute('viewBox',box.join(' '));svg.dataset.view=view;
  viewButtons.forEach(b=>b.setAttribute('aria-pressed',String(b.dataset.view===view)));
  const name=viewButtons.find(b=>b.dataset.view===view).textContent;
  $('#where').textContent=name+'　·　'+(D.views[view][2]/box[2]).toFixed(1)+' ×';
  if(sync)store();
}
function layers(){
  for(const b of boxes){
    for(const g of all('#layer-'+b.value+',#detail-'+b.value))g.style.display=b.checked?'inline':'none';
  }
}
function jump(v){
  view=v;box=D.views[v].slice();paint();
}
function ensure(b){
  const x=boxes.find(i=>i.value===b);if(x)x.checked=true;
}
const hasShape=k=>(shapes.get(k)||[]).length>0;
function related(p){
  if(!p)return [];
  const keys=[p.id];if(p.role==='路水图段')keys.push(...p.carrier);
  if(D.alias[p.id])keys.push(D.alias[p.id]);
  return [...new Set(keys.flatMap(k=>shapes.get(k)||[]))];
}
function group(g){return g.closest('[data-panel]').dataset.panel}
function layer(g){return g.closest('g[id]').id.replace(/^(layer|detail)-/,'')}
function highlight(){
  all('#plate .hit').forEach(g=>g.classList.remove('hit'));halo.replaceChildren();
  const p=records.get(id);nodes=related(p);
  list.querySelectorAll('button').forEach(b=>b.classList.toggle('active',b.dataset.id===id));
  for(const g of nodes){
    if(g.closest('g[id]').style.display==='none')continue;
    g.classList.add('hit');
    if(p.xy && ['city','inner'].includes(group(g))){
      const [u,v,l,n,s]=D.transform[group(g)],x=u+(p.xy[0]-l)*s,y=v+(n-p.xy[1])*s;
      const r=document.createElementNS(svg.namespaceURI,'circle');
      for(const [k,a] of Object.entries({cx:x,cy:y,r:16,fill:'#ffbb232a',stroke:'#ce531e','stroke-width':2.8}))r.setAttribute(k,a);
      halo.append(r);
    }
  }
}
function focus(p){
  if(!nodes.length)return;
  nodes.forEach(g=>ensure(layer(g)));layers();highlight();
  const focusPanel=['city','inner','gate','temple'].find(v=>nodes.some(g=>group(g)===v));
  view=focusPanel;
  const [X,Y,W,H]=D.views[view];
  const b=nodes.filter(g=>group(g)===view).map(g=>g.getBBox());
  const L=Math.max(X,Math.min(...b.map(q=>q.x))),R=Math.min(X+W,Math.max(...b.map(q=>q.x+q.width)));
  const T=Math.max(Y,Math.min(...b.map(q=>q.y))),B=Math.min(Y+H,Math.max(...b.map(q=>q.y+q.height)));
  if(view==='gate'||view==='temple'||R<L||B<T){jump(view);return}
  const w=Math.min(W,Math.max(410,(R-L)*1.25+64)),h=Math.min(H,Math.max(328,(B-T)*1.25+64));
  box=[Math.max(X,Math.min(X+W-w,(L+R-w)/2)),Math.max(Y,Math.min(Y+H-h,(T+B-h)/2)),w,h];paint();
}
function link(text,url){
  if(!/^https?:\/\//i.test(url||''))return;
  const a=options('a',text,'',card);a.href=url;a.target='_blank';a.rel='noopener noreferrer';
}
function detail(){
  card.replaceChildren();const p=records.get(id);
  if(!p){
    options('h3','如何读这幅图','',card);
    options('p','先看宫城南门，沿铜驼街向南，经永宁寺东侧，至洛水北岸。永桥只标过河候选段，桥头与内城南墙保留缺口。','',card);
    for(const [k,t] of [['ic_changhe_palace','宫城阊阖门'],['ic_yongning','永宁寺'],['S26-YONG-CROSS','永桥'],['D01','查看断口']]){
      const b=options('button',t,'',card);b.onclick=()=>select(k,true);
    }
    return;
  }
  options('span',p.id,'id',card);options('h3',p.name,'',card);
  options('p',[p.region,p.role,p.phase].filter(Boolean).join(' · '),'note',card);
  if(!nodes.length)options('p',p.xy?'图面不另置签，候选位置仅存于工作图。':p.kind==='文献目录'?'正图未定位，不另加点。':'原笔仅供对照，见工作图。','note',card);
  else{
    const b=options('button','在图上查看','',card);b.id='locate';b.onclick=()=>{focus(p);panel.scrollIntoView({block:'center'})};
  }
  if(D.labels[id])options('p',D.labels[id].join('、'),'',card);
  for(const t of [...new Set([p.rule,p.detail,p.period])])if(t)options('p',t,'',card);
  for(const k of p.carrier||[]){
    if(records.has(k)){const b=options('button',k,'',card);b.onclick=()=>select(k,true)}
  }
  if(p.source)options('p',p.source,'source',card);
  link('查原文或图源 ↗',p.url);link('查 R33.8 校核图 ↗',D.previous);
}
function select(k,zoom){
  if(!records.has(k))return;
  id=k;highlight();detail();
  if(zoom&&nodes.length)focus(records.get(k));else store();
  if(zoom&&nodes.length&&innerWidth<=1000)panel.scrollIntoView({block:'center'});
}
function results(){
  const q=query.value.trim().toLowerCase(),s=scope.value;
  matches=D.rows.filter(p=>(!s||s===p.kind||s===p.role)&&(!q||[p.name,p.short,p.id,...(D.labels[p.id]||[])].some(t=>t&&t.toLowerCase().includes(q))));
  list.replaceChildren();$('#results').textContent=matches.length+' 条记录　/　点选查看出处或位置';
  list.scrollTop=0;
  const frag=document.createDocumentFragment();
  for(const p of matches){
    const b=options('button','',p.id===id?'active':'',frag);b.dataset.id=p.id;
    options('span',(p.role==='断口'?p.id+'　':'')+p.name,'',b);options('small',p.role,'',b);
  }
  list.append(frag);
}
function reset(){
  id='';query.value='';scope.value='';boxes.forEach(b=>b.checked=b.value!=='gaps');
  layers();results();highlight();detail();jump('all');
}
function restore(){
  const h=new URLSearchParams(location.hash.slice(1)),v=h.get('view');
  view=Object.hasOwn(D.views,v)?v:'all';id=records.has(h.get('id'))?h.get('id'):'';
  const b=(h.get('box')||'').split(',').map(Number);
  const valid=b.length===4&&b.every(n=>Number.isFinite(n)&&Math.abs(n)<10000)&&b[2]>10&&b[3]>10;
  box=valid?b:D.views[view].slice();
  query.value=(h.get('q')||'').slice(0,120);scope.value=h.get('scope')||'';
  boxes.forEach(b=>b.checked=h.has('layers')?h.get('layers').split(',').includes(b.value):b.value!=='gaps');
  layers();results();highlight();detail();
  if(!valid&&!v&&nodes.length)focus(records.get(id));else paint(false);
}
function zoom(f,point){
  let [x,y,w,h]=box;
  const [a,b]=point||[x+w/2,y+h/2];f=Math.max(80/Math.min(w,h),Math.min(f,3750/Math.max(w,h)));
  box=[a+(x-a)*f,b+(y-b)*f,w*f,h*f];paint();
}
function point(e){const a=new DOMPoint(e.clientX,e.clientY).matrixTransform(svg.getScreenCTM().inverse());return [a.x,a.y]}
function move(x,y,old=box){
  let [a,b,w,h]=old;box=[Math.max(-w*.88,Math.min(3364-w*.12,a+x)),Math.max(-h*.88,Math.min(2376-h*.12,b+y)),w,h];paint(false);
}
panel.addEventListener('pointerdown',e=>{
  if(e.button!==0||!e.isPrimary)return;
  drag={x:e.clientX,y:e.clientY,start:box.slice(),scale:svg.getScreenCTM().a,target:e.target.closest('[data-key]'),pointer:e.pointerId};
  panel.setPointerCapture(e.pointerId);moved=false;
});
panel.addEventListener('pointermove',e=>{
  if(!drag||e.pointerId!==drag.pointer)return;
  const x=drag.x-e.clientX,y=drag.y-e.clientY;if(Math.abs(x)+Math.abs(y)>4)moved=true;
  if(moved){panel.classList.add('dragging');move(x/drag.scale,y/drag.scale,drag.start)}
});
function stop(e){
  if(!drag||drag.pointer!==e.pointerId)return;
  const target=drag.target;drag=null;panel.classList.remove('dragging');
  if(!moved&&target&&e.type==='pointerup'){
    const k=target.dataset.key;query.value=records.get(k)?.name||'';scope.value='';results();select(k,false);
    if(document.body.classList.contains('large'))expand();
    if(innerWidth<=1000)card.scrollIntoView({block:'center'});
  }else store();
}
panel.addEventListener('pointerup',stop);panel.addEventListener('pointercancel',stop);
panel.addEventListener('dblclick',e=>zoom(.57,point(e)));
panel.addEventListener('wheel',e=>{if(e.ctrlKey||e.metaKey){e.preventDefault();zoom(e.deltaY>0?1.2:1/1.2,point(e))}},{passive:false});
panel.addEventListener('keydown',e=>{
  if(e.key==='0')jump('all');
  else if(['+','=','-'].includes(e.key))zoom(e.key==='-'?1.35:1/1.35);
  else if(e.key.startsWith('Arrow')){
    move(({ArrowRight:1,ArrowLeft:-1}[e.key]||0)*box[2]*.12,({ArrowUp:-1,ArrowDown:1}[e.key]||0)*box[3]*.12);store();
  }else return;e.preventDefault();
});
function expand(){
  const on=document.body.classList.toggle('large');$('#expand').textContent=on?'退出':'大图';$('#expand').setAttribute('aria-pressed',String(on));
}
$('#expand').onclick=expand;document.addEventListener('keydown',e=>{if(e.key==='Escape'&&document.body.classList.contains('large'))expand()});
viewButtons.forEach(b=>b.onclick=()=>jump(b.dataset.view));
boxes.forEach(b=>b.onchange=()=>{layers();highlight();store()});
$('#plus').onclick=()=>zoom(1/1.45);$('#minus').onclick=()=>zoom(1.45);$('#reset').onclick=reset;
$('#clear').onclick=()=>{query.value='';scope.value='';id='';results();highlight();detail();store()};
query.oninput=scope.onchange=()=>{results();store()};
query.onkeydown=e=>{if(e.key==='Enter'&&matches.length)select(matches[0].id,true)};
list.onclick=e=>{const b=e.target.closest('button');if(b)select(b.dataset.id,true)};
window.addEventListener('hashchange',restore);restore();
})();
