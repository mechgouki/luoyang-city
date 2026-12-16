/* R39: the analytical plan and the painted view have separate cameras. */
'use strict';
(() => {
  const D = Atlas39, $ = id => document.getElementById(id), all = q => [...document.querySelectorAll(q)];
  const stage=$('stage'), canvas=stage.querySelector('canvas'), ctx=canvas.getContext('2d',{alpha:false});
  const offline=location.protocol==='file:', book=$('reading'), jump=$('jump'), vector=$('vector');
  const escape = s=>String(s).replaceAll('&','&amp;').replaceAll('<','&lt;').replaceAll('>','&gt;').replaceAll('"','&quot;');
  const items=[...D.pairs,...D.zones], groups=[...new Set(D.pairs.map(p=>p.group))];
  const pad=n=>String(n).padStart(2,'0'), file=(i,which)=>['../panorama-r37/map/','../route-r38/cuts/','cuts/'][which]+pad(i)+'.jpg';
  const cuts=new Map(D.updates.map(r=>[r.tile,r])), cache=new Map(), width=15360, height=8640;
  const make=(tag,att,inner)=>`<${tag} ${att}>${inner}</${tag}>`;
  const btn=(key,s,cls='action')=>make('button',`class="${cls}" data-to="${key}"`,s);
  const link=(url,name)=>make('a',`href="${escape(url)}" target="_blank" rel="noopener"`,escape(name));
  const fact=rows=>make('div','class="facts"',rows.map(([n,l])=>`<div><b>${n}</b>${l}</div>`).join(''));
  const intro=(label,title)=>`<div class="kicker">${label}</div><h2>${title}</h2>`;
  const note=text=>`<p class="note">${text}</p>`;
  const state={mode:'plan',key:'city',year:false,tab:''};
  let cx,cy,zoom,fit,token=0,frame,dpr,W,H,paint=[],drag=null;
  const isPlan=()=>state.mode==='plan', active=()=>items.find(r=>r.id===state.key);
  const view=(x,y)=>[(x-cx)*zoom+W/2,(y-cy)*zoom+H/2];
  vector.innerHTML=D.sheetVector;
  const svg=vector.firstElementChild;
  svg.removeAttribute('width'); svg.removeAttribute('height');
  svg.setAttribute('preserveAspectRatio','none');
  for(const n of [...svg.firstElementChild.nextElementSibling.nextElementSibling.children]){
    if(!['city-panel','pair-labels','pair-points'].includes(n.id)) n.remove();
  }
  all('[data-label]').forEach(el=>el.addEventListener('click',()=>go(el.dataset.label)));
  jump.add(new Option('全城总览','city'));
  for(const g of [...groups,'八处精绘']){
    const og=document.createElement('optgroup');og.label=g;
    for(const r of items.filter(p=>(p.group||'八处精绘')===g))
      og.append(new Option(r.caption?r.caption.slice(0,2).join(' · '):r.id+'  '+r.name,r.id));
    jump.append(og);
  }
  if(offline){
    $('return').title='返回离线全卷';
    $('progress').textContent='原图位于解压目录的 R39.jpg。点击上方按钮可在新标签页打开。';
    $('master').firstChild.nodeValue='打开全图　·　15,360 × 8,640 ';
    $('open').firstChild.nodeValue='文件 ';
    $('file-title').textContent='查看本地文件';
    for(const node of all('#files a[download]')){
      node.removeAttribute('download');node.target='_blank';node.rel='noopener';
    }
  }
  const sleep=t=>new Promise(done=>setTimeout(done,t));
  async function retry(op){
    for(let i=0;;i++)try{return await op()}catch(e){
      if(i>=2||e.permanent)throw e;
      await sleep(400*(i+1));
    }
  }
  async function pool(values,n,op){
    let i=0; const result=[];
    await Promise.all(Array.from({length:Math.min(n,values.length)},async()=>{
      while(i<values.length){const j=i++;result[j]=await op(values[j],j)}
    }));
    return result;
  }
  function image(path){
    if(!cache.has(path)){
      const promise=retry(async()=>{
        const img=new Image();
        img.src=path;
        await img.decode();
        if(!img.naturalWidth)throw new Error(path);
        return img;
      }).catch(e=>{cache.delete(path);throw e});
      cache.set(path,promise);
    }
    const p=cache.get(path);
    cache.delete(path);cache.set(path,p);
    while(cache.size>38)cache.delete(cache.keys().next().value);
    return p;
  }
  function status(s){$('status').textContent=s}
  function init(){
    W=stage.clientWidth;H=stage.clientHeight;dpr=Math.min(2,devicePixelRatio||1);
    canvas.width=Math.round(W*dpr);canvas.height=Math.round(H*dpr);
    let r=active(),x=0,y=0,w=width,h=height;
    if(isPlan()){x=60;y=230;w=2192;h=1944}
    fit=Math.min(W/w,H/h)*.974;
    cx=x+w/2;cy=y+h/2;zoom=fit;
    if(r?.ends){
      const [[a,b],[u,v]]=isPlan()?r.plan:r.ends;
      cx=(a+u)/2;cy=(b+v)/2;
      const side=isPlan()?224:850;
      zoom=Math.min((W-36)/Math.max(side,Math.abs(a-u)*1.8),(H-48)/Math.max(side*.74,Math.abs(b-v)*1.8));
    }else if(r?.box){
      [x,y,w,h]=r.box;cx=x+w/2;cy=y+h/2;
      zoom=Math.min(W/w,H/h);
    }
    schedule();
  }
  function adjust(factor,x=W/2,y=H/2){
    const z=Math.max(fit,Math.min(isPlan()?70:5,zoom*factor));
    cx+=(x-W/2)*(1/zoom-1/z);cy+=(y-H/2)*(1/zoom-1/z);zoom=z;
    schedule();
  }
  function schedule(){
    stage.dataset.ready='no';token++;cancelAnimationFrame(frame);
    frame=requestAnimationFrame(render);
  }
  function markers(){
    const r=active(), ps=isPlan()?r?.plan:r?.ends;
    $('marks').innerHTML=(ps||[]).map((p,i)=>{
      const [x,y]=view(...p);
      return `<span class="pin" style="left:${x}px;top:${y}px"><b>${i?'B':'A'}</b></span>`;
    }).join('');
    $('kind').textContent=ps?r.id+' · '+r.name+'　/　两端未接':isPlan()?'朱色标路　青色标水　·　点编号看局部':'由洛水向北望　·　艺术推绘';
    $('ratio').textContent=isPlan()?(zoom/fit).toFixed(1)+' ×':Math.round(zoom*100)+'%';
  }
  function redraw(){
    const x=Number($('wipe').value)/100;
    $('split').firstElementChild.style.left=x*100+'%';
    ctx.setTransform(dpr,0,0,dpr,0,0);
    ctx.fillStyle='#282f2b';ctx.fillRect(0,0,W,H);
    const [u,v]=view(0,0);
    ctx.imageSmoothingQuality='high';
    for(const [img,i,y,side] of paint){
      ctx.save();
      if(state.mode==='compare'&&side){
        ctx.beginPath();ctx.rect(side===1?0:W*x,0,side===1?W*x:W*(1-x),H);ctx.clip();
      }
      ctx.translate(u,v);ctx.scale(zoom,zoom);
      if(i<0)ctx.drawImage(img,0,0,width,height);
      else ctx.drawImage(img,i%10*1536,Math.floor(i/10)*960+y);
      ctx.restore();
    }
  }
  async function render(){
    const rev=token, compare=state.mode==='compare', plan=isPlan();
    const [l,t,r,b]=plan?[60,230,2252,2174]:[0,0,width,height];
    const clamp=(p,a,b,side)=>Math.min(b-Math.min((b-a)/2,side/2/zoom),Math.max(a+Math.min((b-a)/2,side/2/zoom),p));
    cx=clamp(cx,l,r,W);cy=clamp(cy,t,b,H);
    vector.classList.toggle('details',!!active()||zoom>2.3);
    vector.hidden=!plan;canvas.hidden=plan;$('split').hidden=!compare;
    stage.classList.toggle('painting',!plan);
    markers();status('');
    if(plan){
      svg.setAttribute('viewBox',[cx-W/2/zoom,cy-H/2/zoom,W/zoom,H/zoom].join(' '));
      $('pair-labels').style.display=active()||zoom>1.9?'none':'';
      $('pair-points').style.display=active()?'none':'';
      all('#city-panel [data-panel=city]').forEach(p=>{
        if(p.parentElement.id==='layer-captions')p.style.display=active()?'none':'';
      });
    }else{
      const jobs=[];
      if(compare)jobs.push(['../route-r38/full.webp',-1,0,1]);
      jobs.push(['full.webp',-1,0,2]);
      if(zoom>.19||active()){
        for(let i=0;i<90;i++){
          const [a,b]=view(i%10*1536,Math.floor(i/10)*960);
          if(a>W||b>H||a+1536*zoom<0||b+960*zoom<0)continue;
          jobs.push([file(i,0),i,0,0]);
          if(D.cuts38[i])jobs.push([file(i,1),i,D.cuts38[i][0]*16,0]);
          if(cuts.has(i))jobs.push([file(i,2),i,cuts.get(i).start*16,2]);
        }
      }
      const wait=setTimeout(()=>{if(token===rev)status('正在读取分幅…')},240);
      try{
        const result=await pool(jobs,5,async([url,...args])=>rev===token?[await image(url),...args]:null);
        if(rev!==token)return;
        paint=result;redraw();
      }catch(e){
        if(rev===token){stage.dataset.ready='error';status('分幅读取失败，请点复位重试。')}
        return;
      }finally{clearTimeout(wait)}
    }
    if(rev===token){stage.dataset.ready='yes';status('')}
  }
  function read(){
    const r=active(), index=items.indexOf(r), isScene=!!r?.caption;
    for(const id of ['plan','art','compare'])$(id).setAttribute('aria-pressed',state.mode===id);
    jump.value=state.key;
    let s='';
    if(state.tab==='list'){
      s=intro('图上索引　/　24 组','逐处校读');
      for(const g of groups){
        s+=`<div class="group">${g}</div>`;
        for(const p of D.pairs.filter(p=>p.group===g))s+=btn(p.id,`<b>${p.id}</b>${p.name}`,'list');
      }
    }else if(state.tab==='scenes'){
      s=intro('R38  →  R39','八处精绘')+'<p>拖动分界线对照同一位置。左侧为旧图，右侧为本次修订。</p>';
      for(const [i,p] of D.zones.entries())s+=btn(p.id,`<b>${pad(i+1)}</b>${p.caption[0]} · ${p.caption[1]}`,'list');
    }else if(!r){
      s=intro('北魏　/　516 — 528','路与水在何处相遇')+
        '<p>从洛水南岸渡向宫城，再沿横街走到两侧城门。看见相邻的两笔，怎样判断它们曾经相通？</p>'+
        fact([['24','组断口'],['48','个原端点'],['8','处画面对照']])+
        btn('D16','从永桥南岸读起　→')+
        '<h3>按方位选读</h3><div class="grid">'+
        groups.map((g,i)=>btn(D.pairs.find(p=>p.group===g).id,['御道南北','宫前横街','东郭与东壕','西郭与西壕','北侧水道'][i]+`<small>${D.groups[i]} 组断口</small>`,'area')).join('')+
        btn('scenes','八处精绘<small>R38 对照</small>','area')+'</div>'+
        note('时间取熙平元年至河阴之变前。全城图综合不同时层的线索，不能逐段断定同期通行。')+
        link('sheet.svg','看三幅路水关系示意')+'<br>'+link('../route-r38/index.html#catalog','查阅 R38 的 339 条名物依据');
    }else if(isScene){
      const [area,title,study,limit,ref]=r.caption;
      s=intro(`精绘 ${pad(index-23)} / 08　·　${area}`,title)+`<p>${study}</p>`+note(limit)+
        '<p class="minor">此处用生成图像辅助精绘。两版对照共用同一视角，可放大查看。</p>'+
        btn(ref,'对读　'+ref+' · '+D.pairs.find(p=>p.id===ref).name)+
        btn('scenes','查看全部八处','link');
    }else{
      const ids=r.ids.map(s=>escape(s));
      s=intro(`${r.group}　/　${r.id}`,r.title)+`<p>${r.study}</p>`+note(r.limit);
      if(r.time)s+=`<button class="event" id="year" aria-pressed="${state.year}">${state.year?'返回盛时合图':'查看 527 年桥况注记'}</button>`+
        (state.year?`<p id="timeNote">${r.time}</p>`:'');
      s+=fact([[r.span.toFixed(1),'端距 · 图面米'],[r.turn.toFixed(1)+'°','切向夹角'],[r.frames[0]===r.frames[1]?'同图':'跨图','两笔来源']]);
      if(r.road)s+=`<p class="minor">两端直弦${r.intersects?'与原路笔 '+r.road+' 相交。仅说明图中位置关系，不能推定桥跨。':'未与 '+r.road+' 相交。路笔还需延长约 '+r.extension+' 图面米才会相交。图中未画延长线。'}</p>`;
      s+='<p class="minor">端距是底图上的两点间距，不能作古代路长或水宽。</p>';
      s+='<details id="sources"><summary>原笔、图号与出处</summary>'+ids.map((s,i)=>{
        const line=D.lines[s];
        return `<p>${i?'B':'A'} · ${s}　${escape(line.name)}<br>${link(line.url,line.source)}<br>${escape(line.locator)}</p>`;
      }).join('')+r.refs.map(k=>{const [t,p,url]=D.refs[k];return `<p>${link(url,t)}<br>${escape(p)}</p>`}).join('')+'</details>';
      const scene=D.zones.find(z=>z.caption[4]===r.id);
      if(scene)s+=btn(scene.id,'对照精绘　·　'+scene.caption[0],'link');
      s+=btn(D.pairs[(index+1)%24].id,'下一处　'+D.pairs[(index+1)%24].name+'　→');
    }
    book.innerHTML=s;book.scrollTop=0;
  }
  function go(key,mode,year=false,replace=false){
    const item=items.find(p=>p.id===key);
    state.tab=['list','scenes'].includes(key)?key:'';
    state.key=item?key:'city';state.year=!!item?.time&&year;
    state.mode=mode||(item?.box||key==='scenes'?'compare':item?.ends&&state.mode==='art'?'art':'plan');
    if(item?.box&&isPlan())state.mode='compare';
    if(state.mode==='compare')$('wipe').value=50;
    const suffix=state.tab||state.key, natural=item?.box?'compare':'plan';
    const hash='#'+suffix+(natural!==state.mode?'~'+state.mode:'')+(state.year?'~527':'');
    if(location.hash!==hash)history[replace?'replaceState':'pushState'](null,'',hash);
    read();init();
    if(innerWidth<=800 && scrollY>20)window.scrollTo(0,0);
  }
  function route(){
    const [key,...params]=location.hash.substring(1).split('~');
    if(key==='compare')return go('court','compare',false,true);
    go(key||'city',params.find(p=>['art','compare','plan'].includes(p))||(key.startsWith('D')?'plan':undefined),params.includes('527'),true);
  }
  function step(delta){
    const r=active(), group=r?.box||state.tab==='scenes'?D.zones:D.pairs;
    let i=group.indexOf(r);
    if(i<0)i=delta>0?-1:0;
    go(group[(i+group.length+delta)%group.length].id,state.mode,state.year);
  }
  book.addEventListener('click',e=>{
    const node=e.target.closest('[data-to]');
    if(node)go(node.dataset.to);
    if(e.target.id==='year')go(state.key,state.mode,!state.year);
  });
  $('jump').onchange=()=>go(jump.value);
  $('back').onclick=()=>step(-1); $('next').onclick=()=>step(1);
  $('home').onclick=()=>go('city','plan');
  $('all').onclick=()=>go('list','plan');$('places').onclick=()=>go('scenes','compare');
  $('art').onclick=()=>go(state.key,'art',state.year);
  $('plan').onclick=()=>go(active()?.caption?.[4]||state.key,'plan',state.year);
  $('compare').onclick=()=>go(active()?state.key:'court','compare',state.year);
  $('wipe').oninput=redraw;
  $('in').onclick=()=>adjust(1.6); $('out').onclick=()=>adjust(1/1.6); $('reset').onclick=init;
  const position=e=>{const a=stage.getBoundingClientRect();return [e.clientX-a.left,e.clientY-a.top]};
  stage.addEventListener('wheel',e=>{
    if(e.target.closest('button,input'))return;
    e.preventDefault();adjust(e.deltaY>0?.84:1.19,...position(e));
  },{passive:false});
  stage.ondblclick=e=>{if(!e.target.closest('button,input'))adjust(2,...position(e))};
  stage.onpointerdown=e=>{
    if(e.target.closest('button,input,[data-label]'))return;
    stage.setPointerCapture(e.pointerId);drag=[e.clientX,e.clientY,cx,cy,e.pointerId];
  };
  stage.onpointermove=e=>{
    if(!drag||e.pointerId!==drag[4])return;
    cx=drag[2]-(e.clientX-drag[0])/zoom;cy=drag[3]-(e.clientY-drag[1])/zoom;schedule();
  };
  stage.onpointerup=stage.onpointercancel=()=>{drag=null};
  stage.onkeydown=e=>{
    if(e.target!==stage)return;
    if(e.key==='+'||e.key==='=')adjust(1.5);
    if(e.key==='-')adjust(1/1.5);
    if(e.key==='ArrowRight'||e.key==='ArrowLeft'){e.preventDefault();step(e.key==='ArrowRight'?1:-1)}
  };
  $('open').onclick=()=>$('files').showModal();
  function save(href){
    const a=document.createElement('a');a.href=href;a.download='北魏洛阳_R39_全城精绘.jpg';
    document.body.append(a);a.click();a.remove();
  }
  async function bytes(url){
    return retry(async()=>{
      const response=await fetch(url);
      if(!response.ok)throw Object.assign(new Error(url),{permanent:response.status<500&&![408,429].includes(response.status)});
      return new Uint8Array(await response.arrayBuffer());
    });
  }
  async function digest(body){
    const hash=await crypto.subtle.digest('SHA-256',body);
    return Array.from(new Uint8Array(hash),b=>b.toString(16).padStart(2,'0')).join('');
  }
  function replaceRows(old,data,range){
    const [start,n]=range, h=Strips.split(old,1536,960);
    h.parts.splice(start,n,...Strips.split(data,1536,16*n).parts);
    return Strips.pack(h,h.parts,1536,960);
  }
  $('master').onclick=async()=>{
    if(offline)return window.open('../R39.jpg','_blank','noopener');
    $('master').disabled=true;
    let count=0;
    try{
      $('progress').textContent='正在读取全城分幅…';
      const tiles=await pool(Array.from({length:90},(_,i)=>i),4,async i=>{
        let tile=await bytes(file(i,0));
        if(D.cuts38[i])tile=replaceRows(tile,await bytes(file(i,1)),D.cuts38[i]);
        const v=cuts.get(i);
        if(v){
          const cut=await bytes(file(i,2));
          if(await digest(tile)!==v.source||await digest(cut)!==v.cut)throw new Error('校验失败');
          tile=replaceRows(tile,cut,[v.start,v.rows]);
          if(await digest(tile)!==v.sha256)throw new Error('合并错误');
        }
        $('progress').textContent='已读取 '+(++count)+' / 90 幅';
        return tile;
      });
      const master=Strips.city(tiles);
      if(master.length!==D.master.bytes||await digest(master)!==D.master.sha256)throw new Error('全图校验失败');
      const href=URL.createObjectURL(new Blob([master],{type:'image/jpeg'}));
      save(href);setTimeout(()=>URL.revokeObjectURL(href),60000);
      $('progress').textContent='全图 SHA-256 一致，已交给浏览器保存。';
    }catch(e){$('progress').textContent='未能完整读取并校验全图。请检查网络，重新下载。'}
    finally{$('master').disabled=false}
  };
  window.addEventListener('popstate',route);
  new ResizeObserver(init).observe(stage);
  route();
})();
