'use strict';
const el=id=>document.getElementById(id);
const atlas=el('atlas');
const plates=el('plates');
const layers=[['silk','base'],['earth','wash'],['lots','built'],['watercolour','wash'],['survey','base'],['groves','verdure'],['homes','built'],['boughs','verdure'],['buildings','suppose'],['pagoda','emblem'],['light','wash']];
const texts={
  all:'从洛水南岸望向北邙。沿浮桥向北看，铜驼街的西侧是永宁寺，街北是宫城。',
  axis:'太极殿两侧为东西堂，沿轴线向南可见三道宫门。第一道阊阖门前设双阙，横街与铜驼街在这里交会。',
  tower:'从台基向上数九道檐。最上层屋顶之上是塔刹。关闭木塔，便能看见塔后略偏东的佛殿。',
  bridge:'从南岸向北望。古书记为浮桥，图中以舟承木板。船数、桥宽及两端的接岸位置均属画法。',
  art:'全城写实画意稿　·　依据分层图构图。仅用来观览城市风貌，不作比例与位置校核。'
};
const markers={
 all:[['北邙',49,11],['宫城',52,34],['永宁寺',46.9,41.2],['洛阳大市（拟）',29.4,47],['小市（拟）',81.8,49.8,1],['永桥（拟）',46.6,65.4],['洛水',68,81.6],['宣阳门（拟）',48.5,52,1],['千金渠题签区',31.7,22.3,1],['东阳渠',84.8,37.4,1],['铜驼街',50.1,44.8,1],['洛南',43,86,1]],
 axis:[['太极殿',54.7,35.9],['西堂（拟）',51.1,35.9,1],['东堂',58.1,36.4,1],['阊阖门',51.6,54.4],['永宁寺',34.9,77.3],['铜驼街',48.3,82.8,1],['宫前横街',76.1,57,1]],
 tower:[['塔刹',49.8,12.6],['南门',45.7,85.3],['西门',35.4,66.1,1],['佛殿',53.3,58.2,2]],
 bridge:[['永桥（拟）',50.1,45.6],['洛水',21,48.3],['北岸',71,29.6,1]]
};
const keys=['suppose','emblem','built','verdure','wash','labels'];
function showLayers(){
 const v=atlas.dataset.view;
 if(v==='art'||!markers[v])return;
 for(const img of plates.querySelectorAll('img')){
   const group=img.dataset.group;
   img.hidden=group!=='base' && (!el(group).checked || (group==='emblem' && !el('suppose').checked));
 }
 el('emblem').disabled=!el('suppose').checked;
 el('markers').replaceChildren();
 if(!el('labels').checked)return;
 for(const [title,x,y,minor] of markers[v]){
   if(minor===2&&el('emblem').checked&&el('suppose').checked)continue;
   const m=document.createElement('span');
   if(minor===1)m.className='minor';
   m.textContent=title;m.style.left=x+'%';m.style.top=y+'%';el('markers').append(m);
 }
}
let seq=0;
async function loadPlate(src,group){
 const href=new URL(src,document.baseURI).href;
 let detail='';
 for(let attempt=0;attempt<3;attempt++){
  const photo=new Image();
  photo.alt='';photo.draggable=false;photo.dataset.group=group;
  try{
   await new Promise((resolve,reject)=>{
     photo.onload=resolve;photo.onerror=()=>reject(new Error('load'));
     photo.src=href;
   });
   await photo.decode();
   if(!photo.naturalWidth)throw new Error('empty frame');
   return photo;
  }catch(err){detail=err.message}
 }
 throw new Error(src+' · '+detail);
}
async function render(v){
 if(!Object.hasOwn(texts,v))v='all';
 const art=v==='art';
 el('markers').replaceChildren();
 el('caption').textContent=texts[v];atlas.setAttribute('aria-label',texts[v]);
 el('switches').hidden=art;el('artNote').hidden=!art;
 for(const b of document.querySelectorAll('#views button'))b.setAttribute('aria-pressed',String(b.id===v));
 const ticket=++seq;
 atlas.dataset.view='loading';atlas.setAttribute('aria-busy','true');
 el('caption').textContent='正在载入图层…';
 const queue=art?[['interpretation','base']]:layers;
 const next=[];
 let pos=0;
 async function each(){
  while(pos<queue.length&&ticket===seq){
   const i=pos++,[key,group]=queue[i];
   next[i]=await loadPlate(art?'interpretation.png':v+'/'+key+'.webp',group);
  }
 }
 try{
  await Promise.all([each(),each(),each()]);
  if(ticket!==seq)return;
  plates.replaceChildren(...next);
  atlas.dataset.view=v;
  el('caption').textContent=texts[v];
  showLayers();
 }catch(err){
  if(ticket===seq){
   atlas.dataset.view='error';
   el('caption').textContent='图层未能载入，请重新选择取景。'+err.message;
  }
 }finally{if(ticket===seq)atlas.setAttribute('aria-busy','false')}
}
for(const btn of document.querySelectorAll('#views button'))btn.onclick=()=>{
 if(location.hash!=='#'+btn.id)history.pushState(null,'','#'+btn.id);
 render(btn.id);
};
window.addEventListener('hashchange',()=>render(location.hash.slice(1)));
for(const k of keys)el(k).onchange=showLayers;
el('reset').onclick=()=>{for(const k of keys)el(k).checked=k!=='labels';showLayers()};
if(!document.fullscreenEnabled){el('expand').hidden=true}
el('expand').onclick=()=>atlas.requestFullscreen().catch(()=>{el('expand').hidden=true});
atlas.ondblclick=()=>{if(document.fullscreenElement)document.exitFullscreen().catch(()=>{});else el('expand').click()};
render(location.hash.slice(1));
