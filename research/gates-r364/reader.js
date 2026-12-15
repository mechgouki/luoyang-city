'use strict';
(() => {
  const $=x=>document.getElementById(x);
  const {sources,cases,ledger}=study364;
  let key, row, mode='layer', focus='', vector;
  function tiles([x,y,w,h]) {
    const images=[];
    for (let j=0;j<8;j++) for (let i=0;i<8;i++) {
      const l=i*1920-x, t=j*1080-y;
      if (l>=w || t>=h || l<=-1920 || t<=-1080) continue;
      const part=String(8*j+i).padStart(2,'0');
      images.push(`<img alt="" src="../light-r356/zoom/${part}.webp" style="left:${l*100/w}%;top:${t*100/h}%;width:${1920*100/w}%;height:${1080*100/h}%">`);
    }
    return images.join('');
  }
  function draw() {
    const {frame,svg}=makePlate(row,mode,focus);
    const single=row.gaps.find(g=>g.id===focus);
    const art=mode==='art';
    $('tiles').innerHTML=mode==='plan'?'':tiles(frame);
    $('ink').innerHTML=svg;
    $('plate').setAttribute('aria-label',row.name+' · '+(single?single.name:row.observe));
    for (const btn of document.querySelectorAll('[data-mode]'))
      btn.setAttribute('aria-pressed',btn.dataset.mode===mode);
    for (const btn of document.querySelectorAll('[data-pair]'))
      btn.setAttribute('aria-pressed',btn.dataset.pair===focus);
    $('reset').disabled=!focus;
    $('legend').innerHTML=art?'R35.6　·　底画局部，画中建筑和水岸含推绘。':
      [['ends','原线端点'],['road','道路'],['water','水线'],['wall','墙体'],['bridge','过河候选线']]
        .filter(([k])=>k==='ends'||row.lines.some(v=>v.kind===k))
        .map(([k,v])=>`<span><i class="${k}"></i>${v}</span>`).join('')+
        (row.lines.some(v=>v.grade==='A')?'<span>实线 A · 规划图</span>':'')+'<span>虚线 C · 研究图</span>';
    $('caption').textContent=art?'切换到叠图查看图源所绘的线段。'+(key==='08'?'画中门楼不作平面定位。':''):
      (single?single.comment:row.observe)+(key==='07'&&!single?' 菱形标示来源图中的门符中心。':'');
    const flat=mode==='plan'?svg:makePlate(row,'plan',focus).svg;
    if (vector) URL.revokeObjectURL(vector);
    vector=URL.createObjectURL(new Blob([flat],{type:'image/svg+xml;charset=utf-8'}));
    $('vector').href=vector;
    $('vector').download='luoyang-r364-'+key+(focus?'-'+focus:'')+'.svg';
  }
  for (const modeBtn of document.querySelectorAll('[data-mode]')) modeBtn.onclick=()=>{mode=modeBtn.dataset.mode;draw();};
  $('reset').onclick=()=>{focus='';draw();};
  function route() {
    const hash=location.hash.slice(1);
    key=Object.hasOwn(cases,hash)||hash==='all'?hash:'07';
    const all=key==='all';
    for (const el of document.querySelectorAll('nav a')) {
      if (el.hash==='#'+key) el.setAttribute('aria-current','page');
      else el.removeAttribute('aria-current');
    }
    $('study').hidden=all;
    $('ledger').hidden=!all;
    document.querySelector('.back').hidden=all;
    window.scrollTo(0,0);
    if (all) {
      document.title='全卷索引 · 北魏洛阳 R36';
      return;
    }
    row=cases[key]; focus=''; mode='layer';
    document.title=row.name+' · 城门与永桥 · 北魏洛阳';
    $('eyebrow').textContent='审图 '+key+'　／　'+row.name;
    for (const part of ['question','answer','need']) $(part).textContent=row[part];
    $('pairs').innerHTML=row.gaps.map(g=>`<button data-pair="${g.id}"><span><b>${g.id}</b> ${g.name}</span><em>图面 ${g.map_distance.toFixed(2)} 米</em><small>${g.comment}</small></button>`).join('');
    for (const btn of $('pairs').children) btn.onclick=()=>{
      focus=focus===btn.dataset.pair?'':btn.dataset.pair;
      if (mode==='art') mode='layer';
      draw();
      if (window.innerWidth<900) document.querySelector('.toolbar').scrollIntoView({block:'start'});
    };
    $('audit').href='../axis-r36/index.html#audit-'+key;
    let refs=[];
    $('evidence').innerHTML=row.evidence.map(([title,body,ids])=>{
      const links=ids.map(id=>{
        if (!refs.includes(id)) refs.push(id);
        return `<a href="${sources[id][2]}" title="${sources[id][0]}" aria-label="${sources[id][0]}">[${refs.indexOf(id)+1}]</a>`;
      }).join(' ');
      return `<section><h4>${title}</h4><p>${body} ${links}</p></section>`;
    }).join('');
    $('sources').innerHTML='<ol>'+refs.map(id=>{
      const [name,detail,url]=sources[id];
      return `<li><a href="${url}">${name}</a>　${detail}</li>`;
    }).join('')+'</ol><h4>母图条目</h4>'+row.catalog.map(([id,name,ref,url])=>
      `<p><a href="${url}">${name}</a>　${ref}　<code>${id}</code></p>`).join('')+
      '<h4>原线段</h4>'+row.lines.map(v=>`<p><code>${v.id}</code>　${v.name}　${v.grade} · ${sources[v.source][0]}</p>`).join('');
    document.querySelector('details').open=false;
    draw();
  }
  $('rows').innerHTML=ledger.map(r=>{
    const extras=r.id==='10'?'<small>'+['a','b','c','d'].map(n=>`<a href="../places-r363/index.html#10${n}">10${n.toUpperCase()}</a>`).join('　')+'</small>':'';
    return `<section class="entry"><b>${r.id}</b><div><a href="${r.href}">${r.title} ↗</a>${extras}<span>R${r.version}</span></div><p>${r.action}</p><a href="${r.review}">原框</a></section>`;
  }).join('');
  // Labels are offset from the recorded points to separate the central cluster.
  const labels=[[493,107],[416,155],[573,175],[589,269],[396,254],[398,329],[735,193],[570,368],[489,507],
    [739,290],[199,339],[655,111],[154,435],[318,461],[155,83],[880,467]];
  const positions=ledger.map(r=>r.pixel.map(x=>x/15.36));
  $('pins').innerHTML=positions.map(([x,y],i)=>
    `<path d="M${x} ${y} L${labels[i].join(' ')}" stroke="#173933" stroke-width="4"/>
     <path d="M${x} ${y} L${labels[i].join(' ')}" stroke="#fff8e0" stroke-width="2"/>
     <circle cx="${x}" cy="${y}" r="4" fill="#963d23" stroke="#fff8e0" stroke-width="2"/>`).join('');
  function choose(r) {
    for (const e of document.querySelectorAll('#overview button')) e.setAttribute('aria-pressed',e.textContent===r.id);
    $('choice').innerHTML=`<h3>${r.id}　${r.title}</h3><small>R36.1 审图</small><p>${r.finding}</p>
      <small>R${r.version} ${cases[r.id]?'校读':'精绘'}</small><p>${r.action}</p>
      <a href="${r.href}">查看成果 ↗</a><a href="${r.review}">回看原框 ↗</a>`;
  }
  ledger.forEach((r,i)=>{
    const b=document.createElement('button');
    b.textContent=r.id; b.setAttribute('aria-label',r.id+' '+r.title);
    b.style.left=labels[i][0]/10+'%'; b.style.top=labels[i][1]/5.625+'%';
    b.onclick=()=>choose(r);
    $('overview').append(b);
  });
  choose(ledger[6]);
  window.addEventListener('hashchange',route);
  route();
})();
