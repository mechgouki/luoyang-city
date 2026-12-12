'use strict';
const $ = id => document.getElementById(id);
const windows = {
    city: ['全城', [-5300,-7500,6900,2600], 'S26-XUAN-APP', '由北向南依次看宫城、永宁寺和洛水。外围线迹可在全域查看。'],
    court: ['宫城与永宁寺', [-450,-2000,1470,490], 'R02-P01', '寺院位于纵道以西。转为垂直俯视可分辨塔基、佛殿与寺南门。'],
    temple: ['永宁寺', [-130,-1860,435,-1310], 'YN11-ROAD-JINYANG-W-P01', '由南向北看寺门、塔基、佛殿。降低俯角可看九层塔的示意体量，垂直俯视可核对建筑落点。'],
    south: ['宣阳门外', [-1300,-4850,2450,-1920], 'S26-XUAN-APP', '纵道、门外御道、跨河候选段各有独立图源。原图断口均保留。'],
    river: ['永桥两岸', [-200,-4890,1190,-3390], 'S26-YONG-CROSS', '青色虚线为 2025 年水带中线，深蓝为图 3.6 里的两岸。圆圈标出轴路和渡河段笔端。'],
    all: ['全域', [-10500,-8000,17600,3000], 'SLW01', '包括原图可转入同一坐标的远郊线迹。原图分期不同，线条叠合仅供比读。']
};
const picks = ['R01-P03','S26-XUAN-APP','S26-YONG-CROSS','S26-SIYI-APP'];
let study, scope, chosen;
const map = $('map');
function element(tag, attrs, parent = map) {
    const node = document.createElementNS('http://www.w3.org/2000/svg', tag);
    for (const [name,value] of Object.entries(attrs)) node.setAttribute(name, value);
    parent.append(node);
    return node;
}
function draw() {
    if (!study) return;
    const width = map.clientWidth, height = map.clientHeight;
    const [left,bottom,right,top] = windows[scope][1];
    const radians = Number($('tilt').value) * Math.PI / 180;
    const sin = Math.sin(radians), cos = Math.cos(radians);
    const scale = Math.min((width-26)/(right-left),(height-34)/((top-bottom)*sin));
    const project = ([e,n,z=0]) => [width/2+(e-(left+right)/2)*scale,
        height/2-((n-(bottom+top)/2)*sin+z*cos)*scale];
    map.replaceChildren();
    map.setAttribute('viewBox', [0,0,width,height].join(' '));
    const path = (points,attrs,tag='polyline') => element(tag, {
        points:points.map(p=>project(p).join(',')).join(' '), fill:'none', 'stroke-linejoin':'round', ...attrs
    });
    function dot(point,r,attrs) {
        const [cx,cy] = project(point);
        return element('circle',{cx,cy,r,...attrs});
    }
    for (const item of study.features) {
        const {type,coordinates} = item.geometry;
        const dashed = /underground|outer-city/.test(item.id);
        if (type==='Point') {
            if (scope==='court') dot(coordinates,2,{fill:'#355949'});
            continue;
        }
        for (const line of type==='LineString'?[coordinates]:coordinates) {
            path(line,{stroke:'#445d4a','stroke-width':dashed?1.3:1.9,
                'stroke-dasharray':dashed?'5 4':'none',fill:type==='Polygon'?'#b9c8ae':'none'});
        }
    }
    const selected = study.segments[chosen];
    const segments = Object.values(study.segments).filter(s=>s!==selected);
    for (const s of [...segments,selected]) {
        if (!$(s.domain).checked) continue;
        const emphasis = s===selected;
        const ink = s.domain==='water'?'#227894':'#b37442';
        const color = emphasis?'#af3021':s.id==='SLW01'?'#168a86':ink;
        const attrs = {stroke:color, 'stroke-width':emphasis?3.6:s.domain==='water'?2:1.6,
            'data-id':s.id, 'stroke-dasharray':s.id==='SLW01'?'6 4':'none'};
        const shape = s.world.length===1?dot(s.world[0],3,{...attrs,fill:'#fff'}):path(s.world,attrs);
        element('title',{},shape).textContent=s.name;
        if (emphasis || (['river','south'].includes(scope) && picks.includes(s.id))) {
            for (const p of [s.world[0],s.world.at(-1)]) {
                dot(p,emphasis?3.6:2.6,{stroke:color,fill:'#f9f7ef','stroke-width':1.5,'data-id':s.id});
            }
        }
    }
    if ($('mass').checked && +$('tilt').value<90) {
        const depth = m=>m.world_vertices.reduce((a,[,n,z])=>a+n*cos-z*sin,0)/m.world_vertices.length;
        const meshes = [...study.meshes].sort((a,b)=>depth(b)-depth(a));
        for (const m of meshes) {
            const roof = m.part.startsWith('roof');
            const fill = roof?'#44534e':m.part.startsWith('body')?'#a04a34':'#bda98a';
            path(m.world_vertices,{fill:m.primitive==='polygon'?fill:'none',stroke:'#5a5446',
                 'stroke-width':0.45, 'pointer-events':'none', opacity:m.opacity},m.primitive);
        }
    }
    const label = (x,y,name,size=13) => element('text',{x,y,fill:'#203f36','font-size':size}).textContent=name;
    const labels = {city:['geo-taiji-hall-reference','geo-yongning-pagoda-reference','geo-jianchun-gate'],
        court:['geo-taiji-hall-reference','geo-changhe-palace-gate','geo-yongning-pagoda-reference']};
    const names = {'geo-taiji-hall-reference':'太极殿','geo-changhe-palace-gate':'阊阖门',
        'geo-yongning-pagoda-reference':'永宁寺','geo-jianchun-gate':'建春门'};
    for(const key of labels[scope]||[]) {
        const [x,y]=project(study.features.find(f=>f.id===key).geometry.coordinates);
        label(x+(key.includes('yongning')?-49:9),y+3,names[key]);
    }
    if (scope==='temple') {
        for (const [id,name] of [['BUDDHA-HALL','佛殿'],['TOWER-PLINTH','塔基'],['GATE-S','南门']]) {
            const feature=study.features.find(f=>f.id==='r11-yongning-YN11-'+id);
            const [x,y]=project(feature.geometry.coordinates[0][0]);
            label(x+42,y+4,name);
        }
    }
    if ($('water').checked && ['river','south','city'].includes(scope)) {
        const [x,y] = project(study.segments['S26-YONG-CROSS'].world[1]);
        label(x+14,y+12,'洛水');
    }
    label(14,24,'北 ↑');
    $('angle').value = $('tilt').value + '°';
}
function paragraph(parent,text) {
    const p = document.createElement('p');
    p.textContent=text;
    parent.append(p);
    return p;
}
function sourceLink(parent,params,text) {
    const link = document.createElement('a');
    link.href='../luoyang-roads-water-r26.html#view=plan&'+params;
    link.textContent=text;
    parent.append(link);
}
function show(sync=true) {
    $('where').textContent=windows[scope][0];
    $('guide').textContent=windows[scope][3];
    for(const b of document.querySelectorAll('[data-window]')) b.setAttribute('aria-pressed', b.dataset.window===scope);
    $('choose').value=chosen;
    const s=study.segments[chosen], detail=$('detail');
    detail.replaceChildren();
    paragraph(detail,s.name+' · '+s.id);
    paragraph(detail,s.period);
    paragraph(detail,s.limits);
    sourceLink(detail,'record='+encodeURIComponent(s.records[0])+'&segment='+encodeURIComponent(chosen),'查原图与端点 ↗');
    if(!$(s.domain).checked) paragraph(detail,'所选图层已隐藏。');
    if(sync) {
        const hash=new URLSearchParams({area:scope,angle:$('tilt').value,segment:chosen,
            hidden:['road','water','mass'].filter(k=>!$(k).checked).join(',')});
        history.replaceState(null,'','#'+hash.toString());
    }
    draw();
}
function pick(key,area) {
    if(area) scope=area;
    chosen=key;
    $(study.segments[key].domain).checked=true;
    show();
}
function restore() {
    const params=new URLSearchParams(location.hash.slice(1));
    scope=Object.hasOwn(windows,params.get('area'))?params.get('area'):'city';
    $('tilt').value=params.get('angle')||60;
    chosen=Object.hasOwn(study.segments,params.get('segment'))?params.get('segment'):windows[scope][2];
    const hidden=(params.get('hidden')||'').split(',');
    for(const key of ['road','water','mass']) $(key).checked=!hidden.includes(key);
    show(false);
}
function zoomSouth(id,area) {
    $('water').checked=$('road').checked=true;
    pick(id,area);
    $('windows').scrollIntoView({block:'start'});
}
function init(data) {
    study=data;
    for(const s of Object.values(data.segments)) $('choose').add(new Option(s.id+'　'+s.name,s.id));
    for(const pair of data.checks) {
        const article=document.createElement('article');
        const title=document.createElement('h3');
        title.textContent=pair.title;
        article.append(title);
        paragraph(article,(pair.same_frame?'同图分段。':'跨图比读。')+pair.note);
        for(const id of [pair.start,pair.end]) {
            const button=document.createElement('button');
            button.textContent=id;
            button.onclick=()=>zoomSouth(id,pair.same_frame?'river':'south');
            article.append(button);
        }
        $('checks').append(article);
    }
    $('difference').textContent='将张炜论文图 3.6 中的渡河候选段从北到南记为 0% 到 100%。在该段两端的平均横坐标处，Sun、Liu 2025 年图 4 的水带中线落在约 '+
        Math.round(data.river.fraction*100)+'% 处，偏向北端。这个差异反映两图的画法和套合误差，实际古岸仍待查证。';
    $('scale-check').textContent='中线与候选段北端在绘图坐标中相差约 '+Math.round(data.river.north_offset_drawing_m)+
        ' 米。图 3.6 用东阳门、西明门两处图符检查套合，均方根差为 '+data.river.comparison_fit.holdout_rms_m+
        ' 米，已大于这段图面差值。城南位于这些图符范围之外，桥头位置继续留缺。';
    $('compare').onclick=()=>zoomSouth('SLW01','river');
    for (const [id,r] of Object.entries(data.records)) {
        const row=document.createElement('p');
        sourceLink(row,'record='+id,id+' '+r.name);
        row.append('　'+data.labels[r.disposition]+'。'+r.missing);
        $('records').append(row);
    }
    for (const button of document.querySelectorAll('[data-window]')) button.onclick=()=>{
        const area=button.dataset.window;
        pick(windows[area][2],area);
    };
    $('choose').onchange=()=>{
        const id=$('choose').value;
        const [left,bottom,right,top]=windows[scope][1];
        const visible=study.segments[id].world.some(([x,y])=>x>=left && x<=right && y>=bottom && y<=top);
        pick(id,visible?scope:'all');
    };
    map.onclick=e=>{if(e.target.dataset.id) pick(e.target.dataset.id)};
    for (const id of ['road','water','mass','tilt']) $(id).oninput=()=>show();
    $('flat').onclick=()=>{$('tilt').value=90;show()};
    window.addEventListener('hashchange',restore);
    new ResizeObserver(draw).observe(map);
    restore();
}
fetch('study.json').then(r=>r.json()).then(init).catch(err=>{
    $('guide').textContent='载入失败，请重新打开本页。';
    console.error(err);
});
