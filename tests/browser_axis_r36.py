"""Exercise R36's registered detail, comparison slider and numbered audit plate."""
import hashlib
import json
from urllib.parse import urlsplit

from playwright.sync_api import expect


VIEWS = ('all', 'hall', 'gate', 'road', 'tower', 'audit')
MODES = ('new', 'split', 'old')


def exercise_axis(page, base, device, out, info, shots, destinations):
    root = 'axis-r36/'
    url = base + root + 'index.html'
    q = page.locator
    stage, plane = q('#stage'), q('#plane')
    images, resources = {}, {}

    def ready(key=None, mode=None):
        if key:
            expect(stage).to_have_attribute('data-view', key, timeout=60000)
        if mode:
            expect(stage).to_have_attribute('data-mode', mode)
            expect(q(f'#modes [data-mode="{mode}"]')).to_have_attribute('aria-pressed', 'true')
        expect(stage).to_have_attribute('data-ready', 'yes', timeout=60000)
        expect(stage).to_be_visible()
        expect(q('#status')).to_be_empty()
        assert page.evaluate('document.documentElement.scrollWidth <= innerWidth + 1')

    def decode(selector, name, size):
        src, w, h = q(selector).evaluate("""i => {
            if (!i.complete || !i.naturalWidth) throw new Error('Not loaded: '+i.src);
            const c = document.createElement('canvas');
            c.width = c.height = 64;
            const ctx = c.getContext('2d', {willReadFrequently:true});
            ctx.drawImage(i,0,0,64,64);
            const values = ctx.getImageData(0,0,64,64).data.filter((v,k)=>k%4===1);
            if (Math.max(...values)-Math.min(...values)<15)
                throw new Error('Blank plate: '+i.src);
            return [i.currentSrc,i.naturalWidth,i.naturalHeight];
        }""")
        assert urlsplit(src).path == urlsplit(base + root + name).path, (name, src)
        assert (w, h) == size, (name, w, h)

    def positions(selector, rows, width, height):
        # Check rendered button centres in the plane, including fractional
        # offsets from scaling and the mobile browser's layout rounding.
        points = plane.evaluate("""(p,s) => {
            const f = p.getBoundingClientRect();
            return Array.from(p.querySelectorAll(s), node => {
                const b = node.getBoundingClientRect();
                return [b.x+b.width/2-f.x, b.y+b.height/2-f.y, f.width, f.height];
            });
        }""", selector)
        assert len(points) == len(rows) > 0
        for (x, y, w, h), row in zip(points, rows):
            a, b = row['pixel']
            assert abs(x-a*w/width) < 1 and abs(y-b*h/height) < 1, row

    def grab(key):
        ready()
        raw = stage.screenshot(animations='disabled', timeout=60000)
        digest = hashlib.sha256(raw).hexdigest()
        assert len(raw) > 5000 and digest not in images.values(), (key, len(raw), digest)
        name = f'{device}-r36-{key}.png'
        images[key] = shots[name] = digest
        (out / name).write_bytes(raw)

    def check(name, raw=None):
        if raw is None:
            response = page.context.request.get(base + root + name, timeout=90000)
            try:
                assert response.ok, (name, response.status)
                raw = response.body()
            finally:
                response.dispose()
        digest = hashlib.sha256(raw).hexdigest()
        assert digest == info['files_sha256'][root + name], name
        resources[name] = dict(sha256=digest, bytes=len(raw))
        if name.endswith('.json'):
            return json.loads(raw)

    def zoom():
        return float(stage.get_attribute('data-zoom'))

    def switch(mode):
        q(f'#modes [data-mode="{mode}"]').click()
        ready('tower', mode)

    def drag(node, dx, dy):
        node.scroll_into_view_if_needed()
        box = node.bounding_box()
        x = box['x'] + box['width'] / 2
        y = box['y'] + box['height'] / 2
        page.mouse.move(x, y)
        page.mouse.down()
        page.mouse.move(x + dx, y + dy, steps=6)
        page.mouse.up()

    home = q('a[href="./axis-r36/index.html"]')
    expect(home).to_have_text('宫城与御道')
    home.click()
    ready('all', 'new')
    assert page.url in (url, url + '#all')
    destinations['宫城与御道'] = url
    expect(q('#art')).to_be_visible()
    expect(q('#marks')).to_be_hidden()
    expect(q('#anchors')).to_be_hidden()
    expect(q('#layers')).to_have_attribute('href', '../light-r356/index.html#all')
    decode('#art', 'axis.jpg', (3960, 5280))
    decode('#preview', 'small.jpg', (1350, 1800))
    register = check('register.json')
    audit = check('audit.json')
    initial = zoom()
    assert initial == 1
    grab('all')
    q('#pin').click()
    positions('#anchors button', register['anchors'], 3960, 5280)
    pin = q('#anchors button[title*="太极殿"]').first
    pin.click()
    expect(pin).to_have_attribute('aria-pressed', 'true')
    expect(q('#annotation')).to_contain_text('太极殿')
    q('#pin').click()
    expect(q('#anchors')).to_be_hidden()

    for key in ('hall', 'gate', 'road', 'tower'):
        q(f'#views a[href="#{key}"]').click()
        expect(page).to_have_url(url + '#' + key)
        if key == 'tower':
            assert page.reload().ok
        ready(key, 'new')
        assert zoom() > initial
        grab(key)
    expect(q('#layers')).to_have_attribute('href', '../light-r356/index.html#tower')
    q('#count').click()
    expect(q('#marks')).to_be_visible()
    assert q('#marks text').all_text_contents() == list('123456789')
    assert len(register['eaves']) == 9
    offsets = q('#marks g').evaluate_all("""groups => groups.map(g => {
        const {e, f} = g.transform.baseVal.getItem(0).matrix;
        return [e, f];
    })""")
    for actual, expected in zip(offsets, register['eaves'], strict=True):
        assert max(abs(x-y) for x, y in zip(actual, expected)) < .01
    grab('eaves')
    q('#count').click()
    expect(q('#marks')).to_be_hidden()
    geometry = plane.get_attribute('style')
    switch('old')
    expect(q('#art')).to_be_hidden()
    expect(q('#old')).to_be_visible()
    decode('#old', 'before.jpg', (1650, 2200))
    assert plane.get_attribute('style') == geometry
    grab('old')
    switch('split')
    expect(q('#art')).to_be_visible()
    expect(q('#old')).to_be_visible()
    slider = q('#divider')
    expect(slider).to_have_attribute('aria-valuenow', '50')
    slider.press('ArrowRight')
    expect(slider).to_have_attribute('aria-valuenow', '54')
    drag(slider, stage.bounding_box()['width'] * .1, 0)
    assert 54 < int(slider.get_attribute('aria-valuenow')) < 98
    assert q('#old').evaluate('i=>i.style.clipPath.startsWith("inset(")')
    assert plane.get_attribute('style') == geometry
    grab('split')
    switch('new')
    expect(slider).to_be_hidden()
    q('#reset').click()
    ready('all', 'new')
    assert zoom() == initial
    q('#plus').click()
    enlarged = zoom()
    assert enlarged > initial
    dragged = False
    if device == 'desktop':
        previous = plane.get_attribute('style')
        drag(stage, 0, stage.bounding_box()['height'] * .1)
        assert plane.get_attribute('style') != previous
        dragged = True
    q('#minus').click()
    assert zoom() == initial
    q('#full').click()
    page.wait_for_function("document.querySelector('#reader').classList.contains('expanded')")
    grab('expanded')
    q('#full').click()
    page.wait_for_function("!document.querySelector('#reader').classList.contains('expanded')")
    ready('all')

    q('#audit-tab').click()
    expect(page).to_have_url(url + '#audit')
    ready('audit')
    expect(q('#map')).to_be_visible()
    decode('#map', 'audit.jpg', (3840, 2160))
    positions('#hotspots button', audit['items'], 15360, 8640)
    expect(q('#issues a')).to_have_count(len(audit['items']))
    grab('audit')
    item = next(x for x in audit['items'] if x.get('view') in VIEWS)
    href = '#audit-' + str(item['id'])
    link = q(f'#issues a[href="{href}"]')
    link.click()
    expect(page).to_have_url(url + href)
    ready('audit')
    assert zoom() > initial
    expect(link).to_have_attribute('aria-current', 'true')
    expect(q('#finding-title')).to_contain_text(item['title'])
    expect(q('#observed')).to_have_text(item['finding'])
    expect(q('#response')).to_have_text(item['action'])
    hot = q('#hotspots button[aria-pressed="true"]')
    expect(hot).to_have_attribute('title', str(item['id']) + '　' + item['title'])
    grab('issue')
    q('#go').click()
    ready(item['view'], 'new')
    q('#audit-tab').click()
    ready('audit')
    q('#issues a[href="#audit-06"]').click()
    ready('audit')
    expect(q('#go')).to_be_visible()
    expect(q('#go')).to_have_attribute('href', 'street.jpg')
    q('#reset').click()
    ready('audit')
    assert zoom() == initial
    dots = q('#hotspots button')
    stage.scroll_into_view_if_needed()
    shown = dots.evaluate_all("""nodes => nodes.findIndex(b => {
        const r = b.getBoundingClientRect();
        return document.elementFromPoint(r.x+r.width/2,r.y+r.height/2) === b;
    })""")
    assert shown >= 0
    if device == 'mobile':
        dots.nth(shown).tap()
    else:
        dots.nth(shown).click()
    ready('audit')
    expect(q('#finding-title')).to_contain_text(audit['items'][shown]['title'])
    q('#axis-tab').click()
    ready('all', 'new')

    downloads = ['axis.jpg', 'small.jpg', 'audit.jpg', 'atlas.pdf', 'street.jpg']
    for name in downloads:
        q('#get').click()
        link = q(f'#downloads a[href="{name}"][download]')
        with page.expect_download(timeout=90000) as download:
            link.click()
        check(name, download.value.path().read_bytes())
    for name in ('before.jpg', 'viewer.js', 'style.css', 'study.html'):
        check(name)
    assert page.goto(base).ok
    return dict(status='passed', device=device, source_commit=info['source_commit'], page=url,
                images=images, resources=resources, views=list(VIEWS), reloaded=['tower'],
                modes=list(MODES), eaves=9, anchors=len(register['anchors']), issues=len(audit['items']),
                zoom=[initial, enlarged], fullscreen=True, dragged=dragged, downloads=downloads)
