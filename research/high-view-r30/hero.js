(() => {
    const hero = document.getElementById('home-hero');
    const toggle = hero.querySelector('#swap-view');
    const image = hero.querySelector('img');
    const enlarge = image.parentElement;
    const full = hero.querySelector('.r28-image-links a');
    const caption = hero.querySelector('#view-caption');
    const far = {src: image.getAttribute('src'), sources: image.getAttribute('srcset'),
        alt: image.alt, description: caption.textContent};
    const near = {
        src: './core-r29/shengshi.webp',
        sources: './core-r29/shengshi-small.webp 960w, ./core-r29/shengshi.webp 1672w',
        alt: '由城南近看浮桥、宣阳门与御道西侧的永宁寺塔。',
        description: '宫前近景。可放大查看阊阖门前的双阙与永宁寺院。'
    };
    toggle.addEventListener('click', () => {
        const close = image.getAttribute('src') === far.src;
        const view = close ? near : far;
        image.srcset = view.sources;
        image.src = view.src;
        image.alt = view.alt;
        enlarge.href = full.href = view.src;
        caption.textContent = view.description;
        toggle.textContent = close ? '返回全城' : '看宫前近景';
    });
})();
