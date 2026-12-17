/* R41. Each plate uses its own design grid. These are picture units, never metres.
   H hall, L lecture, R domestic, P pool, M former house, K stele / reliquary,
   T tower, G gate, B passage, S image, A platform, Y vegetation, E meditation. */
function compound(site,{flat=false,only=false,tiny=false}={}){
  const {style:s,id,parts,tower}=site
  const number=Number(id.slice(1))
  let state=number*191+17
  const rand=()=>((state=state*48271%2147483647)/2147483647)
  const view=tiny?'0 0 440 442':'0 0 760 560'
  function pt(x,y,z=0){
    if(tiny)return [220+x*2+(y-120)*.015,218+(y-120)*1.54-z*1.85]
    if(flat)return [380+1.97*x,282+1.97*(y-120)-z*.001]
    return [380+x*2.08-(y-120)*1.03,291+.61*x+1.39*(y-120)-z*1.82]
  }
  const a=n=>Math.round(n*10)/10
  const p=(...v)=>pt(...v).map(a).join(',')
  const draw=(points,fill,stroke='none',width=.8,fade=1)=>'<'+(fill==='none'?'polyline':'polygon')+' points="'+points.map(v=>p(...v)).join(' ')+'" fill="'+fill+'" stroke="'+stroke+'" stroke-width="'+width+'" opacity="'+fade+'"/>'
  const line=(points,c,w=1)=>draw(points,'none',c,w)
  const box=(x,y,w,h,z,f,edge='none',width=.7)=>draw([[x-w/2,y-h/2,z],[x+w/2,y-h/2,z],[x+w/2,y+h/2,z],[x-w/2,y+h/2,z]],f,edge,width)
  function oval(x,y,z,rx,ry,c,o=1){
    const [cx,cy]=pt(x,y,z)
    return '<ellipse cx="'+a(cx)+'" cy="'+a(cy)+'" rx="'+a(rx)+'" ry="'+a(ry)+'" fill="'+c+'" opacity="'+o+'"/>'
  }
  const rim='#574432',shadow='#69573d',ink='#5d392a',tile='#55514a'
  function solid(x,y,w,d,z,h,f,sun,side){
    let l=x-w/2,r=x+w/2,b=y-d/2,t=y+d/2
    if(flat)return box(x,y,w,d,z+h,f,rim,.7)
    return draw([[l,t,z],[r,t,z],[r,t,z+h],[l,t,z+h]],sun,rim,.6)+
      draw([[r,t,z],[r,b,z],[r,b,z+h],[r,t,z+h]],side,rim,.6)+box(x,y,w,d,z+h,f,rim,.55)
  }
  const items=[],base=[],seen=new Set()
  const gardenBits=() => {
    if(!tiny)return ''
    let v=''
    for(let i=0;i<270;i++)v+=oval(rand()*188-94,rand()*213+11,0,rand()*2+.4,rand()*2+.3,i%2?'#ede1a1':'#573e2b',.27)
    for(let side of [-1,1])for(let i=0;i<10;i++){
      let y=30+i*20
      const u=side*(36+rand()*33)
      if(s==='三池' && ((u<0&&y<93)||(u<0&&y>144)||(u>0&&y>106&&y<167)))continue
      tree(u,y,1.2+rand()*.91)
    }
    return v
  }
  function put(z,k,drawn,term){
    const att=parts.includes(k)
    const g='<g data-part="'+k+'" data-evidence="'+(att?'noted':'proposed')+'"'+(only&&!att?' opacity=".09"':'')+'>'+drawn+'</g>'
    if(term&&(!only||att))seen.add(term)
    items.push([z,g])
  }
  function shade(x,y,w,d,ht){
    const dx=-ht*.38,dy=ht*.4
    let l=x-w/2,r=x+w/2,b=y-d/2,t=y+d/2
    return draw([[l,b],[r,t],[r+dx,t+dy],[l+dx,t+dy],[l+dx,b+dy]],shadow,'none',0,flat?.08:.28)
  }
  function roof(x,y,w,d,z,h,tip=false){
    const l=x-w/2,r=x+w/2,b=y-d/2,t=y+d/2
    const axis=w>=d,D=Math.min(w,d),k=tip?0:Math.abs(w-d)*.38+.065*D
    const A=[x-(axis?k:0),y-(axis?0:k),z+h],B=[x+(axis?k:0),y+(axis?0:k),z+h]
    const corners=[[l,b,z+.55],[r,b,z+.55],[r,t,z+.55],[l,t,z+.55]]
    const ridges=axis?[A,B,B,A]:[A,A,B,B]
    let v=box(x,y,w-.6,d-.6,z-.9,'#302924',rim,1.4)
    for(let i=0;i<4;i++){
      const nxt=(i+1)%4,L=corners[i],R=corners[nxt],I=ridges[i],J=ridges[nxt]
      v+=draw([L,R,J,I],['#898475','#46443e','#736c5d','#a59b83'][i],tile,.6)
      if(!tiny){
        const count=Math.max(4,Math.round(Math.hypot(L[0]-R[0],L[1]-R[1])/2))
        for(let n=1;n<count;n++){
          const point=(l,r)=>l.map((u,i)=>u+(r[i]-u)*n/count)
          v+=line([point(L,R),point(I,J)],i===1?'#635e53':'#b9b09c',.36)
        }
      }
      v+=line([L,I],'#d1b992',tiny?1.65:1.25)+line([L,R],i===2?'#d6b489':'#978163',1)
    }
    if(!tip) v+=line([A.map((q,i)=>i===2?q+1.5:q),A,B,B.map((q,i)=>i===2?q+1.5:q)],'#ecd6a9',1.85)
    return v
  }
  function facade(x,y,w,d,z,h,n,small,colour){
    const dark=small?'#836249':'#673c2a'
    let v=solid(x,y,w,d,z,h,'#8d6246',small?'#d6b78e':'#a56440',small?'#957356':'#67412f')
    if(flat)return v
    let t=y+d/2,r=x+w/2,dx=w/n
    for(let i=0;i<n;i++){
      const l=x-w/2+i*dx
      let near=i===Math.floor(n/2)
      v+=draw([[l+dx*.18,t,z+.2],[l+dx*.82,t,z+.2],[l+dx*.82,t,z+h*.75],[l+dx*.18,t,z+h*.75]],near?'#382d21':dark)
      v+=line([[l,t,z],[l,t,z+h]],colour,small?1.3:2.4)
      if(!small&&!near)for(let m=1;m<4;m++)v+=line([[l+dx*m/4,t,z+1],[l+dx*m/4,t,z+h*.67]],'#b16b46',.9)
    }
    v+=line([[r,t,z],[r,t,z+h]],colour,2)
    for(let i=0;i<3;i++)v+=line([[r,y-d*.5+i*d/3,z],[r,y-d*.5+i*d/3,z+h]],ink,1.4)
    return v+line([[x-w*.5,t,z+h*.8],[r,t,z+h*.8]],'#643721',2.2)
  }
  const order=(x,y)=>y+(flat||tiny?0:x*.28)
  function hall(x,y,w,d,k='H',n=5,h=12,title='佛殿',z=0){
    if(tiny){w*=1.09;d*=1.15;h*=1.18}
    let small=k==='R'||k==='E'||k==='B'
    const shadecol=['环塔','殿庭','讲院'].includes(s)?'#a1442b':'#87452e'
    let v=shade(x,y,w,d,h)+solid(x,y,w+1,d+1,z,small?1:3,'#dfcaa5','#c4aa82','#a28763')
    if(!small&&!flat)for(let i=0;i<3;i++)v+=solid(x,y+d/2+2.1-i*1.2,w*.22,1.55,z,i+1,'#e2cda7','#c7ae89','#89745b')
    v+=facade(x,y,w-3,d-2,z+(small?1:3),h,n,small,shadecol)
    v+=roof(x,y,w+3,d+3,z+h+(small?1:3),Math.min(11,Math.min(w,d)*.48))
    put(order(x,y)+d*.25,k,v,title)
  }
  function pagoda(x,y,size=1){
    if(tiny)size*=1.42
    const work=tower.startsWith('工'),N=Number(tower.replace('工',''))
    if(!N)return
    const z0=3,bw=24*size
    let v=shade(x,y,bw,bw,work?4:N*16)+solid(x,y,bw+4,bw+4,0,3,'#e5cca8','#b99e78','#937855')
    if(work){
      v+=box(x,y,bw,bw,3,'#d8b17c',rim,1.6)
      for(let i=-2;i<=2;i++)for(let j=-2;j<=2;j++)v+=oval(x+i*bw/5,y+j*bw/5,4,2.1,1.5,'#ac8053')
      for(let i=0;i<4;i++)v+=line([[x+bw*.65+i*1.6,y-7,1],[x+bw*.65+i*1.6,y+8,1]],'#7d512c',2.2)
    }else{
      for(let n=0;n<4;n++)v+=box(x+[0,1,0,-1][n]*(bw/2+3),y+[1,0,-1,0][n]*(bw/2+3),6,6,1,'#cfb996',rim)
      let z=z0
      for(let i=0;i<N;i++){
        const w=(22-i*(N>6?1.16:1.76))*size,h=(i===0?12:8.6)*size
        v+='<g data-tier="'+(i+1)+'">'
        v+=facade(x,y,w,w,z,h,5,false,s==='素塔'||s==='砖塔'?'#795639':'#a0472c')
        v+=roof(x,y,w+7,w+7,z+h,i===N-1?9*size:6*size,true)+'</g>'
        z+=h+(i===N-1?9:3.8)*size
      }
      const c=s==='素塔'||s==='砖塔'?'#77664a':'#d79c38'
      if(!flat){
        v+=line([[x,y,z-.5],[x,y,z+16]],c,2)
        for(let j=0;j<7;j++)v+=oval(x,y,z+j*1.65,4.6-j*.45,1.18,c)
      }
    }
    put((tiny?400:order(x,y)+9),'T',v,work?'营塔基址示意':N+'层塔')
  }
  function tree(x,y,r=1,k='Y'){
    const h=r*(10+rand()*5)
    const colors=['#40644a','#75804a','#948649','#697743','#5e7446','#79804d']
    const c=colors[Math.floor(rand()*colors.length)]
    let v=oval(x-3,y+3,0,9*r,4*r,shadow,.24)+line([[x,y,0],[x,y,h]],'#675537',2*r)
    v+=oval(x,y,h,10*r,9*r,c)+oval(x+1,y+2,h*.89,8*r,6*r,'#39593c',.45)
    for(let i=0;i<(tiny?3:9);i++)v+=oval(x+(rand()-.65)*6*r,y+(rand()-.6)*6*r,h+(rand()*4-1)*r,(2.7+rand()*3)*r,(2+rand()*2)*r,i%3===0?'#c1af66':c,.92)
    put(order(x,y),'Y',v,'林木')
  }
  function pond(x,y,w,h){
    let points=[]
    for(let n=0;n<30;n++){let ang=n*Math.PI/15,j=.9+rand()*.14;points.push([x+w*Math.cos(ang)*j/2,y+h*Math.sin(ang)*j/2,.15])}
    let v=draw(points,'#689b91','#aaa362',3.3)
    for(let n=0;n<23;n++)v+=oval(x+w*(rand()-.5)*.57,y+h*(rand()-.5)*.53,.2,rand()*4+1,1,n%2?'#b4c6a2':'#456d5b',.8)
    put(-220,'P',v,'池水')
  }
  function wall(x,y,w,h,k='W',height=5){
    put(order(x,y),k,solid(x,y,w,h,0,height,'#77664c','#dac198','#a69067')+box(x,y,w+.6,h+.6,height+.1,'#635c50',rim),'院墙')
  }
  function gate(x=0,y=235){
    hall(x,y,id==='T32'?35:31,id==='T32'?13:10,'G',3,id==='T32'?13:7.7,id==='T32'?'高门':'院门')
    if(s==='永宁')for(let i=0;i<2;i++){
      let z=12.5+i*8
      put(order(x,y)+5+i,'G',facade(x,y,24-i*5,8,z,6,3,false,'#923d27')+roof(x,y,31-4*i,13,z+6,5),'三重南门')
    }
  }
  function icon(x,y,k){
    let v=solid(x,y,8,7,0,2,'#d4bb88','#b59b6b','#89704d')
    if(k==='S'){
      if(s==='殿庭'){
        v+=solid(x,y,8,7,2,6,'#bf8b50','#ae6d32','#704b24')+roof(x,y,10,10,8,3,true)
        for(let i of [-3,3])v+=oval(x+i,y+4,1,2,2,'#52422a')
      }else v+=oval(x,y,5,6,5,'#c3923a')+oval(x,y,10,5,6,'#dfad4f')+oval(x,y,15,3,3,'#c89139')
    }else v+=solid(x,y,5,2,2,10,'#79705b','#aaa18e','#6b665a')
    put(order(x,y)+2,k,v,k==='S'?(s==='殿庭'?'像辇':'造像'):s==='经堂'?'供养处':'碑刻')
  }
  function row(x,y,w=40){hall(x,y,w,12,'R',5,7,'房舍')}
  function side(x,y,d=44,k='R'){hall(x,y,12,d,k,3,7,k==='B'?'廊道':k==='E'?'禅室':'房舍')}
  function collonade(y0,y1,x=81){for(let j of [-x,x])side(j,(y0+y1)/2,y1-y0)}
  function walk(x,y,w,d){
    let v=''
    for(let j of [-1,1])for(let i=-2;i<=2;i++)v+=line([[x+i*w/4,y+j*d/2,0],[x+i*w/4,y+j*d/2,13]],ink,2.6)
    v+=solid(x,y,w,d,9,2,'#c9945e','#925731','#805130')+roof(x,y,w+3,d+4,17,5)
    put(order(x,y)+4,'B',v,'复道')
  }
  const limit=['里名','山麓','关口','存名'].includes(s)&&id!=='T71'
  if(limit){
    const hill=['山麓','关口'].includes(s)
    base.push(box(0,120,202,222,0,'#e8e1c8','#b5a582'))
    if(hill){
      for(let i=0;i<10;i++){
        const x=rand()*136-68,y=rand()*137+44,h=20+rand()*53
        const v=draw([[x-35,y],[x-12,y-12,h*.6],[x,y-15,h],[x+34,y],[x,y+21]],'#94a384','#6c7e65')+draw([[x,y-15,h],[x+34,y],[x,y+21]],'#67846a')
        put(y,'Y',v)
      }
      for(let j=0;j<43;j++)tree(rand()*167-83,115+rand()*93,.74)
    }else{
      for(let x of [-48,48])for(let y of [71,160]){
        base.push(box(x,y,83,78,0,'#e1cea8','#968967'))
        for(let i=0;i<3;i++)row(x+(rand()-.5)*10,y+(i-1)*22,46+rand()*11)
        tree(x-30,y+28);tree(x+32,y-12)
      }
    }
  }else{
    base.push(box(0,120,212,243,0,'#ecdcbb','#bca580'),box(0,120,196,226,.2,'#e8d1aa'))
    for(let i=0;i<130;i++)base.push(oval(rand()*193-96,rand()*219+10,.4,rand()*1.4+.2,.62,'#a88456',.27))
    if(s==='高台')put(-350,'A',solid(0,120,223,253,-9,9,'#dbc091','#ae805b','#a07a53'),'台地')
    const home=s==='旧宅',garden=['果园','禅园','小庭','林池','桑庭','石池'].includes(s)
    const gateX=['并院','讲院'].includes(s)?-23:s==='分宅'?-42:s==='分宅右'?36:0
    base.push(box(gateX,172,14,129,0,'#f2dfb9'))
    for(let i of [-1,1]){wall(i*98,120,2,228);wall(i*(59+gateX*i/2),234,78-i*gateX,2)}
    wall(0,6,198,2)
    gate(gateX,234)
    if(s==='永宁'){
      hall(0,65,51,20,'H',9,14,'塔北推定佛殿')
      pagoda(0,139,1.1)
      for(let x of [-58,0,58])row(x,22,47)
      for(let y of [68,178])collonade(y-32,y+32)
      for(let x of [-98,98])hall(x,124,12,29,'G',3,10,'东西门')
      for(let x of [-58,58])for(let y of [45,89,174,203])tree(x,y,1.3)
    }else if(s==='三池'){
      pond(-61,57,57,69);pond(59,140,55,72);pond(-55,183,66,73)
      hall(-7,45,60,21,'H',7,14,'后殿');hall(-6,107,65,24,'H',7,15,'前殿')
      walk(-53,117,33,8);walk(53,102,43,9);walk(-40,151,42,8)
      row(47,23,52);row(61,210,44);row(-53,138,37);side(85,68,52)
      pagoda(4,177,1.05)
      for(let [x,y] of [[-76,96],[-30,84],[35,67],[85,178],[-79,141],[41,192],[-32,35]])tree(x,y,1.28)
    }else if(s==='客院'||s==='林房'){
      hall(0,41,53,21,'H',5,12,'礼拜堂')
      for(let dir of [-1,1]){
        for(let j=0;j<(s==='客院'?4:3);j++){
          let y=74+j*(s==='客院'?39:56)
          row(dir*55,y,s==='客院'?58:46)
          for(let x of [36,64])tree(dir*x,y+17,s==='客院'?.76:1.5)
        }
        if(s==='客院')side(dir*88,136,153)
        row(dir*61,26,41)
      }
      if(s==='林房')icon(13,121,'K')
      else for(let i of [-1,1])side(i*17,122,116,'B')
    }else if(s==='复道'){
      hall(-48,69,52,24,'M',5,13,'旧堂');hall(48,69,52,24,'M',5,13,'旧堂')
      walk(0,70,43,10);collonade(119,190);pond(33,158,56,46);icon(-26,243,'S')
      for(let x of [-76,-43,-24,22,51,77]){tree(x,102,1.4);tree(x,32)}
      row(-39,174,36)
    }else if(s==='分宅'){
      wall(17,119,2,224,'M');hall(-42,82,61,22,'M',5,12,'分宅旧堂')
      hall(58,54,41,19,'M',5,9,'余宅');hall(58,117,38,18,'M',5,10,'前厅')
      side(-81,150,84);row(57,184,41);row(-52,32,48);side(0,150,80)
      for(let [x,y] of [[-61,112],[-31,169],[46,148],[77,79]])tree(x,y,1.18)
    }else if(['并院','讲院'].includes(s)){
      wall(39,113,2,184);hall(-23,53,69,24,s==='并院'?'L':id==='T32'?'L':'H',7,14,s==='并院'||id==='T32'?'讲殿':'佛殿')
      pagoda(-23,140)
      for(let y of [34,84,137,190])row(67,y,37)
      side(-81,121,90,s==='讲院'?'E':'R');side(26,137,68,s==='讲院'?'E':'R')

      for(let x of [-57,12])for(let y of [91,176,208])tree(x,y,1.1)
    }else if(['前塔','门塔','素塔','砖塔','宅塔','环塔','石池'].includes(s)){
      const ring=s==='环塔',house=['砖塔','宅塔'].includes(s),front=s==='门塔'
      if(ring){row(0,22,141);collonade(33,216,84);row(49,214,53);row(-49,214,53)}
      else{
        hall(0,61,house?56:66,22,house?'M':'H',house?5:7,13,house?'宅堂':'佛殿')
        if(front)hall(0,114,50,18,'L',5,10,'后进厅堂')
        collonade(48,183,83);row(-44,25,55);row(44,25,55)
      }
      pagoda(0,front?182:ring?119:138,s==='素塔'?.88:1)
      if(s==='石池')pond(49,164,43,68)
      for(let i of [-1,1])for(let y of [58,93,185,211])if(s!=='石池'||i<0||y<110)tree(i*(52+rand()*6),y,1.06)
    }else if(garden){
      const house=s==='桑庭'||s==='林池'&&id==='T64'
      const locus=s==='禅园'?36:0
      hall(locus,65,58,23,s==='禅园'?'L':house?'M':'H',5,12,s==='禅园'?'讲殿':house?'旧堂':'佛堂')
      row(50,25,55);side(82,146,106)
      if(s==='禅园'){side(14,143,80);hall(-55,114,35,19,'R',3,8,'禅房')}
      if(s==='林池')pond(-46,151,63,92)
      if(id==='T64'||id==='T06')icon(4,86,'S')
      if(s==='桑庭')tree(-8,114,2.35)
      for(let i=0;i<(s==='果园'?28:16);i++){
        const x=(i%2===0?-1:1)*(39+rand()*36),y=35+rand()*168
        if(s==='林池'&&x<0&&y>87||s==='禅园'&&y>85&&y<131)continue
        tree(x,y,.8+rand()*.58)
      }
      if(s==='果园'||s==='小庭')row(-49,128,48)
    }else{
      let dwell=home||s==='宅院',k=dwell?'M':s==='讲堂'?'L':'H'
      let shift=s==='简院'?((number%3)-1)*12:0
      hall(shift,55,50+number%4*6,21,k,5,12,dwell?'后堂':k==='L'?'论义场所':'礼拜堂')
      if(dwell||s==='联屋')hall(0,136,53,20,dwell?'M':'H',5,10,dwell?'前厅':'前殿')
      if(s==='殿庭'||s==='胡饰'||s==='联屋'){row(0,21,139);collonade(29,206,85);row(50,206);row(-50,206)}
      else{side(-78,115,56+number%3*20);side(76,111,58);if(number%2)row(52,178)}
      if(parts.includes('S'))icon(s==='殿庭'?30:0,103,'S')
      if(s==='经堂')icon(0,78,'K')
      for(let i of [-1,1])for(let y of [62,113,160,191])tree(i*(45+rand()*9),y,rand()*.4+.8)
    }
  }
  if(!limit&&!tiny&&!only)for(let n=0;n<8;n++){
    let x=(rand()-.5)*15,y=190+rand()*31
    put(order(x,y),'I',oval(x,y,1.9,1.55,2.9,n%3===0?'#934229':'#48514d')+oval(x,y,4,1.1,1.2,'#493727'))
  }
  base.push(gardenBits())
  items.sort((a,b)=>a[0]-b[0])
  let art=base.join('')+items.map(v=>v[1]).join('')
  return {svg:'<svg xmlns="http://www.w3.org/2000/svg" role="img" viewBox="'+view+'" stroke-linejoin="round" stroke-linecap="round" aria-label="'+id+' 建筑关系示意">'+art+'</svg>',terms:Array.from(seen),art}
}
if(typeof module!=='undefined')module.exports=compound
