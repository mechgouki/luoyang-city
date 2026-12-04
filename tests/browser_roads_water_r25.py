"""Check the same selectable segment across the published map views and downloads."""
from historical_home import r27_url
import hashlib
import json
from playwright.sync_api import expect


def exercise_r25(page, base, out, device, info):
    page.goto(r27_url(base))
    page.locator('#home-r25-open').click()
    expect(page.locator('#view-plan')).to_have_attribute('aria-pressed','true')
    page.locator('#find-record').click()
    page.locator('#record-search').fill('W27')
    expect(page.locator('#record-select option')).to_have_count(1)
    expect(page.locator('#record-detail')).to_contain_text('景明寺')
    assert page.locator('#record-relations li').count() >= 1
    page.locator('#record-search').fill('')
    expect(page.locator('#record-select option')).to_have_count(107)
    selected=page.locator('#segment-select').input_value()
    assert selected
    for view in ('aerial','source','plan'):
        page.locator('#view-'+view).click()
        expect(page.locator('#view-'+view)).to_have_attribute('aria-pressed','true')
        expect(page.locator('#segment-select')).to_have_value(selected)
        expect(page.locator('#segment-detail')).to_contain_text(selected)
        expect(page.locator('#map a[aria-current="true"]').first).to_be_visible()
    page.locator('#map a[data-segment]').first.focus()
    page.locator('#map a[data-segment]').first.press('Enter')
    key=page.locator('#segment-select').input_value()
    assert 'segment=' in page.url
    page.reload()
    expect(page.locator('#segment-select')).to_have_value(key)
    page.locator('#view-palace').click()
    expect(page.locator('#view-palace')).to_have_attribute('aria-pressed','true')
    page.locator('#view-source').click()
    expect(page.locator('#source-frame')).to_be_visible()
    page.locator('#source-frame').select_option(index=0)
    expect(page.locator('#segment-detail a[href^="http"]').first).to_be_visible()
    page.locator('#view-plan').click()
    page.locator('#map').scroll_into_view_if_needed()
    page.screenshot(path=str(out/f'r25-{device}.png'),animations='disabled')
    assert page.locator('html').evaluate('(el)=>el.scrollWidth<=innerWidth+1')
    checks={}
    for anchor,name in [('atlas','atlas.pdf'),('segments','segments.csv'),('study','study.json'),('offline','offline.zip')]:
        for attempt in range(2):
            with page.expect_download() as event:
                page.locator('#download-'+anchor).click()
            download=event.value
            if download.failure()!='canceled' or attempt: break
        assert not download.failure(),(name,download.failure())
        dest=out/f'r25-{device}-{name}'
        download.save_as(dest)
        checks[name]=hashlib.sha256(dest.read_bytes()).hexdigest()
        assert info['files_sha256']['roads-water-r25/'+name]==checks[name]
    report={'source_commit':info['source_commit'],'device':device,'counts':info['roads_water_r25']['counts'],
            'downloads':checks,'map_views_selection_navigation_and_deep_link':'passed'}
    (out/f'r25-{device}.json').write_text(json.dumps(report,ensure_ascii=False,indent=2)+'\n')
