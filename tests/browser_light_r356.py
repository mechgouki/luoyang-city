"""Exercise the R35.5–6 panorama from the homepage on desktop and mobile."""
import hashlib
from urllib.parse import urlsplit

from playwright.sync_api import expect


VIEWS = ('all', 'palace', 'gate', 'tower', 'road', 'market', 'bridge', 'dawn')
LAYERS = ('earth', 'lots', 'water', 'roads', 'groves', 'houses', 'trees', 'buildings',
          'guess', 'tower', 'light')


def exercise_light(page, base, device, out, info, shots, destinations):
    root = 'light-r356/'
    url = base + root + 'index.html'
    q = page.locator
    stage = q('#stage')
    images, resources = {}, {}

    def layout():
        assert page.evaluate('document.documentElement.scrollWidth <= innerWidth + 1')

    def ready(key=None):
        if key is not None:
            expect(stage).to_have_attribute('data-view', key, timeout=60000)
        expect(stage).to_have_attribute('data-ready', 'yes', timeout=60000)
        expect(stage).to_be_visible()
        layout()

    def decode(img, name, size=None):
        # Read actual pixel data one plate at a time, releasing the native
        # surface before the next plate. img.decode() on eleven resident 4K
        # surfaces can exhaust Chromium's discardable decode cache.
        src, w, h = img.evaluate("""async i => {
            if (!i.complete || !i.naturalWidth) throw new Error('Not loaded: '+i.src);
            const bitmap = await createImageBitmap(i);
            try {
                if (bitmap.width !== i.naturalWidth || bitmap.height !== i.naturalHeight)
                    throw new Error('Bitmap dimensions: '+i.src);
                const canvas = document.createElement('canvas');
                canvas.width=960; canvas.height=540;
                const ctx=canvas.getContext('2d', {willReadFrequently:true});
                ctx.drawImage(bitmap, 0, 0, 960, 540);
                const data=ctx.getImageData(0, 0, 960, 540).data;
                if (!data.some((v,k)=>k%4===3 && v>0)) throw new Error('No pixels: '+i.src);
                return [i.currentSrc, bitmap.width, bitmap.height];
            } finally {
                bitmap.close();
            }
        }""")
        assert urlsplit(src).path == urlsplit(base + root + name).path, (name, src)
        if size:
            assert (w, h) == size, (name, w, h)
        else:
            assert w >= 1400 and w > h, (name, w, h)

    def grab(key):
        ready()
        data = stage.screenshot(animations='disabled', timeout=60000)
        digest = hashlib.sha256(data).hexdigest()
        assert len(data) > 5000 and digest not in images.values(), (key, len(data), digest)
        name = device + '-r356-' + key + '.png'
        images[key] = shots[name] = digest
        (out / name).write_bytes(data)

    def check(name, data=None):
        if data is None:
            response = page.context.request.get(base + root + name, timeout=90000)
            try:
                assert response.ok, (name, response.status)
                data = response.body()
            finally:
                response.dispose()
        digest = hashlib.sha256(data).hexdigest()
        assert digest == info['files_sha256'][root + name], name
        resources[name] = dict(sha256=digest, bytes=len(data))

    def zoom():
        return stage.evaluate('e => parseFloat(e.dataset.zoom)')

    def select(key):
        q('#places a[href="#' + key + '"]').click()
        if key != 'all':
            expect(page).to_have_url(url + '#' + key)
        else:
            assert page.url in (url, url + '#all')
        ready(key)

    q('a[href="./light-r356/index.html"]').click()
    ready('all')
    assert page.url in (url, url + '#all')
    destinations['初秋全景'] = url
    finish = q('#finish')
    expect(finish).to_have_attribute('aria-pressed', 'true')
    expect(q('#art')).to_be_visible()
    expect(q('#stack')).to_be_hidden()
    decode(q('#art'), 'preview.jpg', (3840, 2160))
    for key in VIEWS:
        select(key)
        if key == 'tower':
            assert page.reload().ok
            expect(page).to_have_url(url + '#tower')
            ready('tower')
            visible = q('#tiles img').evaluate_all('imgs=>imgs.map(i=>[i.naturalWidth,i.naturalHeight])')
            assert 1 <= len(visible) <= 9 and all(v == [1920, 1080] for v in visible)
            q('#count').click()
            expect(q('#marks')).to_be_visible()
            expect(q('#marks text')).to_have_count(9)
            assert q('#marks text').all_text_contents() == list('123456789')
            grab('eaves')
            # Changing the rendering must preserve the crop and eave markers.
            # No 16K tiles should cover the 4K underpainting.
            before = q('#plane').get_attribute('style')
            q('#layers').click()
            finish.click()
            ready('tower')
            expect(q('#stack')).to_be_visible()
            expect(q('#tiles img')).to_have_count(0)
            expect(q('#marks')).to_be_visible()
            assert q('#plane').get_attribute('style') == before
            finish.click()
            ready('tower')
            expect(q('#stack')).to_be_hidden()
            expect(q('#tiles img')).to_have_count(len(visible))
            expect(q('#marks')).to_be_visible()
            assert q('#plane').get_attribute('style') == before
            q('#layers').click()
            q('#count').click()
            expect(q('#marks')).to_be_hidden()
        if key == 'dawn':
            expect(q('#dawnImg')).to_be_visible()
            decode(q('#dawnImg'), 'dawn.jpg')
        grab(key)

    select('all')
    q('#pins').click()
    expect(q('#registration')).to_be_visible()
    grab('registered')
    q('#pins').click()
    expect(q('#registration')).to_be_hidden()

    # Leave water off while testing the other controls so the viewer must show
    # the actual layers even if it substitutes the preview when all are on.
    q('#layers').click()
    switches = q('#choices input[type=checkbox]')
    expect(switches).to_have_count(10)
    assert set(switches.evaluate_all('els => els.map(e => e.value)')) == set(LAYERS[1:])
    expect(q('#choices input[type=checkbox]:checked')).to_have_count(10)

    # Compare the finished picture with the intact underpainting at the same
    # scale. Close the floating controls so they cannot cause the difference.
    finish.click()
    expect(finish).to_have_attribute('aria-pressed', 'false')
    ready('all')
    expect(q('#art')).to_be_hidden()
    expect(q('#stack')).to_be_visible()
    for name in LAYERS:
        expect(q('#layer-' + name)).to_be_visible()
    q('#layers').click()
    expect(q('#choices')).to_be_hidden()
    assert zoom() == 1
    grab('research')
    q('#layers').click()
    finish.click()
    expect(finish).to_have_attribute('aria-pressed', 'true')
    ready('all')
    expect(q('#art')).to_be_visible()
    expect(q('#stack')).to_be_hidden()

    def toggle(key, on):
        switch = q('#choices input[value="' + key + '"]')
        switch.set_checked(on)
        expect(switch).to_be_checked(checked=on)
        layer = q('#layer-' + key)
        if on:
            expect(layer).to_be_visible(timeout=60000)
        else:
            expect(layer).to_be_hidden(timeout=60000)
        ready()

    toggle('water', False)
    expect(finish).to_have_attribute('aria-pressed', 'false')
    expect(q('#art')).to_be_hidden()
    for key in LAYERS:
        if key != 'water':
            img = q('#layer-' + key)
            expect(img).to_be_visible(timeout=60000)
            decode(img, 'layers/' + key + '.webp', (3840, 2160))
    grab('water-off')
    for key in LAYERS:
        if key not in ('earth', 'water', 'light'):
            toggle(key, False)
            toggle(key, True)
    toggle('light', False)
    toggle('water', True)
    decode(q('#layer-water'), 'layers/water.webp', (3840, 2160))
    q('#choices input[value="light"]').check()
    expect(q('#choices input[type=checkbox]:checked')).to_have_count(10)
    q('#restore').click()
    expect(finish).to_have_attribute('aria-pressed', 'true')
    ready('all')
    expect(q('#art')).to_be_visible()
    expect(q('#stack')).to_be_hidden()
    q('#layers').click()
    ready()

    initial = zoom()
    q('#plus').click()
    ready()
    enlarged = zoom()
    assert enlarged > initial, (initial, enlarged)
    grab('zoom')
    dragged = False
    if device == 'desktop':
        stage.evaluate("e => e.scrollIntoView({block:'center', behavior:'instant'})")
        box = stage.bounding_box()
        x = box['x'] + box['width'] / 2
        y = box['y'] + box['height'] / 2
        page.mouse.move(x, y)
        page.mouse.down()
        page.mouse.move(x + box['width'] * .12, y + box['height'] * .05, steps=8)
        page.mouse.up()
        ready()
        shifted = stage.screenshot(animations='disabled', timeout=60000)
        assert hashlib.sha256(shifted).hexdigest() != images['zoom']
        dragged = True
    q('#minus').click()
    ready()
    assert zoom() < enlarged
    q('#plus').click()
    q('#reset').click()
    ready('all')
    assert zoom() == initial
    q('#full').click()
    page.wait_for_function("document.querySelector('#viewer').classList.contains('expanded')")
    grab('expanded')
    q('#full').click()
    page.wait_for_function("!document.querySelector('#viewer').classList.contains('expanded')")
    ready('all')

    for section in ('#light', '#register'):
        q(section).scroll_into_view_if_needed()
        expect(q(section)).to_be_visible()
        layout()
    downloads = ['master.jpg', 'offline.zip', 'mobile.jpg', 'finish.pdf']
    expect(q('#original')).to_have_attribute('href', 'master.jpg')
    expect(q('#bundle')).to_have_attribute('href', 'offline.zip')
    for name in ('mobile.jpg', 'finish.pdf'):
        expect(q('header nav a[href="' + name + '"]:not([download])')).to_be_visible()
    for name in downloads:
        link = q('#files a[href="' + name + '"][download]')
        expect(link).to_be_visible()
        with page.expect_download(timeout=90000) as download:
            link.click()
        check(name, download.value.path().read_bytes())
    for name in ('preview.jpg', 'dawn.jpg', 'geometry/control.svg', 'light/daylight.svg',
                 'plates.json', 'atlas.pdf', 'finish.json',
                 *(f'layers/{key}.webp' for key in LAYERS)):
        check(name)
    assert page.goto(base).ok
    return dict(status='passed', device=device, source_commit=info['source_commit'], page=url,
                images=images, resources=resources, reloaded=['tower'], views=list(VIEWS),
                layers=list(LAYERS), switches=10, finish=True, fullscreen=True, dragged=dragged,
                zoom=[initial, enlarged], downloads=downloads)
