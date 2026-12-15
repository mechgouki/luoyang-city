import fs from 'node:fs';
import zlib from 'node:zlib';
const all=zlib.gunzipSync(fs.readFileSync('input/old.svgz')).toString('utf8').trim().replace(/<\/svg>$/,'');
const [d,...ls]=all.split(/(?=<g inkscape:groupmode="layer")/g);
const defs=d.replace('width="15360" height="8640" viewBox="0 0 15360 8640"', 'width="1650" height="2200" viewBox="6830 2440 1650 2200"');
if(ls.length!==11) throw Error('expected 11 series');
for(let s of ls){
 const k=s.match(/ id="(.*?)"/)[1];
 if(['groves','trees'].includes(k))s=s.replace(/<use [^>]*?transform="translate\(([-\d.]+) ([-\d.]+)\)[^>]*\/>/g,(ref,u,v)=>u>6430&&u<8880&&v>2040&&v<5040?ref:'')
 fs.writeFileSync('work/layers/'+k+'.svg',defs+s+'</svg>')
}
