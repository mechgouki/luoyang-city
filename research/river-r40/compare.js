(() => {
    'use strict';
    const $ = id => document.getElementById(id);
    const stage = $('stage'), line = $('line'), label = $('factor');
    const views = [...$('locations').querySelectorAll('a')];
    const versions = [...document.querySelectorAll('[data-split]')];
    const imgs = [$('before'), $('after')];
    const W = 1672, H = 941;
    const clamp = (n, low, high) => Math.min(high, Math.max(n, low));
    const contacts = new Map();
    let active, cx, cy, zoom, fraction = 50, width, height, fit;
    let drag, tap, initial = true;

    function draw() {
        const unit = fit * zoom;
        const halfX = Math.min(W / 2, width / unit / 2);
        const halfY = Math.min(H / 2, height / unit / 2);
        cx = clamp(cx, halfX, W - halfX);
        cy = clamp(cy, halfY, H - halfY);
        for (const img of imgs) {
            img.style.width = W * unit + 'px';
            img.style.height = H * unit + 'px';
            img.style.transform = 'translate(' + (width/2 - cx*unit) + 'px,' + (height/2 - cy*unit) + 'px)';
        }
        label.textContent = +(zoom.toFixed(1)) + '×';
        $('out').disabled = zoom <= 1;
        $('in').disabled = zoom >= 14;
    }

    function split(value) {
        fraction = clamp(Math.round(value), 0, 100);
        stage.style.setProperty('--split', fraction + '%');
        line.setAttribute('aria-valuenow', fraction);
        line.setAttribute('aria-valuetext', '上版 ' + fraction + '%，R40 ' + (100 - fraction) + '%');
        line.hidden = fraction === 0 || fraction === 100;
        $('left-label').hidden = fraction < 21;
        $('right-label').hidden = fraction > 79;
        for (const b of versions) {
            b.setAttribute('aria-pressed', +b.dataset.split === (line.hidden ? fraction : 50));
        }
    }

    function focus() {
        const [x,y,w,h] = active.dataset.box.split(',').map(Number);
        cx = x + w/2;
        cy = y + h/2;
        zoom = clamp(Math.min(width/w, height/h) / fit, 1, 14);
        initial = true;
        draw();
    }

    function route() {
        active = views.find(v => v.hash === location.hash) || views[0];
        stage.dataset.region = active.hash.substring(1);
        width = stage.clientWidth;
        height = stage.clientHeight;
        fit = Math.min(width/W, height/H);
        for (const v of views) {
            if (active === v) v.setAttribute('aria-current','location');
            else v.removeAttribute('aria-current');
        }
        $('name').textContent = active.dataset.title;
        $('note').textContent = active.dataset.note;
        $('evidence').href = active.dataset.url;
        $('evidence').textContent = active.dataset.link + ' ↗';
        document.title = active.textContent.trim() + ' · 洛水北望 | 北魏洛阳文献地图';
        focus();
    }
    function resize() {
        width = stage.clientWidth; height = stage.clientHeight;
        if (!width || !height) return;
        fit = Math.min(width / W, height / H);
        if (!active) route();
        else if (initial) focus();
        else draw();
    }
    function scale(value,x=width/2,y=height/2) {
        initial = false;
        const target = clamp(value,1,14);
        const delta = (1/zoom - 1/target) / fit;
        cx += (x-width/2)*delta;
        cy += (y-height/2)*delta;
        zoom = target;
        draw();
    }
    function reset() { focus(); split(50); }
    function pair() {
        const [a,b] = contacts.values();
        return {x:(a.x+b.x)/2, y:(a.y+b.y)/2, d:Math.max(4,Math.hypot(b.x-a.x,b.y-a.y))};
    }
    function point(e) {
        const rect = stage.getBoundingClientRect();
        return {x:e.clientX-rect.left, y:e.clientY-rect.top};
    }
    stage.addEventListener('pointerdown', e => {
        if (e.button !== 0 || contacts.size > 1) return;
        const p = point(e);
        stage.setPointerCapture(e.pointerId);
        contacts.set(e.pointerId,p);
        if (contacts.size === 2) {
            drag = {kind:'pinch',...pair()};
            tap = null;
        } else {
            drag = {kind:line.contains(e.target) ? 'split' : 'pan', start:p, moved:false};
            if (drag.kind === 'pan') stage.classList.add('moving');
        }
    });
    stage.addEventListener('pointermove', e => {
        if (!contacts.has(e.pointerId)) return;
        const old = contacts.get(e.pointerId), p = point(e);
        contacts.set(e.pointerId,p);
        if (contacts.size === 2) {
            const next = pair();
            scale(zoom * next.d / drag.d, next.x, next.y);
            cx -= (next.x-drag.x)/(fit*zoom);
            cy -= (next.y-drag.y)/(fit*zoom);
            drag = {kind:'pinch', ...next};
            draw();
        } else if (drag.kind === 'split') {
            split(clamp(p.x / width * 100, 3, 97));
        } else {
            if (Math.hypot(p.x-drag.start.x,p.y-drag.start.y)>3) drag.moved = true;
            if (drag.moved) {
                initial=false;
                cx-=(p.x-old.x)/(fit*zoom);
                cy-=(p.y-old.y)/(fit*zoom);
                draw();
            }
        }
    });
    function release(e) {
        if (!contacts.delete(e.pointerId)) return;
        stage.classList.remove('moving');
        if (contacts.size) {
            drag={kind:'pan',start:[...contacts.values()][0],moved:true};
        } else if (e.type==='pointerup' && drag.kind === 'pan' && !drag.moved) {
            const p=point(e), now=performance.now();
            if (tap && now-tap.time<360 && Math.hypot(tap.x-p.x,tap.y-p.y)<26) {
                scale(zoom>10?zoom/2:zoom*1.85,p.x,p.y);
                tap=null;
            } else tap={...p,time:now};
        } else tap=null;
    }
    for (const event of ['pointerup','pointercancel','lostpointercapture']) stage.addEventListener(event,release);
    stage.addEventListener('wheel',e=>{
        if (!e.ctrlKey && !stage.matches(':focus-within')) return;
        e.preventDefault();
        const p=point(e);
        scale(zoom*Math.exp(-e.deltaY*.0025),p.x,p.y);
    },{passive:false});
    line.addEventListener('keydown',e=>{
        const keys={ArrowRight:4,ArrowUp:4,ArrowLeft:-4,ArrowDown:-4,Home:-100,End:100};
        if (!Object.hasOwn(keys,e.key)) return;
        e.preventDefault(); e.stopPropagation(); split(fraction+keys[e.key]);
        if (line.hidden) versions.find(b => +b.dataset.split===fraction).focus();
    });
    stage.addEventListener('keydown',e=>{
        const dir={ArrowRight:[1,0],ArrowLeft:[-1,0],ArrowDown:[0,1],ArrowUp:[0,-1]}[e.key];
        if (dir) {
            initial=false;
            cx+=dir[0]*width/(fit*zoom)*.12;
            cy+=dir[1]*height/(fit*zoom)*.12;
            draw();
        } else if (e.key==='+'||e.key==='=') scale(zoom*1.5);
        else if (e.key==='-') scale(zoom/1.5);
        else if (e.key==='0') reset();
        else return;
        e.preventDefault();
    });

    for (const b of versions) b.onclick=()=>split(+b.dataset.split);
    for (const v of views) v.addEventListener('click',()=>{ if (v===active) focus(); });
    $('in').onclick=()=>scale(zoom*1.5);
    $('out').onclick=()=>scale(zoom/1.5);
    $('reset').onclick=reset;
    resize(); split(50);
    window.addEventListener('hashchange', route);
    new ResizeObserver(resize).observe(stage);
    Promise.all(imgs.map(i=>i.decode())).then(()=>{
        $('loading').hidden=true;
        stage.dataset.ready='true';
    }).catch(()=>{
        $('loading').textContent='图像未载入，请刷新或使用上方的原图下载。';
    });
})();
