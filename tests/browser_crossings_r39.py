"""Reach R39 through the real homepage, including exact byte downloads in both layouts."""
from hashlib import sha256
from playwright.sync_api import expect


def exercise_crossings(page, base, device, out, info, shots, destinations):
    meta = info['crossings_r39']
    url = base+meta['page']
    mobile = device == 'mobile'
    q = page.locator
    pictures, downloads = {}, {}

    def click(selector):
        node = q(selector)
        node.tap() if mobile else node.click()

    def ready(name=None):
        page.evaluate('()=>new Promise(done=>requestAnimationFrame(()=>requestAnimationFrame(done)))')
        expect(q('#stage')).to_have_attribute('data-ready','yes',timeout=60000)
        assert page.evaluate('document.documentElement.scrollWidth<=innerWidth+1')
        if name:
            snap = page.screenshot(animations='disabled', timeout=60000)
            digest = sha256(snap).hexdigest()
            assert len(snap)>12500 and digest not in pictures.values()
            filename = f'{device}-r39-{name}.png'
            (out/filename).write_bytes(snap)
            pictures[name] = shots[filename] = digest

    for n,(label,suffix) in enumerate([('R39　路水合图',''),('八处精绘对照','#compare')], 1):
        node = q('.main39 a:nth-child('+str(n)+')')
        expect(node).to_be_visible()
        assert node.inner_text() == label
        expect(node).to_have_attribute('href','./'+meta['page']+suffix)
        destinations[label] = url+suffix
    click('.main39 a:first-child')
    expect(q('#jump option')).to_have_count(33)
    expect(q('#vector [data-gap] circle')).to_have_count(48)
    ready('plan')
    click('#all')
    expect(q('#reading .list')).to_have_count(24)
    click('[data-to="D16"]')
    keys = q('#jump option').evaluate_all('els=>els.slice(1,25).map(e=>e.value)')
    assert set(keys) == {f'D{i:02}' for i in range(1,25)}
    for i, key in enumerate(keys):
        if i:
            q('#jump').select_option(key)
        expect(q('#jump')).to_have_value(key)
        expect(q('#marks .pin')).to_have_count(2)
        expect(q('#reading .kicker')).to_contain_text(key)
        ready('ward' if key=='D07' else None)
        assert q('#marks .pin').evaluate_all("""pins=>pins.every(el=>{
            const p=el.getBoundingClientRect(),r=el.parentElement.getBoundingClientRect();
            return p.x>=r.left-6 && p.y>=r.top-6 && p.x<r.right && p.y<r.bottom})""")
    q('#jump').select_option('D12')
    expect(q('#reading')).to_contain_text('100.7')
    click('summary')
    assert q('#sources a').count()>=4
    q('#jump').select_option('D01')
    click('#year')
    expect(page).to_have_url(url+'#D01~527')
    page.reload()
    expect(q('#timeNote')).to_contain_text('527')
    ready('time')
    click('#year')
    expect(q('#timeNote')).to_have_count(0)
    q('#jump').select_option('D15')
    click('#art')
    ready('river')
    before = q('#ratio').inner_text()
    click('#in')
    ready()
    assert q('#ratio').inner_text()!=before
    click('#reset')
    ready()
    expect(q('#ratio')).to_have_text(before)
    click('#home')
    click('#places')
    expect(q('#reading .list')).to_have_count(8)
    scenes = q('#jump option').evaluate_all('els=>els.slice(25).map(e=>e.value)')
    assert set(scenes)==set('court temple street river west east gate north'.split())
    for i,key in enumerate(scenes):
        if not i:
            click('[data-to="court"]')
        else:
            click('#next')
        expect(q('#jump')).to_have_value(key)
        ready('street' if key=='street' else None)
        expect(q('#wipe')).to_be_visible()
        # The two sides must differ inside this actual, same-camera view.
        assert q('#wipe').evaluate("""el=>{
            const c=document.querySelector('canvas'),x=c.width,y=c.height;
            function sample(value){
                el.value=value;el.dispatchEvent(new Event('input'));
                return c.getContext('2d').getImageData(0,0,x,y).data
            }
            const left=sample(0),right=sample(100);
            el.value=50;el.dispatchEvent(new Event('input'));
            return left.some((v,i)=>v!==right[i]);
        }""")
    click('#open')
    for name in ('sheet.svg','gaps.csv','register.json','北魏洛阳_R39_全城精绘.jpg'):
        master = name.endswith('.jpg')
        selector = '#master' if master else '#files a[href="'+name+'"]'
        with page.expect_download(timeout=180000) as pending:
            click(selector)
        item = pending.value
        assert item.suggested_filename == name
        downloads[name] = sha256(item.path().read_bytes()).hexdigest()
        assert downloads[name] == (meta['master_sha256'] if master else info['files_sha256']['crossings-r39/'+name])
    click('#close')
    click('#return')
    expect(q('#home-hero .main39')).to_be_visible()
    click('.main39 a:last-child')
    expect(q('#jump')).to_have_value('court')
    ready('court')
    click('#return')
    expect(q("#home-hero .main39")).to_be_visible()
    return dict(status='passed',device=device,source_commit=info['source_commit'],pairs=keys,scenes=scenes,
                screenshots=pictures,downloads=downloads,deep_link=url+'#D01~527')
