'use strict';
const $ = id => document.getElementById(id);
const art = {palace:'palace.webp',temple:'temple.webp'};
const crop = {city:[0,0,1672,941],palace:[614,184,485,372],gate:[682,341,313,189],temple:[638,422,233,185]};
const names = {art:'艺术试绘',scene:'分层试排',plan:'保护底稿',old:'首页原图',districts:'内外城',city:'全域线位'};
const cache = new Map();
let data,area,mode,shown,zoom=1,token=0,currentURL;
const labels={source:'遗存与来源线',candidate:'候选线与图符',reserve:'添绘避让带',mass:'主体推演',annex:'匿名附屋',tree:'乔木',low:'竹丛与低草',notes:'图上标注'};
const imageMode=()=>['art','old'].includes(mode);
function node(tag,text,cls){
  const el=document.createElement(tag);el.textContent=text;
  if(cls)el.className=cls;
  return el;
}
function modes(){
  if(area==='city')return ['districts','city','old'];
  return (area==='gate'?[]:['art']).concat(['scene','plan','old']);
}
function defaults(){
  if(area==='city')return ['source','candidate','notes'];
  if(mode==='plan')return ['source','reserve','notes'];
  return ['source','mass','annex','tree','low','notes'];
}
function reportLocation(){
  const q=new URLSearchParams({area,mode});
  if(!imageMode())q.set('layers',[...shown].join(','));
  history.replaceState(null,'','#'+q);
}
function fit(k){
  zoom=Math.max(1,Math.min(k,4));
  const f=$('frame'),p=$('plot');
  const img=p.firstElementChild;
  if(!img)return;
  const ratio=img.tagName.toLowerCase()==='svg'?img.viewBox.baseVal.width/img.viewBox.baseVal.height:img.naturalWidth/img.naturalHeight;
  if(!ratio)return;
  const base=Math.min(f.clientWidth,innerWidth>950?innerHeight*.76*ratio:f.clientWidth);
  const x=(f.scrollLeft+f.clientWidth/2)/Math.max(1,f.scrollWidth);
  const y=(f.scrollTop+f.clientHeight/2)/Math.max(1,f.scrollHeight);
  p.style.width=base*zoom+'px';
  $('reset').textContent=Math.round(zoom*100)+'%';
  f.scrollLeft=zoom===1?0:f.scrollWidth*x-f.clientWidth/2;
  f.scrollTop=zoom===1?0:f.scrollHeight*y-f.clientHeight/2;
  $('less').disabled=zoom===1;$('more').disabled=zoom===4;
}
function detail(){
  const [title,stage,intro,desc]=data.areas[area];
  $('chapter').textContent=stage;$('badge').textContent=names[mode];
  $('areaTitle').textContent=title;
  $('summary').textContent=desc;
  const links=data.ledger.filter(row=>row[1]===area);
  $('prompts').replaceChildren();$('items').replaceChildren();
  for(const [id,,name,level,explanation,question,...refs] of links){
    const prompt=node('p','');prompt.append(node('b',id),document.createTextNode(question));$('prompts').append(prompt);
    const item=node('details','');item.append(node('summary',id+'　'+name),node('span',level+'　'+data.grades[level],'tag'),node('p',explanation));
    for(const ref of refs){
      const [s,u]=data.sources[ref];const link=node('a',s+' ↗');link.href=u;link.target='_blank';link.rel='noopener';item.append(link);
    }
    $('items').append(item);
  }
  $('layers').hidden=imageMode();
  $('artnote').hidden=!imageMode();
  $('goLayers').textContent=area==='city'?'查看保护底图 ↗':'分层查看底稿 ↗';
  $('caption').textContent=mode==='old'?'R30 现行首页原画'+(area==='city'?'。':'局部。仅供对照，视点与研究底稿不同。'):
    mode==='art'?(area==='temple'?'初夏试绘。九层木塔、树冠疏密与附屋外观供评审，塔刹不计入层数。寺外零星院落为环境示意。':
    '初夏试绘。宫墙与街面的连续画法、屋面和林地为画意。三号门只表现台地，精确路口仍待核。'):
    mode==='plan'?'正投影。橙色为本版添绘避让带，空心点标出路笔端点或图符。可单独叠加试排。':
    mode==='scene'?'固定高视角。建筑高度、屋面、树形与落点只供比例和疏密比较。':
    '同一图面上的路水线迹和遗存。断笔、跨图错位原样保留。地方图不强制拼接。';
}
function updateLayers(){
  for(const el of $('plot').querySelectorAll('[data-layer]')){
    const layer=el.dataset.layer;el.style.display=layer==='caption'||shown.has(layer)?'':'none';
  }
  for(const input of $('checks').querySelectorAll('input'))input.checked=shown.has(input.value);
  if(!imageMode()&&$('plot').querySelector('svg')){
    if(currentURL)URL.revokeObjectURL(currentURL);
    currentURL=URL.createObjectURL(new Blob([new XMLSerializer().serializeToString($('plot').firstElementChild)],{type:'image/svg+xml'}));
    $('download').href=currentURL;$('download').download='luoyang-'+area+'-'+mode+'.svg';
    $('download').textContent='下载当前图层 SVG';
  }
  reportLocation();
}
function layerButtons(){
  $('checks').replaceChildren();
  for(const [key,name] of Object.entries(labels)){
    if(area==='city'&&!['source','candidate','reserve','notes'].includes(key))continue;
    if(key==='low'&&area!=='temple')continue;
    const line=node('label',''),input=node('input','');
    input.type='checkbox';input.value=key;input.id='toggle-'+key;input.checked=shown.has(key);
    input.onchange=()=>{if(input.checked)shown.add(key);else shown.delete(key);updateLayers();};
    line.append(input,document.createTextNode(name));$('checks').append(line);
  }
  $('legend').textContent='褐色为路，蓝色为水。虚线含候选、残存或尺度参照。橙色避让带的显示宽度不等于史料宽度。';
}
function oldView(){
  const [x,y,w,h]=crop[area];
  return '<svg xmlns="http://www.w3.org/2000/svg" width="'+w+'" height="'+h+'" viewBox="'+[x,y,w,h].join(' ')+'" role="img" aria-label="首页原图局部"><image href="../high-view-r30/shengshi.webp" width="1672" height="941"/></svg>';
}
async function show(next,kind,layers=null){
  const serial=++token;
  area=Object.hasOwn(data.areas,next)?next:'palace';
  mode=modes().includes(kind)?kind:modes()[0];
  shown=new Set(layers===null?defaults():layers.split(',').filter(k=>Object.hasOwn(labels,k)));
  for(const b of $('areas').children)b.setAttribute('aria-pressed',b.dataset.area===area);
  $('modes').replaceChildren(...modes().map(k=>{
    const button=node('button',names[k]);button.dataset.mode=k;
    button.setAttribute('aria-pressed',mode===k);button.onclick=()=>show(area,k);return button;
  }));
  detail();layerButtons();reportLocation();
  const plot=$('plot');
  plot.removeAttribute('data-loaded');plot.style.width='100%';plot.textContent='正在加载…';
  $('download').hidden=true;
  try{
    if(imageMode()){
      const path=mode==='art'?art[area]:'../high-view-r30/shengshi.webp';
      const pic=new Image();pic.src=path;pic.alt=data.areas[area][0]+' · '+names[mode];
      await pic.decode();if(serial!==token)return;
      if(mode==='art')plot.replaceChildren(pic);else plot.innerHTML=oldView();
      $('download').href=path;$('download').download=path.split('/').pop();
      $('download').textContent=mode==='art'?'下载试绘原图':'下载首页全幅';
    }else{
      const path=(area==='city'?mode:area+(mode==='plan'?'-plan':''))+'.svg';
      if(!cache.has(path)){
        const response=await fetch(path);if(!response.ok)throw Error(path);
        cache.set(path,await response.text());
      }
      if(serial!==token)return;
      plot.innerHTML=cache.get(path);updateLayers();
    }
    fit(1);plot.dataset.loaded=area+'-'+mode;$('download').hidden=false;
  }catch(error){if(serial===token)plot.textContent='图稿暂未加载，请刷新页面或使用底部下载。';throw error;}
}
function restore(){
  const q=new URLSearchParams(location.hash.slice(1));
  return show(q.get('area'),q.get('mode'),q.get('layers'));
}
async function init(){
  const response=await fetch('study.json');data=await response.json();
  for(const [area,status,note] of data.zones){
    const div=node('div','');div.append(node('strong',area+' · '+status),node('span',note));$('zones').append(div);
  }
  const count=k=>data.placements.filter(p=>p.layer===k).length;
  $('audit').textContent='本次试排有 '+count('annex')+' 栋匿名附屋、'+count('tree')+' 处乔木和 '+count('low')+' 处竹草。另有两座侧堂示意。试排外接框与来源线、保留区的平面交叠已检查。数量只用于本版绘图，不作古代统计。';
  $('missing').textContent='沿用 R31 只记录、不单独落点的 13 项。'+data.missing.join('、')+'。';
  $('areas').onclick=e=>{if(e.target.dataset.area)show(e.target.dataset.area);};
  $('goLayers').onclick=()=>show(area,area==='city'?'districts':'scene');
  $('default').onclick=()=>{shown=new Set(defaults());updateLayers();};
  $('less').onclick=()=>fit(zoom-.5);$('more').onclick=()=>fit(zoom+.5);$('reset').onclick=()=>fit(1);
  window.addEventListener('hashchange',restore);window.addEventListener('resize',()=>fit(zoom));
  await restore();
}
init().catch(err=>{$('plot').textContent='载入失败，请重新打开评审页。';throw err;});
