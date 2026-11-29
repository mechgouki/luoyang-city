/* A local-file-compatible reader: no fetch, network dependency or map invention. */
(() => {
  'use strict';
  const raw = document.getElementById('roads-water-data');
  if (!raw) return;
  const data = JSON.parse(raw.textContent);
  const views = data.views, ids = views.map(v => v.id);
  const tabs = [...document.querySelectorAll('[data-view]')];
  const cards = [...document.querySelectorAll('.evidence-card')];
  const search = document.getElementById('evidence-search');
  const kind = document.getElementById('evidence-kind');
  let selected = 'city', zoom = 100, sourceComparison = false;
  const comparisonButton = document.getElementById('source-comparison');
  if (['http:', 'https:'].includes(location.protocol)) {
    const origin = 'https://mechgouki.github.io/luoyang-city/';
    document.querySelectorAll('a[href]').forEach(a => {
      const href = a.getAttribute('href');
      if (href.startsWith(origin)) a.setAttribute('href', './' + href.slice(origin.length));
    });
  }
  function writeHash() {
    const p = new URLSearchParams({view:selected});
    if (zoom !== 100) p.set('zoom', zoom);
    if (sourceComparison) p.set('source', 'legacy');
    if (search.value.trim()) p.set('q', search.value.trim());
    if (kind.value !== 'all') p.set('kind', kind.value);
    history.replaceState(null, '', '#' + p.toString());
  }
  function select(id, write = false) {
    selected = ids.includes(id) ? id : 'city';
    tabs.forEach(tab => {
      const active = tab.dataset.view === selected;
      tab.setAttribute('aria-selected', String(active));
      tab.tabIndex = active ? 0 : -1;
      document.getElementById('view-' + tab.dataset.view).hidden = !active;
    });
    const view = views.find(v => v.id === selected);
    const prefix = selected === 'city' && sourceComparison ? 'source_' : '';
    for (const format of ['svg','png']) document.getElementById('download-view-' + format).href = './roads-water-r21/' + view[prefix + format];
    document.getElementById('open-view-svg').href = './roads-water-r21/' + view[prefix + 'svg'];
    const city = views.find(v => v.id === 'city');
    document.querySelector('#view-city img').src = './roads-water-r21/' + city[sourceComparison ? 'source_svg' : 'svg'];
    document.querySelector('#view-city img').alt = sourceComparison ? '旧来源对照：紫色点划恢复旧总图R04直贯线，仅供追溯；不是本轮复原路线' : 'R21同源全城鸟瞰：宫内旧直贯路段撤出当前解释，保留来源位置与核心体量';
    comparisonButton.hidden = selected !== 'city';
    comparisonButton.setAttribute('aria-pressed', String(sourceComparison));
    comparisonButton.textContent = sourceComparison ? '返回本轮道路判断' : '显示旧来源直贯线';
    document.body.dataset.sourceComparison = String(sourceComparison);
    document.body.dataset.selectedView = selected;
    if (write) writeHash();
  }
  function setZoom(value, write = false) {
    zoom = Number.isFinite(value) ? Math.max(100, Math.min(800, Math.round(value))) : 100;
    document.querySelectorAll('.map-drawing').forEach(box => { box.style.width = zoom + '%'; });
    document.getElementById('zoom-label').textContent = zoom + '%';
    document.getElementById('zoom-in').disabled = zoom >= 800;
    document.getElementById('zoom-out').disabled = zoom <= 100;
    if (write) writeHash();
  }
  function filter(write = false) {
    const query = search.value.trim().toLocaleLowerCase();
    let visible = 0;
    cards.forEach(card => {
      const match = (kind.value === 'all' || card.dataset.kind === kind.value) && card.textContent.toLocaleLowerCase().includes(query);
      card.hidden = !match;
      if (match) visible++;
    });
    document.getElementById('evidence-count').textContent = '显示 ' + visible + ' / ' + cards.length + ' 项';
    document.getElementById('evidence-empty').hidden = visible > 0;
    if (write) writeHash();
  }
  function readHash() {
    const hash = location.hash.slice(1);
    if (hash.startsWith('evidence-')) {
      search.value = ''; kind.value = 'all'; filter();
      requestAnimationFrame(() => document.getElementById(hash)?.scrollIntoView());
      return;
    }
    if (hash && !hash.includes('=')) return;
    const p = new URLSearchParams(hash);
    sourceComparison = p.get('source') === 'legacy';
    select(p.get('view'));
    setZoom(Number(p.get('zoom') || 100));
    search.value = p.get('q') || '';
    kind.value = ['road','water'].includes(p.get('kind')) ? p.get('kind') : 'all';
    filter();
  }
  tabs.forEach(tab => {
    tab.addEventListener('click', () => select(tab.dataset.view, true));
    tab.addEventListener('keydown', event => {
      if (!['ArrowLeft','ArrowRight','Home','End'].includes(event.key)) return;
      event.preventDefault();
      const index = event.key === 'Home' ? 0 : event.key === 'End' ? ids.length - 1 : (ids.indexOf(selected) + (event.key === 'ArrowRight' ? 1 : -1) + ids.length) % ids.length;
      select(ids[index], true); tabs[index].focus();
    });
  });
  document.getElementById('zoom-in').addEventListener('click', () => setZoom(zoom+50, true));
  comparisonButton.addEventListener('click', () => { sourceComparison = !sourceComparison; select(selected, true); });
  document.getElementById('zoom-out').addEventListener('click', () => setZoom(zoom-50, true));
  document.getElementById('zoom-fit').addEventListener('click', () => {
    setZoom(100, true); document.querySelectorAll('.map-scroller').forEach(box => { box.scrollLeft=0; box.scrollTop=0; });
  });
  search.addEventListener('input', () => filter(true));
  kind.addEventListener('change', () => filter(true));
  document.getElementById('evidence-reset').addEventListener('click', () => { search.value=''; kind.value='all'; filter(true); });
  addEventListener('hashchange', readHash);
  document.querySelector('.view-tabs').hidden = false;
  document.querySelector('.map-tools').hidden = false;
  document.querySelector('.evidence-controls').hidden = false;
  document.body.classList.add('is-enhanced');
  select('city'); setZoom(100); filter(); readHash();
  document.body.dataset.roadsWaterReady = 'true';
})();
