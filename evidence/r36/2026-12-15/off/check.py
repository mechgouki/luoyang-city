from pathlib import Path
from playwright.sync_api import sync_playwright
from xml.etree import ElementTree as ET
import hashlib
f=Path('work/exports/R36.2-分层审图.html')
with sync_playwright() as p:
    browser=p.chromium.launch()
    for w,h in [(1440,960),(390,844),(320,695)]:
        with browser.new_context(viewport={'width':w,'height':h},is_mobile=w<600,has_touch=w<600,offline=True) as c:
            pg=c.new_page()
            err=[]
            pg.on("pageerror",lambda exc:err.append(str(exc)))
            pg.goto(f.resolve(strict=True).as_uri(),timeout=90000)
            pg.wait_for_load_state()
            pg.evaluate("document.fonts.ready")
            root=pg.locator('#folio')
            assert not err,err
            assert pg.evaluate('document.documentElement.scrollWidth<=innerWidth+1')
            assert pg.locator('input').count()==21
            assert pg.locator('[data-pt]').count()==15
            pics=set()
            def shot(n):
                s=root.screenshot(path=f'work/{w}-{n}.png')
                key=hashlib.sha256(s).hexdigest()
                assert key not in pics,n
                pics.add(key)
            shot('master')
            pg.locator('#without').click()
            shot('remove')
            pg.locator('input[value=edges]').check()
            assert pg.locator('#L-spire').is_visible()
            shot('eaves')
            pg.locator('#sketch').click()
            shot('ground')
            pg.locator('input[value=houses]').uncheck()
            shot('homes')
            pg.locator('#picture').click()
            pg.locator('input[value=pins]').check()
            shot('pins')
            pg.locator('#plus').click()
            pg.locator('[data-frame]').first.click()
            pg.locator('input[value=pins]').uncheck()
            for x in pg.locator('[data-kind=photo]').all():
                x.uncheck();name=x.get_attribute('value')
                assert pg.locator('#L-'+name).is_hidden()
                x.check()
            with pg.expect_download() as got:
                pg.locator('#save').click()
            d=got.value
            assert not d.failure()
            data=d.path().read_bytes()
            svg=ET.fromstring(data)
            groups=[e for e in svg if e.tag.endswith('}g')]
            assert len(groups)==21
            assert len([a for a in svg.iter() if a.tag.endswith('}image')])==11
            if w==1440:Path('work/offline.svg').write_bytes(data)
            assert not err,err
            print(w,h,'6 distinct views',len(groups),'Inkscape layers',len(data),'bytes',err,flush=True)
    browser.close()
