'use strict';
(() => {
 const $=id=>document.getElementById(id),G=Guide38,D={...frame37,master:G.master};
 const tours=G.tour,zones=G.zones,scenes=[...scenes37,...zones,...tours];
 const groupOf=id=>tours.find(p=>p[0]===id),areaOf=id=>zones.find(p=>p[0]===id);
 const refs=G.reviews,entries=G.entries,book=$('book'),panel=$('content'),plane=$('plane');
 let currentPlace='',planeKey='',fromStop='',filter='',query='';
 const map=$('map'),ctx=map.getContext('2d'),stage=$('stage'),controls=Object.entries(D.controls);
 const [W,H]=D.size,cache=new Map(),pins=[],pressed=new Map();
 const num=n=>String(n).padStart(2,'0'),clamp=(v,a,b)=>Math.min(b,Math.max(a,v));
 const prev='../panorama-r37/',local=location.protocol==='file:';
 let cw=0,ch=0,dpr=1,base,s,x,y,dx,dy,active=0,evidence=false,compare=false,nine=false,
   needed,failed,frameToken=0,selection='',lastTap,custom=false;
 const view=(id,on)=>$(id).setAttribute('aria-pressed',String(on));
 function update(){ if(!frameToken)frameToken=requestAnimationFrame(paint) }
 const sx=X=>dx+X*s, sy=Y=>dy+Y*s;
 const visible=(X,Y,w,h)=>sx(X)<cw&&sy(Y)<ch&&sx(X+w)>0&&sy(Y+h)>0;
 function bounded(){
   s=clamp(s,base,5.5);
   let rx=Math.min(cw/s,W)/2,ry=Math.min(ch/s,H)/2;
   x=clamp(x,rx,W-rx);y=clamp(y,ry,H-ry);dx=cw/2-x*s;dy=ch/2-y*s
 }
 function part(key,X,Y,w,h){
   if(!visible(X,Y,w,h))return;
   let img=cache.get(key);
   if(!img){
     img=new Image();img.onload=img.onerror=update;img.src=key;
   }else cache.delete(key);
   cache.set(key,img);needed.add(key);
   if(img.complete&&img.naturalWidth){
     // Shared physical pixel boundaries avoid gaps under fractional DPR.
     const L=Math.round(sx(X)*dpr)/dpr,T=Math.round(sy(Y)*dpr)/dpr;
     ctx.drawImage(img,L,T,Math.round(sx(X+w)*dpr)/dpr-L,Math.round(sy(Y+h)*dpr)/dpr-T)
   }else if(img.complete)failed++;
 }
 function layer(old){
   part((old?prev:'')+(cw<620?'pocket.webp':'full.webp'),0,0,W,H);
   if(s*dpr>.125)part(prev+'overview.webp',0,0,W,H);
   if(s*dpr>.238){
     for(let j=0;j<90;j++)part(prev+'map/'+num(j)+'.jpg',j%10*1536,Math.floor(j/10)*960,1536,960);
   }
   if(!old&&s*dpr>.125){
     for(const [j,[r,n]] of Object.entries(G.cuts))
       part('cuts/'+j+'.jpg',j%10*1536,Math.floor(j/10)*960+16*r,1536,16*n)
   }
   if(s*dpr>.84){
     for(let j=0;j<12;j++)part(prev+'axis/'+num(j)+'.webp',6830+j%3*550,2440+Math.floor(j/3)*550,550,550)
   }
 }
 function tag(x0,y0,text,color){
   ctx.font='600 12px sans-serif';let width=ctx.measureText(text).width+13;
   let X=clamp(x0,3,cw-width-4),Y=clamp(y0,3,ch-23);
   ctx.fillStyle=color;ctx.fillRect(X,Y,width,21);ctx.fillStyle='#fffbea';ctx.fillText(text,X+6,Y+15)
 }
 function lines(){
   ctx.fillStyle='rgba(243,236,215,.30)';ctx.fillRect(dx,dy,W*s,H*s);
   for(const [id,type,p] of D.lines){
     if(!p.length)continue;
     let dashed=type==='candidate'||type==='water'&&!id.startsWith('YN11')||id.includes('underground');
     ctx.beginPath();for(const [u,v]of p)ctx.lineTo(sx(u),sy(v));
     ctx.setLineDash(dashed?[6,5]:[]);
     ctx.strokeStyle='#fffdf0ce';ctx.lineWidth=3.9;ctx.stroke();
     ctx.strokeStyle=({road:'#aa5a09',candidate:'#b17b25',water:'#156995',wall:'#165843'})[type];ctx.lineWidth=1.8;ctx.stroke()
   }
   ctx.setLineDash([]);
   const records=[...controls.map(([id,v])=>[id,[v.pixel],v.name,false]),...D.gaps.map(g=>[g.id,g.ends,g.id,true])];
   let taken=[];
   for(let [id,pts,name,gap]of records.sort((a,b)=>Number(a[0]===selection)-Number(b[0]===selection))){
     let selected=id===selection,color=gap?'#96204b':'#144939';
     for(let [u,v] of pts) {
       let X=sx(u),Y=sy(v);if(X<-15||Y<-15||X>cw+15||Y>ch+15)continue;
       ctx.beginPath();ctx.arc(X,Y,selected?8:s<.15?3.4:5,0,2*Math.PI);
       ctx.fillStyle=gap?'#ffede4aa':'#fff7dc'; ctx.fill();ctx.lineWidth=4;ctx.strokeStyle='#fff6dc';ctx.stroke();ctx.lineWidth=2;ctx.strokeStyle=color;ctx.stroke();
       pins.push([X,Y,id]);
       if(pts[0][0]===u&&(selected||s>.35&&!taken.some(([a,b])=>Math.abs(X-a)<114&&Math.abs(Y-b)<28))){
         tag(X+10,Y-23,name,color);taken.push([X,Y])
       }
     }
   }
 }
 function eaves(){
   for(let i=0;i<D.eaves.length;i++){
     const [u,v]=D.eaves[i],X=sx(6830+u/2.4),Y=sy(2440+v/2.4);
     if(Y<-15||Y>ch+15)continue;
     const dist=clamp(s*48,40,150),q=i%2===0?1:-1;
     ctx.beginPath();ctx.moveTo(X,Y);ctx.lineTo(X+q*dist,Y);
     ctx.lineWidth=1.6;ctx.strokeStyle='#fff5ce';ctx.stroke();
     tag(X+q*(dist+9)-10,Y-10,String(i+1),'#902e20')
   }
 }
 function paint(){
   frameToken=0;bounded();needed=new Set();failed=0;pins.length=0;
   document.body.classList.toggle('browse',active===0&&!selection&&!evidence&&!custom);
   ctx.setTransform(dpr,0,0,dpr,0,0);ctx.clearRect(0,0,cw,ch);ctx.imageSmoothingQuality='high';
   layer(false);
   if(compare){
     ctx.save();ctx.beginPath();ctx.rect(0,0,cw*$('slider').value/100,ch);ctx.clip();layer(true);ctx.restore()
   }
   if(evidence)lines();
   if(nine)eaves();
   let pending=0;
   for(let [k,img]of cache){
     if(!needed.has(k)&&cache.size>(cw<600?17:32)){cache.delete(k);img.onload=img.onerror=null;continue}
     if(needed.has(k)&&!img.complete)pending++;
   }
   stage.dataset.ready=failed?'error':pending?'loading':'yes';
   stage.dataset.detail=[...needed].some(k=>k.startsWith(prev+'axis/'))?'axis':s*dpr>.238?'map':'overview';
   stage.dataset.view=[x,y,s].join(',');
   $('level').textContent=+(s/base).toFixed(1)+'×';
   $('loading').textContent=failed?'部分图块缺失，请重新载入':pending?'载入细节…':stage.dataset.detail==='axis'?'中轴细绘':s*dpr>.238?'原幅':'全景';
 }
 function textFor(title,body,index){
   $('name').textContent=title;$('story').textContent=body;$('story').scrollTop=0;$('num').textContent=index
 }
 function sceneLocation(){
   let id=currentPlace?'place-'+currentPlace:selection||scenes[active][0];
   let params=new URLSearchParams();
   if(custom)params.set('v',[Math.round(x),Math.round(y),+(s/base).toFixed(4)].join(','));
   if(fromStop)params.set('via',fromStop);
   if(evidence&&!selection)params.set('ref','1');
   if(compare)params.set('left',$('slider').value);
   if(nine)params.set('eaves','9');
   return '#'+id+(params.size?'?'+params:'')
 }
 function sync(){bounded();const hash=sceneLocation();if(location.hash!==hash)history.replaceState(null,'',hash);update()}
 function mark(){
   const current=$('rail').children[active];
   for(const el of $('rail').children)el.removeAttribute('aria-current');
   if(!selection&&!currentPlace){current.setAttribute('aria-current','true');current.scrollIntoView({inline:'nearest',block:'nearest'})}
   $('count').hidden=!!selection||!['pagoda','tour5'].includes(scenes[active][0]);
   $('proof').hidden=!evidence;$('wipe').hidden=!compare;$('focus').value=selection;
   view('evidence',evidence);view('compare',compare);view('count',nine);
   actions();
   $('divider').style.left=$('slider').value+'%';
 }
 function position(){
   if(currentPlace){
     const [name,area,kind,when,role,,rule,,,,,point]=entries[currentPlace];
     [x,y]=point;s=Math.min(cw/2390,ch/1550);
     textFor(name,area+' · '+when+'。'+(role==='方位候选'?'取原图题签附近宽景，建筑不落点。':'按所录图段看方位，图中未延伸缺失线段。')+rule,role==='方位候选'?'候':'段')
   }else if(selection){
     let p=D.controls[selection],g=D.gaps.find(d=>d.id===selection);
     if(g){
       const [[a,b],[c,d]]=g.ends;x=(a+c)/2;y=(b+d)/2;
       s=Math.min(cw/(Math.abs(a-c)+455),ch/(Math.abs(b-d)+401));
       textFor(g.name,g.source_ids.join(' · ')+'　'+refs[g.id].decision,g.id)
     }else{
       [x,y]=p.pixel;s=Math.min(cw/740,ch/572);
       textFor(p.name,p.reason,p.grade)
     }
   }else{
     let [,title,X,Y,w,h,story]=scenes[active];x=X;y=Y;s=Math.min(cw/w,ch/h);
     textFor(title,story,groupOf(scenes[active][0])?num(active-23):areaOf(scenes[active][0])?['西','东','北','南'][active-20]:num(active+1))
   }
   if(nine){x=7160;y=4210;s=Math.min(cw/290,ch/350)}
   mark();bounded();update()
 }
 function reset(id,save=true){
   currentPlace='';
   if(id.startsWith('place-')&&Object.hasOwn(entries,id.slice(6))&&entries[id.slice(6)][11])currentPlace=id.slice(6);
   if(!selection&&!currentPlace&&groupOf(scenes[active][0])&&save&&id!==scenes[active][0])fromStop=scenes[active][0];
   if(groupOf(id)||areaOf(id)||id==='city')fromStop='';
   let index=scenes.findIndex(p=>p[0]===id);
   selection=Object.hasOwn(D.controls,id)||D.gaps.some(g=>g.id===id)?id:'';
   if(selection)evidence=true;
   else{active=Math.max(0,index);if(save){evidence=false;compare=false}}
   custom=false;nine=false;position();
   if(save)sync()
 }
 function restore(){
   let [id,q]=location.hash.slice(1).split('?'),pars=new URLSearchParams(q);
   compare=pars.has('left');evidence=pars.has('ref');
   $('slider').value=compare?clamp(+pars.get('left'),0,100):50;
   reset(id||'city',false);
   fromStop=groupOf(pars.get('via'))?pars.get('via'):'';mark();
   if(id==='catalog')catalogue();
   if(id==='zones')districts();
   if(id==='gaps')gaps();
   if(id==='tour1')groups();
   if(id.startsWith('record-'))record(id.slice(7));
   if(pars.has('eaves')&&['pagoda','tour5'].includes(id)){nine=true;position()}
   const pos=(pars.get('v')||'').split(',').map(Number);
   if(pos.length===3&&pos.every(Number.isFinite)&&pos[2]>0){
     x=pos[0];y=pos[1];s=base*pos[2];custom=true;bounded();update()
   }
 }
 function resize(){
   const z=base?s/base:1;
   cw=stage.clientWidth;ch=stage.clientHeight;dpr=Math.min(2,window.devicePixelRatio||1);
   map.width=Math.round(cw*dpr);map.height=Math.round(ch*dpr);
   base=Math.min(cw/W,ch/H);
   if(custom){s=base*z;update()}else position()
 }
 function zoom(r,u=cw/2,v=ch/2){
   let ss=clamp(s*r,base,5.5);
   x+=(u-cw/2)*(1/s-1/ss);y+=(v-ch/2)*(1/s-1/ss);s=ss;custom=true;sync()
 }
 function step(n){
   let at=groupOf(fromStop)||groupOf(scenes[active][0]);
   if(at){go(tours[tours.indexOf(at)+n]?.[0]||'city');return}
   if(refs[selection]){const keys=Object.keys(refs);go(keys[(keys.indexOf(selection)+n+24)%24]);return}
   go(scenes[(active+n+scenes.length)%scenes.length][0])
 }
 function fullscreen(){document.body.classList.toggle('large');$('exit').hidden=!document.body.classList.contains('large');resize()}
 function toggleref(){
   evidence=!evidence;
   if(!evidence&&selection){selection='';const p=scenes[active];textFor(p[1],p[6],num(active+1));custom=true}
   mark();sync()
 }
 for(let [i,[id,title]]of scenes.entries()){
   const a=document.createElement('a');a.href='#'+id;a.textContent=title;
   a.style.backgroundImage='linear-gradient(0deg,#0d1816e6,transparent 80%),url('+prev+'thumb/'+num(scenes[i][9]??i)+'.webp)';
   a.onclick=e=>{if(!e.metaKey&&!e.ctrlKey){e.preventDefault();go(id)}};$('rail').appendChild(a)
 }
 for(let [section,rows] of [['地面参照',controls.map(([k,p])=>[k,p.grade+' · '+p.name])],['保留断口',D.gaps.map(g=>[g.id,g.id+' · '+g.name])]]){
   let group=document.createElement('optgroup');group.label=section;
   rows.forEach(([k,title])=>group.append(new Option(title,k)));$('focus').appendChild(group)
 }
 $('focus').onchange=()=>{if($('focus').value)reset($('focus').value);else reset(scenes[active][0])}
 $('plus').onclick=()=>zoom(1.65);$('minus').onclick=()=>zoom(1/1.65);
 $('fit').onclick=()=>reset('city');$('prev').onclick=()=>step(-1);$('next').onclick=()=>step(1);
 $('evidence').onclick=toggleref;
 $('count').onclick=()=>{nine=!nine;custom=false;if(nine){evidence=false;compare=false}position();sync()}
 $('compare').onclick=()=>{compare=!compare;mark();sync()};
 $('expand').onclick=$('exit').onclick=fullscreen;
 $('slider').oninput=()=>{$('divider').style.left=$('slider').value+'%';sync()}
 $('info').onclick=()=>$('sheet').showModal();
 $('sheet').onclick=e=>{if(e.target===$('sheet')&&!e.target.closest('form')){
   let r=$('sheet').getBoundingClientRect();if(e.clientX<r.left||e.clientX>r.right||e.clientY<r.top||e.clientY>r.bottom)$('sheet').close()
 }};
 $('link').onclick=async()=>{const url=location.href.split('#')[0]+sceneLocation();try{await navigator.clipboard.writeText(url);$('fileState').textContent='当前视角的链接已复制。'}catch{$('fileState').textContent=url}};
 $('save').onclick=async()=>{
   const btn=$('save'),state=$('fileState');btn.disabled=true;
   try{
     let blob;
     if(local){
       const a=document.createElement('a');a.href='city.jpg';a.download='盛时洛阳_R38.jpg';a.click();state.textContent='离线版原图保存在本卷目录的 city.jpg。';return
     }
     let i=0,ready=0;const files=new Array(90);state.textContent='读取分幅…';
     await Promise.all(Array.from({length:5},async()=>{
       while(i<90){
         const k=i++,res=await fetch(prev+'map/'+num(k)+'.jpg');
         if(!res.ok)throw Error('缺少第 '+(k+1)+' 幅');
         files[k]=new Uint8Array(await res.arrayBuffer());
         if(G.cuts[k]){
           let [r,n]=G.cuts[k],patch=await fetch('cuts/'+k+'.jpg');
           if(!patch.ok)throw Error('缺少精绘图块 '+k);
           const block=Strips.split(files[k],1536,960),delta=Strips.split(new Uint8Array(await patch.arrayBuffer()),1536,n*16);
           block.parts.splice(r,n,...delta.parts);
           files[k]=Strips.pack(block,block.parts,1536,960)
         }
         state.textContent='合成全城原图　'+(++ready)+' / 90'
       }
     }));
     const data=Strips.city(files);
     const hash=Array.from(new Uint8Array(await crypto.subtle.digest('SHA-256',data)),n=>n.toString(16).padStart(2,'0')).join('');
     if(hash!==D.master.sha256||data.length!==D.master.bytes)throw Error('画幅校验未通过');
     blob=new Blob([data],{type:'image/jpeg'});
     const a=document.createElement('a');a.href=URL.createObjectURL(blob);a.download='盛时洛阳_R38.jpg';
     document.body.append(a);a.click();a.remove();setTimeout(()=>URL.revokeObjectURL(a.href),60000);
     state.textContent='原图已校验。请在浏览器的下载列表中查看。'
   }catch(e){state.textContent='下载中断，请重试。'+e.message}finally{btn.disabled=false}
 };
 const at=e=>{const r=map.getBoundingClientRect();return [e.clientX-r.left,e.clientY-r.top]};
 map.addEventListener('wheel',e=>{e.preventDefault();zoom(Math.exp(-clamp(e.deltaY,-180,180)*.0028),...at(e))},{passive:false});
 map.onpointerdown=e=>{
   if(e.button!==0)return;map.setPointerCapture(e.pointerId);
   let [a,b]=at(e);pressed.set(e.pointerId,{a,b,start:[a,b],drag:false,split:compare&&Math.abs(a-cw*$('slider').value/100)<22});
   if(pressed.size>1)for(let p of pressed.values()){p.drag=true;p.split=false}
 };
 map.onpointermove=e=>{
   let p=pressed.get(e.pointerId);if(!p)return;
   let [a,b]=at(e),u=a-p.a,v=b-p.b;
   if(Math.hypot(a-p.start[0],b-p.start[1])>=3)p.drag=true;
   if(p.split){$('slider').value=100*a/cw;$('slider').oninput()}
   else if(pressed.size===1&&p.drag){x-=u/s;y-=v/s;custom=true;bounded();update()}
   else if(pressed.size===2){
     const q=[...pressed.values()].find(r=>r!==p);
     const ss=clamp(s*Math.hypot(a-q.a,b-q.b)/Math.max(1,Math.hypot(p.a-q.a,p.b-q.b)),base,5.5);
     x+=(p.a+q.a-cw)/(2*s)-(a+q.a-cw)/(2*ss);y+=(p.b+q.b-ch)/(2*s)-(b+q.b-ch)/(2*ss);
     s=ss;custom=true;bounded();update()
   }
   p.a=a;p.b=b
 };
 map.onpointerup=e=>{
   let p=pressed.get(e.pointerId);pressed.delete(e.pointerId);if(!p)return;
   if(!p.drag&&!p.split){
     const pin=pins.find(([a,b])=>Math.hypot(p.a-a,p.b-b)<11);
     if(pin){reset(pin[2]);return}
     const t=performance.now();if(lastTap&&t-lastTap.t<360&&Math.hypot(p.a-lastTap.a,p.b-lastTap.b)<27){zoom(2,p.a,p.b);lastTap=null}else lastTap={t,a:p.a,b:p.b}
   }
   sync()
 };
 map.onpointercancel=map.onlostpointercapture=e=>pressed.delete(e.pointerId);
 window.addEventListener('keydown',e=>{
   if(book.open||plane.open||$('sheet').open||['INPUT','SELECT','TEXTAREA'].includes(e.target.tagName)||e.altKey||e.metaKey||e.ctrlKey)return;
   if(e.key==='Escape'&&!$('exit').hidden)fullscreen();
   else if(e.key==='0')reset('city');
   else if(['+','='].includes(e.key))zoom(1.5);
   else if(e.key==='-')zoom(1/1.5);
   else if(e.key.startsWith('Arrow')){
      x+=({'ArrowLeft':-1,'ArrowRight':1}[e.key]||0)*cw*.15/s;y+=({'ArrowUp':-1,'ArrowDown':1}[e.key]||0)*ch*.15/s;custom=true;sync()
   }else return;e.preventDefault()
 });
 // The plan has its own ground coordinates. Never invert a screen pixel to create a location.
 const alt={'R01-P02/2':'R01-P02','bridge-N':'D15','bridge-S':'D16','xuan-corridor':'D14',
   'P-HALL-001':'geo-taiji-hall-reference','P-HALL-002':'geo-taiji-hall-reference'};
 const planScene={city:'',axis:'R01-P02',hall:'geo-taiji-hall-reference',gate:'ic_changhe_palace',pagoda:'ic_yongning',
  yaoguang:'ic_yaoguang',jingming:'v3_jingming',avenue:'R01-P02',east:'',workshop:'market_small',shops:'w_dashi',market:'w_dashi',
  wall:'gate_xiyang',eastgate:'gate_dongyang',bridge:'bridge_yong',river:'bridge_yong',boats:'bridge_yong',mang:'ic_jinyong'};
 const keyOf=()=>currentPlace||alt[selection]||selection||scenes[active][7]||planScene[scenes[active][0]]||'';
 const records=Object.entries(entries),ids=Object.keys(refs);
 const byName=k=>entries[k]?.[0]||refs[k]?.name||D.controls[k]?.name||k;
 function el(tag,txt,cls='',parent=panel){
   const n=document.createElement(tag);n.textContent=txt;if(cls)n.className=cls;parent.append(n);return n
 }
 function btn(label,fn,parent=panel,cls='chip'){
   let node=el('button',label,cls,parent);node.onclick=fn;return node
 }
 function link(title,url,parent=panel){
   if(!url||!/^https?:\/\//.test(url))return;
   let a=el('a',title+' ↗','src',parent);a.href=url;a.target='_blank';a.rel='noopener';return a
 }
 function openBook(title,wide=false){
   $('bookTitle').textContent=title;panel.replaceChildren();book.classList.toggle('wide',wide);
   if(!book.open)book.showModal();book.scrollTop=0;panel.scrollTop=0
 }
 function closeBook(){book.close();sync()}
 function go(id,wipe=false){
   if(book.open)book.close();if(plane.open)plane.close();
   if(refs[id]||D.controls[id])compare=false;
   reset(id);
   if(wipe){compare=true;$('slider').value=50;mark();sync()}
   if(id==='tour1')groups()
 }
 function actions(){
   let bar=$('actions'),id=scenes[active][0],at=groupOf(id),z=areaOf(id);
   bar.replaceChildren();bar.scrollLeft=0;
   const add=(t,f)=>btn(t,f,bar,'action');
   if(selection||currentPlace){
     add(refs[selection]?'断口校读':'查看出处',()=>record(currentPlace||selection));
     if(fromStop)add('回到第 '+fromStop.slice(-1)+' 站',()=>go(fromStop));
     if(refs[selection])add('全部 24 组',gaps)
   }else if(at){
     add('第 '+id.slice(-1)+' / 8 站',itinerary);
     if(id==='tour1')add('馆里分组',groups);
     at[8].forEach(k=>add((refs[k]?k+' ':'')+byName(k).split(' · ')[0],()=>go(k)));
     if(id==='tour5')add('数九檐',()=>$('count').click());
     if(id==='tour8')add('返回全城',()=>go('city'))
   }else if(z){
     add('四区对照',districts);
     if(z===zones[0]||z===zones[1])add('东西同尺',paired);
     add('查'+byName(z[7]),()=>record(z[7]));
     if(z===zones[3])add('馆里分组',groups)
   }
   bar.hidden=!bar.childElementCount;
   for(const [k,on] of [['tour',!!(at||fromStop)],['districts',!!z],['homeview',id==='city'&&!selection&&!currentPlace]])view(k,on);
 }
 function itinerary(){
   openBook('御道八站　·　洛南至太极殿');
   for(let [i,r] of tours.entries()){
     const b=btn(num(i+1)+'　'+r[1],()=>go(r[0]),panel,'row');el('small',r[6],'',b)
   }
 }
 function groups(){
   openBook('第一站　·　洛南四馆、四里');
   el('p','北向上。顺着永桥南御道看两旁。以下只分东西，不排南北先后。原画下缘止于馆里以北。');
   let grid=el('div','','groups');
   for(const [heading,keys] of [['道西 · 四里',['li_guizheng','li_guide','li_muhua','li_muyi']],['道东 · 四馆',['guan_jinling','guan_yanran','guan_fusang','guan_yanzi']]]){
     const col=el('div','','',grid);el('h3',heading,'',col);
     for(const k of keys)btn(byName(k),()=>record(k),col)
   }
   el('p','《洛阳伽蓝记》卷三将馆与里分列道旁。图中的院落仅示洛南聚居，不对应单个馆里。');
   btn('平面看馆里',()=>showPlan('guan_jinling',true));btn('下一站 · 永桥',()=>go('tour2'));link('卷三原文',G.refs.v3[2])
 }
 function paired(){
   openBook('同一比例　·　西郭与东郭',true);
   let pair=el('div','','pair');
   for(const z of zones.slice(0,2)){
     const tile=z[8][0],[r,n]=G.cuts[tile],b=btn(z[1]+'　↗',()=>go(z[0]),pair,'plate');
     let pic=el('div','','pic',b);
     pic.style.backgroundImage='url('+prev+'map/'+tile+'.jpg)';
     let patch=el('img','','',pic);patch.alt=z[1];patch.src='cuts/'+tile+'.jpg';patch.style.top=r/60*100+'%';patch.style.height=n/60*100+'%';
     el('small',z[6],'',b)
   }
   el('p','每幅截取原画 1,536 × 960 像素。点图单独放大。');btn('四区今昔对照',districts)
 }
 function districts(){
   openBook('四区精绘　·　左 R37，右 R38',true);
   btn('西郭与东郭同尺对读',paired);el('p','点选一处，拖动分界线对照。两版共用视点与地面参照。');
   const grid=el('div','','zones');
   for(const z of zones){
     const b=btn(z[1]+'　↗',()=>go(z[0],true),grid,'row');b.dataset.zone=z[0];
     const img=el('img','','',b);img.alt='';img.src='cuts/'+z[8][0]+'.jpg';el('small',z[6],'',b)
   }
 }
 function gaps(){
   openBook('路水断口　·　五组校读');btn('检索 339 条目录',catalogue);
   const a=el('a','下载校读表 ↓','src');a.href='gaps.csv';a.download='gaps.csv';
   let title='';
   for(let k of ids){
     const row=refs[k];if(row.title!==title)el('h3',title=row.title);
     let b=btn(k+'　'+row.name,()=>record(k),panel,'row');b.dataset.gap=k;el('small',row.question,'',b)
   }
 }
 function catalogue(){
   openBook('查依据　·　全城目录');
   btn('24 组断口',gaps);btn('叠加地面参照',()=>{closeBook();if(!evidence)toggleref()});
   const key=keyOf();if(key)btn('当前 · '+byName(key),()=>record(key));
   let q=el('input','','find');q.type='search';q.placeholder='搜名称、编号、分区或类别';q.setAttribute('aria-label',q.placeholder);q.value=query;
   let f=el('select','','types');f.setAttribute('aria-label','按依据筛选');
   f.add(new Option('全部依据',''));
   for(const k of ['图源参照','方位候选','路水图段','仅录文献','分期附记'])f.add(new Option(k,k));
   f.value=filter;
   const status=el('p','','total'),results=el('div','','results');
   function show(){
     filter=f.value;query=q.value.trim();let text=query.toLowerCase();
     let matches=records.filter(([k,v])=>(!filter||v[4]===filter)&&[k,...v.slice(0,6)].join(' ').toLowerCase().includes(text));
     let other=filter||!text?[]:ids.filter(k=>(k+refs[k].name+refs[k].ids.join(' ')).toLowerCase().includes(text));
     status.textContent=matches.length+' / 339 条'+(other.length?'　·　另有 '+other.length+' 组断口':'');
     results.replaceChildren();
     for(let k of other)btn(k+'　'+refs[k].name,()=>record(k),results,'row').dataset.gap=k;
     for(let [k,v]of matches){
       let b=btn(v[0],()=>record(k),results,'row');b.dataset.item=k;el('small',[v[1],v[4],k].join('　·　'),'',b)
     }
     if(!matches.length&&!other.length)el('p','没有相符条目。可改用单个地名，或清除筛选。','',results)
   }
   q.oninput=f.onchange=show;show();
 }
 function record(k){
   if(!Object.hasOwn(refs,k)&&!Object.hasOwn(entries,k)&&!Object.hasOwn(D.controls,k)){
     if(k==='R01-P02')return record('ic_palace_avenue');
     return catalogue()
   }
   const r=refs[k],v=entries[k],c=D.controls[k];
   openBook(k+'　·　'+byName(k));
   if(r){
     el('h2',r.question);el('p',r.reading);el('p',r.decision,'callout');
     btn('鸟瞰看两端',()=>go(k));btn('平面看两端',()=>showPlan(k));btn('24 组断口',gaps);
     el('h3',r.title+'　·　'+r.status);
     for(const [i,id] of r.ids.entries()){
       const s=G.lines[id];
       el('h3',id+'　'+s.name);el('p','底图坐标　'+r.ground[i].join(' / ')+'　·　原画像素　'+r.ends[i].join(' / '),'note');
       el('p',s.source+'　'+s.locator);el('p',s.period);el('p',s.limits);link('核对来源图',s.url)
     }
     if(r.refs.length)el('h3','文献与参读');
     for(let id of r.refs){const [t,p,url]=G.refs[id];link(t+' · '+p,url)}
     el('p','底图坐标用于复核原笔，不能据此量算当时的路宽或桥长。','note')
   }else if(v){
     const [name,region,kind,period,role,ids,rule,note,time,loc,url,point,anchor]=v;
     el('h2',name);el('p',[region,kind,period].join('　·　'));el('p',role+'　'+rule,'callout');
     if(point)btn(anchor?'鸟瞰看参照':role==='路水图段'?'查看图段周边':'只看周边方位',()=>go(anchor||'place-'+k));
     else el('p',role==='方位候选'?'馆里题签在原画以外，转看平面分组。':'此条不在鸟瞰画面设点。');
     btn(point||role==='方位候选'?'查平面':'查平面目录',()=>showPlan(k));btn('返回目录',catalogue);
     if(ids)el('p','关联原笔　'+ids);
     if(time)el('p',time);
     if(note)el('p',note);
     if(loc)el('p','底本页行　'+loc,'note');
     link('阅读底本',url)
   }else{
     el('h2',c.name);el('p',c.grade+'　'+c.reason,'callout');
     if(k.includes('HALL-00'))el('p','东西堂为试排。平面转到太极殿台基参照。');
     btn('平面核对',()=>showPlan(alt[k]||k));btn('回到参照',()=>go(k));
     let row=records.find(([id,v])=>v[12]===k);if(row)btn('查文献目录',()=>record(row[0]));
     const a=el('a','查 R37 参照记录 ↓','src');a.href=prev+'register.json';a.download='register.json'
   }
   btn('全城目录',catalogue)
 }
 function showPlan(k='',south=false){
   planeKey=k;
   const frame=$('surface'),url='../plan-r339/index.html#'+(south?'view=south&':'')+(k?'id='+encodeURIComponent(k):'view=city');
   $('planeTitle').textContent=refs[k]?k+'　'+byName(k):byName(k)||'全城平面';
   frame.onload=()=>{
     try{
       let doc=frame.contentDocument;
       if(!doc)return;
       if(!doc.getElementById('compact38')){
         let style=doc.createElement('style');style.id='compact38';
         style.textContent='header,.title,.files,.help{display:none!important}main{padding:8px!important;margin:auto!important;width:97%!important}#plate svg{max-height:65vh} #card{order:-1}';
         doc.head.append(style)
       }
     }catch{}
   };
   if(frame.getAttribute('src')!==url)frame.src=url;
   else try{frame.contentWindow.location.replace(new URL(url,location.href).href)}catch{frame.src=url}
   plane.showModal()
 }
 $('return').onclick=()=>{plane.close();if(book.open)closeBook()};
 $('planeSource').onclick=()=>{
   let id=planeKey;
   try{id=new URLSearchParams($('surface').contentWindow.location.hash.slice(1)).get('id')||id}catch{}
   plane.close();
   if(id&&G.lines[id]){
     const place=records.find(([,v])=>v[5].split(" ").includes(id));if(place)return record(place[0]);
     const rr=ids.find(k=>refs[k].ids.includes(id));if(rr)return record(rr)
   }
   if(id)record(id);else catalogue()
 };
 $('closebook').onclick=closeBook;
 book.oncancel=()=>sync();
 $('plan').onclick=()=>showPlan(keyOf(),scenes[active][0]==='tour1'&&!selection);
 $('tour').onclick=itinerary;$('districts').onclick=districts;$('homeview').onclick=()=>go('city');
 $('evidenceBook').onclick=()=>{const k=keyOf();if(k)record(k);else catalogue()};


 window.addEventListener('hashchange',restore);resize();restore();new ResizeObserver(resize).observe(stage)
})();
