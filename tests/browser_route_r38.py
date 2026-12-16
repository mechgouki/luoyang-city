"""Test the public R38 links, paired samples, catalogue, map round trip and exact JPEG."""
from hashlib import sha256
from playwright.sync_api import expect


def exercise_route(page, base, device, out, info, shots, destinations):
    q = page.locator
    meta = info['route_r38']
    url = base + meta['page']
    pictures, downloads = {}, {}
    mobile = device == 'mobile'

    def click(selector):
        node = q(selector)
        node.tap() if mobile else node.click()

    def ready(key=None):
        page.evaluate('()=>new Promise(r=>requestAnimationFrame(()=>requestAnimationFrame(()=>r())))')
        expect(q('#stage')).to_have_attribute('data-ready', 'yes', timeout=60000)
        assert page.evaluate('document.documentElement.scrollWidth<=innerWidth+1')
        if key:
            raw = page.screenshot(animations='disabled', timeout=60000)
            digest = sha256(raw).hexdigest()
            assert len(raw) > 13500 and digest not in pictures.values()
            name = f'{device}-r38-{key}.png'
            (out/name).write_bytes(raw)
            pictures[key] = shots[name] = digest

    for i,(label,suffix) in enumerate([('看全城',''),('沿御道','#tour1'),('查依据','#catalog')],1):
        a=q('.route38 a:nth-child('+str(i)+')')
        expect(a).to_be_visible()
        expect(a).to_have_text(label)
        expect(a).to_have_attribute('href','./'+meta['page']+suffix)
        destinations[label]=url+suffix
    click('.route38 a:first-child')
    expect(q('#rail a')).to_have_count(32)
    expect(q('#focus optgroup option')).to_have_count(52)
    ready('city')
    click('#districts')
    expect(q('[data-zone]')).to_have_count(4)
    click('#content > button:first-child')
    expect(q('.plate')).to_have_count(2)
    q('.pic img').evaluate_all('imgs=>Promise.all(imgs.map(i=>i.decode()))')
    assert q('.pic').evaluate_all('nn=>new Set(nn.map(n=>n.clientWidth)).size===1')
    ready('paired')
    click('.plate:first-child')
    expect(q('#name')).to_have_text('西郭大市')
    for zone in ('west38','east38','north38','south38'):
        click('#districts')
        click(f'[data-zone="{zone}"]')
        expect(q('#wipe')).to_be_visible()
        q('#slider').press('ArrowLeft')
        assert page.url.endswith('#'+zone+'?left=49')
        ready(zone)
    click('#back')
    click('.route38 a:nth-child(2)')
    expect(q('.groups button')).to_have_count(8)
    ready('south')
    click('#closebook')
    stops=['洛南四馆、四里','永桥两岸','宣阳门方向','铜驼街南段','西望永宁寺','宫前横街','宫城阊阖门','太极殿']
    for index,title in enumerate(stops,1):
        expect(q('#name')).to_have_text(title)
        assert page.url.endswith('#tour'+str(index))
        if index==2:
            click('#actions button:last-child')
            expect(q('#focus')).to_have_value('D15')
            click('#plus')
            ready('bridge')
            before=page.url
            assert '#D15?v=' in before and 'via=tour2' in before
            pos=q('#stage').get_attribute('data-view')
            click('#plan')
            frame=page.frame_locator('#surface')
            expect(frame.locator('#card .id')).to_have_text('D15',timeout=60000)
            expect(frame.locator('#locate')).to_be_visible()
            expect(frame.locator('#plate svg')).not_to_have_attribute('data-view','all')
            ready('plan')
            click('#planeSource')
            expect(q('#content')).to_contain_text('图 3.6')
            expect(q('#content')).to_contain_text('题签遮线')
            ready('source')
            click('#closebook')
            ready()
            assert page.url==before and q('#stage').get_attribute('data-view')==pos
            assert page.reload().ok
            expect(q('#focus')).to_have_value('D15')
            ready()
            assert page.url==before
            click('#actions button:nth-child(2)')
        if index==5:
            click('#count')
            expect(q('#count')).to_have_attribute('aria-pressed','true')
            ready('eaves')
        if index==6:
            expect(q('#actions button')).to_have_count(6)
        click('#next')
    expect(q('#name')).to_have_text('盛时全城')
    click('#back')
    click('.route38 a:last-child')
    expect(q('[data-item]')).to_have_count(339)
    for name,count in meta['catalogue'].items():
        q('.types').select_option(name)
        expect(q('[data-item]')).to_have_count(count)
    q('.types').select_option('分期附记')
    click('[data-item]:first-child')
    expect(q('#content')).to_contain_text('不在鸟瞰画面设点')
    click('#closebook')
    click('#evidenceBook')
    q('.types').select_option('')
    q('.find').fill('永宁寺')
    click('[data-item="ic_yongning"]')
    expect(q('#content')).to_contain_text('图源参照')
    click('#content > .chip:first-of-type')
    expect(q('#focus')).to_have_value('geo-yongning-pagoda-reference')
    click('#homeview')
    click('#evidenceBook')
    click('#content > button:first-child')
    expect(q('[data-gap]')).to_have_count(24)
    click('#closebook')
    click('#info')
    for selector,name,expected in [
            ('#sheet a[href="gaps.csv"]','gaps.csv',info['files_sha256']['route-r38/gaps.csv']),
            ('#sheet a[href="register.json"]','register.json',info['files_sha256']['route-r38/register.json']),
            ('#save','盛时洛阳_R38.jpg',meta['master_sha256'])]:
        with page.expect_download(timeout=160000) as wait:
            click(selector)
        item=wait.value
        assert item.suggested_filename==name
        downloads[name]=sha256(item.path().read_bytes()).hexdigest()
        assert downloads[name]==expected
    click('.close')
    click('#back')
    return dict(status='passed',device=device,source_commit=info['source_commit'],page=url,
                images=pictures,downloads=downloads,roundtrip='D15',restored=before,stops=stops,
                entries=339,reviewed=24,zones=4,scenes=32)
