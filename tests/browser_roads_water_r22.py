"""Exercise R22 map selection, shared IDs, provenance, downloads and offline navigation."""
from historical_home import r27_url
import argparse
import hashlib
import json
from pathlib import Path
from tempfile import TemporaryDirectory
from zipfile import ZipFile

from playwright.sync_api import expect, sync_playwright
from browser_city_west_p472 import base_url, SIZES

PAGE='luoyang-roads-water-r22.html'
DIR='roads-water-r22/'


def exercise(browser,base,device,output,commit):
    report=dict(device=device,checks=[],downloads={},screenshots={},errors=[])
    with browser.new_context(viewport=SIZES[device],is_mobile=device=='mobile',has_touch=device=='mobile',accept_downloads=True) as ctx:
        page=ctx.new_page()
        page.on('pageerror',lambda e:report['errors'].append(str(e)))
        info=ctx.request.get(base+'build-info.json').json()
        assert not commit or info['source_commit']==commit
        report['source_commit']=info['source_commit']
        hashed=info['files_sha256']
        page.goto(r27_url(base))
        page.locator('#home-r22-open').click()
        expect(page.locator('[data-panel="plan"]')).to_be_visible()
        row='R01-P01'
        # The labelled path is an accessible SVG link and can be keyboard-activated at any zoom.
        anchor=page.locator(f'[data-panel="plan"] a[data-segment="{row}"]').first
        anchor.focus()
        anchor.press('Enter')
        expect(page.locator('.readout h3')).to_contain_text(row)
        page.locator('a[data-view="axon"]').click()
        expect(page.locator(f'[data-panel="axon"] a.active[data-segment="{row}"]').first).to_be_visible()
        page.reload()
        expect(page.locator('.readout')).to_contain_text('原图断笔')
        page.locator('#zoom').click()
        expect(page.locator('[data-panel="axon"] .mapframe')).to_have_class('mapframe zoom')
        page.locator('#zoom').click()
        report['checks'].append('艺术全景入口、地图选段、同段轴测投影、放大和刷新恢复')
        for view in ('plan','axon','relations'):
            page.locator(f'a[data-view="{view}"]').click()
            page.locator('#atlas').scroll_into_view_if_needed()
            shot=output/f'{device}-{view}.png'
            page.screenshot(path=str(shot),animations='disabled')
            report['screenshots'][shot.name]=hashlib.sha256(shot.read_bytes()).hexdigest()
        assert page.locator('html').evaluate('(el)=>el.scrollWidth<=innerWidth+1')
        page.locator('.relrow[data-segment="RW-G02-02"]').click()
        expect(page.locator('.readout')).to_contain_text('阮曲')
        expect(page.locator('.readout a',has_text='查看核读影叶')).to_be_visible()
        page.locator('#filter').fill('G04-02')
        summary=page.locator('details#G04-02 > summary')
        summary.click()
        page.locator('details#G04-02 a.locate').click()
        expect(page.locator('.readout h3')).to_contain_text('G04-02')
        report['checks'].append('分区关系、影叶链接、依据表检索与明细反查')
        for name in ('plan.svg','axon.svg','atlas.pdf','segments.csv','atlas.json','offline.zip'):
            with page.expect_download() as pending:
                page.locator(f'.downloads a[href="./{DIR}{name}"]').click()
            target=output/(device+'-'+name)
            pending.value.save_as(target)
            h=hashlib.sha256(target.read_bytes()).hexdigest()
            assert h==hashed[DIR+name]
            report['downloads'][name]=h
        with TemporaryDirectory() as tmp, ZipFile(output/(device+'-offline.zip')) as archive:
            archive.extractall(tmp)
            offline=ctx.new_page()
            offline.goto((Path(tmp)/PAGE).as_uri()+'#v=relations&s=G01-R02')
            expect(offline.locator('.readout')).to_contain_text('浮桥')
            offline.locator('a[data-view="plan"]').click()
            expect(offline.locator('[data-panel="plan"]')).to_be_visible()
        report['checks'].append('6次原生下载匹配生产清单，离线解包后深链接与切图')
        assert not report['errors'],report
    return report


if __name__=='__main__':
    p=argparse.ArgumentParser()
    p.add_argument('--base-url');p.add_argument('--commit');p.add_argument('--output',default='artifacts/roads-water-r22-browser');p.add_argument('--executable')
    a=p.parse_args();dest=Path(a.output);dest.mkdir(parents=True,exist_ok=True)
    with base_url(a.base_url) as base,sync_playwright() as pw:
        browser=pw.chromium.launch(executable_path=a.executable)
        for device in SIZES:
            result=exercise(browser,base,device,dest,a.commit)
            (dest/(device+'.json')).write_text(json.dumps(result,ensure_ascii=False,indent=2))
        browser.close()
