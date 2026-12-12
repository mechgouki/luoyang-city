"""Additional checks called for both production and PR by the project homepage suite."""
import hashlib
from xml.etree import ElementTree as ET
from playwright.sync_api import expect

def districts(page,base,device,out,info,shots,destinations):
    title='四郊与全城校核'
    page.locator('#home-hero').get_by_role('link',name=title,exact=True).click()
    home=base+'plan-r338/index.html'
    destinations[title]=page.url.split('#')[0]
    assert destinations[title]==home
    svg=page.locator('#plot svg')
    expect(svg).to_have_attribute('data-view','overview')
    expect(page.locator('#areas button')).to_have_count(6)
    expect(page.locator('#tabs button')).to_have_count(17)
    resources=page.locator('#files a[download]').evaluate_all("items=>items.map(a=>a.getAttribute('href'))")
    assert len(set(resources))==len(resources)==16
    assert all('plan-r338/'+k in info['files_sha256'] for k in resources)
    def area(part):
        page.locator(f'#areas button[data-area="{part}"]').click()
    def show(view):
        if view!='overview':page.locator(f'#tabs button[data-view="{view}"]').click()
        expect(svg).to_have_attribute('data-view',view)
        assert page.evaluate('document.documentElement.scrollWidth<=innerWidth+1')
        if view in ('block','bridges','southkey','fringe','bounds','phases'):
            expect(page.locator('#layers')).to_be_hidden()
            expect(page.locator('#scale')).to_have_count(0)
        else:
            expect(page.locator('#layers')).to_be_visible()
            assert page.locator('#layers input').evaluate_all("""boxes=>boxes.length===10&&boxes.every(b=>
              b.checked===(document.querySelector('#plot [data-layer="'+b.value+'"]').getAttribute('display')!=='none'))""")
        if view in ('overview','dashi','bridges','luonan','fringe','network','bounds'):
            p=out/f'{device}-r338-{view}.png'
            page.locator('.paper').screenshot(path=str(p),animations='disabled')
            shots[p.name]=hashlib.sha256(p.read_bytes()).hexdigest()
    show('overview')
    for part,items in [('33.4','xiguo dashi estates block'),('33.5','dongguo jianchun bridges xiaoshi'),
                       ('33.6','ritual luonan southkey'),('33.7','north jinyong fringe'),('33.8','network bounds phases')]:
        area(part)
        for view in items.split():show(view)
    def select(key,query):
        page.locator('#query').fill(query)
        page.locator(f'#list button[data-id="{key}"]').click()
        expect(page.locator('#card .kicker')).to_have_text(key)
    area('33.4')
    select('w_baoguang','宝光寺')
    expect(page.locator('#card')).to_contain_text('南 → 北')
    page.locator('#compare').click()
    page.locator('#plus').click()
    page.reload()
    expect(page.locator('#card .kicker')).to_have_text('w_baoguang')
    expect(page.locator('#layers input[value="old"]')).to_be_checked()
    expect(page.locator('#plot [data-layer="old"]')).to_have_attribute('display','inline')
    page.locator('#layers input[value="water"]').uncheck()
    expect(page.locator('#plot [data-layer="water"]')).to_have_attribute('display','none')
    page.locator('#reset').click()
    select('market_sitong','四通市')
    expect(page.locator('#halo > *')).to_have_count(0)
    expect(page.locator('#card')).to_contain_text('未定位')
    page.locator('#card [data-goto="southkey"]').click()
    expect(svg).to_have_attribute('data-view','southkey')
    expect(page.locator('#plot .selected')).to_have_count(1)
    area('33.7')
    page.locator('#scope').select_option('城北与外围')
    expect(page.locator('#list button')).to_have_count(34)
    page.locator('#phase').select_option('仅存名号')
    expect(page.locator('#list button')).to_have_count(1)
    page.locator('#clear').click()
    area('33.8')
    select('C001','C001')
    expect(page.locator('#card')).to_contain_text('同一来源')
    with page.expect_download() as event:page.locator('#export').click()
    assert ET.parse(event.value.path()).getroot().get('data-view')=='network'
    if device=='desktop':
        with page.expect_download() as event:page.locator('#png').click()
        png=event.value.path().read_bytes()
        assert png[:4]==b'\x89PNG' and (int.from_bytes(png[16:20],'big'),int.from_bytes(png[20:24],'big'))==(4800,3680)
    for k in ['atlas.pdf','offline.zip','conflicts.csv','terrain.csv','study.json']:
        with page.expect_download() as event:page.locator(f'a[download][href="{k}"]').click()
        assert hashlib.sha256(event.value.path().read_bytes()).hexdigest()==info['files_sha256']['plan-r338/'+k]
    page.locator('#inner-link').click()
    expect(svg).to_have_attribute('data-view','city')
    assert page.goto(base).ok

