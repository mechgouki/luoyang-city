import fs from 'node:fs';
const {items}=JSON.parse(fs.readFileSync('city/research/axis-r36/audit.json','utf8'));
const sea='#0f3532',paper='#fff7e4',sand='#e8c281',paint=['#a43e2c','#254f82','#245945'];
const code=['本轮精绘','保留疑问','后续处理'];
// All label offsets are in the reduced (4K) frame. The numbered disc is exactly on each target.
const positions=[[-188,-121],[202,-114],[212,-12],[185,35],[-160,-66],[-164,-13],[163,-89],[-195,19],[165,53],[175,14],[190, -42],[169,-63],[-186,-36],[-155,77],[171,47],[160,-92]];
let s='<svg width="3840" height="2160" viewBox="0 0 3840 2160" xmlns="http://www.w3.org/2000/svg"><g font-family="Noto Sans CJK SC">';
function text(x,y,t,size,color=paper,weight=400,center=false,spacing=0){
 s+='<text x="'+x+'" y="'+y+'" fill="'+color+'" font-weight="'+weight+'" text-anchor="'+(center?'middle':'start')+'" font-size="'+size+'" letter-spacing="'+spacing+'">'+t+'</text>';
}
function rect(x,y,w,h,c,op=1,r=0){
 s+='<rect x="'+x+'" y="'+y+'" width="'+w+'" height="'+h+'" fill="'+c+'" opacity="'+op+'" rx="'+r+'"/>';
}
function disc(x,y,r,fill,w=3.5,stroke=paper){s+='<circle cx="'+x+'" cy="'+y+'" r="'+r+'" stroke="'+stroke+'" stroke-width="'+w+'" fill="'+fill+'"/>'}
function leader(x,y,dx,dy){
 let path='M'+x+' '+y+' L'+(x+dx*.68)+' '+(y+dy)+' H'+(x+dx);
 for(const [c,w] of [[sea,6],[paper,3.4]])s+='<path d="'+path+'" fill="none" stroke-linejoin="round" stroke-width="'+w+'" stroke="'+c+'"/>';
}
rect(56,54,1110,156,sea,.95);rect(56,54,11,156,sand);
text(101,116,'北魏洛阳',42,sand,700,false,5);text(337,117,'全城审图',52,paper,700,false,6);
text(929,114,'R36.1',40,paper,500,false,4);
text(105,169,'初秋晨光　·　由南望北　　/　　原图 R35.6　　/　　516 至 528 年河阴之变前',24,paper);
rect(2880,2034,896,70,sea,.9);text(2912,2079,'编号指向复核部位。建筑与地貌的证据等级请查对应条目。',25,'#d3ded1');
rect(2710,57,1060,112,sea,.95);
code.forEach((g,i)=>{
 let x=2768+i*347;
 disc(x,113,29,paint[i],2.5);text(x,123,'0'+items.filter(t=>t.group===g).length,26,paper,700,true);text(x+53,124,g,32,paper,500,false,3);
});
items.forEach((d,i)=>{
 let x=d.pixel[0]/4,y=d.pixel[1]/4,[dx,dy]=positions[i],w=30.5*d.title.length+51,t=x+dx-(dx<0?w:0),b=y+dy-29,c=paint[code.indexOf(d.group)];
 leader(x,y,dx,dy);rect(t+3,b+4,w,58,sea,.54,6);rect(t,b,w,58,paper,.98,5);
 rect(t+(dx<0?w-9:0),b,9,58,c);text(t+(dx<0?18:26),b+40,d.title,29,c,700,false,1);
 disc(x+1,y+2,29,sea,1.2,sea);disc(x,y,27,c);text(x,y+9.8,d.id,26,paper,700,true)
});
rect(58,2034,896,70,sea,.9);text(90,2079,'图上圆心与全幅像素对应　　·　　方向可比，地面距离请查平面图',24,paper);
s+='</g></svg>';fs.writeFileSync('work/map.svg',s)
