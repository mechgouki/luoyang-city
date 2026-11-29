/* Both diagrams and all downloads remain available without JavaScript. */
(() => {
  'use strict';
  const raw = document.getElementById('plan-data');
  if (!raw) return;
  const data = JSON.parse(raw.textContent);
  // Online previews and the public site follow their own matching build.
  // File downloads keep the explicit public URLs for the larger prior studies.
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
  let selected = 'all';
  let zoom = 1;
  function readHash() {
    const id = new URLSearchParams(location.hash.slice(1)).get('view');
    return ids.includes(id) ? id : 'all';
  }
  function select(id, writeHash = false) {
    selected = ids.includes(id) ? id : 'all';
    tabs.forEach(tab => {
      const active = tab.dataset.view === selected;
      tab.setAttribute('aria-selected', String(active));
      tab.tabIndex = active ? 0 : -1;
      document.getElementById('view-' + tab.dataset.view).hidden = !active;
    });
    const view = views.find(item => item.id === selected);
    document.getElementById('download-view-svg').href = './homepage-plan-r18/' + view.svg;
    document.getElementById('download-view-png').href = './homepage-plan-r18/' + view.png;
    document.getElementById('open-view-svg').href = './homepage-plan-r18/' + view.svg;
    document.body.dataset.selectedView = selected;
    if (writeHash) history.replaceState(null, '', '#view=' + selected);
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
  function setZoom(value) {
    zoom = Math.max(1, Math.min(8, value));
    document.querySelectorAll('.map-link').forEach(link => { link.style.width = Math.round(zoom * 100) + '%'; });
    document.getElementById('zoom-label').textContent = Math.round(zoom * 100) + '%';
    document.getElementById('zoom-in').disabled = zoom >= 8;
    document.getElementById('zoom-out').disabled = zoom <= 1;
  }
  document.getElementById('zoom-in').addEventListener('click', () => setZoom(zoom + .5));
  document.getElementById('zoom-out').addEventListener('click', () => setZoom(zoom - .5));
  document.getElementById('zoom-fit').addEventListener('click', () => {
    setZoom(1);
    document.querySelectorAll('.map-scroller').forEach(box => { box.scrollLeft = 0; box.scrollTop = 0; });
  });
  addEventListener('hashchange', () => select(readHash()));
  document.body.classList.add('is-enhanced');
  document.querySelector('.view-tabs').hidden = false;
  document.querySelector('.map-tools').hidden = false;
  select(readHash());
  setZoom(1);
  document.body.dataset.planReady = 'true';
})();
