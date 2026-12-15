// R35.6 and R36.3 use the same single-scan JPEG header and quantization.
// Copy matching runs in the entropy stream, with shifts of up to seven bits.
// This preserves all original coefficients outside the ten registered frames.
'use strict';
const CityImage = (() => {
  const header = 623;
  function unpack(jpeg) {
    if (jpeg[609] !== 255 || jpeg[610] !== 218 || jpeg.at(-1) !== 217)
      throw Error('无法识别底图版本');
    const scan = new Uint8Array(jpeg.length);
    let end = 0;
    for (let i = header; i < jpeg.length - 2; i++) {
      const value = scan[end++] = jpeg[i];
      if (value === 255 && jpeg[++i] !== 0) throw Error('底图数据不完整');
    }
    return scan.subarray(0, end);
  }
  function apply(original, patch) {
    const base = unpack(original);
    const view = new DataView(patch.buffer, patch.byteOffset, patch.byteLength);
    let pos = 0;
    const u32 = () => { const v = view.getUint32(pos,true); pos += 4; return v; };
    const size = u32();
    if (size !== 31597499) throw Error('全图长度不符');
    const jpg = new Uint8Array(size);
    jpg.set(original.subarray(0, header));
    let end = header;
    while (pos < patch.length) {
      const start = u32(), length = u32();
      if (!length || end + length > size) throw Error('图块长度不符');
      const shift = start % 8;
      const data = start === 0xffffffff ? patch : base;
      const first = data === patch ? pos : start >>> 3;
      if (data === patch) pos += length;
      if (first + length > data.length) throw Error('图块缺失');
      for (let i = first; i < first + length; i++) {
        const value = data === patch || !shift ? data[i] :
          ((data[i] << shift) | (data[i+1] >>> (8-shift))) & 255;
        jpg[end++] = value;
        if (value === 255) jpg[end++] = 0;
      }
    }
    if (end !== size-2) throw Error('全图不完整');
    jpg[end] = 255;
    jpg[end+1] = 217;
    return jpg;
  }
  async function digest(data) {
    const bytes = new Uint8Array(await crypto.subtle.digest('SHA-256', data));
    return Array.from(bytes, v => v.toString(16).padStart(2,'0')).join('');
  }
  async function compose(data, update) {
    const get = async (path, hash) => {
      const response = await fetch(path);
      if (!response.ok) throw Error('下载中断');
      const buf = new Uint8Array(await response.arrayBuffer());
      if (await digest(buf) !== hash) throw Error('下载校验未通过');
      return buf;
    };
    const [base,delta] = await Promise.all([
      get('../light-r356/master.jpg', data.old_sha256), get('city.dat', data.delta_sha256)
    ]);
    update();
    const jpg = apply(base, delta);
    if (await digest(jpg) !== data.new_sha256) throw Error('精绘全图校验未通过');
    return new Blob([jpg], {type:'image/jpeg'});
  }
  return {unpack,apply,compose};
})();
if (typeof module !== 'undefined') module.exports = CityImage;
