"""Published sheet, source downloads and deep links in both project browser profiles."""
import hashlib
from playwright.sync_api import expect

def formal(page,base,device,out,info,shots,destinations):
    label='全城复原图'
    page.locator('#home-hero').get_by_role('link',name=label,exact=True).click()
    dest=base+'plan-r339/index.html'
    destinations[label]=page.url.split('#')[0]
    assert destinations[label]==dest
    svg=page.locator('#plate svg')
    expect(svg).to_have_attribute('data-view','all')
    expect(page.locator('#list button')).to_have_count(616)
    expect(page.locator('#views button')).to_have_count(9)
    expect(page.locator('#layers input')).to_have_count(7)
    def capture(name,selector='#plate'):
        f=out/f'{device}-r339-{name}.png'
        page.locator(selector).screenshot(path=str(f),animations='disabled')
        shots[f.name]=hashlib.sha256(f.read_bytes()).hexdigest()
    def show(view):
        page.locator(f'#views button[data-view="{view}"]').click()
        expect(svg).to_have_attribute('data-view',view)
        assert page.evaluate('document.documentElement.scrollWidth<=innerWidth+1')
    for view in 'all city inner west east north south gate temple'.split():
        show(view)
        if view in ['all','inner','gate','temple']:capture(view)
    page.locator('#expand').click()
    expect(page.locator('#expand')).to_have_attribute('aria-pressed','true')
    page.locator('#expand').click()
    page.locator('#reset').click()
    page.locator('#scope').select_option(label='文献目录')
    expect(page.locator('#list button')).to_have_count(339)
    page.locator('#scope').select_option(label='方位候选')
    expect(page.locator('#list button')).to_have_count(135)
    page.locator('#clear').click()
    def select(key,query):
        page.locator('#query').fill(query)
        page.locator(f'#list button[data-id="{key}"]').click()
        expect(page.locator('#card .id')).to_have_text(key)
    select('w_baima_xiyang','白马寺')
    expect(page.locator('#halo circle').first).to_be_attached()
    water=page.locator('#layers input[value="water"]')
    water.uncheck()
    expect(page.locator('#layer-water')).to_have_css('display','none')
    page.locator('#plus').click()
    before=svg.get_attribute('viewBox')
    page.reload()
    expect(page.locator('#card .id')).to_have_text('w_baima_xiyang')
    expect(water).not_to_be_checked()
    after=svg.get_attribute('viewBox')
    assert max(abs(float(a)-float(b)) for a,b in zip(before.split(),after.split()))<.001
    page.locator('#reset').click()
    select('market_sitong','四通市')
    expect(page.locator('#card')).to_contain_text('未定位')
    expect(page.locator('#halo circle')).to_have_count(0)
    expect(page.locator('#locate')).to_have_count(0)
    select('ic_donggong_reserved','拟建东宫')
    expect(page.locator('#card')).to_contain_text('分期附记')
    select('ic_palace_avenue','宫前御道')
    expect(page.locator('#layer-roads .hit').first).to_be_attached()
    select('D14','D14')
    expect(page.locator('#layers input[value="gaps"]')).to_be_checked()
    expect(page.locator('#layer-gaps [data-key="D14"] circle')).to_have_count(3)
    expect(page.locator('#card')).to_contain_text('未接续')
    capture('break')
    page.locator('#reset').click()
    show('inner')
    page.locator('#layer-sites [data-panel="inner"] [data-key="ic_yongning"] text').first.click()
    expect(page.locator('#card .id')).to_have_text('ic_yongning')
    expect(page.locator('#card')).to_contain_text('B12n0078')
    links=page.locator('a[download]').evaluate_all("items=>items.map(a=>a.getAttribute('href'))")
    assert len(links)==len(set(links))==7
    for k in links:
        with page.expect_download() as event:page.locator(f'a[download][href="{k}"]').click()
        assert hashlib.sha256(event.value.path().read_bytes()).hexdigest()==info['files_sha256']['plan-r339/'+k]
    assert page.goto(base).ok
