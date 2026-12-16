"""Interact with R37 through the served homepage on both browser sizes."""
from hashlib import sha256
from playwright.sync_api import expect


def exercise_panorama(page, base, device, out, info, shots, destinations):
    q = page.locator
    meta = info['panorama_r37']
    url = base + meta['page']
    pictures, downloads = {}, {}

    def click(selector):
        target = q(selector)
        target.tap() if device == 'mobile' else target.click()

    def ready(title, key):
        expect(q('#name')).to_have_text(title)
        page.evaluate('()=>new Promise(r=>requestAnimationFrame(()=>requestAnimationFrame(()=>r())))')
        expect(q('#stage')).to_have_attribute('data-ready', 'yes', timeout=60000)
        assert page.evaluate('document.documentElement.scrollWidth <= innerWidth+1')
        raw = page.screenshot(animations='disabled', timeout=60000)
        digest = sha256(raw).hexdigest()
        assert len(raw) > 15000 and digest not in pictures.values()
        name = f'{device}-r37-{key}.png'
        (out/name).write_bytes(raw)
        pictures[key] = shots[name] = digest

    click('a[href="./panorama-r37/index.html"]')
    destinations['全城精绘'] = url
    expect(q('#rail a')).to_have_count(20)
    expect(q('#focus optgroup option')).to_have_count(52)
    ready('盛时全城', 'city')
    click('#rail a[href="#pagoda"]')
    click('#count')
    ready('永宁寺', 'pagoda')
    expect(q('#stage')).to_have_attribute('data-detail', 'axis')
    assert '#pagoda?eaves=9' in page.url
    click('#rail a[href="#market"]')
    click('#compare')
    q('#slider').press('ArrowLeft')
    expect(q('#slider')).to_have_value('49')
    ready('大市南缘', 'market')
    assert '#market?left=49' in page.url
    click('#compare')
    click('#evidence')
    q('#focus').select_option('D15')
    expect(q('#name')).to_have_text('永桥北岸')
    assert page.url == url + '#D15'
    assert page.reload().ok
    expect(q('#focus')).to_have_value('D15')
    ready('永桥北岸', 'bridge')
    click('#plus')
    assert '?v=' in page.url
    click('#info')
    for selector, name, expected in [
            ('a[download]', 'register.json', info['files_sha256']['panorama-r37/register.json']),
            ('#save', '盛时洛阳_R37.jpg', meta['master_sha256'])]:
        with page.expect_download(timeout=150000) as wait:
            click(selector)
        item = wait.value
        assert item.suggested_filename == name
        downloads[name] = sha256(item.path().read_bytes()).hexdigest()
        assert downloads[name] == expected
    click('.close')
    click('#back')
    return dict(status='passed', device=device, source_commit=info['source_commit'], page=url,
                images=pictures, downloads=downloads, restored='D15', comparison=49, scenes=20)
