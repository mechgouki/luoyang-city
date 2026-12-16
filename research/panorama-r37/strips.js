/* R37 | A 96-MCU restart interval makes each strip separately decodable.
   Rearrange compressed data only. No canvas size limit, re-encoding or metadata changes. */
'use strict';
const Strips = (() => {
  function split(bytes, w, h) {
    const view = new DataView(bytes.buffer, bytes.byteOffset, bytes.byteLength);
    const check = yes => { if (!yes) throw new Error('分幅 JPEG 格式不符') };
    check(view.getUint16(0) === 0xffd8);
    let hOffset, interval, start = 2;
    while(start < bytes.length) {
      check(bytes[start] === 255);
      const kind = bytes[start+1], len = view.getUint16(start+2);
      if(kind === 0xc0) {
        hOffset = start + 5;
        check(view.getUint16(hOffset)===h && view.getUint16(hOffset+2)===w && bytes[start+11]===0x22);
      }
      if(kind === 0xdd) interval = view.getUint16(start+4);
      start += len + 2;
      if(kind === 0xda) break;
    }
    check(hOffset && interval === 96);
    const head = new Uint8Array(bytes.subarray(0,start)), parts=[];
    let j = start;
    for(let i=start;i<bytes.length;i++) {
      if(bytes[i]!==255)continue;
      if(bytes[i+1]===0) {i++;continue}
      check(bytes[i+1]===(i===bytes.length-2?0xd9:0xd0+parts.length%8));
      parts.push(bytes.subarray(j,i)); i++;j=i+1;
    }
    check(parts.length===w*h/(16*1536) && j===bytes.length);
    return {head, hOffset, parts};
  }
  function pack(header, parts, w, h) {
    const out=new Uint8Array(header.head.length+parts.reduce((s,p)=>s+p.length+2,0));
    out.set(header.head);
    const v=new DataView(out.buffer);
    v.setUint16(header.hOffset,h);v.setUint16(header.hOffset+2,w);
    let offset=header.head.length;
    for(let i=0;i<parts.length;i++) {
      const s=parts[i]; out.set(s,offset);offset+=s.length;
      out[offset++]=255;out[offset++]=i===parts.length-1?0xd9:0xd0+i%8;
    }
    return out;
  }
  function tiles(master) {
    const h=split(master,15360,8640);
    return Array.from({length:90},(_,i)=>pack(h,Array.from({length:60},(_,r)=>
        h.parts[600*Math.floor(i/10)+10*r+i%10]),1536,960));
  }
  function city(files) {
    if(files.length!==90)throw new Error('全城分幅不全');
    const blocks=files.map(f=>split(f,1536,960));
    return pack(blocks[0],Array.from({length:5400},(_,i)=>
      blocks[10*Math.floor(i/600)+i%10].parts[Math.floor(i/10)%60]),15360,8640);
  }
  return {city,tiles};
})();
if(typeof module!=='undefined')module.exports=Strips;
