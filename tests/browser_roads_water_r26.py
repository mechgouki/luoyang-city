"""Live coverage, missing-source handling, spatial connections and portable exports."""
import hashlib
import json
from playwright.sync_api import expect

def exercise_r26(page,base,out,device,info):
    page.goto(base)
    page.locator('#home-r26-open').click()
    expect(page.locator('#pick option')).to_have_count(115)
    page.locator('#domain').select_option('water')
    expect(page.locator('#pick option')).to_have_count(31)
    page.locator('#query').fill('W34')
    expect(page.locator('#detail')).to_contain_text('石窦')
    page.locator('[data-list="gaps"]').click()
    page.locator('#query').fill('B04')
    expect(page.locator('#detail')).to_contain_text('永桥')
    page.goto(base+'luoyang-roads-water-r26.html#view=plan&junction=S26-J-FLOAT')
    expect(page.locator('#detail')).to_contain_text('岸际')
    expect(page.locator('#map a[data-junction="S26-J-FLOAT"]')).to_have_count(2)
    page.locator('[data-view="aerial"]').click()
    page.locator('#map [data-junction="S26-J-FLOAT"]').first.focus()
    page.locator('#map [data-junction="S26-J-FLOAT"]').first.press('Enter')
    page.reload()
    expect(page.locator('#pick')).to_have_value('S26-J-FLOAT')
    page.locator('[data-view="index"]').click()
    expect(page.locator('#map [data-junction="S26-J-FLOAT"]')).to_be_visible()
    page.locator('[data-view="source"]').click()
    expect(page.locator('#map svg')).to_be_visible()
    page.goto(base+'luoyang-roads-water-r26.html#view=plan&junction=S26-J-FLOAT')
    page.locator('#map').scroll_into_view_if_needed()
    page.screenshot(path=str(out/f'r26-{device}.png'),animations='disabled')
    assert page.locator('html').evaluate('(el)=>el.scrollWidth <= innerWidth+1')
    digests={}
    for name in ('catalog.csv','junctions.csv','gaps.csv','segments.csv','study.json','atlas.pdf','offline.zip'):
        for i in range(2):
            with page.expect_download() as ev:page.locator(f'a[download][href$="/{name}"]').click()
            dl=ev.value
            if dl.failure()!='canceled' or i:break
        assert not dl.failure(),(name,dl.failure())
        path=out/f'r26-{device}-{name}';dl.save_as(path)
        digests[name]=hashlib.sha256(path.read_bytes()).hexdigest()
        assert digests[name]==info['files_sha256']['roads-water-r26/'+name]
        # The signed manifest and digest identify the public download. Retain one PDF
        # and ZIP per release in Pages; the acceptance artifact retains the digest.
        path.unlink()
    (out/f'r26-{device}.json').write_text(json.dumps(dict(source_commit=info['source_commit'],device=device,
        counts=info['roads_water_r26']['counts'],downloads=digests,checks='115 records, 31 water targets, gaps, junction selection, both riverbanks, source frame, history, responsive layout'),ensure_ascii=False,indent=2)+'\n')
