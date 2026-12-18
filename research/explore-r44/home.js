(() => {
  const button = document.querySelector('#walk-toggle');
  const guide = document.querySelector('#walk-marks');
  const art = document.querySelector('[data-home-primary-image]');
  const view = document.querySelector('[data-luo-view="luo"]');
  if (!button || !guide || !view || !art) return;
  function fit() {
    if (guide.hidden) return;
    const frame = guide.offsetParent.getBoundingClientRect();
    const {left,top,width,height} = art.getBoundingClientRect();
    Object.assign(guide.style, {left:left-frame.left+'px', top:top-frame.top+'px',
      width:width+'px', height:height+'px'});
  }
  function toggle(open) {
    guide.hidden = !open;
    button.setAttribute('aria-expanded',String(open));
    button.textContent = open ? '收起标记' : '画中探索';
    fit();
  }
  function sync() {
    button.hidden = view.getAttribute('aria-pressed') !== 'true';
    if (button.hidden) toggle(false);
    else fit();
  }
  button.addEventListener('click',()=>toggle(guide.hidden));
  document.addEventListener('keydown',e=>{
    if (e.key==='Escape' && !guide.hidden) {toggle(false); button.focus();}
  });
  new MutationObserver(sync).observe(view,{attributes:true,attributeFilter:['aria-pressed']});
  new ResizeObserver(fit).observe(art);
  art.addEventListener('load',fit);
  window.addEventListener('pageshow',sync);
  sync();
})();
