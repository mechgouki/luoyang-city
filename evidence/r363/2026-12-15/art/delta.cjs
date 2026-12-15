// node art/delta.cjs old.jpg new.jpg path/to/places-r363
const fs = require('fs'), path = require('path');
const [a,b,root] = process.argv.slice(2);
const codec = require(path.resolve(root,'city.js'));
const original = fs.readFileSync(a), result=fs.readFileSync(b);
const base=codec.unpack(original), dest=codec.unpack(result);
const index=new Uint32Array(1<<24);
const key=(buf,i,s)=>Math.imul((((buf[i]<<24)|(buf[i+1]<<16)|(buf[i+2]<<8)|buf[i+3])<<s)|(buf[i+4]>>>(8-s)),0x9e3779b1)>>>8;
for(let i=0;i+12<base.length;i+=4)index[key(base,i,0)]=i+1;
let parts=[],last=0;
function add(x){let f=Buffer.alloc(4);f.writeUInt32LE(x);parts.push(f);}
function literal(end){
  if(end===last)return;
  add(0xffffffff);add(end-last);parts.push(dest.subarray(last,end));
}
add(result.length);
let i=0;
while(i+20<dest.length){
  let end=i;
  for(let s=0;s<8;s++){
    const j=index[key(dest,i,s)]-1;
    if(j<1)continue;
    const start=j*8-s,offset=start>>>3,shift=start%8;
    while(end<dest.length&&offset+end-i<base.length){
      const k=offset+end-i;
      if(dest[end]!==(((base[k]<<shift)|(base[k+1]>>>(8-shift)))&255))break;
      end++;
    }
    if(end-i>=24){literal(i);add(start);add(end-i);last=end;break;}
    end=i;
  }
  i=Math.max(end,i+1);
}
literal(dest.length);
const patch=Buffer.concat(parts);
const out=Buffer.from(codec.apply(original,patch));
if(!result.equals(out))throw Error('JPEG replay mismatch');
fs.writeFileSync(path.resolve(root,'city.dat'),patch);
console.log(JSON.stringify({patch:patch.length,bytes:out.length,verified:true}));
