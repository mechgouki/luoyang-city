"""Check the temple atlas, including cross-links, periods, downloads and toggle states."""
from hashlib import sha256
from playwright.sync_api import expect


def exercise_temples(page, base, device, out, info, shots, destinations):
    meta = info['temples_r41']
    url = base + meta['page']
    q = page.locator

    def press(selector):
        target = q(selector).first
        target.tap() if device == 'mobile' else target.click()

    def check(key, view='record'):
        page.wait_for_function('([k,v])=>document.documentElement.dataset.record===k && '
                               'document.documentElement.dataset.page===v',arg=[key,view],timeout=45000)
        assert page.evaluate('document.documentElement.scrollWidth<=innerWidth+1')

    def mode(name):
        press('[data-mode="'+name+'"]')
        expect(q('[data-mode="'+name+'"]')).to_have_attribute('aria-pressed','true')

    press('.temple-launch')
    expect(page).to_have_url(url+'#T01')
    check('T01')
    destinations['全城佛寺'] = page.url
    q('#stage img').evaluate('i=>i.decode()')
    target = out / f'{device}-temples.png'
    page.screenshot(path=str(target),animations='disabled')
    shots[target.name] = sha256(target.read_bytes()).hexdigest()
    mode('plan')
    press('#zone')
    expect(q('#inferred')).to_be_hidden()
    mode('diagram')
    press('#solo')
    expect(q('[data-evidence=proposed]').first).to_have_attribute('opacity','.09')
    expect(q('#stage [data-tier]')).to_have_count(9)
    press('#nav [data-page=map]')
    check('T01','map')
    mode('city')
    q('#stage img').evaluate('i=>i.decode()')
    press('#rings')
    expect(q('.marker')).to_have_count(18)
    mode('map')
    press('a[data-link=T38]')
    check('T38')
    page.reload()
    check('T38')
    expect(q('#name')).to_have_text('景明寺')
    press('#nav [data-page=compare]')
    check('T01','compare')
    press('[data-ratio="0"]')
    q('.scrub').focus()
    page.keyboard.press('ArrowRight')
    expect(q('.scrub')).to_have_value('1')
    mode('wide')
    press('#nav [data-page=sources]')
    check('T01','sources')
    q('#search').fill('建中')
    assert q('#rows a').count() >= 2
    press('#clear')
    counts = [30,47,7,2]
    for index,count in enumerate(counts):
        q('#phase').select_option(str(index))
        expect(q('#rows a')).to_have_count(count)
    press('#clear')
    expect(q('#rows a')).to_have_count(86)
    for key in [meta['table'],meta['catalogue'],meta['plan'],meta['wide']['art_full']]:
        response = page.request.get(base+key)
        assert response.ok and sha256(response.body()).hexdigest() == info['files_sha256'][key]
    assert page.goto(base).ok
    return dict(counts=counts, located=18, records=86, deep_link='T38', downloads_verified=4)
