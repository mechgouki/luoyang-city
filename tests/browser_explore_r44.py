"""Real desktop and touch exercise, on both staging and the deployed Pages site."""
import hashlib
import xml.etree.ElementTree as ET

from playwright.sync_api import expect


def exercise_44(context, base, device, out, info):
    stage = info['explore_r44']
    hashes = info['files_sha256']
    page = context.new_page()
    errors, shots, downloads = [], {}, {}
    page.on('pageerror', lambda err: errors.append(str(err)))
    art = info['qinglan_r431']
    source = base + stage['page']
    marks = page.locator('#walk-marks')
    toggle = page.locator('#walk-toggle')
    svg = page.locator('#drawing svg')
    study = context.request.get(base + stage['study'])
    assert study.ok and hashlib.sha256(study.body()).hexdigest() == hashes[stage['study']]
    records = study.json()['temples']

    def capture(label):
        dest = out / f'{device}-explore-{label}.png'
        page.screenshot(path=str(dest), animations='disabled')
        shots[dest.name] = hashlib.sha256(dest.read_bytes()).hexdigest()

    def check_width():
        assert page.evaluate('document.documentElement.scrollWidth <= innerWidth + 1'), page.url

    def route(key):
        page.evaluate('k => location.hash = k', key)
        page.wait_for_function('k => document.querySelector("#layout").dataset.sheet === k', arg=key)
        check_width()

    def download(css):
        with page.expect_download() as action:
            page.locator(css).click()
        asset = action.value
        assert asset.failure() is None
        data = asset.path().read_bytes()
        downloads[asset.suggested_filename] = hashlib.sha256(data).hexdigest()
        return data

    for home in ('', 'v3.0-dual.html#home'):
        assert page.goto(base + home).ok
        expect(toggle).to_be_visible()
        expect(marks).to_be_hidden()
        expect(page.locator('[data-home-primary-image]')).to_have_attribute('src','./'+art['art_full'])
        check_width()
        toggle.click()
        expect(marks).to_be_visible()
        assert marks.locator('a').evaluate_all('a=>a.map(e=>e.hash.slice(1))') == stage['guide']
        assert marks.evaluate("""m=>{
          const b = document.querySelector('[data-home-primary-image]').getBoundingClientRect();
          const list = [...m.querySelectorAll('a')].map(a=>a.getBoundingClientRect());
          return list.every((a,i)=>a.left>=b.left-1 && a.right<=b.right+1 && a.top>=b.top-1 && a.bottom<=b.bottom+1 &&
            list.every((c,j)=>j===i||a.left>=c.right||a.right<=c.left||a.top>=c.bottom||a.bottom<=c.top));
        }""")
        if not home:
            capture('guide')
            page.locator('[data-luo-view="city"]').click()
            expect(marks).to_be_hidden()
            expect(toggle).to_be_hidden()
            page.locator('[data-luo-view="luo"]').click()
            expect(toggle).to_be_visible()
            expect(marks).to_be_hidden()
            toggle.click()
        key = 'palace' if home else 'T01'
        marks.locator(f'a[href$="#{key}"]').click()
        expect(page).to_have_url(source+'#'+key)
        expect(svg).to_be_visible()
        page.reload()
        expect(svg).to_be_visible()
        check_width()

    for key in ('scale','view','avenue','heights','palace','offices','homes','market','bridge','cargo'):
        route(key)
        expect(svg).to_be_visible()
        if key in ('scale','heights','homes','bridge'):
            capture(key)
        if key == 'scale':
            page.locator('#point0').select_option('C03')
            page.locator('#point1').select_option('C04')
            expect(page.locator('#answer')).to_contain_text('9.00 m')
            page.locator('[name="water"]').uncheck()
            page.locator('[name="water"]').check()
        if key == 'palace':
            expect(svg).to_contain_text('574 m')
            page.locator('[name="old"]').uncheck()
            expect(svg).not_to_contain_text('574 m')
        if key == 'bridge':
            expect(svg.locator('[data-pontoons] use')).to_have_count(44)
            page.locator('[name="deck"]').uncheck()
            expect(svg).to_contain_text('承桥舟列')
    route('T01')
    capture('yongning')
    page.locator('#big').click()
    page.locator('#more').click()
    expect(page.locator('#size')).to_have_text('150%')
    page.locator('#names').click()
    expect(svg.locator('[data-annotations]')).to_be_hidden()
    page.locator('#names').click()
    page.locator('#big').click()
    xml = ET.fromstring(download('#save'))
    assert xml.tag == '{http://www.w3.org/2000/svg}svg'
    assert '九层木塔' in ''.join(xml.itertext())
    for name in ('plots.csv','gaps.csv','temples.csv','study.json','scene.json','reference.json'):
        body = download(f'.downloads a[href="{name}"]')
        assert hashlib.sha256(body).hexdigest() == hashes['explore-r44/'+name]
    page.locator('#catalog').click()
    page.locator('#period').select_option('0')
    expect(page.locator('#entries a')).to_have_count(30)
    page.locator('#mode').select_option('no')
    expect(page.locator('#entries a')).to_have_count(12)
    page.locator('#mode').select_option('works')
    expect(page.locator('#entries a')).to_have_count(2)
    page.locator('#reset').click()
    page.locator('#search').fill('平等寺')
    page.locator('#entries a[href="#T34"]').click()
    expect(page.locator('#summary')).to_contain_text('532')
    page.locator('#reset').click()
    expect(page.locator('#entries a')).to_have_count(86)
    plans = set()
    for r in records:
        route(r['id'])
        expect(page.locator('h1')).to_have_text(r['name'])
        if r['mapped']:
            expect(svg).to_be_visible()
            assert 'NaN' not in svg.inner_html()
            plans.add(hashlib.sha256(svg.inner_html().encode()).hexdigest())
        else:
            expect(svg).to_have_count(0)
            expect(page.locator('.dossier')).to_be_visible()
    assert len(plans) == 18 and not errors, errors
    page.close()
    return dict(status='passed', guide=stage['guide'], entries=2, drawings=10+len(plans),
                records=len(records), mapped=len(plans), screenshots=shots, downloaded_sha256=downloads,
                page_errors=errors, original_png_sha256=art['download_sha256'])
