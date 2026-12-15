'use strict';
const $ = id => document.getElementById(id);
const frame = $('frame'), plane = $('plane'), slider = $('slider');
const rows = edition.regions;
const root = 'plates/';
const offline = location.protocol === 'file:';
let row, mode = 'new', scale = 1, x = 0, y = 0, token = 0, show = false;
const fingers = new Map();
const setText = (id, text) => { $(id).textContent = text; };
function makeLink(target, label, item) {
  const el = document.createElement('a');
  el.href = '#' + item.id;
  el.textContent = label;
  el.title = item.name;
  el.dataset.key = item.id;
  $(target).append(el);
  return el;
}
for (const item of rows) {
  const id = item.id;
  if (item.window) {
    makeLink('houses', id.toUpperCase(), item);
    const tr = $('pairs').insertRow();
    for (const val of [id.toUpperCase(), item.window.slice(0,2).join(', '), item.peer.slice(0,2).join(', '),
                       item.correlation.old.toFixed(4), item.correlation.new.toFixed(4)]) tr.insertCell().textContent = val;
  }
  if (id === '10a' || !item.window) {
    const el = makeLink('strip','',item);
    const picture = new Image();
    picture.src = root + id + '-new.webp';
    picture.alt = '';
    const label = document.createElement('div'), number = document.createElement('small');
    number.textContent = id.slice(0,2);
    label.append(number, item.window ? '东西郭' : item.name);
    el.append(picture,label);
  }
  const dot = makeLink('locator', id.toUpperCase(), item);
  dot.style.left = item.focus[0] / 15360 * 100 + '%';
  dot.style.top = item.focus[1] / 8640 * 100 + '%';
  dot.setAttribute('aria-label', item.name);
  dot.addEventListener('click', () => {
    if (frame.getBoundingClientRect().top < -40) frame.scrollIntoView({block:'start'});
  });
}
function transform() {
  const dx=frame.clientWidth*(1-scale), dy=frame.clientHeight*(1-scale);
  x=Math.max(dx, Math.min(0,x)); y=Math.max(dy,Math.min(0,y));
  plane.style.transform='translate('+x+'px,'+y+'px) scale('+scale+')';
  frame.dataset.scale=scale.toFixed(2).replace(/\.00$/,'');
  setText('reset',Number(scale.toFixed(1))+'×');
  clip();
}
function clip() {
  const r=mode==='old'?1:mode==='new'?0:Number(slider.value)/100;
  const part = mode==='split' ? (r*frame.clientWidth-x)/(frame.clientWidth*scale) : r;
  $('old').style.clipPath='inset(0 '+(1-part)*100+'% 0 0)';
  $('division').style.left=r*100+'%';
}
function changeMode(next) {
  mode = next;
  for (const el of document.querySelectorAll('[data-mode]')) el.setAttribute('aria-pressed', el.dataset.mode===mode);
  for (const key of ['slider','division','tags']) $(key).hidden = mode!=='split';
  frame.dataset.display = mode;
  clip();
}
function zoom(factor, cx=frame.clientWidth/2, cy=frame.clientHeight/2) {
  const next=Math.min(6,Math.max(1,scale*factor));
  x=cx-(cx-x)*next/scale; y=cy-(cy-y)*next/scale;
  scale=next; transform();
}
function reset(){x=0;y=0;scale=1;transform();}
function mark(value) {
  show=value;
  $('mark').hidden=!show;
  $('focus').setAttribute('aria-pressed',show);
  setText('focus',show?'隐藏位置':row.window?'标出取样框':'标出审图位置');
}
async function render() {
  const key=location.hash.slice(1).toLowerCase() || '11';
  row = rows.find(item=>item.id===key) || (key==='10'?rows[0]:rows[4]);
  const id=row.id, num=id.slice(0,2), serial=++token;
  frame.dataset.ready='no'; frame.dataset.key=id;
  $('load').hidden=false; setText('load','正在读图…');
  for (const a of document.querySelectorAll('a[data-key]')) {
    const active=a.closest('#strip') ? a.dataset.key.slice(0,2)===num : a.dataset.key===id;
    if (active) a.setAttribute('aria-current','true');
    else a.removeAttribute('aria-current');
  }
  const selected=$('strip').querySelector('[aria-current]');
  $('strip').scrollLeft=selected.offsetLeft-$('strip').clientWidth/2+selected.clientWidth/2;
  setText('id','图 '+id.toUpperCase()+'  /  '+(row.window?'东西郭宅院':'全城精绘'));
  for (const field of ['name','before','after','limit']) setText(field,row[field]);
  document.title=row.name+' · 街坊与山水 | 北魏洛阳 R36.3';
  $('houses').hidden=!row.window;
  $('source').href=(offline?'https://mechgouki.github.io/luoyang-city/':'../')+'axis-r36/index.html#audit-'+num;
  const [left,top,w,h]=row.crop;
  $('mark').classList.toggle('box',!!row.window);
  $('mark').style.left=(row.focus[0]-left)*100/w+'%';
  $('mark').style.top=(row.focus[1]-top)*100/h+'%';
  mark(false);reset();slider.value='50';changeMode(mode);
  $('detail').href=root+id+'-new.webp';
  $('detail').download='R36.3-'+id+'.webp';
  for(const k of ['new','old']){
    $(k).src=root+id+'-'+k+'.webp';
    $(k).alt=row.name+(k==='new'?'精绘':'原图');
  }
  try{
    await Promise.all([$('new').decode(),$('old').decode()]);
    if(serial!==token)return;
    $('load').hidden=true; frame.dataset.ready='yes';
  } catch {
    if(serial===token)setText('load','图像未载入，可刷新页面或下载图册。');
  }
}
$('focus').onclick=()=>{if(!show)reset(); mark(!show);};
for(const el of document.querySelectorAll('[data-mode]'))el.onclick=()=>changeMode(el.dataset.mode);
slider.oninput=clip;
$('minus').onclick=()=>zoom(1/1.5);
$('plus').onclick=()=>zoom(1.5);
$('reset').onclick=reset;
function enlarge(on){
  document.body.classList.toggle('big',on);
  $('toggle').setAttribute('aria-pressed',on);
  $('toggle').setAttribute('aria-label',on?'退出放大':'放大看图');
  reset();
}
$('toggle').onclick=()=>enlarge(!document.body.classList.contains('big'));
window.addEventListener('keydown',e=>{if(e.key==='Escape')enlarge(false);});
frame.addEventListener('keydown',e=>{
  if(e.target!==frame)return;
  const keys={ArrowLeft:()=>x+=45,ArrowRight:()=>x-=45,ArrowUp:()=>y+=45,ArrowDown:()=>y-=45,
              '+':()=>zoom(1.5),'=':()=>zoom(1.5),'-':()=>zoom(1/1.5),'0':reset};
  if(Object.hasOwn(keys,e.key)){e.preventDefault();keys[e.key]();transform();}
});
frame.addEventListener('wheel',e=>{
  if(e.ctrlKey)return;
  e.preventDefault();
  const r=frame.getBoundingClientRect();
  zoom(Math.exp(-e.deltaY*.0016),e.clientX-r.left,e.clientY-r.top);
},{passive:false});
const dist=([a,b])=>Math.hypot(a.x-b.x,a.y-b.y);
frame.addEventListener('pointerdown',e=>{
  if(e.target===slider || e.button!==0)return;
  frame.setPointerCapture(e.pointerId);
  fingers.set(e.pointerId,{x:e.clientX,y:e.clientY});
});
frame.addEventListener('pointermove',e=>{
  const prev=fingers.get(e.pointerId);if(!prev)return;
  const last=[...fingers.values()];
  fingers.set(e.pointerId,{x:e.clientX,y:e.clientY});
  if(fingers.size===2){
    const points=[...fingers.values()], [p,q]=points, r=frame.getBoundingClientRect();
    zoom(dist(points)/Math.max(1,dist(last)),(p.x+q.x)/2-r.left,(p.y+q.y)/2-r.top);
  }else if(scale>1){
    x+=e.clientX-prev.x;y+=e.clientY-prev.y;transform();
  }else if(mode==='split'){
    slider.value=100*(e.clientX-frame.getBoundingClientRect().left)/frame.clientWidth;clip();
  }
});
for(const ev of ['pointerup','pointercancel','lostpointercapture'])frame.addEventListener(ev,e=>fingers.delete(e.pointerId));
window.addEventListener('resize',reset);
window.addEventListener('hashchange',render);
function download(href){
  const link=document.createElement('a');link.href=href;link.download='北魏洛阳_R36.3_全城精绘.jpg';
  document.body.append(link);link.click();link.remove();
}
$('city').onclick=async()=>{
  if(offline){download('city.jpg');return;}
  const button=$('city');button.disabled=true;
  $('status').hidden=false;setText('status','正在读取全城图和修订数据，约 32 MB…');
  try{
    const file=await CityImage.compose(edition,()=>setText('status','正在合成并核对全图…'));
    const href=URL.createObjectURL(file);
    download(href);
    setTimeout(()=>URL.revokeObjectURL(href),60000);
    setText('status','全城图已通过校验，已发起下载。');
  }catch(e){setText('status','未能保存全图。请检查网络和可用内存后重试，或下载图册。');}
  finally{button.disabled=false;}
};
render();
