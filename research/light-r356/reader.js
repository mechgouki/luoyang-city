'use strict';
(() => {
  const by = id => document.getElementById(id);
  const stage = by('stage'), plane = by('plane'), viewer = by('viewer');
  const online = location.protocol !== 'file:';
  const base = 'https://mechgouki.github.io/luoyang-city/light-r356/';
  const views = {
    all:[7680,4320,1,'从洛水望北邙','左西右东。沿永桥向北，循铜驼街可见阊阖门和三座殿堂。'],
    palace:[7703,3000,12,'太极殿与东西堂','中央大殿与两堂并列。西堂的对称位置和三殿上部均取复原方案。'],
    gate:[7684,3530,15,'宫城南门','由宫前横街向北，先见两侧阙台，阊阖门在后。再往北还有两重宫门。'],
    tower:[7162,4220,16,'永宁寺九层木塔','由台基向上数檐，金刹另计。关掉木塔，可看其北的佛殿。'],
    road:[7664,4440,9,'铜驼街','向北望去，永宁寺在左手。两旁的槐荫、车马和铺舍只作示意。'],
    market:[4334,5261,10,'西郭大市','据西阳门外、御道南的文献关系取景。市墙、棚铺和街口尚无可靠定位。'],
    bridge:[7604,7281,10,'洛水浮桥','桥身取候选过河段。两端与岸线未能密合，留白表示资料缺口，不代表当年桥断。'],
    dawn:[7680,4320,1,'初秋晨光 · 旧构图习作','为便于辨识，塔身与殿堂有意放大。取景与精绘不同，请回到全城图核对位置。']
  };
  const parts = {earth:'大地与北邙',lots:'院地与田畴',water:'水系与舟船',roads:'道路与墙线',groves:'林丛',houses:'无名里坊市肆',trees:'庭院树',buildings:'宫殿与门阙',guess:'推定门桥',tower:'九层木塔',light:'斜光与远雾'};
  const images = new Map(), checks = [], tiles = new Map();
  let key='all', z=1, cx=.5, cy=.5, w=0, h=0, dx=0, dy=0, ticket=0;
  const clamp=(x,a,b)=>Math.max(a,Math.min(b,x));
  function load(img,src){
    if(images.has(img)) return images.get(img);
    const done=new Promise((resolve,reject)=>{
      img.onload=()=>resolve();
      img.onerror=()=>{img.onerror=null;images.delete(img);img.removeAttribute('src');reject(new Error(src));};
      // Retry a failed preload in case its error event preceded the script.
      if(!img.getAttribute('src') || (img.complete && !img.naturalWidth)) img.src=src;
      if(img.complete && img.naturalWidth) resolve();
    });
    images.set(img,done);
    return done;
  }
  function pressed(id,yes){by(id).setAttribute('aria-pressed',String(yes));}
  function panel(yes){
    by('choices').hidden=!yes;
    by('layers').setAttribute('aria-expanded',String(yes));
  }
  // The finish is a composite registered to the same viewport. Turning a
  // research layer off must switch out the whole composite, including HD tiles.
  function setFinish(yes){
    pressed('finish',yes);
    if(yes) for(const c of checks)c.checked=true;
  }
  for(const [name,title] of Object.entries(parts)){
    const img=new Image();
    // Present the stack together. Async decoding can show a blank frame,
    // then isolated surfaces (e.g. landscape with no streets or buildings).
    img.id='layer-'+name; img.alt=title; img.decoding='sync';
    by('stack').append(img);
    if(name==='earth') continue;
    const cb=document.createElement('input'),label=document.createElement('label');
    cb.type='checkbox'; cb.checked=true; cb.value=name;
    label.append(cb,title); by('checks').append(label);
    checks.push(cb);
    cb.onchange=()=>{setFinish(false);render();};
  }
  const heights=[4326.8,4294.96,4265.87,4239.48,4215.26,4192.9,4172.38,4153.69,4129.8];
  by('numerals').innerHTML=heights.map((y,i)=>
    '<g transform="translate(7162 '+y+')"><path d="M'+(32-i)+' 0 H61" stroke="#ffedb5" stroke-width="2"/>'+
    '<circle cx="69" r="9" fill="#7f3322" stroke="#fff2ce"/><text x="69" y="4.6" text-anchor="middle" fill="white" font-family="sans-serif" font-size="13">'+(i+1)+'</text></g>').join('');
  function position(){
    const W=stage.clientWidth,H=stage.clientHeight;
    w=Math.min(W,H*16/9)*z; h=w*9/16;
    const ax=Math.min(.5,W/(2*w)), ay=Math.min(.5,H/(2*h));
    cx=clamp(cx,ax,1-ax); cy=clamp(cy,ay,1-ay);
    dx=(W/2-w*cx); dy=(H/2-h*cy);
    Object.assign(plane.style,{width:w+'px',height:h+'px',transform:'translate('+dx+'px,'+dy+'px)'});
    stage.dataset.zoom=z;
    by('level').textContent=Number(z.toFixed(1))+'×';
  }
  function detail(){
    const need=new Set(), jobs=[];
    const i0=Math.max(0,Math.floor(-8*dx/w)),i1=Math.min(7,Math.floor(8*(stage.clientWidth-dx)/w));
    const j0=Math.max(0,Math.floor(-8*dy/h)),j1=Math.min(7,Math.floor(8*(stage.clientHeight-dy)/h));
    for(let j=j0;j<=j1;j++) for(let i=i0;i<=i1;i++){
      const n=i+j*8;
      need.add(n);
      if(!tiles.has(n)){
        const t=new Image(); t.alt=''; t.style.left=i*12.5+'%'; t.style.top=j*12.5+'%';
        by('tiles').append(t); tiles.set(n,t);
      }
      jobs.push(load(tiles.get(n),'zoom/'+String(n).padStart(2,'0')+'.webp'));
    }
    for(const [n,t] of tiles){
      if(!need.has(n)){t.remove();tiles.delete(n);images.delete(t);}
    }
    return jobs;
  }
  // A decoded plate needs 32 MiB. Queue only visible plates and keep the
  // complete preview on screen until all requested images have arrived.
  async function loadStack(pass){
    for(const name in parts){
      if(pass!==ticket) return;
      const img=by('layer-'+name);
      if(!img.hidden) await load(img,'layers/'+name+'.webp');
    }
  }
  function render(){
    const pass=++ticket;
    stage.dataset.ready='loading'; stage.dataset.view=key;
    const art=key==='dawn', split=!art && by('finish').getAttribute('aria-pressed')==='false';
    const hd=online && !art && !split && z>=2.6;
    const pin=by('pins').getAttribute('aria-pressed')==='true';
    if(!split) by('stack').hidden=true;
    by('art').hidden=art||!by('stack').hidden; by('dawnImg').hidden=!art;
    by('registration').hidden=!pin||art; by('tiles').hidden=!hd;
    if(!hd && tiles.size){
      for(const t of tiles.values()){t.remove();images.delete(t);}
      tiles.clear();
    }
    by('count').hidden=key!=='tower'||!checks.find(c=>c.value==='tower').checked;
    by('marks').hidden=by('count').hidden||by('count').getAttribute('aria-pressed')!=='true';
    by('pins').disabled=by('layers').disabled=art;
    position();
    const tasks=[];
    if(split){
      for(const c of checks) by('layer-'+c.value).hidden=!c.checked;
      tasks.push(loadStack(pass));
    }else if(art) tasks.push(load(by('dawnImg'),'dawn.jpg'));
    else tasks.push(load(by('art'),'preview.jpg'));
    if(!by('registration').hidden) tasks.push(load(by('registration'),'geometry/control.svg'));
    if(hd) tasks.push(...detail());
    by('state').textContent=split?'正在载入研究底稿…':'正在载入图版…';
    Promise.all(tasks).then(()=>{
      if(pass!==ticket) return;
      by('art').hidden=art||split; by('stack').hidden=!split;
      stage.dataset.ready='yes';
      const mode=art?'旧构图习作':split?'4K 研究底稿':hd?'16K 写实精绘':'4K 精绘预览';
      const hint=pin&&!art?'定位线取自研究底稿':z>1?'拖动平移，双击放大':'点地名看局部，双击或双指缩放';
      by('state').textContent=mode+'　'+hint;
    }).catch(()=>{
      if(pass!==ticket) return;
      stage.dataset.ready='error';
      by('state').innerHTML='部分图像未载入。<a href="mobile.jpg">打开轻量图 ↗</a>';
    });
  }
  function choose(name){
    key=name;
    const [x,y,zoom,title,text]=views[key];
    cx=x/15360; cy=y/8640; z=zoom;
    by('where').textContent=title; by('story').textContent=text;
    for(const a of by('places').children){
      if(a.hash==='#'+name) a.setAttribute('aria-current','true');
      else a.removeAttribute('aria-current');
    }
    panel(false);pressed('count',false);render();
  }
  function go(name){
    if(location.hash!=='#'+name)history.pushState(null,'','#'+name);
    choose(name);
  }
  for(const a of by('places').children) a.onclick=e=>{
    if(e.metaKey||e.ctrlKey||e.shiftKey)return;
    e.preventDefault();go(a.hash.slice(1));
  };
  const read=()=>Object.hasOwn(views,location.hash.slice(1))?location.hash.slice(1):'all';
  addEventListener('hashchange',()=>{if(read()!=='all'||!location.hash||location.hash==='#all') choose(read());});
  by('pins').onclick=()=>{pressed('pins',by('registration').hidden);render();};
  by('count').onclick=()=>{pressed('count',by('marks').hidden);render();};
  by('layers').onclick=()=>panel(by('choices').hidden);
  by('finish').onclick=()=>{setFinish(by('finish').getAttribute('aria-pressed')!=='true');render();};
  by('restore').onclick=()=>{setFinish(true);render();};
  by('reset').onclick=()=>{setFinish(true);pressed('pins',false);go('all');};
  function zoomTo(val,x=stage.clientWidth/2,y=stage.clientHeight/2){
    const next=clamp(val,1,64), factor=1-z/next;
    cx+=(x-stage.clientWidth/2)*factor/w;
    cy+=(y-stage.clientHeight/2)*factor/h;
    z=next;render();
  }
  by('plus').onclick=()=>zoomTo(z*1.75);
  by('minus').onclick=()=>zoomTo(z/1.75);
  const point=e=>{const b=stage.getBoundingClientRect();return [e.clientX-b.left,e.clientY-b.top];};
  stage.ondblclick=e=>zoomTo(z*2,...point(e));
  stage.addEventListener('wheel',e=>{
    if(!e.ctrlKey&&z===1&&e.deltaY>0)return;
    e.preventDefault();zoomTo(z*Math.exp(-clamp(e.deltaY,-220,220)*.0025),...point(e));
  },{passive:false});
  const fingers=new Map();
  function gesture(){
    const [a,b=a]=fingers.values();
    return [(a[0]+b[0])/2,(a[1]+b[1])/2,Math.max(1,Math.hypot(b[0]-a[0],b[1]-a[1]))];
  }
  stage.onpointerdown=e=>{
    panel(false);stage.setPointerCapture(e.pointerId);fingers.set(e.pointerId,point(e));
  };
  stage.onpointermove=e=>{
    if(!fingers.has(e.pointerId)) return;
    const [x,y,d]=gesture();
    fingers.set(e.pointerId,point(e));
    const [nx,ny,nd]=gesture();
    cx-=(nx-x)/w;cy-=(ny-y)/h;
    zoomTo(z*nd/d,nx,ny);
  };
  stage.onpointercancel=stage.onpointerup=stage.onlostpointercapture=e=>fingers.delete(e.pointerId);
  stage.onkeydown=e=>{
    const dir={ArrowLeft:[-1,0],ArrowRight:[1,0],ArrowUp:[0,-1],ArrowDown:[0,1]}[e.key];
    if(dir){e.preventDefault();cx+=dir[0]*.15/z;cy+=dir[1]*.15/z;render();}
    else if(e.key==='+'||e.key==='=')by('plus').click();
    else if(e.key==='-')by('minus').click();
    else if(e.key==='0')by('reset').click();
  };
  function expand(yes){
    viewer.classList.toggle('expanded',yes);
    by('full').textContent=yes?'退出':'全屏';pressed('full',yes);render();
  }
  by('full').onclick=()=>{
    if(viewer.classList.contains('expanded')){
      expand(false);if(document.fullscreenElement)document.exitFullscreen().catch(()=>{});
    }else{
      expand(true);
      if(document.fullscreenEnabled)viewer.requestFullscreen().catch(()=>expand(true));
    }
  };
  document.addEventListener('fullscreenchange',()=>expand(document.fullscreenElement===viewer));
  document.addEventListener('keydown',e=>{if(e.key==='Escape'){panel(false);if(!document.fullscreenElement)expand(false);}});
  new ResizeObserver(render).observe(stage);
  if(!online){
    for(const id of ['original','bundle','svgz']){
      const a=by(id);a.href=base+a.getAttribute('href');a.removeAttribute('download');
      a.querySelector('small').textContent+=' · 联网';
    }
  }
  choose(read());
})();
