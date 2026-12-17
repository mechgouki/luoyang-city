// Retain the open group while the reader follows several links in this tab.
(() => {
    const details = document.querySelector('#home-hero .river-past');
    const key = 'luoyang:river-r40:past';
    if (!details) return;
    try {
        details.open = sessionStorage.getItem(key) === 'open';
    } catch { return; }
    details.addEventListener('toggle', () => {
        try {
            if (details.open) sessionStorage.setItem(key, 'open');
            else sessionStorage.removeItem(key);
        } catch { /* The native disclosure works with storage disabled. */ }
    });
})();
