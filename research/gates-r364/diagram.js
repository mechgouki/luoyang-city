'use strict';
// Both coordinates are projected directly from the same archived vertices.
// Never build a path from a pair of endpoints.
function makePlate(row, mode, focus) {
  const flat = mode === 'plan', space = flat ? 'ground' : 'pixel';
  const gap = row.gaps.find(g => g.id === focus);
  let [x,y,w,h] = row.crop;
  x += w/2; y += h/2;
  if (flat) [x,y,w] = row.plane;
  if (gap) {
    const [[a,b],[c,d]] = gap[space];
    x = (a+c)/2; y = (b+d)/2;
    w = Math.min(w * .9, Math.max(w * .22, 2.28 * Math.hypot(a-c,b-d)));
  }
  const frame = [x-w/2,y-w*.35,w,w*.7];
  if (mode === 'art') return {frame,svg:''};
  const round = n => Math.round(n*100)/100;
  const at = ([a,b]) => [round(500+(a-x)*1000/w),round(350+(b-y)*(flat?-1:1)*1000/w)];
  const ink = '#203e39', red = '#973b26', paper = '#fffdf3';
  const colors = {water:'#147382',road:'#ad5228',bridge:'#714786',wall:'#535349'};
  const words = (x,y,t,size=23,color=ink,anchor='middle') =>
    `<text x="${x}" y="${y}" text-anchor="${anchor}" fill="${color}" font-family="Noto Sans CJK SC,Microsoft YaHei,sans-serif" font-size="${size}">${t}</text>`;
  const line = (points,stroke,width,more='') =>
    `<polyline points="${points.map(p=>p.join(',')).join(' ')}" stroke="${stroke}" stroke-width="${width}" fill="none" ${more}/>`;
  let s = '';
  if (flat) {
    s += '<rect width="1000" height="700" fill="#f9f6ea"/>';
    const step = [10,20,50,100,200,500].filter(v=>v<=w*.22).pop() || 10;
    const dx = 1000*step/w;
    for (let i = Math.floor((x-w*.5)/step); i*step < x+w*.5; i++) {
      const u = at([i*step,0])[0];
      s += line([[u,0],[u,700]],'#dddace',1.4);
    }
    for (let i = Math.floor((y-w*.35)/step); i*step < y+w*.35; i++) {
      const v = at([0,i*step])[1];
      s += line([[0,v],[1000,v]],'#dddace',1.4);
    }
    s += '<path d="M928 68L910 129L928 117L946 129Z" fill="#203e39"/><path d="M928 79V114L941 123Z" fill="#fffdf3"/>';
    s += words(928,52,'北',25);
    s += `<rect x="22" y="594" width="${Math.max(dx+35,220)}" height="87" fill="#f9f6ea"/>`;
    s += line([[40,642],[40,655],[40+dx,655],[40+dx,642]],ink,4);
    s += line([[40,650],[40+dx/2,650]],ink,6);
    s += words(40,630,'图面 '+step+' 米',22,ink,'start');
  } else {
    s += '<rect width="1000" height="700" fill="#102b24" opacity=".22"/>';
  }
  for (const segment of row.lines) {
    const pts = segment[space].map(at);
    const wall = segment.kind==='wall', width = wall ? 15 : 7;
    const dash = segment.grade==='C' ? 'stroke-dasharray="16 9"' : '';
    s += `<g data-line="${segment.id}"><title>${segment.name} · ${segment.id} · ${segment.grade}</title>`;
    s += line(pts,paper,width+5,`opacity=".88" ${dash}`);
    s += line(pts,colors[segment.kind],width,dash)+'</g>';
  }
  if (row.mark && !gap) {
    const [a,b]=at(flat?row.mark.world:row.mark.pixel);
    s += `<path d="M${a} ${b-12}l12 12 -12 12 -12 -12Z" fill="${ink}" stroke="${paper}" stroke-width="3"/>`;
    s += line([[a-10,b-11],[a-110,b-116],[a-160,b-116]],paper,5);
    s += line([[a-10,b-11],[a-110,b-116],[a-160,b-116]],ink,2);
    s += `<rect x="${a-273}" y="${b-140}" width="141" height="47" fill="${paper}"/>`+words(a-202,b-107,'东阳门符',24);
  }
  if (row.picture_only && !flat && !gap) {
    const [a,b]=at(row.picture_only);
    s += `<rect x="${a-326}" y="${b-22}" width="198" height="47" fill="${paper}"/>`+words(a-227,b+10,'画中门影  →',24);
  }
  for (const [i,g] of row.gaps.entries()) {
    if (gap && g!==gap) continue;
    const pts=g[space].map(at);
    const [a,b]=pts[i===0?1:0];
    const side = i===0 ? -1 : 1;
    const cx = side<0 ? 177 : 823;
    const cy = gap ? 350 : ({D19:511,D03:173,D17:93,D14:310,D15:119,D16:553})[g.id];
    const leader = [[cx-side*124,cy],[cx-side*151,cy],[a+side*14,b]];
    s += `<g data-gap="${g.id}"><title>${g.id} · ${g.name}</title>`;
    s += line(leader,paper,6) + line(leader,ink,2.6);
    s += `<rect x="${cx-134}" y="${cy-30}" width="268" height="60" fill="${ink}" stroke="${paper}" stroke-width="2"/>`;
    s += words(cx,cy+9,g.id+'　'+g.name,26,paper);
    for (const [u,v] of pts) {
      s += `<circle cx="${u}" cy="${v}" r="8.5" fill="${paper}" stroke="${red}" stroke-width="4"/>`;
    }
    s += '</g>';
  }
  const desc = row.name+' · '+(flat?'平面':'鸟瞰叠图')+' · '+(gap ? gap.name : row.observe);
  const svg = `<svg xmlns="http://www.w3.org/2000/svg" role="img" aria-label="${desc}" width="1000" height="700" viewBox="0 0 1000 700" overflow="hidden"><title>${desc}</title>${s}</svg>`;
  return {frame,svg};
}
