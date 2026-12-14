"""Six real images, mask controls, eaves, mobile zoom and verified downloads."""
import hashlib
from playwright.sync_api import expect


def exercise_quarters(page,base,device,out,info,shots,destinations):
    root='quarters-r353/'
    url=base+root+'index.html'
    page.locator('a[href="./quarters-r353/index.html"]').click()
    expect(page).to_have_url(url)
    destinations['六区鸟瞰']=url
    expect(page.locator('#entries a')).to_have_count(6)
    resources,visible={},{}
    def grab(k):
        data=page.locator('#mount').screenshot(animations='disabled',timeout=60000)
        h=hashlib.sha256(data).hexdigest()
        name=device+'-r353-'+k+'.png'
        assert h not in visible.values() and len(data)>14000
        visible[k]=shots[name]=h
        (out/name).write_bytes(data)
    def check(name,raw=None):
        if raw is None:
            resp=page.context.request.get(base+root+name,timeout=90000)
            assert resp.ok,name
            raw=resp.body()
        h=hashlib.sha256(raw).hexdigest()
        assert h==info['files_sha256'][root+name],name
        resources[name]=dict(sha256=h,bytes=len(raw))
    for k in ('01','02','03','04','05','06'):
        page.locator('#entries a[href="#'+k+'"]').click()
        expect(page).to_have_url(url+'#'+k)
        if k in ('03','06'):
            page.reload()
        expect(page.locator('#counter')).to_have_text(k)
        img=page.locator('#plate')
        name='art/'+k+'.jpg'
        expect(img).to_have_attribute('src',name)
        expect(page.locator('#original')).to_have_attribute('href',name)
        assert img.evaluate('async i=>{await i.decode();return [i.naturalWidth,i.naturalHeight]}')==[1672,941]
        assert page.evaluate('document.documentElement.scrollWidth<=innerWidth+1')
        grab(k)
        check(name)
        if k=='03':
            page.locator('#eaves').click()
            expect(page.locator('#guides text')).to_have_count(9)
            assert page.locator('#guides text').all_text_contents()==list('123456789')
            grab('count')
            page.locator('#zoom').click()
            expect(page.locator('dialog')).to_be_visible()
            expect(page.locator('dialog svg text')).to_have_count(9)
            width=page.locator('dialog .mount').bounding_box()['width']
            page.locator('#bigger').click()
            assert page.locator('dialog .mount').bounding_box()['width']>width
            page.locator('#close').click()
            page.locator('#eaves').click()
        page.locator('#mark').click()
        expect(page.locator('#guides text')).to_have_count(3)
        page.locator('#mark').click()
        page.locator('#layers').click()
        expect(page.locator('.switches input')).to_have_count(6)
        for key in ('core','secondary','land','ground','life','houses'):
            box=page.locator('.switches input[value='+key+']')
            box.uncheck()
            expect(page.locator('#cut [data-layer="'+key+'"]')).to_be_visible()
            if k=='06' and key=='secondary':
                grab('wall-off')
            box.check()
        expect(page.locator('#cut')).to_be_hidden()
        page.locator('#layers').click()
    page.locator('#next').click()
    expect(page.locator('#counter')).to_have_text('01')
    page.locator('#prev').click()
    expect(page.locator('#counter')).to_have_text('06')
    for key,name in (('#save','art/06.jpg'),('#svg','layers/06.svg'),('#zip','offline.zip')):
        with page.expect_download(timeout=90000) as pending:
            page.locator(key).click()
        check(name,pending.value.path().read_bytes())
    for name in ('atlas.pdf','map/index353.svg','scenes.json'):
        check(name)
    assert page.goto(base).ok
    return dict(status='passed',device=device,source_commit=info['source_commit'],
                page=url,resources=resources,images=visible,reloaded=['03','06'],eaves=9,layers_per_scene=6)
