"""Verify the R35.4 reader, evidence, static fallback downloads and real images."""
import hashlib
from playwright.sync_api import expect


def exercise_seasons(page,base,device,out,info,shots,destinations):
    root='seasons-r354/'
    url=base+root+'index.html'
    page.locator('a[href="./seasons-r354/index.html"]').click()
    expect(page).to_have_url(url)
    destinations['初秋城事']=url
    q=page.locator
    expect(q('#entries a')).to_have_count(7)
    resources,visible={},{}
    def grab(k):
        data=q('#mount').screenshot(animations='disabled',timeout=60000)
        h=hashlib.sha256(data).hexdigest()
        name=device+'-r354-'+k+'.png'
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
    for k in ('01','02','03','04','05','06','field'):
        q('#entries a[href="#'+k+'"]').click()
        expect(page).to_have_url(url+'#'+k)
        if k in ('03','field'):
            page.reload()
        img=q('#plate')
        name='art/'+k+'.jpg'
        expect(img).to_have_attribute('src',name)
        expect(q('#orig')).to_have_attribute('href',name)
        assert img.evaluate('async i=>{await i.decode();return i.naturalWidth>1440 && i.naturalHeight>800}')
        assert page.evaluate('document.documentElement.scrollWidth<=innerWidth+1')
        grab(k)
        check(name)
        q('#mark').click()
        expect(q('#mount .markers text')).to_have_count(3)
        q('#mark').click()
        if k=='03':
            q('#eaves').click()
            assert q('#mount .markers text').all_text_contents()==list('123456789')
            grab('count')
            q('#zoom').click()
            expect(q('dialog')).to_be_visible()
            expect(q('dialog .markers text')).to_have_count(9)
            w=q('dialog .mount').bounding_box()['width']
            q('#bigger').click()
            assert q('dialog .mount').bounding_box()['width']>w
            q('#close').click()
            q('#eaves').click()
        if k!='field':
            q('#compare').click()
            expect(q('#slider')).to_be_visible()
            assert q('#mount .prior img').evaluate('async i=>{await i.decode();return i.naturalWidth>1400}')
            q('#slider input').press('ArrowRight')
            expect(q('#slider input')).to_have_value('49')
            if k=='04':grab('comparison')
            q('#compare').click()
        else:expect(q('#compare')).to_be_hidden()
        q('#layers').click()
        expect(q('#choices input')).to_have_count(6)
        for key in ('core','secondary','land','ground','life','houses'):
            box=q('#choices input[value='+key+']')
            box.uncheck()
            target=q('#mount .cut [data-layer="'+key+'"]')
            expect(target).to_be_visible()
            if k=='06' and key=='land':grab('bank-off')
            box.check()
            expect(target).to_be_hidden()
        q('#layers').click()
    for key,name in (('#save','art/field.jpg'),('#svg','layers/field.svg'),('#zip','offline.zip')):
        with page.expect_download(timeout=90000) as pending:
            q(key).click()
        check(name,pending.value.path().read_bytes())
    q('#next').click()
    expect(page).to_have_url(url+'#01')
    q('#prev').click()
    expect(page).to_have_url(url+'#field')
    q('#refs a[href="#W15"]').click()
    expect(q('#record-W15[open]')).to_be_visible()
    q('#more').click()
    expect(q('#cards details')).to_have_count(59)
    q('#family').select_option(label='京师与近郊')
    expect(q('#total')).to_have_text('9 条')
    q('#family').select_option(value='')
    q('#query').fill('F07')
    expect(q('#record-F07')).to_be_visible()
    q('#query').fill('')
    q('header a[href="#map"]').click()
    assert q('.map img').evaluate('async i=>{await i.decode();return i.naturalWidth>1200}')
    for name in ('atlas.pdf','map/vegetation.svg','scenes.json','study.html'):
        check(name)
    q('a[href="study.html"]').click()
    expect(q('section#weather')).to_be_visible()
    assert page.goto(base).ok
    return dict(status='passed',device=device,source_commit=info['source_commit'],page=url,
                resources=resources,images=visible,reloaded=['03','field'],eaves=9,
                records=59,layers_per_scene=6,comparisons=6)
