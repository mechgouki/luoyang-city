"""Run from the regular homepage test on both the build and the public website."""
from hashlib import sha256
from playwright.sync_api import expect


def exercise_places(page,base,device,out,info,shots,destinations):
    topic='places-r363/'
    url=base+topic+'index.html'
    q=page.locator
    q('a[href="./places-r363/index.html"]').click()
    destinations['街坊与山水']=url
    stage=q('#frame')
    images,downloads={},{}
    ids=('10a','10b','10c','10d','11','12','13','14','15','16')

    def ready(key):
        expect(stage).to_have_attribute('data-key',key,timeout=60000)
        expect(stage).to_have_attribute('data-ready','yes',timeout=60000)
        expect(q('#locator a[aria-current]')).to_have_attribute('href','#'+key)
        assert page.evaluate('document.documentElement.scrollWidth<=innerWidth+1')
        assert page.evaluate("""()=>['old','new'].every(k=>{
            const im=document.getElementById(k);
            return im.complete && im.naturalWidth>=720 && im.naturalWidth*2===im.naturalHeight*3;
        })""")

    def grab(key):
        raw=stage.screenshot(animations='disabled',timeout=60000)
        digest=sha256(raw).hexdigest()
        assert len(raw)>5000 and digest not in images.values()
        name=f'{device}-r363-{key}.png'
        (out/name).write_bytes(raw)
        images[key]=shots[name]=digest

    def check(button,name,digest):
        with page.expect_download(timeout=120000) as d:
            q(button).click()
        raw=d.value.path().read_bytes()
        assert sha256(raw).hexdigest()==digest, name
        downloads[name]=dict(sha256=digest,bytes=len(raw))

    ready('11')
    expect(q('#strip a')).to_have_count(7)
    expect(q('#locator a')).to_have_count(10)
    for key in ids:
        selector='#houses' if key in ('10b','10c','10d') else '#strip'
        entry=q(f'{selector} a[href="#{key}"]')
        if device=='mobile':
            entry.tap()
        else:
            entry.click()
        ready(key)
        expect(q('#source')).to_have_attribute('href','../axis-r36/index.html#audit-'+key[:2])
        grab(key)
    page.reload()
    ready('16')
    q('#locator a[href="#12"]').click()
    ready('12')
    page.go_back()
    ready('16')
    page.go_forward()
    ready('12')
    q('[data-mode="old"]').click()
    expect(stage).to_have_attribute('data-display','old')
    grab('old')
    q('[data-mode="split"]').click()
    q('#slider').focus()
    q('#slider').press('ArrowRight')
    expect(q('#slider')).to_have_value('51')
    assert q('#division').evaluate('el=>el.style.left==="51%"')
    grab('split')
    q('#plus').click()
    expect(stage).to_have_attribute('data-scale','1.50')
    q('#reset').click()
    expect(stage).to_have_attribute('data-scale','1')
    q('[data-mode="new"]').click()
    q('#focus').click()
    expect(q('#mark')).to_be_visible()
    q('#toggle').click()
    expect(q('#toggle')).to_have_attribute('aria-pressed','true')
    q('#toggle').click()
    q('#method summary').click()
    expect(q('#pairs tr')).to_have_count(4)
    assert page.evaluate('document.documentElement.scrollWidth<=innerWidth+1')
    check('#detail','12-new.webp',info['files_sha256'][topic+'plates/12-new.webp'])
    check('#atlas','atlas.pdf',info['files_sha256'][topic+'atlas.pdf'])
    check('#city','city.jpg',info['places_r363']['master_sha256'])
    expect(q('#status')).to_contain_text('已通过校验')
    q('#home').click()
    return dict(status='passed',device=device,source_commit=info['source_commit'],
                page=url,frames=list(ids),images=images,downloads=downloads,
                deep_link='16',compare='12',modes=['old','split','new'])
