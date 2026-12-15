'use strict';
(() => {
  const id = key => document.getElementById(key);
  const reader = id('reader'), stage = id('stage'), plane = id('plane');
  const divider = id('divider'), marks = id('marks'), status = id('status');
  const data = {}, photos = new Map(), fingers = new Map();
  const views = {
    all: {title: id('title').textContent, intro: id('intro').textContent, hint: id('clue').textContent},
    hall: {title: '太极殿与东西堂', x:2096,y:1330,w:1460,h:1040,
      intro:'正殿坐北朝南，左为西堂，右为东堂。先看台基与两陛，再看三座殿堂的尺度差别。',
      hint:'东堂台基已见发掘记录，与正殿间的距离仍待核对。西堂采用对称方案。'},
    gate: {title: '阊阖门与双阙', x:2050,y:2580,w:1180,h:980,
      intro:'从宫前横街向北看，先见两侧的阙，阊阖门退居其后。再向北是两重宫门。',
      hint:'母图上阊阖门与太极殿两点相距 573.88 米。另有殿门相距约 460 米的报道，量距端点待核。'},
    road: {title: '铜驼街与寺东里坊', x:1690,y:3830,w:2310,h:1760,
      intro:'沿御道向北是宫城。西侧可见永宁寺墙与塔身，寺东街坊夹在寺墙与御道之间。',
      hint:'寺墙与御道间的街坊仅示意。院宅、树列与行旅均为推绘，具体位置待考。'},
    tower: {title: '永宁寺九层木塔', x:808,y:4345,w:1110,h:1370,
      intro:'选「标出九檐」，从台基上方数到第九道瓦檐。塔顶刹杆与刹盘单列。',
      hint:'为便于辨檐，图中加高了塔身，不能据图量高。可在全城底稿的图层面板中单独隐藏木塔。'}
  };
  const clamp = (t, a, b) => Math.min(b, Math.max(a,t));
  const press = (element, flag) => element.setAttribute('aria-pressed', String(flag));
  const current = (element, flag) => flag ? element.setAttribute('aria-current','true') : element.removeAttribute('aria-current');
  const isAudit = () => key === 'audit';
  const parts = [...document.querySelectorAll('#views a')];
  const modes = [...document.querySelectorAll('#modes button')];
  const plates = {old:'before.jpg',art:'axis.jpg',map:'audit.jpg',preview:'small.jpg'};
  let key = 'all', issue, mode = 'new', serial = 0, ratio = 50, splitFinger;
  let w = 1, h = 1, left = 0, top = 0, z = 1, cx = .5, cy = .5, focus = null;
  let pins = false, eaves = false, selected, canSplit = true;

  function load(which) {
    const photo = id(which);
    if (photos.has(which)) return photos.get(which);
    const request = new Promise(resolve=>{
      function settled(ok) {
        photo.onload = photo.onerror = null;
        resolve(ok && photo.naturalWidth > 0);
      }
      photo.onload = () => settled(true);
      photo.onerror = () => settled(false);
      if (!photo.getAttribute('src') || (photo.complete && !photo.naturalWidth)) photo.src = plates[which];
      if (photo.complete) settled(true);
    });
    photos.set(which,request);
    request.then(ok => { if (!ok) photos.delete(which); });
    return request;
  }
  function place(button, point, width, height) {
    button.style.left = point[0] / width * 100 + '%';
    button.style.top = point[1] / height * 100 + '%';
  }
  function highlight() {
    id('annotation').hidden = !selected || !pins;
    id('anchors').querySelectorAll('button').forEach(b => {
      const active = b === selected && pins;
      press(b,active);
      if (!active) b.replaceChildren();
      else {
        const label = document.createElement('span');
        label.id = 'pin-label';
        label.textContent = b.title;
        b.replaceChildren(label);
        id('annotation').textContent = b.title + '。定位点沿用全城底稿。';
      }
    });
  }
  function register(source) {
    const pinsBox = id('anchors');
    for (const row of source.anchors) {
      const pin = document.createElement('button');
      pin.title = row.name + ' · ' + row.grade;
      pin.setAttribute('aria-label',pin.title);
      press(pin,false);
      place(pin,row.pixel,3960,5280);
      pin.onclick = () => {selected = selected === pin ? null : pin; highlight();};
      pinsBox.append(pin);
    }
    const svg = (tag, attrs) => {
      const node = document.createElementNS('http://www.w3.org/2000/svg',tag);
      for (const [k,v] of Object.entries(attrs)) node.setAttribute(k,v);
      return node;
    };
    source.eaves.forEach(([x,y],i) => {
      const group = svg('g',{transform:'translate('+x+' '+y+')'});
      const line = svg('path',{d:'M'+(82-i*2.8)+' 0H162',stroke:'#fff6c9','stroke-width':5.5});
      const shadow = svg('path',{d:line.getAttribute('d'),stroke:'#482612','stroke-width':9,'stroke-opacity':.8});
      const circle = svg('circle',{cx:182,r:20,fill:'#862d1e',stroke:'#fff6c9','stroke-width':2.8});
      const text = svg('text',{x:182,y:10,fill:'white','font-family':'sans-serif','text-anchor':'middle','font-size':29});
      text.textContent = i+1;
      group.append(shadow,line,circle,text);
      marks.append(group);
    });
  }
  function buildList(source) {
    id('total').textContent = '共 '+source.items.length+' 处';
    for (const item of source.items) {
      const label = item.id+'　'+item.title;
      const button = document.createElement('button');
      button.title = label;
      button.setAttribute('aria-label',label);
      const href = '#audit-'+item.id;
      place(button,item.pixel,15360,8640);
      // Three neighbouring palace points are just 6–8 CSS pixels apart
      // on a phone. Keep every centre reachable and resolve overlap by distance.
      const [x,y] = item.pixel;
      const gap = Math.min(...source.items.filter(r=>r!==item)
        .map(r=>Math.hypot(x-r.pixel[0],y-r.pixel[1])));
      button.style.maxWidth = gap*1.3*100/15360+'%';
      button.onclick = e => {
        if (!e.detail) return navigate(href);
        const rect = plane.getBoundingClientRect();
        const px = (e.clientX-rect.left)*15360/rect.width;
        const py = (e.clientY-rect.top)*8640/rect.height;
        const distance = row => Math.hypot(px-row.pixel[0],py-row.pixel[1]);
        const nearest = source.items.reduce((a,b)=>distance(a)<distance(b)?a:b);
        navigate('#audit-'+nearest.id);
      };
      id('hotspots').append(button);
      const link = document.createElement('a');
      link.href = href;
      const number = document.createElement('i'), group = document.createElement('em');
      number.textContent = item.id;
      group.textContent = item.group;
      group.dataset.status = item.group;
      link.append(number,document.createTextNode(item.title),group);
      id('issues').append(link);
    }
  }
  async function read(name, prepare) {
    if (data[name]) return data[name];
    if (location.protocol === 'file:') return null;
    try {
      const response = await fetch(name+'.json');
      if (!response.ok) return null;
      data[name] = await response.json();
      prepare(data[name]);
      return data[name];
    } catch { return null; }
  }
  const table = read('register',register);
  const list = read('audit',buildList);
  function arrangeSplit() {
    const split = !isAudit() && mode === 'split' && canSplit;
    id('orientation').hidden = split;
    id('captions').hidden = divider.hidden = !split;
    if (!split) { id('old').style.clipPath = ''; return; }
    // The slider spans the visible frame even when panned into a small detail.
    const origin = Math.max(left,0);
    const limit = Math.min(stage.clientWidth,left+w);
    const boundary = origin + (limit-origin)*ratio/100;
    id('old').style.clipPath = 'inset(0 '+ Math.max(0,left+w-boundary) +'px 0 0)';
    divider.style.left = boundary+'px';
    divider.style.top = Math.max(top,0)+'px';
    divider.style.height = Math.min(h,stage.clientHeight)+'px';
    divider.setAttribute('aria-valuenow',String(Math.round(ratio)));
  }
  function position() {
    const W = stage.clientWidth, H = stage.clientHeight;
    if (!W || !H) return;
    const width = isAudit() ? 15360 : 3960, height = isAudit() ? 8640 : 5280;
    const fit = Math.min(W/width,H/height);
    if (focus) {
      z = clamp(Math.min(W/focus.w,H/focus.h)/fit,1,20);
      cx = focus.x / width;
      cy = focus.y / height;
    }
    w = width*fit*z;
    h = height*fit*z;
    const ax = Math.min(.5,W*.5/w), ay = Math.min(.5,H*.5/h);
    cx = clamp(cx,ax,1-ax);
    cy = clamp(cy,ay,1-ay);
    left = W*.5-cx*w;
    top = H*.5-cy*h;
    Object.assign(plane.style,{width:w+'px',height:h+'px',transform:'translate('+left+'px,'+top+'px)'});
    id('scale').textContent = Number(z.toFixed(1))+'×';
    stage.dataset.zoom = z.toFixed(5);
    id('minus').disabled = z<=1;
    id('plus').disabled = z>=20;
    arrangeSplit();
  }
  function overlays() {
    id('anchors').hidden = isAudit() || !pins;
    marks.toggleAttribute('hidden',isAudit() || !eaves);
    id('hotspots').hidden = !isAudit();
    for (const [label,flag] of [['pin',pins],['count',eaves]]) {
      press(id(label),flag);
      id(label).firstChild.textContent = flag?'−':'＋';
    }
    highlight();
  }
  function showIssue() {
    id('finding').hidden = !issue;
    const entries = id('issues'), index = data.audit?.items.indexOf(issue);
    if (issue) {
      id('finding-title').textContent = issue.id+'　'+issue.title+' · '+issue.grade;
      id('observed').textContent = issue.finding;
      id('response').textContent = issue.action;
      const street = issue.id === '06';
      id('go').hidden = !street && !views[issue.view];
      id('go').textContent = street ? '打开御道南段原图 ↗' : '查看对应精绘 ↗';
      if (street) id('go').href = 'street.jpg';
      else if (views[issue.view]) id('go').href = '#'+issue.view;
      else id('go').removeAttribute('href');
    } else entries.scrollTop = 0;
    Array.from(entries.children).forEach((a,i) => {
      current(a,i===index);
      press(id('hotspots').children[i],i===index);
      if (i===index) {
        const box = a.getBoundingClientRect(), outer = entries.getBoundingClientRect();
        if (box.top<outer.top || box.bottom>outer.bottom) entries.scrollTop += box.top-outer.top;
      }
    });
  }
  async function render() {
    const token = ++serial, audit = isAudit();
    if (reader.classList.contains('audit') !== audit) {
      id('art').hidden = id('map').hidden = id('old').hidden = true;
      id('preview').hidden = audit;
    }
    stage.dataset.ready = 'no';
    stage.dataset.view = key;
    stage.dataset.mode = mode;
    status.textContent = '正在载入图版…';
    reader.classList.toggle('audit',audit);
    stage.setAttribute('aria-label',(audit?'全城问题图':'宫城与御道')+'。滚轮或双指缩放，拖动或用方向键移动，加减键缩放，数字零复位。');
    id('axis-side').hidden = id('modes').hidden = audit;
    id('audit-side').hidden = id('mapLink').hidden = !audit;
    current(id('axis-tab'),!audit);
    current(id('audit-tab'),audit);
    parts.forEach(a => current(a,a.hash === '#'+key));
    modes.forEach(b => press(b,b.dataset.mode===mode));
    if (!audit) {
      const v=views[key];
      id('title').textContent = v.title;
      id('intro').textContent = v.intro;
      id('clue').textContent = mode==='split'?'左侧为 R35.6 旧图，右侧为本轮精绘。拖动分界线，对照相同位置。':v.hint;
      const related = key==='hall'?'palace':key;
      id('layers').href = '../light-r356/index.html#'+related;
    } else showIssue();
    position();
    overlays();
    const needPrint = !audit && mode!=='old', needOld = !audit && mode!=='new';
    const [ok,prior,small,record] = await Promise.all([
      load(audit?'map':'art'), needOld ? load('old'):false, load('preview'),audit?list:table
    ]);
    if (token!==serial) return;
    id('preview').hidden = audit || !small || ok || (!needPrint && prior);
    id('map').hidden = !audit || !ok;
    id('art').hidden = audit || (!needPrint && prior) || !ok;
    id('old').hidden = !needOld || !prior;
    canSplit = prior && (ok || small);
    arrangeSplit();
    if (audit && !ok) id('hotspots').hidden = true;
    if (!audit) id('pin').disabled = id('count').disabled = !record;
    if (!record) status.textContent = '定位数据未载入，请查看图册。';
    else if (audit&&!ok) status.textContent = '图版未载入，请选「打开全图」。';
    else if (needOld&&!prior) status.textContent = '旧图未载入，请重试。';
    else if (needPrint&&!ok) status.textContent = small?'当前使用轻量图。':'图版未载入，请打开顶部轻量图。';
    else status.textContent = '';
    stage.dataset.ready = 'yes';
  }
  function select(hash) {
    const raw = hash.slice(1);
    key = raw==='audit'||raw.startsWith('audit-') ? 'audit' : Object.hasOwn(views,raw)?raw:'all';
    issue = isAudit() ? data.audit?.items.find(row => String(row.id)===raw.slice(6)) : null;
    z=1;cx=cy=.5;
    focus = issue ? {x:issue.pixel[0],y:issue.pixel[1],w:4320,h:2870} : views[key]?.w ? views[key] : null;
    eaves=false;
    selected=null;
    if (isAudit()) {
      pins=false;
      mode='new';
    }
    id('notes').scrollTop=0;
    render();
  }
  function navigate(hash) {
    if (location.hash !== hash) history.pushState(null,'',hash);
    select(hash);
    if (reader.getBoundingClientRect().top<0) window.scrollTo(0,0);
  }
  function reset() {
    pins = false;
    ratio = 50;
    mode = 'new';
    navigate(isAudit()?'#audit':'#all');
  }
  document.addEventListener('click', e => {
    const a = e.target.closest('a[href^="#"]');
    if (!a||e.metaKey||e.ctrlKey||e.altKey||e.shiftKey) return;
    e.preventDefault();
    navigate(a.hash);
  });
  window.addEventListener('hashchange',()=>select(location.hash));
  modes.forEach(b=>{b.onclick=()=>{mode=b.dataset.mode;ratio=50;render();};});
  id('pin').onclick=()=>{pins=!pins;selected=null;overlays();};
  id('count').onclick=()=>{
    if (!eaves) navigate('#tower');
    eaves=!eaves;
    if (eaves && Math.min(stage.clientWidth/views.tower.w,stage.clientHeight/views.tower.h)<.5) {
      focus = {x:848,y:4248,w:730,h:870};
    } else if (!eaves) focus = views.tower;
    position();
    overlays();
  };
  id('reset').onclick=reset;
  id('get').onclick=()=>id('downloads').showModal();
  id('close').onclick=()=>id('downloads').close();
  id('downloads').addEventListener('click',e=>{if(e.target.closest('a'))id('downloads').close();});
  function expand(yes) {
    reader.classList.toggle('expanded',yes);
    press(id('full'),yes);
    id('full').title=yes?'退出全屏':'全屏';
    id('full').setAttribute('aria-label',id('full').title);
    position();
  }
  function full(yes) {
    expand(yes);
    if (yes && document.fullscreenEnabled) reader.requestFullscreen().catch(()=>{});
    else if (!yes && document.fullscreenElement) document.exitFullscreen().catch(()=>{});
  }
  id('full').onclick=()=>full(!reader.classList.contains('expanded'));
  document.addEventListener('fullscreenchange',()=>expand(document.fullscreenElement===reader));
  document.addEventListener('keydown',e=>{if(e.key==='Escape'&&reader.classList.contains('expanded'))full(false);});

  function zoom(factor, x=stage.clientWidth/2, y=stage.clientHeight/2) {
    const next = clamp(z*factor,1,20);
    const k = 1-z/next;
    focus = null;
    cx += (x-stage.clientWidth/2)*k/w;
    cy += (y-stage.clientHeight/2)*k/h;
    z = next;
    position();
  }
  function drag(dx,dy) {
    focus=null;
    cx-=dx/w;cy-=dy/h;position();
  }
  function slide(value) {
    ratio=clamp(value,2,98);
    arrangeSplit();
  }
  function moveLine(e) {
    const start = Math.max(left,0);
    slide((e.clientX-stage.getBoundingClientRect().left-start)*100/(Math.min(stage.clientWidth,left+w)-start));
  }
  divider.onpointerdown=e=>{
    e.stopPropagation();
    divider.setPointerCapture(e.pointerId);
    splitFinger=e.pointerId;
    moveLine(e);
  };
  divider.onpointermove=e=>{if(e.pointerId===splitFinger)moveLine(e);};
  divider.onlostpointercapture=()=>{splitFinger=null;};
  divider.onkeydown=e=>{
    if (['ArrowLeft','ArrowRight','Home','End'].includes(e.key)) {
      e.stopPropagation();e.preventDefault();
      slide(e.key==='Home'?2:e.key==='End'?98:ratio+(e.key==='ArrowLeft'?-4:4));
    }
  };
  id('plus').onclick=()=>zoom(1.6);
  id('minus').onclick=()=>zoom(1/1.6);
  stage.addEventListener('wheel',e=>{
    e.preventDefault();
    const box=stage.getBoundingClientRect();
    zoom(Math.exp(clamp(-e.deltaY*.002,-.5,.5)),e.clientX-box.left,e.clientY-box.top);
  },{passive:false});
  stage.ondblclick=e=>{
    if (e.target.closest('button,#divider')) return;
    const box=stage.getBoundingClientRect();
    zoom(2,e.clientX-box.left,e.clientY-box.top);
  };
  stage.onkeydown=e=>{
    if (e.key==='+'||e.key==='=')zoom(1.5);
    else if (e.key==='-')zoom(1/1.5);
    else if (e.key==='0')reset();
    else if (e.key==='ArrowLeft')drag(stage.clientWidth*.15,0);
    else if (e.key==='ArrowRight')drag(-stage.clientWidth*.15,0);
    else if (e.key==='ArrowUp')drag(0,stage.clientHeight*.15);
    else if (e.key==='ArrowDown')drag(0,-stage.clientHeight*.15);
    else return;
    e.preventDefault();
  };
  function gesture() {
    const [a,b]=fingers.values();
    return b ? {x:(a.x+b.x)/2,y:(a.y+b.y)/2,d:Math.hypot(a.x-b.x,a.y-b.y)} : a;
  }
  stage.onpointerdown=e=>{
    if (e.button||e.target.closest('button,#divider')||fingers.size>=2) return;
    stage.setPointerCapture(e.pointerId);
    fingers.set(e.pointerId,{x:e.clientX,y:e.clientY});
  };
  stage.onpointermove=e=>{
    if (!fingers.has(e.pointerId))return;
    const a=gesture();
    fingers.set(e.pointerId,{x:e.clientX,y:e.clientY});
    const b=gesture();
    if (a.d&&b.d) {
      const box=stage.getBoundingClientRect();
      zoom(b.d/a.d,a.x-box.left,a.y-box.top);
    }
    drag(b.x-a.x,b.y-a.y);
  };
  stage.onpointercancel=stage.onpointerup=stage.onlostpointercapture=e=>fingers.delete(e.pointerId);
  new ResizeObserver(position).observe(stage);
  select(location.hash);
  list.then(()=>{if(isAudit())select(location.hash);});
})();
