import fs from 'node:fs';
let num=94423;
const rn=()=>(num=Math.imul(num,1664525)+1013904223>>>0)/4294967296;
let scene='';
const put=s=>scene+=s;
const rect=(x,y,w,h,c,op=1)=>put('<rect x="'+x+'" y="'+y+'" width="'+w+'" height="'+h+'" fill="'+c+'" opacity="'+op+'"/>');
const poly=(points,c,op=1)=>put('<polygon points="'+points+'" fill="'+c+'" opacity="'+op+'"/>');
const line=(x1,y1,x2,y2,c,w,op=1)=>put('<path d="M'+x1+' '+y1+'L'+x2+' '+y2+'" stroke="'+c+'" stroke-width="'+w+'" opacity="'+op+'"/>');
const tree=(x,y,d)=>{
 for(let j=0;j<3;j++)put('<ellipse cx="'+(x-d*(.9-j*.54))+'" cy="'+(y-d*j*.33)+'" rx="'+d*(1.1-.195*j)+'" ry="'+d*(.67-.093*j)+'" fill="'+['#322b21','#3e502b','#80843d'][j]+'" opacity="'+[.57,1,1][j]+'"/>');
}
function roof(x,y,w,d){
 let x1=x-w/2,x2=x+w/2,D=d*.48,l=x1+D,r=x2-D;
 poly([x1,y-D,l,y,r,y,x2,y-D], '#59616a');
 poly([x1,y-D,l,y,x1,y+D],'#353c42');poly([x2,y-D,r,y,x2,y+D],'#72787b');
 poly([x1,y+D,l,y,r,y,x2,y+D],'#474e55');
 for(let j=x1;j<x2;j+=1.35){
  let off=Math.max(0,l-j,j-r);
  line(j,y+off,j,y+D,'#77797b',.49,.85)
 }
 line(l-1,y-.6,r+1,y-.6,'#a29782',1.4);
 line(x1,y-D,l,y,'#8e8e82',1);line(x1,y+D,l,y,'#ad9d88',1);
 line(x2,y-D,r,y,'#958a78',1);line(x2,y+D,r,y,'#b6aa9a',1);
 line(x1,y+D,x2,y+D,'#201d18',1.35);
}
function house(x,y,w,d=21,h=10,bays=5,floors=1,gate=false){
 let h0=h+(floors-1)*h*.77;
 poly([x-.5*w,y-.5*d,x-.5*w-h0*1.05,y-.5*d-.25*h0,x-.5*w-h0*1.1,y+.46*d-.22*h0,x-.31*w,y+.46*d],'#423322',.6);
 rect(x-w*.43,y-d*.43,w*.86,d*.86+1.6,'#c1aa8e');rect(x-w*.43,y+d*.43-1,w*.86,2,'#efe1c4');
 for(let k=0;k<floors;k++){
  let left=x-.405*w,yp=y+.4*d,door=gate&&k==0,ht=h*(k?.77:1);
  rect(left,yp-ht,w*.81,ht,door?'#ad7554':'#672c20');
  for(let j=0;j<=bays;j++){
   let pitch=w*.81/bays,xx=left+j*pitch;
   if(j<bays){
    rect(xx+.5,yp-ht,pitch-1,ht-1,door&&[1,3,5].includes(j)?'#161110':gate?'#8e5238':j%2?'#352921':'#83422c');
   }
   rect(xx-.7,yp-ht,1.47,ht,'#bb633e');
  }
  rect(left-2,yp-ht-1,w*.81+4,2.5,'#2d231b');rect(left-2,yp-ht+1,w*.81+4,.85,'#aa7346');
  roof(x,y-ht,w,d);
  y-=ht+d*.1;w*=.858;d*=.84;
 }
}
function hcorr(x,y,L,w=13){
 rect(x-6,y-w*.54,L,w,'#4c422c',.68);
 rect(x,y-w*.66,L,w,'#944634');
 for(let j=x;j<x+L;j+=5.6)rect(j,y+1,1.4,4.1,'#653222');
 roof(x+L*.5,y-w*.31,L,w*.94);
}
function vcorr(x,y,L,w=15){
 rect(x-w*.5-6,y-2,w,L,'#281c13',.51);
 rect(x-w*.5,y,w,L,'#545960');rect(x-w*.5,y,w*.48,L,'#373e41');
 rect(x-1,y,1.4,L,'#9a8a75');rect(x+w*.5-1,y,1.2,L,'#9a8f82');
}
function wall(x,y,L){
 rect(x,y-6,L,12,'#986746');rect(x,y-12,L,7,'#d1ae7a');rect(x,y-6,L,1.1,'#ead6b2')
}
function que(x,y,sgn){
 let a=x-sgn*5,b=y+5;
 rect(a-12,b-25,24,21,'#9a5836');house(a,b-13,25,19,9,3,1);
 rect(x+sgn*13-8,b-13,16,18,'#a36040');house(x+sgn*13,b-9,18,15,7,3,1);
 rect(a-14,b-13,28,24,'#93492d');rect(a-15,b+7,30,3,'#dcc298');
 rect(a-14,b-11,28,1.9,'#dec294');house(a,b-11,31,23,11,3,1);
}
function stairs(x,y,w=15,h=12){
 rect(x-w/2,y,w,h,'#a19279');
 for(let j=0;j<=h;j+=1.8)line(x-w/2,y+j,x+w/2,y+j,'#e6d4b6',.69);
 for(let i of [-1,1])rect(x+i*w/2-1.2,y,2.4,h+1,'#efe6d4')
}
// 6830...8480 / 2440...4640 in the R35.6 full image. Keep the courtyard behind the double towers open.
put('<g transform="matrix(1 0 -.030 1 90 0)">');
rect(7468,2688,852,895,'#b7a37d',.99);
for(let i=0;i<770;i++){
 let x=7480+rn()*825,y=2695+rn()*876;rect(x,y,2+rn()*50,rn()*14,'#765c3e',rn()*.09);
}
for(let a of [7475,7539,7858,8074,8192]){
 for(let y of [2709,2908,3103,3290,3437]){
  if(a>7478&&a<7858&&y>2840)continue;
  let w=a>7857?116:62;
  if(a==7858)w=213;
  if(a==7539)w=313;
  rect(a,y,w,136,'#bca781');hcorr(a,y,w,11);vcorr(a,y,136,10);hcorr(a,y+134,w,11);vcorr(a+w,y,136,10);
  house(a+w/2,y+32,w<70?36:65,22,11,5);
  if(w>109)house(a+w/2-24,y+100,43,19,9,3);
  for(let i=0;i<8;i++)tree(a+8+rn()*(w-16),y+35+rn()*87,4+rn()*9)
 }
}
for(let j=0;j<78;j++)tree(7995+rn()*297,2685+rn()*880,5+rn()*9);
rect(7532,2924,343,468,'#c7b38f');
for(let i=0;i<600;i++)rect(7542+rn()*300,3020+rn()*361,rn()*24,rn()*9,'#96704e',rn()*.07);
rect(7694,2980,18,633,'#c1a789');
for(let y of [3165,3441,3510])rect(7534,y-4,348,9,'#beaa8e');
for(let x of [7534,7872]){vcorr(x,2886,508,17);vcorr(x+Math.sign(x-7700)*4,3390,164,13)}
for(let y of [2887,2924])hcorr(7534,y,338,13);
for(let k=0;k<23;k++)for(let x of [7550,7858])if(rn()>.3)tree(x+2*rn(),3044+rn()*334,rn()*5+4);
for(let x of [7548,7651,7755,7855])tree(x,2937,7+rn()*4);
rect(7631,2966,144,68,'#dfcda9');rect(7631,3026,144,9,'#b29574');
for(let x of [7663,7742])stairs(x,3032,18,13);
house(7703,2998,161,66,24,12);
for(let [x,y] of [[7563,3000],[7842,3006]]){
 rect(x-33,y-15,66,33,'#e4d5b4');stairs(x-18,y+15,8,7);stairs(x+18,y+15,8,7);
 house(x,y,77,31,14,7)
}
for(let y of [3396,3477]){
 hcorr(7540,y,325,16);house(7702,y,75,31,13,7,2,true)
}
for(let x of [7582,7816]){house(x,3536,46,23,9,5);for(let i=0;i<6;i++)tree(x-29+rn()*54,3550+rn()*36,4+rn()*4)}
// recessed entrance with two L-shaped groups of platforms, not stand-alone gatehouses
rect(7645,3540,111,80,'#c2ad8b');
for(let x of [7668,7735])vcorr(x,3578,41,9);
house(7702,3573,76,29,12,7,3,true);
wall(7478,3614,181);wall(7748,3618,554);
que(7644,3614,-1);que(7746,3619,1);
put('</g>');
let upper=scene;scene='';
// Draw the internal precinct of the monastery, no tower, so the pagoda has an independent silhouette.
put('<g transform="translate(7161.57 4340.22) matrix(1 .077 -.16 1 0 0)">');
rect(-146,-146,292,267,'#c4ac88');
for(let i=0;i<360;i++)rect(-142+rn()*268,-141+rn()*252,rn()*21,3,'#866737',rn()*.1);
for(let x of [-135,135]){
 vcorr(x,-121,223,11);
 for(let y of [-91,-51,36,84])house(x*.79,y,44,18,8,5);
 for(let i=0;i<23;i++){
   let y=-120+214*rn(),xx=x*.5+rn()*x*.36;tree(xx,y,4+rn()*8)
 }
}
hcorr(-136,-132,272,14);hcorr(-135,111,271,13);
rect(-5,-91,10,232,'#c8b595');rect(-142,-4,282,9,'#c0ae90');
rect(-27,-22,54,43,'#cebd9f');stairs(0,20,9,7);
for(let y of [-122,-107]){
 for(let j of [-65,-45,45,65])tree(j,y,9)
}
house(0,-97,86,34,12,7);
house(-145,0,32,20,8,3,2,true);
house(0,129,74,27,10,7,3,true);
put('</g>');
let abbey=scene;
function out(name,x,y,w,h,body){fs.writeFileSync('work/'+name+'.svg','<svg xmlns="http://www.w3.org/2000/svg" width="'+w*2+'" height="'+h*2+'" viewBox="'+[x,y,w,h].join(' ')+'">'+body+'</svg>')}
out('scheme',6830,2440,1650,2200,upper+abbey);
