(() => {
  const panels = [...document.querySelectorAll('[data-panel]')];
  const entries = [...document.querySelectorAll('details.record')];
  const byId = new Map(entries.map(el => [el.id, el]));
  const readout = document.querySelector('.readout');
  let state = {view: 'plan', id: ''};
  function navigate(view, id) {
    const hash = new URLSearchParams({v: view});
    if (id) hash.set('s', id);
    if (location.hash === '#' + hash) apply();
    else location.hash = hash.toString();
  }
  function apply() {
    const raw = location.hash.slice(1);
    const q = new URLSearchParams(raw);
    const id = q.get('s') || (byId.has(raw) ? raw : '');
    const entry = byId.get(id);
    let view = q.get('v') || (entry?.dataset.mapped === 'false' ? 'relations' : 'plan');
    if (!panels.some(p => p.dataset.panel === view)) view = 'plan';
    state = {view, id: entry ? id : ''};
    panels.forEach(p => p.hidden = p.dataset.panel !== view);
    document.querySelectorAll('[data-view]').forEach(a => a.setAttribute('aria-current', String(a.dataset.view === view)));
    document.querySelectorAll('[data-segment]').forEach(a => a.classList.toggle('active', a.dataset.segment === state.id));
    document.querySelector('#zoom').hidden = view === 'relations';
    const row = entry && view === 'relations' ? document.querySelector('.relrow[data-segment="' + entry.id + '"]') : null;
    const panel = panels.find(p => p.dataset.panel === view);
    (row || panel).after(readout);
    readout.replaceChildren();
    if (entry) {
      const title = document.createElement('h3');
      title.textContent = entry.querySelector('summary').textContent;
      readout.append(title, entry.querySelector('.dossier').cloneNode(true));
      entry.open = true;
    }
  }
  document.addEventListener('click', event => {
    const a = event.target.closest('a[data-segment], a[data-view], a[data-gap]');
    if (!a || event.ctrlKey || event.metaKey || event.shiftKey) return;
    event.preventDefault();
    if (a.dataset.gap) {
      navigate('relations', '');
      requestAnimationFrame(() => document.getElementById('group-' + a.dataset.gap)?.scrollIntoView());
    } else if (a.dataset.view) {
      const same = !state.id || byId.get(state.id)?.dataset.mapped === 'true';
      navigate(a.dataset.view, same || a.dataset.view === 'relations' ? state.id : '');
    } else {
      const entry = byId.get(a.dataset.segment);
      if (!entry) return;
      const origin = a.closest('.register') || a.closest('.dossier');
      const view = entry.dataset.mapped === 'false' ? 'relations' : (state.view === 'relations' ? 'plan' : state.view);
      navigate(view, entry.id);
      if (origin) requestAnimationFrame(() => {
        const destination = view === 'relations' ? document.querySelector('.relrow[data-segment="' + entry.id + '"]') : document.getElementById('atlas');
        destination?.scrollIntoView({block: 'start'});
      });
      else requestAnimationFrame(() => readout.scrollIntoView({block:'nearest'}));
    }
  });
  document.querySelector('#zoom').addEventListener('click', event => {
    const panel = panels.find(p => p.dataset.panel === state.view);
    const zoom = panel.querySelector('.mapframe').classList.toggle('zoom');
    event.currentTarget.setAttribute('aria-pressed', String(zoom));
    event.currentTarget.textContent = zoom ? '适合窗口' : '放大图面';
  });
  document.querySelector('#filter').addEventListener('input', event => {
    const term = event.target.value.toLowerCase().trim();
    entries.forEach(el => el.hidden = !el.textContent.toLowerCase().includes(term));
    document.getElementById('matches').textContent = entries.filter(el => !el.hidden).length + ' 条';
  });
  window.addEventListener('hashchange', apply);
  apply();
})();
