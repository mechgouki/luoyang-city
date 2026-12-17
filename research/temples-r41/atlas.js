'use strict'
;(async function(){
 const $=s=>document.querySelector(s),$$=s=>Array.from(document.querySelectorAll(s))
 const esc=t=>String(t??'').replace(/[&<>"']/g,c=>({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'})[c])
 const offline=window.embedded41
 const res=async name=>{
   if(offline)return offline[name]
   const r=await fetch(name)
   if(!r.ok)throw Error(name)
   return r.text()
 }
 const media=name=>offline?.images[name]||name
 try{
 const [data,plan,sitePlan]=await Promise.all(['register.json','distribution.svg','yongning.svg'].map(res))
 const book=JSON.parse(data), records=book.records
 const byId=Object.fromEntries(records.map(s=>[s.id,s]))
 const located=records.filter(s=>s.xy), street=records.filter(s=>s.near)
 const stage=$('#stage'), work=$('#work'), under=$('#under'), caption=$('#caption')
 const phases=['盛时有据','年代未定','宅在寺先','仅存名号']
 const title={photo:'复原图',diagram:'院落斜望',flat:'俯视图',plan:'遗址平面',map:'文献平面',city:'全城鸟瞰',compare:'局部对照',full:'两版全幅',wide:'全城新旧'}
 let page='record',cur=records[0],mode='photo',previous='',only=false,ratio=30,visible=records
 function link(id,section='record'){return '#'+(section==='record'?'':section+'/')+id}
 function related(ids,target='record'){return ids.map(id=>'<a href="'+link(id,target)+'" '+(cur.id===id?'aria-current="location"':'')+'>'+esc(byId[id].name)+'</a>').join('')}
 function button(m){return '<button data-mode="'+m+'" aria-pressed="'+(m===mode)+'">'+title[m]+'</button>'}
 function direct(view){return offline?.files[view]||offline?.images[view]||view}
 function artLink(view,text){return '<a href="'+direct(view)+'" download="'+view.split('/').pop()+'">'+text+' ↓</a>'}
 function crop(src,box,w=3344,h=1882){
   return '<svg role="img" aria-label="'+esc(cur.name)+' · 画面局部" viewBox="'+box.join(' ')+'" xmlns="http://www.w3.org/2000/svg"><image width="'+w+'" height="'+h+'" href="'+media(src)+'"/></svg>'
 }
 function setMode(value){
   mode=value
   const group=cur.photo||cur.near
   const names=page==='record'?[...(group?['photo']:[]),'diagram','flat',...(cur.id==='T01'?['plan']:[])]:page==='map'?['map','city']:['compare','full','wide']
   if(!names.includes(mode))mode=names[0]
   $('#views').innerHTML=names.map(button).join('')
   stage.className=mode==='flat'?'diagram':mode
   under.innerHTML=''
   if(mode==='photo'){
     stage.innerHTML=cur.photo?'<img src="'+media(cur.photo)+'" alt="'+esc(cur.name+' · '+cur.focus)+'">':crop('Luoyang-R41.jpg',cur.near)
     caption.textContent=(cur.photo?'单寺艺术推绘':'洛水北望局部 · 近景构图示意')+'　'+cur.focus+'。形制与尺度请结合出处阅读。'
     if(cur.photo)under.innerHTML=artLink(cur.photo,'保存图画')
     if(cur.near)under.innerHTML+='<a href="#compare/'+cur.id+'">与 R40 对照 →</a>'
   }else if(['diagram','flat'].includes(mode)){
     const groupOnly=['里名','山麓','关口','存名'].includes(cur.style)&&cur.id!=='T71'
     const d=compound(cur,{flat:mode==='flat',only:only&&!!cur.parts})
     const label=groupOnly?(cur.period===3?'仅存名号 · 不绘寺院':cur.style==='里名'?'里坊环境参考 · 不分配寺址':'山地范围示意 · 不分配寺址'):cur.period===2?'宅第示意 · 改寺以前':cur.period===1?'年代未定 · 仅供比较':(!cur.parts?'同类院落参照':'关系推绘 · 无共同尺标')
     stage.innerHTML=d.svg+'<span class="stamp sub">'+label+'</span>'
     under.innerHTML=(cur.parts?'<label><input id="solo" type="checkbox" '+(only?'checked':'')+'>淡化推绘构件</label>':'')+'<button id="saveDrawing">保存 SVG ↓</button>'
     caption.textContent=groupOnly?'当前只展示区域环境类型。原文没有提供足以绘出这处盛时寺院平面的信息。':cur.parts?'淡化后仅突出有记载或遗存依据的构件类别。位置、数量、外形仍为示意，各图不能直接比较大小。':'此图只展示可能的空间组织，原文缺少可据以复原本寺院形的构件信息。'
     const solo=$('#solo')
     if(solo)solo.onchange=()=>{only=solo.checked;setMode(mode);$('#solo').focus({preventScroll:true})}
     $('#saveDrawing').onclick=()=>{
       const note='<rect width="760" height="560" fill="#f6f2e6"/><text x="22" y="26" fill="#204438" font-size="15" font-family="sans-serif">'+esc(cur.name)+'　'+label+'</text><text x="22" y="550" fill="#674330" font-size="13">北魏洛阳　R41　'+cur.id+'　'+cur.phase+'　·　各图独立取景，构件位置及尺寸推绘</text>'
       const url=URL.createObjectURL(new Blob([d.svg.replace('>'+d.art,'>'+note+d.art)],{type:'image/svg+xml'}))
       let a=document.createElement('a');a.download=cur.id+'-'+mode+'.svg';a.href=url;a.click();setTimeout(()=>URL.revokeObjectURL(url),5000)
     }
   }else if(mode==='plan'){
     stage.innerHTML=sitePlan
     under.innerHTML='<label><input type="checkbox" id="zone" checked>显示僧房推绘区</label>'+artLink('yongning.svg','遗址平面 SVG')
     $('#zone').onchange=e=>$('#inferred').style.display=e.target.checked?'':'none'
     caption.textContent='深绿为基址和墙线，橙色为用途推定，斜纹为推绘区。按发掘平面重刊图等比转绘，中心距为图尺读数。'
   }else if(mode==='map'||mode==='city'){
     if(mode==='map'){
       stage.innerHTML=plan
       const node=stage.querySelector('[data-link="'+cur.id+'"]')
       if(node)node.setAttribute('aria-current','location')
       under.innerHTML=artLink('distribution.svg','分布图 SVG')+'<a href="#directory">查阅其余记录 ↓</a>'
       caption.textContent='点寺名可进入单寺图。底图取自 R33.9，沿用图源和方位候选，线条中断处保留原缺口。寺名标签不是建筑边界。'
     }else{
       stage.innerHTML='<img width="3360" height="1890" alt="全城鸟瞰的寺院复原" src="'+media('city.webp')+'">'+(cur.frame?'<i class="ring" style="left:'+cur.frame[0]/33.6+'%;top:'+cur.frame[1]/18.9+'%"></i>':'')
       under.innerHTML=artLink('city.webp','全城鸟瞰')+'<button id="rings">标出十八处</button>'
       $('#rings').onclick=e=>{
         const marks=$$('.marker')
         if(marks.length){marks.forEach(m=>m.remove());e.target.textContent='标出十八处';return}
         for(const s of located){
           let a=document.createElement('a');a.className='marker';a.href=link(s.id);a.title=s.name;a.textContent=s.id.substring(1);a.setAttribute('aria-label',s.name)
           a.style.left=s.frame[0]/33.6+'%';a.style.top=s.frame[1]/18.9+'%'
           stage.append(a)
         }
         e.target.textContent='隐藏编号'
       }
       caption.textContent='鸟瞰以全城图为底。标记指向画面中的院落，不是考古坐标。放大后可辨院墙、屋顶、塔院和林池。'
     }
   }else{
     stage.className='compare'
     const wide=mode==='wide'
     const bounds=wide?[0,0,3360,1890]:mode==='full'?[0,0,3344,1882]:cur.near
     const size=wide?[3360,1890]:[3344,1882]
     stage.innerHTML=crop(wide?'city.webp':'Luoyang-R41.jpg',bounds,...size)+crop(wide?'../crossings-r39/full.webp':'../river-r40/Luoyang-R40.jpg',bounds,...size)+
       '<span class="stamp old">'+(wide?'R39':'R40')+'</span><span class="stamp new">R41</span><span class="bar"></span><input class="scrub" type="range" min="0" max="100" value="'+ratio+'" aria-label="左侧旧图所占比例">'
     under.innerHTML='<button data-ratio="100">只看旧图</button><button data-ratio="50">左右对照</button><button data-ratio="0">只看新图</button>'+artLink(wide?'city.webp':'Luoyang-R41.jpg','保存新图')
     function split(v){
       ratio=Number(v)
       $('.scrub').value=ratio
       stage.style.setProperty('--ratio',ratio+'%')
       $('.old').hidden=ratio<18;$('.new').hidden=ratio>82;$('.bar').hidden=[0,100].includes(ratio)
       $$('[data-ratio]').forEach(b=>b.setAttribute('aria-pressed',Number(b.dataset.ratio)===(ratio===0||ratio===100?ratio:50)))
     }
     under.querySelectorAll('button').forEach(b=>b.onclick=()=>split(b.dataset.ratio))
     $('.scrub').oninput=e=>split(e.target.value)
     split(ratio)
     caption.textContent='拖动分界线，或轻触按钮切换。'+(wide?'高处鸟瞰采用同一画幅，仅调整寺院周边。':'左边是 R40，右边是 R41。两图沿用洛水南岸的视角。')
   }
   $('#views').querySelectorAll('button').forEach(b=>b.onclick=()=>{setMode(b.dataset.mode);$('#views [aria-pressed="true"]').focus({preventScroll:true})})
 }
 function draw(){
   const [a,b]=location.hash.slice(1).split('/')
   if(a==='directory'){if($('#directory').hidden)return;$('#directory').scrollIntoView();return}
   if(work.classList.contains('expanded'))enlarge(false)
   previous=page
   page=['map','compare','sources'].includes(a)?a:'record'
   cur=byId[page==='record'?a:b]||records[0]
   if(page==='compare'&&!cur.near)cur=records[0]
   $$('#nav a').forEach(el=>{
     const tab=el.dataset.page
     el.href=link(tab==='compare'&&!cur.near?'T01':cur.id,tab)
     if(tab===page)el.setAttribute('aria-current','page')
     else el.removeAttribute('aria-current')
   })
   document.title=(page==='sources'?'考古与文献':cur.name)+' · 洛阳佛寺'
   $('#show').hidden=page==='sources'
   $('#sources').hidden=page!=='sources'
   if(page!=='sources'){
     $('#meta').textContent=cur.id+'　/　'+cur.region+'　/　'+cur.kind
     $('#name').textContent=cur.name
     const pos=cur.xy?cur.role:cur.period===0?'位置未定':'不入盛时寺图'
     const tower=cur.tower==='0'?'':cur.tower.startsWith('工')?cur.tower[1]+' 层塔工程':cur.tower+' 层塔'+(cur.period?'记载':'')
     $('#chips').innerHTML=[phases[cur.period],pos,tower].filter(Boolean).map(t=>'<span>'+esc(t)+'</span>').join('')
     $('#lead').textContent=cur.focus
     $('#fact').textContent=cur.fact
     $('#drawing').textContent=cur.choice
     $('#evidence').open=false
     $('#citation').innerHTML='<p>'+esc(cur.phaseText)+'</p><p>《洛阳伽蓝记》卷'+('一二三四五'[cur.juan-1])+'　'+esc(cur.ref)+'</p><a href="'+esc(cur.url)+'" target="_blank" rel="noopener">目录底本 ↗</a><a href="https://tripitaka2.zensoul.org/B/B0078/'+cur.juan+'" target="_blank" rel="noopener">校注本对读 ↗</a><a href="'+link(cur.id,'sources')+'">研究依据</a>'
     $('#related').innerHTML='<span>参读</span>'+related(cur.see)
     let pool=page==='compare'?street:page==='map'?located:visible.includes(cur)?visible:records
     if(pool.length===1)pool=records
     let idx=pool.indexOf(cur)
     const neighbor=n=>pool[(idx+n+pool.length)%pool.length]
     $('#prev').href=link(neighbor(-1).id,page);$('#next').href=link(neighbor(1).id,page)
     $('#prev').textContent='‹　'+neighbor(-1).name;$('#next').textContent=neighbor(1).name+'　›'
     const explain=$('#explain')
     if(page==='compare')explain.innerHTML='<div class="links">'+related(street.map(s=>s.id),'compare')+'</div><a href="#'+cur.id+'">返回单寺图 →</a>'
     else if(page==='map'){
       explain.innerHTML='<p>'+(cur.xy?'盛时图标出 18 处。'+(cur.id==='T01'?'本寺有遗址图源。':'本寺取方位候选。'):'此条不在图上定点。')+'</p><a href="#'+cur.id+'">查看单寺图 →</a><details><summary>图中十八处</summary><div class="links">'+related(located.map(s=>s.id),'map')+'</div></details>'
     }else explain.innerHTML=cur.xy?'<a href="'+link(cur.id,'map')+'">在全城分布图中查看 →</a>':cur.period===2?'盛时以 '+esc(cur.display)+' 读图。':cur.period===0?'本条只在目录和单寺说明中出现，不指定全城落点。':''
     only=false
     setMode(previous===page&&page==='map'?mode:page==='map'?'map':page==='compare'?'compare':cur.photo||cur.near?'photo':'diagram')
   }
   filter()
   document.documentElement.dataset.record=cur.id
   document.documentElement.dataset.page=page
   window.scrollTo(0,0)
 }
 function filter(){
   const value=k=>$('#'+k).value
   const term=value('search').trim().toLowerCase()
   visible=records.filter(s=>(value('phase')===''||String(s.period)===value('phase'))&&(!value('region')||s.region===value('region'))&&(!value('kind')||s.kind===value('kind'))&&[s.name,s.id,s.key,s.display,s.region,s.focus,s.fact,s.choice].join(' ').toLowerCase().includes(term))
   $('#rows').innerHTML=visible.map(s=>'<a href="#'+s.id+'" '+(s.id===cur.id?'aria-current="location"':'')+'><span>'+s.id+'</span><b>'+esc(s.name)+'</b><small>'+(s.period?phases[s.period]:s.xy?s.role:'盛时 · 无定点')+'</small></a>').join('')
   $('#count').textContent=visible.length?'显示 '+visible.length+' / 86 条，'+visible.filter(s=>s.xy).length+' 条可在盛时分布图中查看。':'没有符合条件的记录。请换一个词或重置筛选。'
 }
 for(let key of ['region','kind'])for(const s of new Set(records.map(t=>t[key])))$('#'+key).add(new Option(s,s))
 $$('.filters input,.filters select').forEach(el=>el.oninput=filter)
 $('#clear').onclick=()=>{$$('.filters input,.filters select').forEach(el=>el.value='');filter()}
 $('#books').innerHTML=Array.from('一二三四五').map((n,i)=>'<a target="_blank" rel="noopener" href="https://tripitaka2.zensoul.org/B/B0078/'+(i+1)+'">卷'+n+' ↗</a>').join('　')
 function enlarge(v){
   work.classList.toggle('expanded',v);document.body.classList.toggle('enlarged',v)
   $('#expand').textContent=v?'收起':'放大'
   $('#expand').setAttribute('aria-expanded',v)
   if(v){work.scrollLeft=Math.max(0,(work.scrollWidth-work.clientWidth)/2);work.focus({preventScroll:true})}
   else $('#expand').focus({preventScroll:true})
 }
 $('#expand').onclick=()=>enlarge(!work.classList.contains('expanded'))
 window.addEventListener('keydown',e=>{if(e.key==='Escape'&&work.classList.contains('expanded'))enlarge(false)})
 window.addEventListener('hashchange',draw)
 document.addEventListener('click',e=>{
   const ref=e.target.closest('a')?.getAttribute('href')
   if(ref&&ref===location.hash){e.preventDefault();draw()}
 })
 $('#status').hidden=true
 $('#directory').hidden=false
 if(location.hash==='#directory'){history.replaceState(null,'','#T01');draw();$('#directory').scrollIntoView()}
 else draw()
 if('scrollRestoration' in history)history.scrollRestoration='manual'
 }catch(error){
  $('#status').hidden=false
  $('#status').textContent='图册未能载入。请刷新页面，或从正式站重新打开。'
  throw error
 }
})()
