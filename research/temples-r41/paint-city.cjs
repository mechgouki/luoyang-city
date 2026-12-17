/* Write an artwork overlay. Run node paint-city.cjs > layer.svg and render at 3360x1890. */
const fs=require('fs'), render=require('./draw.js'), frames=require('./frames.json')
const rows=fs.readFileSync(__dirname+'/sites.txt','utf8').trim().split('\n').map(line=>{
  const [id,kind,style,tower,parts]=line.split('|')
  return {id,kind,style,tower,parts}
})
let sheet='<svg xmlns="http://www.w3.org/2000/svg" width="3360" height="1890" viewBox="0 0 3360 1890" stroke-linejoin="round">'
let seed=4152
const rand=()=>(seed=seed*48271%2147483647)/2147483647
for(const row of rows){
 if(!frames[row.id])continue
 const [x,y,w,h]=frames[row.id]
 if(row.id==='T01'){
   // Keep the original nine eaves and the two gates and hall visible at this scale.
   sheet+='<g id="T01" fill="#5c4c3b" stroke="#c2a471" stroke-width=".6">'
   for(const [x0,y0] of [[1542,918],[1540,927],[1537,953],[1536,962],[1589,921],[1586,955],[1585,964]]){
     sheet+='<path d="M'+x0+' '+y0+'l6 1 -1 8 -6 -1z"/><path stroke="#988166" d="M'+(x0+3)+' '+(y0+1)+'l-1 6"/>'
   }
   sheet+='</g>'
   continue
 }
 let art=render(row,{tiny:true}).art
 art=art.replaceAll('#ecdcbb','#a8986e').replaceAll('#e8d1aa','#c8a777').replaceAll('#f2dfb9','#e2be8a')
 art=art.replaceAll('#c8a777','#ae8958').replaceAll('#736c5d','#50423a').replaceAll('#a8986e','#747047').replaceAll('#689b91','#476e5a')
   .replace('fill="#747047"','fill="#746540" fill-opacity=".52"').replace('fill="#ae8958"','fill="#b4936b" fill-opacity=".69"')
 let garden=''
 for(let i=0;i<174;i++){
   let a=i%4,b=rand()*54,l=rand()*418+4
   let u=a===0?b:a===1?440-b:l,v=a===2?b:a===3?440-b:l
   if((u>175&&u<265&&v>300)||(u<4||u>436||v>435||v<4))continue
   let c=['#8a8344','#595628','#406045','#535934','#ab9858'][i%5]
   garden+='<circle cx="'+(u-6)+'" cy="'+(v+3)+'" r="15" fill="#4c4330" opacity=".58"/><circle cx="'+u+'" cy="'+v+'" r="12" fill="'+c+'"/><circle cx="'+(u+3)+'" cy="'+(v-4)+'" r="8" opacity=".50" fill="#988a50"/>'
 }
 sheet+='<g id="'+row.id+'" transform="translate('+(x-w/2)+' '+(y-h/2)+') scale('+(w/440)+' '+(h/442)+')" opacity="'+(row.id==='T70'?.69:.97)+'">'+art+garden+'</g>'
}
process.stdout.write(sheet+'</svg>')
