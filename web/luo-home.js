(() => {
    const figure = document.querySelector('#home-hero .r28-panorama');
    const image = figure.querySelector('img');
    const caption = figure.querySelector('#view-caption');
    const open = figure.querySelector('#luo-open');
    const download = figure.querySelector('#luo-save');
    const options = figure.querySelectorAll('[data-luo-view]');
    for (const option of options) {
        option.addEventListener('click', () => {
            if (option.getAttribute('aria-pressed') === 'true') return;
            const view = option.dataset;
            image.srcset = view.sources;
            image.src = view.full;
            image.width = Number(view.width);
            image.height = Number(view.height);
            image.alt = view.alt;
            open.href = image.parentElement.href = view.full;
            download.href = view.download;
            download.download = view.download.split('/').pop();
            download.textContent = view.download.endsWith('.jpg') ? '下载 JPG' : '下载原图';
            caption.textContent = view.caption;
            for (const button of options) {
                button.setAttribute('aria-pressed', String(button === option));
            }
        });
    }
    figure.querySelector('.luo-views').hidden = false;
})();
