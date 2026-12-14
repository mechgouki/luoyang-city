"""R35.1 and R35.2. Render both paintings, a clean plate, architectural families and downloads."""
import hashlib
from playwright.sync_api import expect

def exercise_study(page,base,device,out,info,shots,destinations):
    folder='study-r35/'
    url=base+folder+'index.html'
    page.locator('a[href="./study-r35/index.html"]').click()
    expect(page).to_have_url(url)
    destinations['叠合与建筑']=url
    load,assets={},{}
    def capture(node,key):
        data=node.screenshot(animations='disabled',timeout=60000)
        digest=hashlib.sha256(data).hexdigest()
        assert len(data)>1400 and digest not in load.values()
        path=f'{device}-r35-{key}.png'
        (out/path).write_bytes(data)
        shots[path]=load[key]=digest
    def in_frame(selector):
        # A visible group can still have a clipped label or a cropped ground point.
        assert page.locator(selector).evaluate('''el=>{
          const v=el.ownerSVGElement.viewBox.baseVal, b=el.getBBox(), margin=6;
          return b.x>=v.x+margin && b.y>=v.y+margin &&
            b.x+b.width<=v.x+v.width-margin && b.y+b.height<=v.y+v.height-margin;
        }'''),selector
    def fit():
        assert page.evaluate('document.documentElement.scrollWidth<=innerWidth+1')
    def active(name,zoom):
        expect(sheet).to_have_attribute('data-back',name)
        expect(sheet).to_have_attribute('data-zoom',zoom)
        page.locator('#under').evaluate('''el => {
          const img=new Image();img.src=el.getAttribute("href");return img.decode().then(()=>{
            if(img.naturalWidth!==1672||img.naturalHeight!==941)throw Error("wrong backing plate");
          })
        }''')
        fit()
    sheet=page.locator('#sheet svg')
    active('view','frame')
    expect(page.locator('#rows tr')).to_have_count(11)
    expect(page.locator('#rows tr.check')).to_have_count(4)
    expect(page.locator('#rows tr.scenario')).to_have_count(3)
    expect(page.locator('#l-view-check')).to_be_visible()
    capture(page.locator('.board'),'view')
    page.locator('#opacity').fill('33')
    expect(page.locator('#amt')).to_have_text('33%')
    page.locator('button[data-zoom="core"]').click()
    page.locator('#c-roads').uncheck()
    page.reload()
    active('view','core')
    expect(page.locator('#opacity')).to_have_value('33')
    expect(page.locator('#c-roads')).not_to_be_checked()
    expect(page.locator('#l-roads')).to_be_hidden()
    in_frame('#l-view-check')
    capture(page.locator('.board'),'core')
    page.locator('button[data-back="home"]').click()
    page.locator('button[data-zoom="south"]').click()
    active('home','south')
    expect(page.locator('#l-home-scenario')).to_be_visible()
    expect(page.locator('#l-view-check')).to_be_hidden()
    in_frame('#l-home-scenario')
    capture(page.locator('.board'),'south')
    page.locator('button[data-back="paper"]').click()
    active('paper','all')
    expect(page.locator('#opacity')).to_be_disabled()
    assert page.locator('#under').evaluate("el=>getComputedStyle(el).opacity")=='0'
    for k in ['trees','houses','gaps']:
        page.locator('#c-'+k).check()
        expect(page.locator('#l-'+k)).to_be_visible()
    capture(page.locator('.board'),'paper')
    page.locator('#reset').click()
    active('view','frame')
    page.locator('#typeLink').click()
    expect(page.locator('#families a')).to_have_count(7)
    seen=[]
    for k in 'taiji hall changhe gate tower buddha cloister estate court cottage market inn farm'.split():
        sel='a[href="#types/'+k+'"]'
        page.locator('#families '+sel+',#variants '+sel).first.click()
        if k=='tower':page.reload()
        expect(page).to_have_url(url+'#types/'+k)
        drawing=page.locator('#drawing')
        expect(drawing).to_have_attribute('src','draw/'+k+'.svg')
        assert drawing.evaluate('async img=>{await img.decode();return [img.naturalWidth,img.naturalHeight]}')==[1200,640]
        assert page.locator('#sources article').count()>0
        fit();seen.append(k)
        if k in ['tower','taiji','farm']:capture(page.locator('.illustration'),k)
    assert len(set(seen))==13
    for name in ['atlas.pdf','data/QGIS.zip','offline.zip','data/residuals.csv','draw/farm.svg','data/registration.svg']:
        link=page.locator('a[href="'+name+'"][download]') if name!='atlas.pdf' else page.locator('#pdf')
        expect(link).to_be_visible()
        target=link.evaluate('a=>a.href')
        assert target==base+folder+name
        if name in ['offline.zip','data/QGIS.zip']:
            with page.expect_download(timeout=90000)as pending:link.click()
            raw=pending.value.path().read_bytes()
        else:
            response=page.context.request.get(target,timeout=90000)
            assert response.ok
            raw=response.body()
        h=hashlib.sha256(raw).hexdigest()
        assert h==info['files_sha256'][folder+name],name
        assets[name]=dict(bytes=len(raw),sha256=h)
    assert page.goto(base).ok
    return dict(url=url,device=device,source_commit=info['source_commit'],status='passed',resources=assets,
                layers=['trees','houses','gaps'],plate_ids=seen,reloaded=['view/core','types/tower'],images=load)
