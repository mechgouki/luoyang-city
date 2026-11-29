/* The page and every evidence card remain readable without JavaScript. */
(() => {
  'use strict';
  const raw = document.getElementById('core-data');
  if (!raw) return;
  const data = JSON.parse(raw.textContent);
  const objects = new Map(data.objects.map(object => [object.id, object]));
  const views = ['plan', 'massing', 'tinted'];
  const tabs = [...document.querySelectorAll('[data-view]')];
  const cards = [...document.querySelectorAll('[data-evidence-object]')];
  const picks = [...document.querySelectorAll('[data-object-target]')];
  const mapObjects = [...document.querySelectorAll('.core-map [data-object-id]')];
  let state = { view: 'tinted', object: data.default_object || data.objects[0].id };
  let zoom = 1;
  const params = () => new URLSearchParams(location.hash.slice(1));
  function readHash() {
    const values = params();
    return {
      view: views.includes(values.get('view')) ? values.get('view') : 'tinted',
      object: objects.has(values.get('object')) ? values.get('object') : state.object,
    };
  }
  function apply(next, updateURL = false) {
    state = next;
    tabs.forEach(tab => {
      const active = tab.dataset.view === state.view;
      tab.setAttribute('aria-selected', String(active));
      tab.tabIndex = active ? 0 : -1;
      document.getElementById('view-' + tab.dataset.view).hidden = !active;
    });
    cards.forEach(card => { card.hidden = card.dataset.evidenceObject !== state.object; });
    picks.forEach(pick => { pick.setAttribute('aria-current', String(pick.dataset.objectTarget === state.object)); });
    mapObjects.forEach(node => {
      node.classList.toggle('is-selected', node.dataset.objectId === state.object);
      node.setAttribute('aria-pressed', String(node.dataset.objectId === state.object));
    });
    document.getElementById('download-view-svg').href = './core-r17/' + state.view + '.svg';
    document.getElementById('open-view-svg').href = './core-r17/' + state.view + '.svg';
    document.getElementById('selection-status').textContent = '已选择：' + objects.get(state.object).label;
    document.body.dataset.selectedObject = state.object;
    document.body.dataset.selectedView = state.view;
    if (updateURL) {
      const values = new URLSearchParams({ view: state.view, object: state.object });
      history.replaceState(null, '', '#' + values.toString());
    }
  }
  function selectObject(id) {
    if (objects.has(id)) apply({ ...state, object: id }, true);
  }
  tabs.forEach(tab => {
    tab.addEventListener('click', () => apply({ ...state, view: tab.dataset.view }, true));
    tab.addEventListener('keydown', event => {
      if (!['ArrowLeft', 'ArrowRight', 'Home', 'End'].includes(event.key)) return;
      event.preventDefault();
      const index = views.indexOf(state.view);
      const next = event.key === 'Home' ? 0 : event.key === 'End' ? views.length - 1
        : (index + (event.key === 'ArrowRight' ? 1 : -1) + views.length) % views.length;
      apply({ ...state, view: views[next] }, true);
      tabs[next].focus();
    });
  });
  picks.forEach(pick => pick.addEventListener('click', event => {
    event.preventDefault();
    selectObject(pick.dataset.objectTarget);
  }));
  mapObjects.forEach(node => {
    const object = objects.get(node.dataset.objectId);
    if (!object) return;
    node.setAttribute('tabindex', '0');
    node.setAttribute('role', 'button');
    node.setAttribute('aria-label', '查看' + object.label + '的依据');
    node.addEventListener('click', event => {
      event.stopPropagation();
      selectObject(object.id);
    });
    node.addEventListener('keydown', event => {
      if (event.key === 'Enter' || event.key === ' ') {
        event.preventDefault();
        event.stopPropagation();
        selectObject(object.id);
      }
    });
  });
  addEventListener('hashchange', () => {
    const values = params();
    if (values.has('view') || values.has('object')) apply(readHash());
  });
  function setZoom(value) {
    zoom = Math.min(4, Math.max(1, value));
    document.querySelectorAll('.core-map').forEach(svg => {
      svg.style.width = (zoom * 100) + '%';
      svg.style.maxWidth = 'none';
    });
    document.getElementById('zoom-label').textContent = Math.round(zoom * 100) + '%';
    document.getElementById('zoom-in').disabled = zoom >= 4;
    document.getElementById('zoom-out').disabled = zoom <= 1;
  }
  document.getElementById('zoom-in').addEventListener('click', () => setZoom(zoom + .5));
  document.getElementById('zoom-out').addEventListener('click', () => setZoom(zoom - .5));
  document.getElementById('zoom-fit').addEventListener('click', () => setZoom(1));
  document.documentElement.classList.add('enhanced');
  document.querySelector('.view-tabs').hidden = false;
  document.querySelector('.map-tools').hidden = false;
  document.querySelector('.interaction-hint').hidden = false;
  apply(readHash());
  setZoom(1);
  document.body.dataset.coreReady = 'true';
})();
