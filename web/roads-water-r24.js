(() => {
  const entries = Array.from(document.querySelectorAll('.entry'));
  const query = document.getElementById('query');
  const domain = document.getElementById('domain');
  const searchText = entries.map(e => e.textContent.toLocaleLowerCase());
  function filter() {
    let visible = 0;
    const text = query.value.trim().toLocaleLowerCase();
    entries.forEach((e, i) => {
      e.hidden = Boolean((domain.value && domain.value !== e.dataset.domain) || !searchText[i].includes(text));
      if (!e.hidden) visible++;
    });
    document.getElementById('total').textContent = visible + ' 项';
  }
  function reveal() {
    const item = document.getElementById(location.hash.slice(1));
    if (!item || item.tagName !== 'DETAILS') return;
    if (item.hidden) {query.value = ''; domain.value = ''; filter();}
    const parent = item.parentElement.closest('details');
    if (parent) parent.open = true;
    item.open = true;
    item.scrollIntoView({block:'start'});
  }
  for (const key of ['plan','aerial']) {
    document.getElementById(key).onclick = () => {
      for (const option of ['plan','aerial']) {
        document.getElementById(option+'-map').hidden=option !== key;
        document.getElementById(option).setAttribute('aria-pressed',String(option===key));
      }
    };
  }
  for (const group of document.querySelectorAll('[data-regional]')) {
    group.setAttribute('tabindex','0');
    group.setAttribute('role','link');
    group.setAttribute('aria-label',group.querySelector('title').textContent);
    const open=()=>{ location.hash='seg-'+group.dataset.regional; reveal(); };
    group.onclick=open;
    group.onkeydown=e=>{ if(e.key==='Enter'||e.key===' '){e.preventDefault();open();} };
  }
  document.getElementById('south-toggle').onchange = e => {
    for (const g of document.querySelectorAll('[data-regional^="SLW"], [data-south-label]'))
      g.style.display = e.target.checked ? '' : 'none';
  };
  domain.onchange=filter; query.oninput=filter;
  window.addEventListener('hashchange',reveal);
  filter(); reveal();
})();
