"""Exercise the published inventory, bridge evidence, map and native downloads."""
from historical_home import r27_url
import argparse
import hashlib
import json
from pathlib import Path

from playwright.sync_api import expect, sync_playwright
from browser_city_west_p472 import SIZES, base_url

PAGE='luoyang-roads-water-r23.html'


def exercise(browser, base, device, out, expected):
    report={'device':device, 'downloads':{}, 'screenshots':{}, 'checks':[], 'page_errors':[]}
    with browser.new_context(viewport=SIZES[device], is_mobile=device=='mobile', has_touch=device=='mobile', accept_downloads=True) as ctx:
        page=ctx.new_page()
        page.on('pageerror',lambda e:report['page_errors'].append(str(e)))
        info=ctx.request.get(base+'build-info.json').json()
        report['source_commit']=info['source_commit']
        assert not expected or expected==report['source_commit']
        page.goto(r27_url(base))
        page.locator('#home-r23-open').click()
        expect(page.locator('.record')).to_have_count(118)
        for domain,n in [('road',84),('water',34)]:
            page.locator('#domain').select_option(domain)
            expect(page.locator('.record:visible')).to_have_count(n)
        page.locator('#query').fill('七里涧')
        expect(page.locator('#row-W31')).to_be_visible()
        page.goto(base+PAGE+'#row-W31')
        expect(page.locator('#row-W31')).to_have_attribute('open','')
        page.reload()
        expect(page.locator('#row-W31')).to_have_attribute('open','')
        report['checks'].append('118 records, domain filters, stream search, stable ID and refresh')
        page.goto(base+PAGE+'#G03')
        expect(page.locator('#G03')).to_contain_text('砖槽')
        page.locator('#G03 a[href*="s=G03-O02-01"]').first.click()
        expect(page.locator('.readout')).to_contain_text('西阳门')
        page.locator('#r22-to-r23').click()
        for label,anchor in [('progress','#progress'),('map','#local-map')]:
            page.locator(anchor).scroll_into_view_if_needed()
            if label=='map':
                expect(page.locator(anchor+' img')).to_be_visible()
                assert page.locator(anchor+' img').evaluate('e=>e.complete && e.naturalWidth>0')
            shot=out/f'{device}-{label}.png'
            page.screenshot(path=str(shot),animations='disabled')
            report['screenshots'][shot.name]=hashlib.sha256(shot.read_bytes()).hexdigest()
        assert page.locator('html').evaluate('(el)=>el.scrollWidth<=innerWidth+1')
        report['checks'].append('Excavation map, R22 backlink, responsive layout and screenshots')
        for name in ['ledger.csv','study.json']:
            link=page.locator(f'a[download][href$="/{name}"]')
            for attempt in range(2):
                with page.expect_download() as event:
                    link.click()
                download=event.value
                error=download.failure()
                if error!='canceled' or attempt==1: break
            assert not error,(name,error)
            dest=out/f'{device}-{name}'
            download.save_as(dest)
            digest=hashlib.sha256(dest.read_bytes()).hexdigest()
            assert digest==info['files_sha256']['roads-water-r23/'+name]
            report['downloads'][name]=digest
        report['checks'].append('Two native downloads match production SHA-256')
        if 'roads_water_r24' in info:
            from browser_roads_water_r24 import exercise_r24
            exercise_r24(page,base,out,device,info['source_commit'])
        if 'roads_water_r25' in info:
            from browser_roads_water_r25 import exercise_r25
            exercise_r25(page,base,out,device,info)
        if 'roads_water_r26' in info:
            from browser_roads_water_r26 import exercise_r26
            exercise_r26(page,base,out,device,info)
        assert not report['page_errors'],report['page_errors']
        (out/(device+'.json')).write_text(json.dumps(report,ensure_ascii=False,indent=2)+'\n')


if __name__=='__main__':
    parser=argparse.ArgumentParser()
    parser.add_argument('--base-url')
    parser.add_argument('--commit')
    parser.add_argument('--output',default='artifacts/roads-water-r23-browser')
    options=parser.parse_args()
    out=Path(options.output);out.mkdir(parents=True,exist_ok=True)
    with base_url(options.base_url) as base, sync_playwright() as pw:
        browser=pw.chromium.launch()
        for device in SIZES:
            exercise(browser,base,device,out,options.commit)
        browser.close()
