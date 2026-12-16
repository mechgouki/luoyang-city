"""Verify the R34 citywide painting in the existing desktop and phone journeys."""
import hashlib

from playwright.sync_api import expect


LAYER_IDS = ('built', 'verdure', 'suppose', 'wash')
FOLDER = 'bird-r34/'


def panorama(page, base, device, out, info, shots, destinations):
    manifest = info['files_sha256']
    url = base + FOLDER + 'index.html'
    link = page.locator('a[href="./bird-r34/index.html"]')
    expect(link).to_have_text('盛时鸟瞰')
    link.click()
    assert page.url.split('#')[0] == url
    destinations['盛时鸟瞰'] = url
    expect(page.locator('h1')).to_have_text('北魏盛时洛阳')
    atlas = page.locator('#atlas')
    expect(atlas).to_be_visible()
    checks = {key: page.locator(f'input[type="checkbox"]#{key}') for key in LAYER_IDS}
    views, disabled, resources = {}, {}, {}

    def layer_state(off):
        actual = {key: box.is_checked() for key, box in checks.items()}
        assert actual == {key: key not in off for key in LAYER_IDS}, (off, actual)
        return actual

    def capture(name=None):
        # Check rendered pixels as well as the checkbox state, including nested layers.
        snap = atlas.screenshot(animations='disabled')
        digest = hashlib.sha256(snap).hexdigest()
        if name:
            filename = f'{device}-r34-{name}.png'
            (out / filename).write_bytes(snap)
            shots[filename] = digest
        return digest

    def ready(view, deep=True):
        expect(atlas).to_have_attribute('aria-busy', 'false', timeout=60000)
        actual = atlas.get_attribute('data-view')
        assert actual == view, (view, actual, page.locator('#caption').inner_text(), atlas.inner_html()[:250])
        expect(atlas).to_have_attribute('data-view', view)
        if deep:
            expect(page).to_have_url(url + '#' + view)
        expect(atlas.locator('img').first).to_be_attached()
        atlas.evaluate("""async el => {
            const shown = img => img.getClientRects().length && getComputedStyle(img).visibility !== 'hidden';
            // Decode in order. Retry only a transient decoder error on a complete, unchanged image.
            for (const img of Array.from(el.querySelectorAll('img')).filter(shown)) {
                const src = img.currentSrc;
                for (let attempt = 0; ; attempt++) {
                    try { await img.decode(); break; }
                    catch(e) {
                        if (e.name !== 'EncodingError' || attempt >= 2 || !img.complete ||
                            !img.naturalWidth || !src || src !== img.currentSrc) throw new Error(String(e)+' '+img.currentSrc);
                        await new Promise(resolve=>setTimeout(resolve,150*(attempt+1)));
                    }
                }
            }
            await document.fonts.ready;
        }""")
        assert page.evaluate('document.documentElement.scrollWidth <= innerWidth + 1')
        size = atlas.bounding_box()
        assert size and size['width'] > 0 and size['height'] > 0
        return [round(size['width'], 2), round(size['height'], 2)]

    size = ready('all', deep=False)
    layer_state(set())
    # Take dimensions from the rendered boxes so a stretched or clipped panorama fails.
    assert abs(size[0] * 9 / 16 - size[1]) < 4, size
    images = atlas.evaluate("""el => {
        const a = el.getBoundingClientRect();
        return Array.from(el.querySelectorAll('img')).filter(img => {
            for (let n = img; n !== el; n = n.parentElement) {
                const s = getComputedStyle(n);
                if (s.visibility === 'hidden' || s.display === 'none' || Number(s.opacity) === 0) return false;
            }
            return img.getClientRects().length > 0;
        }).map(img => {
            const r = img.getBoundingClientRect();
            return {src: img.currentSrc, width: img.naturalWidth, height: img.naturalHeight,
                    bounds: [r.left - a.left, r.top - a.top, a.right - r.right, a.bottom - r.bottom]};
        });
    }""")
    assert len(images) == 11
    for image in images:
        assert image['src'].startswith(base + FOLDER), image['src'][:100]
        image['path'] = image.pop('src').removeprefix(base)
        image['sha256'] = manifest[image['path']]
        assert image['width'] > 0 and image['height'] > 0
        assert abs(image['width'] * 9 / 16 - image['height']) < 3, image
        assert max(map(abs, image['bounds'])) < 4, image

    default = capture('all')
    views['all'] = dict(size=size, sha256=default)
    for key, box in checks.items():
        box.uncheck()
        state = layer_state({key})
        digest = capture()
        assert digest != default, ('No visible change after hiding', key)
        disabled[key] = dict(checked=state, sha256=digest)
        box.check()
        layer_state(set())
    assert len({v['sha256'] for v in disabled.values()}) == len(checks), disabled
    for box in checks.values():
        box.uncheck()
    bare = dict(checked=layer_state(set(checks)), sha256=capture('base'))
    assert bare['sha256'] != default
    for box in checks.values():
        box.check()
    layer_state(set())

    for view in ('axis', 'tower', 'bridge', 'all'):
        page.locator('#' + view).click()
        size = ready(view)
        if view == 'tower':
            assert page.reload().ok
            assert ready(view) == size
            single = page.locator('#emblem')
            with_tower = capture()
            single.uncheck()
            assert capture() != with_tower
            expect(page.locator('img[data-group="emblem"]')).to_be_hidden()
            single.check()
            expect(page.locator('img[data-group="emblem"]')).to_be_visible()
            page.locator('#labels').check()
            expect(page.locator('#markers span').first).to_be_visible()
            page.locator('#reset').click()
            assert capture() == with_tower
        if view != 'all':
            views[view] = dict(size=size, sha256=capture(view))
        views[view]['fragment'] = '#' + view
    assert len({v['sha256'] for v in views.values()}) == len(views), views

    page.locator('#art').click()
    ready('art')
    expect(atlas.locator('img')).to_have_count(1)
    expect(page.locator('#switches')).to_be_hidden()
    assert capture() != default
    assert atlas.locator('img').evaluate("img => img.naturalWidth") == 1672
    page.locator('#all').click()
    ready('all')
    assert capture() == default
    for selector, filename in (('#download', 'panorama.webp'), ('#sources', 'notes.md'), ('a[href="source.zip"]', 'source.zip')):
        anchor = page.locator(selector)
        expect(anchor).to_be_visible()
        href = anchor.evaluate('a => a.href')
        assert href == base + FOLDER + filename
        if anchor.get_attribute('download') is not None:
            with page.expect_download(timeout=60000) as event:
                anchor.click()
            payload = event.value.path().read_bytes()
            method = 'download'
        else:
            response = page.context.request.get(href, timeout=60000)
            assert response.ok
            payload = response.body()
            method = 'linked-resource'
        digest = hashlib.sha256(payload).hexdigest()
        assert payload and digest == manifest[FOLDER + filename]
        if filename.endswith('.webp'):
            assert payload[:4] == b'RIFF' and payload[8:12] == b'WEBP'
        resources[filename] = dict(url=href, method=method, sha256=digest, bytes=len(payload))

    previous = base + 'plan-r339/index.html'
    plan = page.locator('#plan')
    expect(plan).to_be_visible()
    assert plan.evaluate('a => a.href') == previous
    if plan.get_attribute('target') == '_blank':
        with page.expect_popup() as pending:
            plan.click()
        prior = pending.value
    else:
        plan.click()
        prior = page
    expect(prior).to_have_url(previous)
    expect(prior.locator('#plate svg')).to_have_attribute('data-view', 'all')
    if prior != page:
        prior.close()
    assert page.goto(base).ok
    return dict(status='passed', source_commit=info['source_commit'], device=device, url=url,
                images=images, views=views, disabled=disabled, base=bare, reloaded='#tower',
                resources=resources, previous=previous)
