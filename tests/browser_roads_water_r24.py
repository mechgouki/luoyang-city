"""R24 desktop and mobile interactions; run with the existing inventory acceptance."""
from historical_home import r27_url
import hashlib
import json
from playwright.sync_api import expect


def exercise_r24(page, base, out, device, commit):
    page.goto(r27_url(base))
    page.locator('#home-r24-open').click()
    expect(page.locator('.entry')).to_have_count(107)
    page.locator('#domain').select_option('water')
    expect(page.locator('.entry:visible')).to_have_count(31)
    page.locator('#query').fill('W31')
    expect(page.locator('#W31')).to_be_visible()
    page.goto(base+'luoyang-roads-water-r24.html#P05')
    expect(page.locator('#P05')).to_have_attribute('open','')
    expect(page.locator('#P05 .local-plate').first).to_be_visible()
    page.locator('#aerial').click()
    expect(page.locator('#aerial-map')).to_be_visible()
    region=page.locator('#aerial-map [data-regional]').first
    region.focus()
    region.press('Enter')
    expect(page.locator('#segments')).to_have_attribute('open','')
    expect(page.locator('details[id^="seg-"][open]').first).to_be_visible()
    page.reload()
    expect(page.locator('details[id^="seg-"][open]').first).to_be_visible()
    page.locator('#plan').click()
    page.locator('#maps').scroll_into_view_if_needed()
    page.screenshot(path=str(out/f'r24-{device}.png'),animations='disabled')
    assert page.locator('html').evaluate('(el)=>el.scrollWidth<=innerWidth+1')
    info=page.request.get(base+'build-info.json').json()
    assert info['source_commit']==commit
    links=['records.csv','relations.csv','atlas.pdf','atlas.zip','study.json']
    checks={}
    for name in links:
        with page.expect_download() as action:
            page.locator(f'a[download][href$="/{name}"]').click()
        file=out/f'r24-{device}-{name}'
        action.value.save_as(file)
        checks[name]=hashlib.sha256(file.read_bytes()).hexdigest()
        assert checks[name]==info['files_sha256']['roads-water-r24/'+name]
    (out/f'r24-{device}.json').write_text(json.dumps({'commit':commit,'device':device,'counts':info['roads_water_r24']['counts'],'downloads':checks,'filter_deep_link_local_map_and_aerial':'passed'},indent=2))
