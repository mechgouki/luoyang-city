'use strict';
const $=s=>document.querySelector(s), $$=s=>[...document.querySelectorAll(s)], data=JSON.parse($('#study').textContent);
const areas={frame:'0 0 1672 941',core:'420 165 804 452.5',south:'378 492 940 529',all:'-735 -35 3030 1705'};
const layerNames={walls:'城垣',roads:'道路',water:'水系',details:'建筑尺度',fit:'定框点',check:'复核点',scenario:'门桥候选',pins:'名址参照',gaps:'路水断口',houses:'匿名住宅',trees:'植被试排',grid:'五百米网'};
const defaults=['walls','roads','water','fit','check','details'];
const fmt=z=>z.map(v=>Math.round(v)).join('，');
const signed=v=>(v>0?'+':'')+v.toFixed(1);
const safe=s=>s.replaceAll('&','&amp;').replaceAll('<','&lt;').replaceAll('"','&quot;');
let back='view',zoom='frame',opacity=59,ons=new Set(defaults);
let sheet=$('#sheet svg');
sheet.insertAdjacentHTML('afterbegin','<image id="under" x="0" y="0" width="1672" height="941" preserveAspectRatio="none" href="ref/view.png"/><rect id="frameBox" x="0" y="0" width="1672" height="941" stroke="#8c7f69" fill="none" stroke-dasharray="10 8" stroke-width="2.5"/>');
for(const [k,v]of Object.entries(layerNames)){
 $('#boxes').insertAdjacentHTML('beforeend','<label><input type="checkbox" id="c-'+k+'">'+v+'</label>');
 $('#c-'+k).onchange=e=>{if(e.target.checked)ons.add(k);else ons.delete(k);paint()};
}
function paint(update=true){
 const field=back==='home'?'home':'observed',paper=back==='paper';
 $('#under').setAttribute('href',back==='home'?'ref/home.webp':'ref/view.png');
 $('#under').style.opacity=paper?0:opacity/100;
 $('#frameBox').style.display=zoom==='all'||zoom==='south'?'':'none';
 $('#opacity').disabled=paper;$('#opacity').value=opacity;$('#amt').textContent=paper?'—':opacity+'%';
 sheet.setAttribute('viewBox',areas[zoom]);sheet.dataset.back=back;sheet.dataset.zoom=zoom;
 $$('[data-back]').forEach(b=>b.setAttribute('aria-pressed',b.dataset.back===back));
 $$('[data-zoom]').forEach(b=>b.setAttribute('aria-pressed',b.dataset.zoom===zoom));
 for(const k in layerNames){
  const check=$('#c-'+k),pair=['scenario','check'].includes(k);
  check.checked=ons.has(k);check.disabled=paper&&(pair||k==='fit');
  if(pair)for(const side of ['home','view'])$('#l-'+side+'-'+k).style.display=side===back&&ons.has(k)?'':'none';
  else $('#l-'+k).style.display=check.checked&&!check.disabled?'':'none';
 }
 $('#focus').textContent=paper?'底稿按原地面坐标重投。灰框划出原画幅，网线间隔为项目图上 500 米。':zoom==='south'||zoom==='all'?'南端在本方案下超出原幅约 28 像素。换用仿射投影会回到框内。紫色只示候选。':back==='home'?'首页两角和横街两端用来定框，白环标出读点。四处建筑另作复核。':'四处建筑均未参与定框。先看太极殿与阊阖门的间距，再比较路西塔基。';
 $('#deltaCaption').textContent=(field==='home'?'首页原图':'写实第三稿')+'的读点与共同投影比较。左上为原点，右、下为正。差值取投影减读点，单位为原图像素。估读半径来自第二次独立读图。';
 $('#rows').innerHTML=data.frame.points.map(p=>'<tr class="'+p.role+'"><td>'+p.name+'</td><td>'+({fit:'定框',check:'复核',scenario:'候选'})[p.role]+'</td><td>'+fmt(p[field])+'</td><td>'+fmt(p.projected)+'</td>'+p['delta_'+field].map(x=>'<td>'+signed(x)+'</td>').join('')+'<td>'+p['error_'+field].toFixed(1)+'</td><td>±'+p.reader.uncertainty+'</td></tr>').join('');
 if(update)history.replaceState(null,'','#map/'+back+'/'+zoom+'/'+opacity+'/'+[...ons].join(','));
}
$$('[data-back]').forEach(b=>b.onclick=()=>{
 const was=back;back=b.dataset.back;
 if(back==='paper'){ons=new Set(['walls','roads','water','details','grid','pins']);zoom='all'}
 else if(was==='paper'){ons=new Set(defaults);zoom='frame'}
 paint()
});
$$('[data-zoom]').forEach(b=>b.onclick=()=>{
 zoom=b.dataset.zoom;
 if(back!=='paper'&&['south','all'].includes(zoom))ons.add('scenario');
 paint()
});
$('#reset').onclick=()=>{back='view';zoom='frame';opacity=59;ons=new Set(defaults);paint()};
$('#opacity').oninput=e=>{opacity=+e.target.value;paint()};
const types=data.types;
function openType(t){
 const id=t.id,n=types.indexOf(t)+1;
 $('#families').innerHTML=types.filter((a,i)=>!i||a.group!==types[i-1].group).map(a=>'<a href="#types/'+a.id+'" class="'+(a.group===t.group?'current':'')+'">'+a.group+'</a>').join('');
 $('#variants').innerHTML=types.filter(a=>a.group===t.group).map(a=>'<a href="#types/'+a.id+'" class="'+(a.id===id?'current':'')+'">'+a.title+'</a>').join('');
 $('#drawing').alt=t.title;$('#drawing').src=$('#save').href=$('#vector').href='draw/'+id+'.svg';
 $('#index').textContent=String(n).padStart(2,'0')+' / 13';
 $('#description').innerHTML='<small>'+t.group+'　/　'+t.level+'</small><h2>'+t.title+'</h2>'+['看图','依据','限度'].map((v,j)=>'<p><span class="cap">'+v+'</span>'+t.text[j]+'</p>').join('');
 $('#sources').innerHTML=data.sources.filter(s=>s.types.includes(id)).map(s=>'<article class="source"><small>'+s.id+'</small><h3><a href="'+safe(s.url)+'" target="_blank" rel="noreferrer">'+safe(s.title)+' ↗</a></h3><div class="loc">'+safe(s.locator)+'</div><p>'+safe(s.supports)+'</p><p class="loc">'+safe(s.limit)+'</p></article>').join('');
}
function route(){
 const [section,s,z,o,l]=location.hash.slice(1).split('/');
 if(section==='files'){$('#files').scrollIntoView();return}
 const isType=section==='types';
 $('#map').hidden=isType;$('#types').hidden=!isType;
 $('#mapLink').classList.toggle('current',!isType);$('#typeLink').classList.toggle('current',isType);
 if(isType){openType(types.find(t=>t.id===s)||types[0])}
 else{
  back=['home','view','paper'].includes(s)?s:'view';
  zoom=Object.hasOwn(areas,z)?z:back==='paper'?'all':'frame';
  opacity=o!==undefined&&+o>=0&&+o<=100?+o:59;
  ons=new Set(l!==undefined?l.split(',').filter(k=>Object.hasOwn(layerNames,k)):back==='paper'?['walls','roads','water','details','grid','pins']:defaults);
  if(l===undefined&&['south','all'].includes(zoom)&&back!=='paper')ons.add('scenario');
  paint(false);
 }
 window.scrollTo(0,0)
}
window.addEventListener('hashchange',route);
route();
