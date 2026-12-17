"""Exercise matched images, the divider and the public downloads in both layouts."""
from hashlib import sha256
from playwright.sync_api import expect


def exercise_river(page, base, device, out, info, shots, destinations):
    meta = info['river_r40']
    url = base + meta['page']
    mobile = device == 'mobile'
    q = page.locator
    def press(selector):
        target = q(selector)
        target.tap() if mobile else target.click()

    def aligned():
        positions = q('#stage img').evaluate_all("""els=>els.map(el=>{
          const {x,y,width,height}=el.getBoundingClientRect();
          return [x,y,width,height];
        })""")
        assert len(positions)==2 and positions[0]==positions[1]
        assert page.evaluate("document.documentElement.scrollWidth <= innerWidth + 1")
        return positions[0]

    press('.river-launch')
    expect(page).to_have_url(url+'#tower')
    expect(q('#stage')).to_have_attribute('data-ready','true',timeout=45000)
    destinations['R40 同位对照'] = page.url
    assert q('#stage img').evaluate_all('els=>els.map(i=>i.naturalWidth)')==[3344,1672]
    assert q('#locations a').count()==5
    checked=[]
    for key in ['tower','west','east','bridge','all']:
        press('#locations a[href="#'+key+'"]')
        expect(q('#locations [aria-current=location]')).to_have_attribute('href','#'+key)
        expect(q('#stage')).to_have_attribute('data-region',key)
        expect(page).to_have_url(url+'#'+key)
        original=aligned()
        press('#in')
        magnified=aligned()
        assert magnified[2]>original[2]
        for value in [100,0,50]:
            press('[data-split="'+str(value)+'"]')
            expect(q('#line')).to_have_attribute('aria-valuenow',str(value))
            assert magnified == aligned()
        press('#reset')
        assert original == aligned()
        if key=='tower':
            q('#line').press('ArrowLeft')
            expect(q('#line')).to_have_attribute('aria-valuenow','46')
            box = q('#line').bounding_box()
            x,y=box['x']+box['width']/2,box['y']+box['height']/2
            page.mouse.move(x,y)
            page.mouse.down()
            page.mouse.move(x-65,y,steps=7)
            page.mouse.up()
            assert int(q('#line').get_attribute('aria-valuenow'))<46
            press('#reset')
        if key in ('bridge','tower'):
            page.reload()
            expect(q('#stage')).to_have_attribute('data-ready','true',timeout=45000)
            expect(q('#stage')).to_have_attribute('data-region',key)
            name=f'{device}-r40-{key}.png'
            png=q('#stage').screenshot(path=str(out/name),animations='disabled')
            assert len(png)>16000
            shots[name]=sha256(png).hexdigest()
        checked.append(key)
    downloads={}
    for k in ('art_full','download'):
        path=meta[k]
        with page.expect_download(timeout=60000) as event:
            press('.files a[href="./'+path.split('/')[-1]+'"]')
        file=event.value
        assert file.failure() is None and file.suggested_filename==path.split('/')[-1]
        downloads[path]=sha256(file.path().read_bytes()).hexdigest()
        assert downloads[path]==info['files_sha256'][path]
    press('#locations a[href="#bridge"]')
    expect(q('#evidence')).to_have_attribute('href','../crossings-r39/index.html#D15')
    press('#evidence')
    expect(q('#jump')).to_have_value('D15')
    page.go_back()
    expect(q('#stage')).to_have_attribute('data-region','bridge')
    press('a.home')
    expect(q('.river-past .river-folds')).to_be_visible()
    assert page.goto(base).ok
    return dict(status='passed',source_commit=info['source_commit'],positions=checked,
                downloads=downloads,archive_links=18,topics=3)
