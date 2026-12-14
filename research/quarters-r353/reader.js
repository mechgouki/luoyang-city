'use strict';
const $ = selector => document.querySelector(selector);
const all = selector => [...document.querySelectorAll(selector)];
const data=JSON.parse($('#data').textContent);
const offline=location.protocol==='file:';
const host='https://mechgouki.github.io/luoyang-city/';
const root = offline ? host : '../';
const press=(el,v,attr='aria-pressed')=>el.setAttribute(attr,String(v));
const link=(id,s)=>$(id).setAttribute('href',s);
const on=id=>$(id).getAttribute('aria-pressed')==='true';
const dialog=$('dialog');
let current, focus=-1, counter=false, show=false, scale=1;
for(const a of all('[data-city]'))a.href=root+a.dataset.city;
if(offline)link('#zip',host+'quarters-r353/offline.zip');
const text=(s,t)=>$(s).textContent=t;

function labels(){
  const marks=current.points.map(([x,y,name],i)=>{
    const color=(focus<0||focus===i)?'#933f28':'#165350';
    return '<g transform="translate('+x+' '+y+')" fill="'+color+'"><title>'+name+'</title>'+
      '<circle r="29" stroke="#fff9e8" stroke-width="4"/><text y="12" text-anchor="middle" fill="white" font-family="Georgia,serif" font-weight="bold" font-size="36">'+(i+1)+'</text></g>';
  });
  const eaves=(current.eaves||[]).map(([x,y],i)=>
    '<g transform="translate('+x+' '+y+')" stroke="#fff8df"><path d="M-90 0H0" stroke-width="3"/>'+
    '<circle r="5" fill="#9f3f20" stroke-width="2"/><circle cx="-104" r="19" fill="#173e3c" stroke-width="2"/>'+
    '<text x="-104" y="9" text-anchor="middle" font-size="27" font-weight="bold" fill="white" stroke="none">'+(i+1)+'</text></g>');
  $('#guides').innerHTML=(show?marks.join(''):'')+(counter?eaves.join(''):'');
  press($('#mark'),show);press($('#eaves'),counter);
  all('#annotations button').forEach((a,i)=>press(a,show&&focus===i));
}

function masks(){
  const ids=all('.switches input').filter(el=>!el.checked).map(el=>el.value);
  const cut=$('#cut');
  cut.hidden=ids.length===0;
  cut.toggleAttribute('hidden',ids.length===0);
  all('#cut [data-layer]').forEach(g=>g.style.display=ids.includes(g.dataset.layer)?'inline':'none');
  if(ids.includes('core')){counter=false;labels()}
}
function display(){
  current=data.scenes.find(s=>s.id===location.hash.slice(1))||data.scenes[0];
  const i=data.scenes.indexOf(current);
  if(dialog.open)dialog.close();
  for(const a of all('#entries a')){
    if(a.hash==='#'+current.id)a.setAttribute('aria-current','page');
    else a.removeAttribute('aria-current')
  }
  $('#viewer').hidden=false;
  text('#title',current.title);text('#counter',current.id);text('#intro',current.intro);
  document.title=current.title+' · 北魏洛阳六区鸟瞰';
  const img=$('#plate');
  $('.oops').hidden=true;
  img.onerror=()=>$('.oops').hidden=false;
  img.onload=()=>$('.oops').hidden=true;
  img.src=current.image;img.alt=current.title+'。'+current.intro;
  for(const k of ['#original','#save','#retry'])link(k,current.image);
  $('#save').download='Luoyang-R35.3-'+current.id+'.jpg';
  link('#svg','layers/'+current.id+'.svg');$('#svg').download='Luoyang-R35.3-'+current.id+'.svg';
  link('#prev','#'+data.scenes[(i+5)%6].id);
  link('#next','#'+data.scenes[(i+1)%6].id);
  link('#plan',current.plan.replace(host,root));
  link('#type',root+'study-r35/index.html#types/'+current.types[0]);
  $('#annotations').innerHTML=current.points.map(([x,y,n,g,t],j)=>
    '<button aria-pressed="false"><i>'+(j+1)+'</i><span><b>'+n+'</b><em>'+g+'</em><span>'+t+'</span></span></button>').join('');
  all('#annotations button').forEach((b,j)=>b.onclick=()=>{
    show=!show||focus!==j;focus=show?j:-1;labels();
    if($('#mount').getBoundingClientRect().top<0)$('#mount').scrollIntoView({block:'center'});
  });
  $('#basis').innerHTML='<p>'+current.basis+'</p>';
  text('#limits',current.limit);
  text('#rel',current.gaps.length?'保留原图断口　'+current.gaps.join('、'):'未增加地面定点');
  text('#frame',current.frame);
  $('#source').innerHTML=current.types.map(k=>'<a href="'+root+'study-r35/index.html#types/'+k+'">'+data.names[k]+'</a>').join('　');
  $('#sources').innerHTML=current.sources.map(k=>'<a target="_blank" rel="noopener" href="'+data.sources[k].url+'">'+k+'　'+data.sources[k].title+' ↗</a>').join('');
  $('#checks').innerHTML=current.qa.map((t,j)=>'<p><strong>'+['历史','建筑','空间','画面'][j]+'</strong>'+t+'</p>').join('');
  $('.switches').innerHTML=current.layers.map(l=>'<label><input type="checkbox" value="'+l.id+'" checked>'+l.name+' · '+l.grade+'</label>').join('');
  all('.switches input').forEach(el=>el.onchange=masks);
  $('#cut').innerHTML=current.mask;
  $('#controls').hidden=true;press($('#layers'),false,'aria-expanded');
  $('#eaves').hidden=!current.eaves;
  focus=-1;show=false;counter=false;
  masks();labels();
}
$('#mark').onclick=()=>{show=!show;focus=-1;labels()};
$('#eaves').onclick=()=>{
  counter=!counter;
  if(counter){$('.switches input[value=core]').checked=true;masks()}
  labels();
};
$('#layers').onclick=()=>{
  $('#controls').hidden=!$('#controls').hidden;
  press($('#layers'),!$('#controls').hidden,'aria-expanded');
};
$('#reset').onclick=()=>{all('.switches input').forEach(e=>e.checked=true);masks()};
function size(k){
 const scan=$('.scan'), el=scan.firstElementChild;
 if(!el)return;
 const w=scan.clientWidth,h=scan.clientHeight;
 const fx=(scan.scrollLeft+w/2)/(scan.scrollWidth||w),fy=(scan.scrollTop+h/2)/(scan.scrollHeight||h);
 scale=Math.max(1,Math.min(12,k));
 el.style.width=Math.round(Math.min(w,h*1672/941)*scale)+'px';
 scan.scrollTo(fx*scan.scrollWidth-w/2,fy*scan.scrollHeight-h/2);
}
function enlarge(){
 const art=$('#mount').cloneNode(true);
 // Keep the zoomed copy independent of the definitions and clip paths below.
 for(const el of [art,...art.querySelectorAll('[id]')])el.removeAttribute('id');
 art.querySelector('svg').innerHTML=current.mask.replaceAll('clip353','large353');
 art.querySelectorAll('[data-layer]').forEach(g=>g.style.display=$('#cut [data-layer="'+g.dataset.layer+'"]').style.display);
 $('.scan').replaceChildren(art);
 dialog.showModal();size(innerWidth<740?3:1.4);
}
$('#zoom').onclick=$('#plate').onclick=enlarge;
$('#fit').onclick=()=>size(1);
$('#smaller').onclick=()=>size(scale/1.45);
$('#bigger').onclick=()=>size(scale*1.45);
$('#close').onclick=()=>dialog.close();
dialog.onclose=()=>$('.scan').replaceChildren();
window.addEventListener('resize',()=>{if(dialog.open)size(scale)});
const scan=$('.scan');
let origin;
scan.onpointerdown=e=>{
 if(e.pointerType!=='mouse')return;
 e.preventDefault();scan.setPointerCapture(e.pointerId);
 origin=[e.clientX,e.clientY,scan.scrollLeft,scan.scrollTop];
};
scan.onpointermove=e=>{if(origin)scan.scrollTo(origin[2]+origin[0]-e.clientX,origin[3]+origin[1]-e.clientY)};
scan.onlostpointercapture=()=>origin=null;
window.addEventListener('keydown',e=>{
 if(dialog.open||e.altKey||e.ctrlKey||e.metaKey)return;
 if(e.key==='ArrowRight')$('#next').click();
 if(e.key==='ArrowLeft')$('#prev').click();
});
window.addEventListener('hashchange',display);
display();
