/* Two reviewed drawings remain readable without JavaScript or a network. */
(() => {
  'use strict';
  const raw = document.getElementById('roads-water-data');
  if (!raw) return;
  const data = JSON.parse(raw.textContent);
  if (location.protocol === 'http:' || location.protocol === 'https:') {
    const project = 'https://mechgouki.github.io/luoyang-city/';
    document.querySelectorAll('a[href]').forEach(anchor => {
      const href = anchor.getAttribute('href');
      if (href.startsWith(project)) anchor.setAttribute('href', './' + href.slice(project.length));
    });
  }
  const views = data.views;
  const ids = views.map(view => view.id);
  const tabs = [...document.querySelectorAll('[data-view]')];
  let selected = 'city';
  let zoom = 100;
  function writeHash() {
    history.replaceState(null, '', '#view=' + selected + (zoom === 100 ? '' : '&zoom=' + zoom));
  }
  function select(id, write = false) {
    selected = ids.includes(id) ? id : 'city';
    tabs.forEach(tab => {
      const active = tab.dataset.view === selected;
      tab.setAttribute('aria-selected', String(active));
      tab.tabIndex = active ? 0 : -1;
      document.getElementById('view-' + tab.dataset.view).hidden = !active;
    });
    const view = views.find(item => item.id === selected);
    document.getElementById('download-view-svg').href = './roads-water-r21/' + view.svg;
    document.getElementById('download-view-png').href = './roads-water-r21/' + view.png;
    document.getElementById('open-view-svg').href = './roads-water-r21/' + view.svg;
    document.body.dataset.selectedView = selected;
    if (write) writeHash();
  }
  function setZoom(value, write = false) {
    zoom = Number.isFinite(value) ? Math.max(100, Math.min(800, Math.round(value))) : 100;
    document.querySelectorAll('.map-drawing').forEach(drawing => { drawing.style.width = zoom + '%'; });
    document.getElementById('zoom-label').textContent = zoom + '%';
    document.getElementById('zoom-in').disabled = zoom >= 800;
    document.getElementById('zoom-out').disabled = zoom <= 100;
    if (write) writeHash();
  }
  function readHash() {
    const state = new URLSearchParams(location.hash.slice(1));
    if (location.hash && !state.has('view') && !state.has('zoom')) return;
    select(state.get('view'));
    setZoom(Number(state.get('zoom') || 100));
  }
  tabs.forEach(tab => {
    tab.addEventListener('click', () => select(tab.dataset.view, true));
    tab.addEventListener('keydown', event => {
      if (!['ArrowLeft', 'ArrowRight', 'Home', 'End'].includes(event.key)) return;
      event.preventDefault();
      const next = event.key === 'Home' ? 0 : event.key === 'End' ? ids.length - 1
        : (ids.indexOf(selected) + (event.key === 'ArrowRight' ? 1 : -1) + ids.length) % ids.length;
      select(ids[next], true);
      tabs[next].focus();
    });
  });
  document.getElementById('zoom-in').addEventListener('click', () => setZoom(zoom + 50, true));
  document.getElementById('zoom-out').addEventListener('click', () => setZoom(zoom - 50, true));
  document.getElementById('zoom-fit').addEventListener('click', () => {
    setZoom(100, true);
    document.querySelectorAll('.map-scroller').forEach(box => { box.scrollLeft = 0; box.scrollTop = 0; });
  });
  addEventListener('hashchange', readHash);
  document.body.classList.add('is-enhanced');
  document.querySelector('.view-tabs').hidden = false;
  document.querySelector('.map-tools').hidden = false;
  select('city');
  setZoom(100);
  readHash();
  document.body.dataset.roadsWaterReady = 'true';
})();
