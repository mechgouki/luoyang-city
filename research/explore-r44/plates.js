/* All geometry is drawn in a local plane. Only the city views use the common
   east/north origin. No pixel of the painting is sampled or transformed. */
const ink='#254c47', oxide='#a0442d', clay='#af7951', jade='#628168', sand='#e8daba';
const digits=n=>Number(n.toFixed(3));
function el(tag,attrs,body='') {
  let a=Object.entries(attrs).map(([k,v])=>' '+k+'="'+v+'"').join('');
  return '<'+tag+a+'>'+body+'</'+tag+'>';
}
const defs=`<defs>
<linearGradient id="silk" x2="0" y2="1"><stop stop-color="#fbf5e6"/><stop offset="1" stop-color="#efe4cb"/></linearGradient>
<linearGradient id="tiles" x2="0" y2="1"><stop stop-color="#92a69a"/><stop offset=".48" stop-color="#627e77"/><stop offset=".52" stop-color="#1c4544"/><stop offset="1" stop-color="#476863"/></linearGradient>
<linearGradient id="red" x2="0" y2="1"><stop stop-color="#cc9462"/><stop offset=".48" stop-color="#b96d42"/><stop offset=".52" stop-color="#833e31"/><stop offset="1" stop-color="#a75638"/></linearGradient>
<linearGradient id="river" x1="0" y1="0" x2=".3" y2="1"><stop stop-color="#b8cec1"/><stop offset=".5" stop-color="#76a7a2"/><stop offset="1" stop-color="#9abbb0"/></linearGradient>
<pattern id="linen" width="9" height="9" patternUnits="userSpaceOnUse"><path d="M0 1H9M1 0V9" stroke="#755f31" opacity=".06" stroke-width=".6"/></pattern>
<pattern id="works" width="7" height="7" patternUnits="userSpaceOnUse"><path d="M-2 5L5-2M0 10L10 0" stroke="#a05730" stroke-width="1.5"/></pattern>
<clipPath id="paper"><rect x="14" y="14" width="932" height="664"/></clipPath>
<g id="leaf"><circle cx="2" cy="3" r="9" fill="#8d7744" opacity=".23"/><path d="M-4-8Q6-12 7-5Q12-1 8 3Q7 9 0 8Q-8 10-8 4Q-13-4-4-8" fill="currentColor" stroke="#415e48" stroke-width=".7"/><path d="M-8 1Q-5-10 4-7L-1-4L-3 1Z" fill="#fff0a9" opacity=".37"/><path d="M4 4L-1-2L-1-6M-5 4L3-3" fill="none" stroke="#284b3c" stroke-width=".6" opacity=".6"/></g>
<g id="raft"><path d="M-50 0Q-44-9-25-10H27Q41-8 50 0Q41 9 24 10H-22Q-40 9-50 0" fill="#9e5d35" stroke="#563b2e" stroke-width="2.4"/><path d="M-40 0H40M-30-7V7M30-7V7M0-8V8" stroke="#f5d497" stroke-width="2"/></g>
</defs>`;
const repeat=(n,f)=>Array.from({length:n},(_,i)=>f(i)).join('');
const group=(s,transform='',more={})=>el('g',{transform,...more},s);
const path=(d,c='none',w=0,f='none',a={})=>el('path',{d,fill:f,stroke:c,'stroke-width':w,...a});
const line=(x,y,u,v,c,w,a)=>path(`M${x} ${y}L${u} ${v}`,c,w,'none',a);
const box=(x,y,w,h,fill,stroke='none',thick=0,attrs={})=>el('rect',{x:x-w/2,y:y-h/2,width:w,height:h,fill,stroke,'stroke-width':thick,...attrs});
const oval=(cx,cy,rx,ry,fill,attrs={})=>el('ellipse',{cx,cy,rx,ry,fill,...attrs});
const label=(x,y,text,sz=20,color=ink,anchor='middle',more={})=>el('text',{x,y,'text-anchor':anchor,'font-size':sz,fill:color,...more},text);
const use=(which,x,y,s,angle=0,more={})=>el('use',{href:'#'+which,transform:`translate(${x} ${y}) rotate(${angle}) scale(${s})`,...more});
const tree=(x,y,r=4,i=0)=>use('leaf',x,y,r/10,53*i,{color:['#84965b','#718969','#9fa364','#547863','#a99855'][i%5]});
const grove=(x,y,n,dx,dy,r)=>repeat(n,i=>tree(x+dx*i+.18*r*Math.cos(i*5),y+dy*i,r*(1+.17*Math.sin(i*2)),i));
const dash={'stroke-dasharray':'6 5'};
const halo={'paint-order':'stroke','stroke':'#f8f0dc','stroke-width':5,'stroke-linejoin':'round'};
const link=(id,body,desc)=>el('a',{href:'#'+id,'aria-label':desc},el('title',{},desc)+body);

function hall(x,y,w,h,red=false,angle=0) {
  const a=w/2,b=h/2,u=Math.max(0,a-.82*b),r=Math.min(w,h);
  let s=box(-.09*r,.13*r,w*1.045,h*1.07,'#704524','none',0,{opacity:.25});
  s+=box(0,0,w*1.04,h*1.06,'#e2bd87','#67432b',r*.025);
  s+=box(0,0,w,h,red?'url(#red)':'url(#tiles)',red?'#794029':'#2d4c47',.034*r);
  for(let j=-1;j<=1;j+=2){
    s+=path(`M${j*a} ${-b}L${j*u} 0L${j*a} ${b}`, '#dacc9b',r*.021,red?'#9d5234':'#3f5e58');
  }
  let n=Math.min(28,Math.round(u*9/r));
  s+=repeat(n+1,i=>line(-u+2*u*i/(n||1),-b,-u+2*u*i/(n||1),b,'#e4dfbe',r*.017,{opacity:.45}));
  s+=line(-u,0,u,0,'#ffe1a2',r*.052);
  return group(s,`translate(${x} ${y}) rotate(${angle})`);
}
function wall(x,y,w,h,t=1.65){
  return box(x,y,w,h,'#f3e5c7','#82654b',t)+box(x,y,w-2*t,h-2*t,'none','#bc9568',t*.5);
}
function foundation(x,y,w,h){
  return box(x,y,w,h,'#ddc09b','#886040',.85)+box(x,y,w-2,h-2,'none','#fbebc8',.85);
}
function tower(x,y,w,tiers,plain=false){
  let s=foundation(0,0,w,w);
  for(let a=0;a<360;a+=90)s+=group(box(0,w*.53,w*.28,w*.11,'#d8b385','#8f7653',w*.012),'rotate('+a+')');
  s+=repeat(tiers,i=>{
    const r=w*(.4-.26*i/tiers);
    return box(0,0,r*2,r*2,plain?'url(#tiles)':'url(#red)','#f4d5a3',w*.011)+
      path(`M${-r} ${-r}L${r} ${r}M${-r} ${r}L${r} ${-r}`,'#ecd299',w*.012);
  });
  return group(s+oval(0,0,w*.06,w*.06,plain?ink:'#f4c468'),`translate(${x} ${y})`);
}
function water(x,y,w,h) {
  return group(`<path d="M-50 1C-49-33-37-51-13-44S15-59 35-40S52-3 38 31S8 37-14 46S-49 35-50 1Z" fill="url(#river)" stroke="#759180" stroke-width="2"/><path d="M-37 1h23M-15-10h41M-7 18h30M-27 24h15M12-28h16" stroke="#efedc0" stroke-width="1.5"/>`,`translate(${x} ${y}) scale(${w/100} ${h/100})`);
}
function cargoBoat(x,y,w,a=0,sail=true){
  let s=use('raft',0,0,1)+box(4,0,37,16,'#efc782','#754a30',1.4)+repeat(5,i=>line(-12+i*8,-8,-12+i*8,8,'#9d633b',1.4));
  if(sail)s+=path('M1 -44Q-24-39-30-12L-1-7Z','#86522a',1.2,'#f7dc9a')+line(1,-46,1,4,'#694529',2.3);
  return group(s,`translate(${x} ${y}) rotate(${a}) scale(${w/100})`);
}
function figure(title,cx,cy,s,unit,dir='北') {
  let notes='',base='';
  const pos=(x,y)=>[480+(x-cx)*s,345+(y-cy)*s];
  function tag(x,y,t,left,top,href,accent=false) {
    let [a,b]=pos(x,y), w=t.length*19+24,c=accent?oxide:ink;
    const side=left>a?1:-1;
    const end=left-side*w/2, elbow=Math.abs(left-a)<w/2+15?a:end-side*15;
    let l=path(`M${a} ${b}L${elbow} ${top}H${end}`,c,1.25)+
      oval(a,b,4.5,4.5,c,{stroke:'#fff4d5','stroke-width':2})+
      box(left,top,w,32,accent?oxide:'#fcf7e9',c,1,{rx:3})+
      label(left,top+6.2,t,18,accent?'#fff7e7':c);
    notes+=href?link(href,l,t):l;
  }
  function build() {
    let scale='';
    if(unit){
      const L=unit*s;
      scale=group(box(0,0,L+120,34,'#f8f0dc','none',0,{opacity:.93,rx:4})+
        box(-L/4,0,L/2,5,ink)+box(L/4,0,L/2,5,'none',ink,1)+
        label(-L/2-12,5,'0',15)+label(L/2+10,5,unit+' m',15,ink,'start'),'translate(475 651)');
    }
    return `<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 960 692" role="group" aria-label="${title}" font-family="Noto Serif CJK SC, Songti SC, SimSun, serif"><title>${title} · 516—528 年复原研究图</title>${defs}`+
      box(480,346,960,692,'url(#silk)')+box(480,346,960,692,'url(#linen)')+
      group(group(base,`translate(480 345) scale(${s}) translate(${-cx} ${-cy})`),'',{'clip-path':'url(#paper)'})+
      box(480,346,932,664,'none','#a18754',1)+box(480,346,920,652,'none','#bca87b',.55)+
      label(42,55,title,22,ink,'start',halo)+
      (dir?label(900,52,dir,17,ink,'middle',halo)+path('M900 59L891 89L900 83L909 89Z',ink,1,ink)+path('M900 60L900 82L908 88Z','none',0,'#f0e0b4'):'')+
      scale+label(39,654,'北魏洛阳   ·   盛时合成',15,ink,'start',halo)+label(921,654,'R44   /   推绘',15,oxide,'end',halo)+
      group(notes,'',{'data-annotations':'true'})+'</svg>';
  }
  return {tag,build,pos,add:body=>{base+=body;}};
}


const coords=pts=>pts.map(([x,y])=>digits(x)+','+digits(-y)).join(' ');
const road=(pts,width,c)=>el('polyline',{points:coords(pts),fill:'none',stroke:c,'stroke-width':width,'stroke-linejoin':'round'});
const area=(pts,c,stroke='none',w=0,attrs={})=>el('polygon',{points:coords(pts),fill:c,stroke,'stroke-width':w,...attrs});
const palette={'御道':'#b88c5a','宅里':'#819973','宫苑':'#bc6b50','市':'#c28a33','寺院':'#386760'};
function city(id,m,data,selected,settings) {
  const axis=id==='avenue', frame=axis?figure('铜驼街与城南御道',0,1520,.14,500):figure('全城院址与水陆',460,605,.091,1000);
  const {add,tag}=frame;
  add(area(m.inner,'#e7dabe'));
  add(area(m.palace,'#eac8ac'));
  add(area(m.fort,'#dfc2a1'));
  if(settings.water) {
    add(area([...m.bank,...[...m.south].reverse()],'url(#river)','#5f978d',6));
    for(const [,points,width] of m.waters) add(road(points,width,'#679e9b'));
  }
  if(settings.roads)for(const [pts,w,k] of m.streets){
    add(road(pts,w+4,k==='axis'?oxide:'#c6a574'));
    if(k!=='axis')add(road(pts,w,'#fef5d9'));
  }
  for(const q of [m.inner,m.palace,m.fort])add(road(q,q===m.inner?17.5:8,'#74593b'));
  if(settings.sites)for(const p of data.plots) {
    const target=p.kind==='寺院'?p.id:p.kind==='宫苑'?'palace':p.kind==='市'?'market':p.kind==='御道'?'offices':'homes';
    add(link(target,area(p.poly,palette[p.kind],'#fbf2dd',5),p.id+' '+p.name));
  }
  for(const [key,point] of Object.entries(m.anchors)){
    if(key.startsWith('geo-') && key.includes('-gate'))add(box(point[0],-point[1],71,38,ink));
  }
  const [xn,yn]=m.anchors['bridge-N'],[xs,ys]=m.anchors['bridge-S'];
  add(line(xn,-yn,xs,-ys,clay,26));
  add(box(0,-460,100.35,60,oxide));
  for(const y of [175,95,0,-1845])add(box(0,-y,66,27,oxide));
  if(selected.length)for(const p of selected) {
    add(area(p.poly,'none','#ffed9b',42)+area(p.poly,'none','#b32f19',19));
  }
  if(axis) {
    tag(0,-460,'太极殿',320,64,'palace');
    tag(0,0,'阊阖门',629,100,'palace');
    tag(-352,742,'永宁寺',271,205,'T01');
    tag(0,1000,'铜驼街',685,221,'offices',true);
    tag(0,1845,'宣阳门',645,367);
    tag(527,2356,'景明寺',718,455,'T38');
    tag(xn,-yn,'北岸',308,532,'bridge');
    tag(xs,-ys,'永桥南端',669,608,'bridge');
    for(const [y,a,b,t] of [[920,-2010,-860,'1,845 m'],[2475,-2000,-860,'1,259 m']])
      add(label((a+b)/2,y,t,125,oxide,'middle',{'paint-order':'stroke',stroke:'#fff4dc','stroke-width':24}));
  } else {
    tag(0,-460,'宫城',277,119,'palace');
    tag(0,866,'铜驼街',712,348,'avenue');
    tag(-352,742,'永宁寺',219,306,'T01');
    tag(1436,-2503,'凝玄寺',696,79,'T70');
    tag(-2260,1618,'大市',126,459,'market');
    tag(3719,1027,'小市',831,259);
    tag(527,2357,'景明寺',705,508,'T38');
    tag(15,3288,'永桥',312,595,'bridge',true);
    tag(131,145.5,'官署院落',693,210,'offices');
  }
  return frame.build();
}
// Independent projection of the ink draft onto the original B view. No scale bar
// is valid on this perspectival plane.
function perspective(m,data,settings){
  const {add,tag,build}=figure('洛水北望  ·  B 视角复核',480,274,.94,0,'');
  function project([x,y,z=0]){
    let [a,b,c]=m.H.map(([u,v,t,w])=>x*u+y*v+t+w*z);
    return [digits(a/c/4096*960),digits(-b/c/2304*540)];
  }
  const trace=(pts,w,c)=>road(pts.map(project),w,c);
  const fill=(pts,c,w=0,edge=ink)=>area(pts.map(project),c,edge,w);
  add(box(480,270,960,540,'#ebdabe','#b8946b',1));
  add(fill(m.inner,'#f6e9cc',2));
  add(fill(m.palace,'#d7b798',1));
  if(settings.water){
    add(fill([...m.bank,...[...m.south].reverse()],'url(#river)'));
    for(const [,pts,w] of m.waters)add(trace(pts,1.1,'#659497'));
  }
  if(settings.roads)for(const [pts,w,k] of m.streets)add(trace(pts,k==='axis'?4:1.3,k==='axis'?oxide:'#fffcdd'));
  if(settings.sites)for(const p of data.plots)add(fill(p.poly,palette[p.kind],.7,'#fcf1d6'));
  const c=m.controls;
  add(trace([c['永桥北端'],c['永桥南端']],4,clay));
  add(trace([c['永宁寺塔基'],c['塔刹顶']],6,oxide));
  for(const p of Object.values(c)){
    let [x,y]=project(p);add(oval(x,-y,3,3,oxide,{stroke:'#fff5d9','stroke-width':1}));
  }
  for(const [k,x,y,target] of [['太极殿',322,119,'palace'],['阊阖门',493,129,'palace'],['塔刹顶',178,230,'T01'],['宣阳门',387,369,'avenue'],['景明寺',739,279,'T38'],['永桥北端',763,438,'bridge'],['永桥南端',519,589,'bridge']]){
    const [u,v]=project(c[k]);tag(u,-v,k,x,y,target);
  }
  return build();
}

function palace(settings) {
  const {add,tag,build}=figure('宫城  ·  三门一殿',0,-245,.89,100);
  add(wall(0,-265,290,535,2.6));
  add(box(0,-230,25,460,'#e4c494'));
  for(const y of [51,112,245,377,492])add(box(0,-y,279,6,'#e3c598'));
  for(const a of [-1,1]){
    for(let i=0;i<6;i++)add(hall(144*a,-44-89*i,86,6,false,90));
    for(const v of [49,129])add(hall(a*83,-v,52,11.2));
    add(grove(a*36,-206,18,0,-11.3,4.2));
    add(grove(a*119,-196,14,0,-15,5));
    add(grove(a*70,-350,7,a*7,-3,4.4));
    add(water(a*87,-324,41,28));
    add(hall(a*84,-282,41,14,false,90));
    add(hall(a*78,-533,137,7));
    add(foundation(a*88.2,-460,48,23));
    add(hall(a*88.2,-460,39.52,15.7,true));
    add(hall(a*57.14,-460,14.67,6.21));
    add(hall(a*124,-461,64,6,false,90));
    for(let i of [0,95,175])add(hall(83*a,-i,119,6));
    add(line(23*a,5,36*a,41,clay,5));
    add(hall(a*36,42,15,14,true));
  }
  add(foundation(0,-460,100.35,60));
  for(const a of [-1,1])add(foundation(a*29.55,-424,5.3,18.77));
  add(hall(0,-460,81.8,37.7,true));
  for(const [y,w,d] of [[0,44.5,24.4],[95,44.5,24],[175,40,19]]) {
    add(foundation(0,-y,w,d));
    add(hall(0,-y,w*.94,d*.85,true));
    for(let a of [-1,0,1])add(box(a*10,-y+d*.45,5,5,'#f1d9af',clay,.45));
  }
  if(settings.old){
    add(box(1.8035,-573.8795,100.35,60,'none',oxide,1.8,dash));
    tag(1.8035,-573.8795,'旧参考 574 m',718,65);
  }
  add(line(177,0,177,-460,clay,1.3));
  for(let y of [0,95,175,460])add(line(167,-y,187,-y,clay,1.5));
  for(let [y,t] of [[47.5,'95'],[135,'80'],[317.5,'285']])add(label(200,-y+7,t+' m',20,oxide,'start',halo));
  tag(-88,-460,'西堂',222,105);
  tag(0,-460,'太极殿 · 460 m',735,123,'palace',true);
  tag(88,-460,'东堂',809,186);
  tag(-84,-282,'庭院与廊庑',194,300);
  tag(0,-175,'三号宫门',188,409);
  tag(0,-95,'二号宫门',188,485);
  tag(0,0,'阊阖门',188,562,'avenue',true);
  tag(36,42,'双阙',737,600);
  return build();
}
function offices() {
  const {add,tag,build}=figure('宫前官署  ·  方位次序',0,0,1,0);
  add(box(0,0,51,562,'#e5c798',clay,1));
  for(let j of [-1,1])add(grove(j*36,-221,25,0,20,6));
  add(hall(0,-258,93,28,true));
  add(label(0,-293,'阊阖门',18,oxide));
  add(label(0,2,'铜 驼 街',20,oxide,'middle',{'writing-mode':'vertical-rl'}));
  const seq=[['右卫府','太尉府','将作曹','九级府','太社','凌阴里'],['左卫府','司徒府','国子学','宗正寺','太庙','护军府','衣冠里']];
  seq.forEach((list,j)=>list.forEach((name,i)=>{
    const x=j?159:-159,y=-196+i*(j?72:84);
    let body=wall(x,y,198,62,1.6);
    if(name==='太社')body+=foundation(x,y,46,38)+foundation(x,y,30,23);
    else if(name==='将作曹')body+=repeat(4,k=>hall(x-68+k*45,y,41,17,false,90));
    else{
      body+=hall(x,y-13,55+(i%3)*7,16,i%2>0)+hall(x,y+26,28,9);
      for(let a of [-1,1]){
        body+=hall(x+a*49,y+2,33,9,false,90);
        body+=i%2?grove(x+a*74,y-16,4,0,10,5.5):hall(x+a*76,y,44,12,false,90);
      }
      if(i===2)body+=hall(x,y+5,53,9);
    }
    add(body);
    const tx=j?813:157;
    if(!j&&i<3)add(label(x,y+14,name,16,ink,'middle',halo));
    else tag(x,y,name,tx,345+y);
  }));
  add(wall(-357,-110,114,117,1.5)+tower(-357,-94,34,9)+hall(-357,-143,53,13,true));
  add(link('T01',label(-357,-67,'永宁寺',17,oxide,'middle',halo),'永宁寺'));
  add(label(-357,-190,'御史台',18)+label(-357,-20,'昭玄曹',18));
  add(path('M-357-181V-169M-357-51V-38M-300-110H-258',oxide,1.5,'none',dash));
  return build();
}

// A common 320 × 232 m comparison window, not a new cadastral boundary.
function yard(type,x,y,w,h,seed) {
  let s=wall(0,0,w,h,1.15);
  const gate=(u,n=8)=>hall(u,h/2,n,3.4,true);
  if(type==='mansion'){
    s+=box(-w*.12,0,5,h*.93,'#dcc59f');
    for(let i=0;i<3;i++){
      const u=-w*.12,v=h*(-.37+i*.295);
      s+=foundation(u,v,w*.32+3,h*.099)+hall(u,v,w*.32,h*.085,i===1);
      for(const j of [-1,1]){
        s+=hall(u+j*w*.245,v+h*.135,h*.185,5,false,90);
        s+=grove(u+j*w*.154,v+h*.083,3,0,h*.05,2.4);
      }
    }
    s+=line(w*.173,-h*.49,w*.173,h*.45,clay,1);
    s+=water(w*.32,-h*.13,w*.213,h*.32)+hall(w*.32,-h*.36,16,7);
    s+=grove(w*.24,-h*.04,9,w*.026,h*.047,3.4);
    s+=grove(w*.23,-h*.23,6,w*.038,-1,3.1);
    s+=hall(w*.324,h*.39,23,7)+gate(-w*.12,20);
    s+=hall(-w*.37,h*.432,18,5);
  }else if(type==='home'){
    s+=hall(0,-h*.27,w*(.62+.05*(seed%4)),h*.245);
    if(seed%3)s+=hall(-w*.335,h*.1,h*.355,w*.16,false,90);
    if(seed%2)s+=hall(w*.28,h*.27,w*.31,h*.135,seed%5===0);
    if(!(seed%4))s+=box(w*.23,h*.1,w*.31,h*.38,'#a6a86d');
    s+=tree((seed%2?1:-1)*w*.16,h*.06,2+seed%3,seed);
    s+=gate(seed%2?-w*.14:w*.15,5.2);
  }else if(type==='factory'){
    s+=hall(0,-h*.334,w*.84,8);
    for(const a of [-1,1]){
      s+=hall(w*a*.354,0,h*.4,6,false,90);
      s+=hall(w*a*.26,h*.4,w*.361,7,true);
    }
    s+=repeat(6,i=>oval((i%3-1)*4,Math.floor(i/3)*4,1.6,1.6,clay,{stroke:'#815036','stroke-width':.4}));
    s+=gate(0,7);
  }else{
    s+=repeat(3,i=>hall(w*(i-1)*.284,-h*.12,h*.57,w*.204,false,90));
    s+=repeat(5,i=>box(w*(i-2)*.166,h*.275,w*.148,h*.125,'#be904d','#845c35',.5));
    s+=gate(0,13);
  }
  return group(s,`translate(${x} ${y})`);
}
function people(n,x,y,w,h) {
  return repeat(n,i=>{
    const a=x+w*(Math.sin(i*93+17)*.5),b=y+h*(Math.cos(i*57+11)*.5);
    return oval(a-.23,b+.45,.48,.8,'#927955')+oval(a,b,.48,.63,[ink,oxide,'#6c4524','#d59434'][i%4]);
  });
}
function homes(id){
  const market=id==='market';
  const {tag,add,build}=figure(market?'大市  ·  交易与储货':'里坊  ·  同尺比较',0,0,market?2.04:2.32,50);
  if(!market) {
    add(wall(0,0,313,226,2));
    add(box(0,51,310,14,'#d4b488'));
    add(box(-18,0,9,220,'#dbc19a'));
    add(yard('mansion',-88,-35,121,148,0));
    let widths=[[40,34,45,28],[31,42,35,39],[38,37,41,31]];
    widths.forEach((row,j)=>{
      let x=-9;
      for(let [i,w] of row.entries()){
        add(yard('home',x+w/2,-84+j*50,w,43,4*j+i));
        x+=w+3;
      }
    });
    for(let i=0;i<4;i++)add(yard('factory',-131+35*i,84,32,43,i));
    for(let i=0;i<3;i++)add(yard('store',14+54*i,84,48,43,i));
    add(hall(-18,113,14,5,true));
    add(people(28,0,51,274,8));
    add(grove(0,45,18,8.1,0,2.4));
    tag(-99,-49,'王公宅第',89,118);
    tag(-49,-62,'池园',317,63);
    tag(106,-45,'平民小院',884,172);
    tag(77,-11,'巷道',874,325);
    tag(-68,84,'前铺后作',84,549);
    tag(110,84,'仓院',877,542,'market');
    tag(-18,111,'坊门',302,630);
  }else{
    add(wall(0,0,320,251,1.8));
    add(box(0,9,320,16,'#e3c18e')+box(0,0,14,250,'#e4c99b'));
    for(let a of [-1,1]) {
      for(let i=0;i<3;i++)add(yard('store',a*(33+48*i),-87,43,60,i));
      for(let j=0;j<2;j++)for(let i=0;i<9;i++){
        const x=a*(18+i*16),y=-41+29*j;
        add(hall(x,y,14,9,j===1));
        add(box(x,y+7,12,5,i%2?'#d09755':'#b65c3e','#8e6447',.46));
        add(repeat(4,k=>box(x-4.5+k*3,y+11,2.5,2.2,k%2?'#b7a55b':'#ac7843')));
      }
      for(let i=0;i<4;i++)add(yard('factory',a*(23+i*36),64,33,72,i));
      add(hall(160*a,9,19,7,true,90));
    }
    add(hall(0,125,22,9,true)+hall(0,-125,22,9,true));
    add(grove(-132,113,12,11,0,4));
    add(grove(12,113,12,11,0,4));
    add(people(86,0,8,298,14)+people(25,0,-1,8,196));
    tag(-84,-100,'成排仓院',94,87);
    tag(104,-23,'交易棚',886,241);
    tag(-90,9,'转运通道',90,343);
    tag(95,65,'手工业',890,514);
    tag(160,9,'向市东',879,361);
    tag(0,125,'向市南',302,618);
  }
  return build();
}

// Separate compositions intentionally preserve differences in the written record.
// Constraints in metres for Yongning. The remaining plans use relative units,
// scaled into the hypothetical footprint only after choosing a typology.
function temple(p,r,m) {
  const [,,w,h]=p.box, k=r.id, z=Math.min(535/h,508/w);
  const {add,tag,build}=figure(r.name+'  ·  '+(k==='T01'?'塔院':r.style),0,0,z,h>350?100:h>150?30:20,'北');
  const u=w/100,v=h/100;
  const H=(x,y,a,b,red=false)=>add(hall(x*u,y*v,a*u,b*v,red));
  const V=(x,y,a,b)=>add(hall(x*u,y*v,b*v,a*u,false,90));
  const G=(x,y,n,dx,dy,rad=2.55)=>add(grove(x*u,y*v,n,dx*u,dy*v,rad*u));
  const L=(x,y,t,left,top,special)=>tag(x*u,y*v,t,left?135:820,top,null,special);
  const gate=(x=0,size=18)=>H(x,49,size,5,true);
  const flanks=(x,y,a,b)=>{for(const j of [-1,1])V(x*j,y,a,b);};
  const pool=(x,y,a,b)=>add(water(x*u,y*v,a*u,b*v));
  function pagoda(x,y,a) {
    if(r.tower==='0')throw Error('无塔图符 '+k);
    let w=a*u;
    if(r.tower.startsWith('工')) {
      add(box(x*u,y*v,w,w,'#edd9b6',oxide,1.3)+box(x*u,y*v,w*.9,w*.9,'url(#works)',oxide,1,dash));
    }else add(tower(x*u,y*v,w,+r.tower,k==='T13'));
  }
  add(wall(0,0,w,h,Math.min(w,h)*.011));
  if(k==='T01'){
    // Rotate the inherited gate and hall anchors back to the local axis.
    function local(key) {
      const [x,y]=m.anchors['r11-yongning-YN11-'+key], [e,n,,,a]=p.box;
      return [(x-e)*Math.cos(a)+(y-n)*Math.sin(a),(x-e)*Math.sin(a)-(y-n)*Math.cos(a)];
    }
    const [gx,gy]=local('GATE-S'),[bx,by]=local('BUDDHA-HALL'),[wx,wy]=local('GATE-W');
    add(box(0,16,13,241,'#dec295'));
    for(let a of [-1,1]){
      add(hall(a*86,18,207,10,false,90));
      add(hall(a*63,-72,42,13));
      add(hall(a*60,99,36,11));
      add(grove(a*54,-30,9,0,13,5));
      add(grove(a*35,51,5,0,11,4.4));
      add(hall(a*57,-127,80,14));
      add(hall(a*70,-107,51,9));
    }
    add(foundation(bx,by,54,25)+hall(bx,by,49,21,true));
    add(foundation(gx,gy,45.5,19.1)+hall(gx,gy,43,17,true));
    add(hall(wx,wy,21,10,true,90)+hall(-wx,wy,21,10,true,90));
    add(hall(0,-148,20,8));
    add(tower(0,29.5,38.2,9));
    tag(gx,gy,'南门基',163,590);
    tag(bx,by,'塔北夯土 · 疑佛殿',792,187);
    tag(0,29.5,'九层木塔',143,359,null,true);
    tag(wx,wy,'西门',134,446);
    tag(86,-32,'廊庑推绘',800,332);
    tag(57,-127,'僧房推绘',143,126);
    tag(0,96,'入寺通道',796,525);
  }else if(k==='T38'){
    gate(0,22);
    for(let a of [-1,1]){
      for(let j=0;j<6;j++)H(40*a,-39+15.5*j,14,5.2);
      V(30*a,0,3.5,86);
      H(14*a,-42,29,3);
      H(14*a,42,29,3);
      G(26*a,-38,16,0,5,1.31);
    }
    pool(-17,-7,16,23);pool(16,-9,17,19);pool(-16,22,17,15);
    V(0,-13,3,54);H(0,-7,58,2.7);H(-15,21,30,2.7);
    H(0,-33,29,9,true);H(0,-20,19,6,true);H(17,24,13,7);
    pagoda(0,12,10);
    G(10,9,5,3,1,1.4);G(-21,35,9,4.6,0,1.45);
    L(0,-33,'复殿',true,138);L(40,-24,'重房',false,194);
    L(-18,-6,'三池之一',true,286);L(16,-7,'浮道',false,318);
    L(0,12,'七层塔始造',false,468,true);L(-16,23,'池上通廊',true,529);
  }else{
    // Each site has its own entrance, courts, gathering spaces and omissions.
    switch(k){
      case 'T03':
        gate(0,26);H(0,-36,43,11);flanks(37,-5,9,57);pagoda(0,-8,19);
        add(box(0,29,w*.14,h*.31,'#e1bd89'));G(-25,-23,7,0,9);G(25,-23,7,0,9);
        L(0,-8,'三层塔',true,209);L(0,29,'行像通道',false,492);break;
      case 'T04':
        gate(-15);H(-16,-29,39,10,true);V(12,0,6,85);pagoda(-16,10,23);
        for(let i=0;i<5;i++)H(31,-38+i*18,24,6);
        G(-37,-18,8,0,8);G(6,-34,9,0,9);
        L(-16,-29,'讲殿',true,172);L(31,-2,'尼房',false,295);L(-16,10,'五层塔',true,452);break;
      case 'T05':
        gate(0,29);H(0,-24,48,16,true);flanks(39,0,8,77);H(0,-41,83,6);H(-28,34,23,6);H(28,34,23,6);
        G(-26,-7,5,0,8);G(26,-7,5,0,8);
        add(box(0,15*v,8*u,10*v,clay,oxide,1)+hall(0,14*v,9*u,6*v,true));
        L(0,-24,'佛殿',true,187);L(0,15,'像辇与殿庭',false,446);L(39,-17,'曲房',false,209);break;
      case 'T07':
        gate();flanks(38,0,11,65);H(0,-37,84,11);H(-27,37,30,9);H(27,37,30,9);pagoda(0,0,23);
        for(let a of [-1,1])G(-22,a*23,6,9,0);
        L(0,0,'五重塔',true,341);L(35,-16,'环列房舍',false,191);break;
      case 'T13':
        gate(0,15);H(0,-33,53,9);V(-35,-7,9,52);pagoda(0,13,20);G(30,-32,9,0,8,4);
        L(0,13,'素塔三层',false,420);L(-35,0,'推绘房舍',true,315);break;
      case 'T32':
        gate(0,31);H(0,-32,54,11);pagoda(0,14,18);H(-21,-11,24,10);H(21,-11,24,10);
        flanks(39,2,8,73);G(-23,5,5,0,8);G(23,5,5,0,8);
        L(-21,-11,'诵室',true,242);L(21,-11,'禅堂',false,246);L(0,49,'临街高门',false,603);break;
      case 'T33':
        gate(15);for(let i=0;i<3;i++){H(-8,-37+i*24,63,7);G(-35,-28+i*24,7,9,0,3.5);}
        G(36,-40,10,0,9,4);
        add(foundation(-14*u,36*v,6*u,5*v)+box(-14*u,36*v,4*u,1.4*v,ink));
        L(-14,36,'碑位推定',true,542);L(-12,-28,'房前高树',false,178);break;
      case 'T34':
        gate();H(0,-33,49,10,true);H(0,5,43,11);flanks(32,-11,5,64);
        H(0,-14,63,5);pool(26,32,26,18);G(-29,26,5,3,4);
        L(0,-14,'复道',true,234);L(0,5,'原宅堂宇',false,422);break;
      case 'T35':
        add(line(3*u,-48*v,3*u,48*v,clay,1.7));
        gate(-24,11);gate(27,12);H(-22,-22,31,13,true);H(25,-31,31,10);H(25,3,28,9);V(39,23,8,24);
        G(-36,0,5,0,8);G(15,15,4,0,8);
        L(-22,-22,'分宅为寺',true,193);L(26,3,'余宅',false,366);break;
      case 'T40':
        gate();H(0,-22,60,14);V(-35,6,9,37);G(31,-5,5,0,8,4);
        L(0,-22,'小院推绘',true,207);L(0,49,'入口假设',false,575);break;
      case 'T41':
        gate(15);H(0,-34,55,10);flanks(40,-4,9,74);pagoda(0,0,20);
        G(-25,-19,7,0,9);G(26,-18,6,0,9);
        L(0,0,'西寺五层塔',true,318);L(15,47,'东寺另录',false,550);break;
      case 'T55':
        gate(-12);H(-10,-31,56,12);H(-14,0,31,9);V(-39,12,8,51);G(34,-35,5,0,8);
        pagoda(20,20,21);
        L(-10,-31,'王宅',true,183);L(20,20,'五层塔始造',false,476,true);break;
      case 'T57':
        gate();H(0,-25,47,10);flanks(35,-2,9,55);G(-23,-9,4,0,9);pagoda(0,32,15);
        L(0,32,'近门三层塔',false,484);L(0,49,'寺门',true,600);break;
      case 'T63':
        gate();pagoda(0,-3,17);H(0,-28,40,12,true);H(0,-41,80,6);V(-37,-1,9,61);
        for(let i=0;i<4;i++)H(36,-24+i*16,15,7);
        G(-22,11,4,0,8);G(21,11,4,0,8);
        add(people(42,0,23*v,28*u,21*v));L(0,-28,'佛殿',true,166);L(0,24,'讲经庭院',false,490);break;
      case 'T65':
        gate();for(let j=0;j<4;j++){
          for(let a of [-1,1])H(23*a,-38+j*21,34,6);
          G(-36,-29+j*21,8,10,0,2.65);
        }
        flanks(43,-6,4,80);V(0,-6,4,79);
        L(-22,-17,'连绵客舍',true,218);L(22,13,'竹松相间',false,413);break;
      case 'T70':
        gate(-6);H(-7,14,49,11);H(-7,-25,58,12);V(33,6,9,52);
        G(-35,-10,8,8,1);G(-36,15,4,0,8);G(37,-39,4,-8,1);
        L(-7,14,'原宅前厅',true,450);L(0,-9,'竹柏后院',false,282);break;
      default:throw Error(k);
    }
  }
  return build();
}

function bridge(m,data,settings){
  const {add,tag,build}=figure('永桥  ·  两岸与舟列',14,3288,1.115,100);
  const [x,y]=m.anchors['bridge-N'],[u,v]=m.anchors['bridge-S'];
  const len=Math.hypot(u-x,v-y);
  const strip=pts=>pts.filter(([a])=>Math.abs(a)<470);
  add(area([...strip(m.bank),...strip(m.south).reverse()],'url(#river)','#7a8b6d',2.5));
  for(const [a,b] of [[x,-y-55],[u,-v+55]]){
    add(box(a,b,26,90,'#dcbd8b'));
    for(let j of [-1,1]){
      add(grove(a+28*j,b-30,6,0,11,4));
      add(grove(a+42*j,b,12,12*j,1,5));
      for(let i=0;i<4;i++)add(hall(a+(55+i*39)*j,b-23,30,13,i%3===0));
    }
  }
  add(repeat(74,i=>{
    const a=-390+(i*131)%794;
    const b=3151+(i*103)%269;
    return path(`M${a} ${b}q11 -3 18 0t16 0`,'#f6ebc4',.86,'none',{opacity:.65});
  }));
  for(const [a,b,w,t] of [[-213,3245,29,4],[-141,3325,31,-4],[-188,3357,23,2],[122,3230,35,-9],[241,3401,33,6],[92,3380,25,2],[173,3310,25,1],[-100,3182,27,-13]])add(cargoBoat(a,b,w,t,t%2===0));
  let deck=repeat(44,i=>{
    const dist=7.5+(len-15)*i/43;
    return use('raft',0,dist,.204)+path(`M13 ${dist}l12 -1.5M12 ${dist+1}h8`,'#f1e9c2',.55);
  });
  if(settings.deck){
    deck+=box(0,len/2,10.51,len+22,'#b87942','#694025',.8);
    deck+=repeat(196,i=>line(-5,-10+i*2,5,-10+i*2,'#f3ce89',.54));
    deck+=line(-4.7,-10,-4.7,len+10,'#6a432f',.8)+line(4.7,-10,4.7,len+10,'#6a432f',.8);
    deck+=people(74,0,len/2,6.7,len);
  }
  add(group(deck,`translate(${x} ${-y}) rotate(${-Math.atan2(u-x,y-v)*180/Math.PI})`,{'data-pontoons':44}));
  for(let side of [-1,1])for(let [a,b] of [[x,-y-15],[u,-v+15]]){
    add(foundation(a+side*18,b,5,5)+oval(a+side*18,b,1.45,1.45,oxide));
  }
  add(line(52,-y,52,-v,ink,1)+line(47,-y,57,-y,ink,1)+line(47,-v,57,-v,ink,1));
  add(label(68,3290,len.toFixed(2)+' m',16,ink,'middle',{'writing-mode':'vertical-rl',...halo}));
  tag(x,-y,'北岸 · 向宣阳门',171,105,'avenue');
  tag(u,-v,'南岸 · 向四通市',756,579,'cargo');
  tag(10,3275,settings.deck?'桥面推绘':'承桥舟列',187,315,null,true);
  tag(124,3227,'行舟推绘',783,225,'cargo');
  tag(36,-v+15,'华表示意',199,599);
  return build();
}
function cargo(){
  const {add,tag,build}=figure('舟货  ·  水陆转运示意',0,0,1,0,'');
  add(path('M-480 -48Q-255 -89 0 -39T480 -40V-235H-480Z','none',0,'url(#river)'));
  add(repeat(36,i=>path(`M${-448+i*24} ${-86-(i*37)%126}q12 -3 18 0t17 0`,'#f0ecca',1.3)));
  add(cargoBoat(-206,-133,111,-3)+cargoBoat(70,-146,85,4,false)+cargoBoat(261,-119,98,-9));
  add(wall(-212,112,185,141,2.4));
  for(let i=0;i<3;i++)add(hall(-272+i*60,97,86,36,false,90));
  add(hall(-209,182,44,16,true));
  add(repeat(9,i=>box(-260+(i%5)*23,154+Math.floor(i/5)*13,19,11,'#ba905c','#785231',1)));
  add(box(0,6,104,124,'#c5a06c',clay,2)+repeat(10,i=>line(-52,-50+i*12,52,-50+i*12,'#e6c98c',1.5)));
  add(cargoBoat(0,-68,106,0,false));
  add(people(27,4,6,72,96));
  add(repeat(5,i=>box(-32+i*16,49,12,16,'#8c5537','#73482b',1)));
  add(wall(211,90,207,167,2.2));
  for(let j=0;j<3;j++){
    add(hall(149+j*63,42,51,25)+hall(149+j*63,129,53,21,true));
    for(let i=0;i<4;i++)add(box(130+j*63+13*i,110,10,12,'#ae7645'));
  }
  add(repeat(12,i=>group(oval(0,0,3.2,1.45,ink)+path('M1.8 0L4.3-1.4V1.4Z',ink,.4,ink),
    `translate(${130+Math.floor(i/4)*63+(i%4)*13} 110) rotate(-30)`)));
  add(people(42,214,82,175,48)+grove(122,162,12,16,0,6));
  add(path('M0 72V225H-210V189M-6 200L-6 233M0 225H210V173',oxide,2.5,'none',{'stroke-dasharray':'8 6'}));
  add(grove(-399,227,9,18,-1,9)+grove(258,225,9,18,0,9));
  tag(-202,-132,'舟载',153,128);tag(31,-4,'装卸假设',621,261,null,true);
  tag(-213,96,'仓储',98,428);tag(214,110,'鱼市推绘',866,436);
  tag(0,222,'车运假设',638,606);
  return build();
}

export function draw(id,scene,data,r,selected,settings){
  if(id==='scale'||id==='avenue')return city(id,scene,data,selected,settings);
  if(id==='heights')return skyline(scene);
  if(id==='view')return perspective(scene,data,settings);
  if(id==='palace')return palace(settings);
  if(id==='offices')return offices();
  if(id==='homes'||id==='market')return homes(id);
  if(id==='bridge')return bridge(scene,data,settings);
  if(id==='cargo')return cargo();
  if(r?.mapped)return temple(data.plots.find(p=>p.id===id),r,scene);
  return '';
}

// Orthographic comparison, with the silhouettes spaced for reading only.
function skyline(m) {
  const {add,tag,build}=figure('永宁寺塔与太极殿  ·  正立面比较',0,-73,3.21,20,'');
  for(let y=0;y<=140;y+=20){
    add(line(-112,-y,116,-y,'#baa983',.26,{'stroke-dasharray':'2 1.5'}));
    add(label(-116,-y+1.7,y+' m',4.8,'#876e44','end'));
  }
  const roof=(x,z,width,rise,tower=false)=>{
    const a=width/2,u=tower?.35:width*.33;
    let s=path(`M${-a} -1 Q${-a*.7} 0 ${-u} ${-rise} H${u} Q${a*.7} 0 ${a} -1 Q0 1 ${-a} -1Z`,ink,.28,'url(#tiles)');
    const n=Math.floor(width*.68);
    s+=repeat(n+1,i=>{
      const c=i*2/n-1;
      return path(`M${c*u} ${-rise} Q${c*a*.67} -1 ${c*a} ${-.6*c*c}`,'#c1c29e',.124);
    });
    s+=line(-u,-rise,u,-rise,'#4c655b',.5)+path(`M${-a} -1 Q0 .8 ${a} -1`,'#dbb875',.41);
    for(const j of [-1,1]){
      s+=line(j*a*.974,-.77,j*a*.974,.19,'#b78544',.28)+oval(j*a*.974,.35,.32,.46,'#b78439');
      if(!tower)s+=path(`M${j*u} ${-rise}l${j*1.08} -1.7l${-j*2} 1.1Z`,ink,.27,ink);
    }
    return group(s,`translate(${x} ${-z})`);
  };
  function facade(x,z,w,h,bays){
    let s=box(0,-h/2,w,h,'#d8a367','#843922',.22);
    const pitch=w/bays;
    for(let i=0;i<bays;i++){
      const a=-w/2+(i+.5)*pitch,door=(i%3===1);
      s+=box(a,-h*.48,.8*pitch,h*(door?.81:.61),door?'#643727':'#394b42','#b86337',.26);
      s+=repeat(4,k=>line(a+pitch*(k-1.5)*.15,-h*.76,a+pitch*(k-1.5)*.15,-h*.24,'#b79c6a',.13));
      s+=line(a-pitch/2,0,a-pitch/2,-h,'#9b3828',.52);
      s+=box(a-pitch/2,-h+.23,pitch*.68,.78,'#b14e32','#732a1f',.2);
    }
    s+=box(0,-h+.2,w+2,.79,'#8b3728')+box(0,-.23,w+1.7,.69,'#9b432f');
    s+=repeat(bays*2+1,i=>line(-w/2+i*pitch/2,-.6,-w/2+i*pitch/2,-1.44,'#a04024',.21));
    s+=line(-w/2-.4,-1.31,w/2+.4,-1.31,'#a04024',.25);
    return group(s,`translate(${x} ${-z})`);
  }
  add(line(-112,0,116,0,'#705433',.7));
  add(foundation(-65,-1.1,38.2,2.2));
  for(const [i,w] of m.tower.entries()){
    const z=m.towerZ[i],h=i===8?9.8:m.towerZ[i+1]-z-2.5;
    add(facade(-65,z,w,h,9)+roof(-65,z+h,w+8.8,i===8?131.8-z-h:5.5,true));
  }
  add(line(-65,-131.8,-65,-147,'#733828',.82));
  for(let j=0;j<11;j++)add(oval(-65,-133.66-.993*j,2.56-.151*j,.38,'#c48734',{stroke:'#97652d','stroke-width':.15}));
  add(oval(-65,-145.7,.8,1.2,'#c6882e'));
  for(let j of [-1,1])add(path(`M-65 -134.5Q${-65+j*4} -127 ${-65+j*14} -125`,'#765239',.25));
  add(foundation(42,-3.66,100.35,7.32));
  add(repeat(10,i=>box(42,-i*.66,18-i*.6,.56,'#9b744c')));
  add(facade(42,7.32,81.8,12.53,12));
  add(roof(42,19.16,90.0256,3.03));
  add(facade(42,20.92,73.8654,2.62,12));
  add(roof(42,23.51,81.97,9.29));
  add(label(-65,10,'永宁寺塔',6.2,ink)+label(42,10,'太极殿',6.2,ink));
  tag(-65,-147,'刹顶假设 147 m',495,93,null,true);
  tag(-54,-81,'九层木构',529,299);
  tag(42,-32.8,'殿顶假设 32.8 m',770,391,null,true);
  tag(91,-5,'夯土台基',839,507);
  return build();
}
