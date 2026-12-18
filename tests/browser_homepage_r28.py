"""Check the public single-artwork homepage and its destinations in a real browser."""
import argparse
import hashlib
import json
from pathlib import Path
from urllib.parse import urlsplit

from playwright.sync_api import expect, sync_playwright
from browser_city_west_p472 import SIZES, base_url


def exercise(browser, base, device, out, commit):
    mobile = device == 'mobile'
    with browser.new_context(viewport=SIZES[device], is_mobile=mobile, has_touch=mobile,
                             reduced_motion='reduce', device_scale_factor=1) as context:
        info = context.request.get(base + 'build-info.json').json()
        assert info['homepage_r28']['layout_revision'] == 'r28-home-1'
        assert not commit or info['source_commit'] == commit
        page = context.new_page()
        audit = info.get('core_spatial_r29')
        high = info.get('high_view_r30')
        active = info.get('qinglan_r431') or info.get('temples_r41') or info.get('river_r40') or info.get('luo_home') or info.get('crossings_r39') or info.get('route_r38') or info.get('panorama_r37') or high or audit
        r40 = 'river_r40' in info
        art_paths = {active['art_full'], active['art_small']} if active else {v['path'] for v in info['homepage_r27']['assets'].values()}
        if 'luo_home' in info:
            art_paths.add(active['art_medium'])
        if r40:
            art_paths.add(active['art_large'])
        errors = []
        page.on('pageerror', lambda error: errors.append(str(error)))
        hero = page.locator('#home-hero')
        image = hero.locator('img')
        topics = page.locator('#home-introduction').get_by_role('navigation', name='盛时洛阳研究入口')
        shots = {}
        has_bird = 'bird_r34' in info or 'bird-r34/index.html' in info['files_sha256']
        bird_home = []
        for home in ('', 'v3.0-dual.html#home'):
            assert page.goto(base + home).ok
            expect(hero.get_by_role('heading', name='盛时洛阳', exact=True)).to_be_visible()
            expect(hero.locator('figure')).to_have_count(1)
            expect(page.locator('#home-introduction img')).to_have_count(4)
            expect(topics.locator('.r28-topic')).to_have_count(3)
            expect(page.locator('img[src*="yongning-v16"]')).to_have_count(0)
            assert page.locator('#home-introduction').evaluate("el => el.nextElementSibling.id === 'page-map'")
            image.evaluate('el => el.decode()')
            artwork = image.evaluate('el => el.currentSrc')
            path = artwork.removeprefix(base)
            raw = context.request.get(artwork).body()
            assert path in art_paths
            assert hashlib.sha256(raw).hexdigest() == info['files_sha256'][path]
            if r40:
                fold = hero.locator('details.river-past')
                expect(fold.locator('summary')).to_be_visible()
                expect(fold.locator('.river-folds h3')).to_have_count(3)
                expect(fold.locator('.river-folds a')).to_have_count(18)
                if not home:
                    assert not fold.evaluate('d => d.open')
                    expect(fold.locator('.river-folds')).to_be_hidden()
                    fold.locator('summary').click()
                    page.evaluate("scrollTo({top:0,behavior:'instant'})")
                expect(fold.locator('.river-folds')).to_be_visible()
                expect(hero.locator('.river-launch')).to_have_attribute('href', './'+info['river_r40']['page']+'#tower')
            if 'panorama_r37' in info:
                link = page.locator('a[href="./panorama-r37/index.html"]')
                expect(link).to_have_text('全城精绘')
                expect(link).to_be_visible()
                expect(page.locator('a[href="./high-view-r30/shengshi.webp"]')).to_be_visible()
                old_path = high['art_small' if mobile else 'art_full']
                old_art = context.request.get(base + old_path)
                assert old_art.ok and hashlib.sha256(old_art.body()).hexdigest() == info['files_sha256'][old_path]
            if 'light_r356' in info:
                light_link = page.locator('a[href="./light-r356/index.html"]')
                expect(light_link).to_have_text('初秋全景')
                expect(light_link).to_be_visible()
            if 'axis_r36' in info:
                axis_link = page.locator('a[href="./axis-r36/index.html"]')
                expect(axis_link).to_have_text('宫城与御道')
                expect(axis_link).to_be_visible()
            if 'places_r363' in info:
                places_link = page.locator('a[href="./places-r363/index.html"]')
                expect(places_link).to_have_text('街坊与山水')
                expect(places_link).to_be_visible()
            if 'gates_r364' in info:
                gates_link = page.locator('a[href="./gates-r364/index.html"]')
                expect(gates_link).to_have_text('城门与永桥')
                expect(gates_link).to_be_visible()
            if 'seasons_r354' in info:
                seasons_link = page.locator('a[href="./seasons-r354/index.html"]')
                expect(seasons_link).to_have_text('初秋城事')
                expect(seasons_link).to_be_visible()
            if 'quarters_r353' in info:
                quarters_link = page.locator('a[href="./quarters-r353/index.html"]')
                expect(quarters_link).to_have_text('六区鸟瞰')
                expect(quarters_link).to_be_visible()
                if mobile and not home:
                    page.set_viewport_size({'width': 320, 'height': SIZES[device]['height']})
                    assert page.evaluate('document.documentElement.scrollWidth <= innerWidth + 1')
                    assert quarters_link.evaluate('a => a.getBoundingClientRect().right <= innerWidth')
                    if 'seasons_r354' in info:
                        assert seasons_link.evaluate('a => a.getBoundingClientRect().right <= innerWidth')
                    if 'light_r356' in info:
                        assert light_link.evaluate('a => a.getBoundingClientRect().right <= innerWidth')
                    if 'axis_r36' in info:
                        assert axis_link.evaluate('a => a.getBoundingClientRect().right <= innerWidth')
                    if 'places_r363' in info:
                        assert places_link.evaluate('a => a.getBoundingClientRect().right <= innerWidth')
                    if 'gates_r364' in info:
                        assert gates_link.evaluate('a => a.getBoundingClientRect().right <= innerWidth')
                    page.set_viewport_size(SIZES[device])
            if 'study_r35' in info:
                study_link=page.locator('a[href="./study-r35/index.html"]')
                expect(study_link).to_have_text('叠合与建筑')
                expect(study_link).to_be_visible()
            if has_bird:
                bird_link = page.locator('a[href="./bird-r34/index.html"]')
                expect(bird_link).to_have_text('盛时鸟瞰')
                expect(bird_link).to_be_visible()
                bird_home.append(dict(page=home or 'index.html', artwork=path,
                                      sha256=info['files_sha256'][path]))
            box = image.bounding_box()
            assert abs(box['width'] / box['height'] - 1672 / 941) < .01
            assert image.evaluate('el => getComputedStyle(el).objectFit !== "cover"')
            assert image.evaluate('el => el.getBoundingClientRect().top >= 0 && el.getBoundingClientRect().top < innerHeight * .5')
            cells = [t.bounding_box() for t in topics.locator('.r28-topic').all()]
            if mobile:
                assert cells[0]['y'] < cells[1]['y'] < cells[2]['y']
            else:
                assert max(t['y'] for t in cells) - min(t['y'] for t in cells) < 1
            assert all(t['height'] < 100 for t in cells)
            assert page.evaluate('document.documentElement.scrollWidth <= innerWidth + 1')
            if not home:
                for label, area in [('opening', page), ('topics', topics)]:
                    target = out / f'{device}-{label}.png'
                    area.screenshot(path=str(target), animations='disabled')
                    shots[target.name] = hashlib.sha256(target.read_bytes()).hexdigest()
            if 'luo_home' in info:
                save = hero.locator('#luo-save')
                expect(save).to_have_attribute('href', './' + active['download'])
                if 'qinglan_r431' in info:
                    expect(image).to_have_attribute('src', './' + active['art_full'])
                    expect(save).to_have_attribute('download', 'Luoyang-R43.1-Qinglan.png')
                    expect(hero.locator('#view-caption')).to_contain_text('晴岚')
                if not home:
                    with page.expect_download() as event:
                        save.click()
                    download = event.value
                    assert download.failure() is None
                    download_hash = hashlib.sha256(Path(download.path()).read_bytes()).hexdigest()
                    assert download_hash == active['download_sha256'] == info['files_sha256'][active['download']]
                for label, view in [('全城鸟瞰', info.get('temples_r41',{}).get('wide',info['crossings_r39'])), ('原版近景', audit), ('洛水北望', active)]:
                    button = hero.get_by_role('button', name=label, exact=True)
                    button.click()
                    expect(button).to_have_attribute('aria-pressed', 'true')
                    image.evaluate('el => el.decode()')
                    current = image.evaluate('el => el.currentSrc').removeprefix(base)
                    assert current in (view['art_full'], view['art_small'], view.get('art_medium'), view.get('art_large'))
                    expect(hero.get_by_role('link', name='查看全幅')).to_have_attribute('href', './' + view['art_full'])
                    expect(hero.locator('figure > a')).to_have_attribute('href', './' + view['art_full'])
                    expect(save).to_have_attribute('href', './' + (active['download'] if view is active else view['art_full']))
                    assert page.evaluate('document.documentElement.scrollWidth <= innerWidth + 1')
                assert image.evaluate('el => el.currentSrc') == artwork
                if 'qinglan_r431' in info:
                    expect(save).to_have_attribute('download', 'Luoyang-R43.1-Qinglan.png')
                    expect(hero.locator('#view-caption')).to_have_text(active['caption'])
                expect(hero.locator('figure img')).to_have_count(1)
            elif high:
                hero.get_by_role('button', name='看宫前近景').click()
                image.evaluate('el => el.decode()')
                assert image.evaluate('el => el.currentSrc').removeprefix(base) in {audit['art_full'], audit['art_small']}
                expect(hero.get_by_role('link', name='查看全幅')).to_have_attribute('href', './' + audit['art_full'])
                hero.get_by_role('button', name='返回全城').click()
                image.evaluate('el => el.decode()')
                assert image.evaluate('el => el.currentSrc') == artwork
                expect(hero.locator('figure img')).to_have_count(1)
            page.get_by_role('link', name='探索城市地图').click()
            expect(page.locator('#map-viewport')).to_be_in_viewport()
            expect(page.locator('.feature-target')).to_have_count(179)
            if mobile:
                page.locator('#filter-toggle').tap()
            page.locator('#place-search').fill('永宁')
            page.locator('.search-item').first.click()
            expect(page.locator('.inspector-name')).to_have_text('永宁寺')
            page.reload()
            expect(page.locator('.inspector-name')).to_have_text('永宁寺')

        page.goto(base)
        destinations = {}
        if 'temples_r41' in info:
            from browser_temples_r41 import exercise_temples
            temples_report = exercise_temples(page,base,device,out,info,shots,destinations)
            expect(hero).to_be_visible()
        if r40:
            from browser_river_r40 import exercise_river
            river_report = exercise_river(page,base,device,out,info,shots,destinations)
            expect(hero).to_be_visible()
        for label, expected in [
            ('查看全幅', active['art_full'] if active else info['homepage_r27']['assets']['full']['path']),
            ('对照原图', info['homepage_r27']['base_artwork']['path']),
            ('查看道路与水系依据', 'luoyang-roads-water-r26.html'),
            ('道路与水系', 'luoyang-roads-water-r26.html'),
            ('全城平面', 'luoyang-homepage-plan-r18.html'),
            ('研究鸟瞰', 'luoyang-city-panorama-r20.html'),
            ('永宁寺', 'luoyang-yongning-v6.html'),
        ]:
            link = page.locator('#home-introduction').get_by_role('link', name=label, exact=True)
            link.click()
            assert urlsplit(page.url).path.endswith('/' + expected), (label, page.url)
            destinations[label] = page.url
            if label == '道路与水系':
                expect(page.locator('#pick')).to_have_value('R01')
            if label == '永宁寺':
                fig = page.locator('#panorama-v16')
                expect(fig).to_be_in_viewport()
                page.reload()
                expect(fig).to_be_in_viewport()
                fig.locator('img').evaluate('el => el.decode()')
                assert 'yongning-v16' in fig.locator('img').evaluate('el => el.currentSrc')
                target = out / f'{device}-yongning.png'
                fig.screenshot(path=str(target), animations='disabled')
                shots[target.name] = hashlib.sha256(target.read_bytes()).hexdigest()
            page.go_back()
            expect(hero).to_be_visible()
        if has_bird:
            from browser_bird_r34 import panorama
            bird_report = panorama(page, base, device, out, info, shots, destinations)
            bird_report['homepage'] = bird_home
            expect(hero).to_be_visible()
        if info.get('study_r35'):
            from browser_study_r35 import exercise_study
            study_report = exercise_study(page, base, device, out, info, shots, destinations)
            expect(hero).to_be_visible()
        if info.get('quarters_r353'):
            from browser_quarters_r353 import exercise_quarters
            quarters_report = exercise_quarters(page, base, device, out, info, shots, destinations)
            expect(hero).to_be_visible()
        if info.get('seasons_r354'):
            from browser_seasons_r354 import exercise_seasons
            seasons_report = exercise_seasons(page, base, device, out, info, shots, destinations)
            expect(hero).to_be_visible()
        if info.get('light_r356'):
            from browser_light_r356 import exercise_light
            light_report = exercise_light(page, base, device, out, info, shots, destinations)
            expect(hero).to_be_visible()
        if info.get('axis_r36'):
            from browser_axis_r36 import exercise_axis
            axis_report = exercise_axis(page, base, device, out, info, shots, destinations)
            expect(hero).to_be_visible()
        if info.get('places_r363'):
            from browser_places_r363 import exercise_places
            places_report = exercise_places(page, base, device, out, info, shots, destinations)
            expect(hero).to_be_visible()
        if info.get('panorama_r37'):
            from browser_panorama_r37 import exercise_panorama
            panorama37_report = exercise_panorama(page, base, device, out, info, shots, destinations)
            expect(hero).to_be_visible()
        if info.get('crossings_r39'):
            from browser_crossings_r39 import exercise_crossings
            crossings39_report = exercise_crossings(page,base,device,out,info,shots,destinations)
            expect(hero).to_be_visible()
        if info.get('route_r38'):
            from browser_route_r38 import exercise_route
            route38_report = exercise_route(page,base,device,out,info,shots,destinations)
            expect(hero).to_be_visible()
        if info.get('gates_r364'):
            from browser_gates_r364 import exercise_gates
            gates_report = exercise_gates(page, base, device, out, info, shots, destinations)
            expect(hero).to_be_visible()
        if info.get('plan_r339'):
            from browser_plan_r339 import formal
            formal(page,base,device,out,info,shots,destinations)
            expect(hero).to_be_visible()
        if info.get('plan_r338'):
            from browser_plan_r338 import districts
            districts(page,base,device,out,info,shots,destinations)
            expect(hero).to_be_visible()
        if info.get('plan_r33'):
            hero.get_by_role('link', name='内城平面图', exact=True).click()
            root=base+'plan-r33/'
            destinations['内城平面图']=page.url.split('#')[0]
            assert destinations['内城平面图']==root+'index.html'
            expect(page.locator('#plot svg')).to_have_attribute('data-view','city')
            expect(page.locator('#tabs button')).to_have_count(12)
            def check_layers():
                toggles=page.locator('#layers input')
                expect(toggles).to_have_count(10)
                assert toggles.evaluate_all("""boxes => boxes.every(box =>
                    box.checked === (document.querySelector('#plot [data-layer="' + box.value + '"]').getAttribute('display') !== 'none')
                )""")
            check_layers()
            for view in ('city','gates','streets','palace','front','temple','south','places','offices','west','east','garden'):
                page.locator(f'#tabs button[data-view="{view}"]').click()
                expect(page.locator('#plot svg')).to_have_attribute('data-view',view)
                check_layers()
                assert page.evaluate('document.documentElement.scrollWidth <= innerWidth + 1')
                if view in ('gates','offices','temple'):
                    target=out/f'{device}-r33-{view}.png'
                    page.locator('.paper').screenshot(path=str(target),animations='disabled')
                    shots[target.name]=hashlib.sha256(target.read_bytes()).hexdigest()
            page.locator('#tabs button[data-view="offices"]').click()
            page.locator('#query').fill('太尉府')
            page.locator('#list [data-id="ic_taiwei"]').click()
            expect(page.locator('#card h2')).to_have_text('太尉府')
            page.locator('#compare').click()
            page.locator('#plus').click()
            saved=page.url
            page.reload()
            expect(page.locator('#card h2')).to_have_text('太尉府')
            expect(page.locator('#plot [data-layer="old"]')).to_have_attribute('display','inline')
            check_layers()
            assert 'ic_taiwei' in saved and 'view=offices' in page.url
            page.locator('#query').fill('元乂宅')
            page.locator('#list [data-id="ic_yuancha_house"]').click()
            expect(page.locator('#halo > *')).to_have_count(0)
            expect(page.locator('#card')).to_contain_text('未定位')
            page.locator('#tabs button[data-view="front"]').click()
            page.locator('#layers input[value="road"]').uncheck()
            expect(page.locator('#plot [data-layer="road"]')).to_have_attribute('display','none')
            check_layers()
            page.locator('#reset').click()
            check_layers()
            expect(page.locator('#layers input[value="road"]')).to_be_checked()
            expect(page.locator('#layers input[value="old"]')).not_to_be_checked()
            with page.expect_download() as dd:
                page.locator('#export').click()
            import xml.etree.ElementTree as ET
            assert ET.parse(dd.value.path()).getroot().get('data-view')=='front'
            if not mobile:
                with page.expect_download() as dd:
                    page.locator('#png').click()
                raw=dd.value.path().read_bytes()
                assert raw[:4]==b'\x89PNG' and int.from_bytes(raw[16:20],'big')==4800
            for filename in ('atlas.pdf','offline.zip','inner.csv','study.json'):
                with page.expect_download() as downloaded:
                    page.locator(f'a[download][href="{filename}"]').click()
                data=downloaded.value.path().read_bytes()
                assert hashlib.sha256(data).hexdigest()==info['files_sha256']['plan-r33/'+filename]
            page.goto(base)
            expect(hero).to_be_visible()
        if info.get('landscape_r32'):
            hero.get_by_role('link', name='景观评审').click()
            root = base + 'landscape-r32/'
            expect(page.locator('#plot')).to_have_attribute('data-loaded','palace-art')
            destinations['景观评审'] = page.url.split('#')[0]
            assert destinations['景观评审'] == root+'index.html'
            for area, modes in [('city',('districts','city','old')),
                                ('palace',('art','scene','plan','old')),
                                ('gate',('scene','plan','old')),
                                ('temple',('art','scene','plan','old'))]:
                page.locator(f'[data-area="{area}"]').click()
                for mode in modes:
                    page.locator(f'[data-mode="{mode}"]').click()
                    plot = page.locator('#plot')
                    expect(plot).to_have_attribute('data-loaded',area+'-'+mode)
                    assert page.evaluate('document.documentElement.scrollWidth<=innerWidth+1')
                    if mode in ('art','scene','districts'):
                        target=out/f'{device}-landscape-{area}-{mode}.png'
                        page.locator('.visual').screenshot(path=str(target),animations='disabled')
                        shots[target.name]=hashlib.sha256(target.read_bytes()).hexdigest()
                    if mode == 'art':
                        with page.expect_download() as downloaded:
                            page.locator('#download').click()
                        raw=downloaded.value.path().read_bytes()
                        assert hashlib.sha256(raw).hexdigest()==info['files_sha256']['landscape-r32/'+area+'.webp']
                    if mode == 'scene' and area=='temple':
                        expect(plot.locator('[data-key="r11-yongning-YN11-TOWER-PLINTH"] [data-storey]')).to_have_count(9)
                        for layer in ('tree','annex','low'):
                            page.locator('#toggle-'+layer).uncheck()
                            expect(plot.locator(f'[data-layer="{layer}"]').last).to_be_hidden()
                        page.reload()
                        expect(plot).to_have_attribute('data-loaded','temple-scene')
                        expect(page.locator('#toggle-tree')).not_to_be_checked()
                        with page.expect_download() as downloaded:
                            page.locator('#download').click()
                        assert b'display: none' in downloaded.value.path().read_bytes()
                        page.locator('#default').click()
                        expect(page.locator('#toggle-tree')).to_be_checked()
                        page.locator('#more').click()
                        expect(page.locator('#reset')).to_have_text('150%')
                        page.locator('#reset').click()
                    if mode == 'plan':
                        expect(page.locator('#toggle-reserve')).to_be_checked()
                        expect(page.locator('#toggle-annex')).not_to_be_checked()
                    if mode == 'old':
                        expect(plot.locator('image')).to_have_attribute('href','../high-view-r30/shengshi.webp')
            page.locator('#items summary').first.click()
            expect(page.locator('#items details[open] a').first).to_be_visible()
            for filename in ('register.csv','placements.csv','study.json','city.svg','districts.svg'):
                with page.expect_download() as downloaded:
                    page.locator(f'footer a[download][href="{filename}"]').click()
                raw=downloaded.value.path().read_bytes()
                assert hashlib.sha256(raw).hexdigest()==info['files_sha256']['landscape-r32/'+filename]
            prompt=context.request.get(root+'blender-prompt.txt').body()
            assert hashlib.sha256(prompt).hexdigest()==info['files_sha256']['landscape-r32/blender-prompt.txt']
            assert '1440'.encode() in prompt
            assert page.goto(base).ok
        if info.get('outer_r31'):
            hero.get_by_role('link', name='东西郭与水道').click()
            expect(page.locator('#pick option')).to_have_count(30)
            destinations['东西郭与水道'] = page.url.split('#')[0]
            for scope in ('east', 'pond', 'corridor', 'all', 'gaps', 'west', 'canal', 'w', 'e'):
                page.locator(f'[data-view="{scope}"]').click()
                assert page.evaluate('document.documentElement.scrollWidth <= innerWidth + 1')
                expect(page.locator('#map polyline').first).to_be_attached()
                if scope in ('east', 'pond', 'w', 'gaps', 'e'):
                    target = out / f'{device}-outer-{scope}.png'
                    page.locator('.sheet').screenshot(path=str(target), animations='disabled')
                    shots[target.name] = hashlib.sha256(target.read_bytes()).hexdigest()
                if scope == 'pond':
                    expect(page.locator('#pick option')).to_have_count(12)
                    expect(page.locator('#map circle:not([data-k])')).to_have_count(7)
                if scope == 'all':
                    expect(page.locator('#pick option')).to_have_count(33)
                if scope == 'gaps':
                    page.locator('#pick').select_option('11')
                    expect(page.locator('#details')).to_contain_text('投影超出可见路段')
                if scope == 'w':
                    page.locator('#pick').select_option('object-w_dahuo')
                    expect(page.locator('#details')).to_contain_text('仅记录')
                    expect(page.locator('#map [data-k="object-w_dahuo"]')).to_have_count(0)
            page.locator('#tilt').click()
            page.locator('#pick').select_option('object-li_suimin')
            page.reload()
            expect(page.locator('#pick')).to_have_value('object-li_suimin')
            expect(page.locator('#tilt')).to_have_attribute('aria-pressed', 'true')
            mark = page.locator('#map [data-k="object-li_suimin"]')
            expect(mark.first).to_be_attached()
            page.locator('#wards').uncheck()
            expect(mark).to_have_count(0)
            page.locator('#wards').check()
            page.locator('#flat').click()
            with page.expect_download() as downloaded:
                page.locator('#save').click()
            assert b'object-li_suimin' in downloaded.value.path().read_bytes()
            for filename in ('study.json', 'ends.csv', 'crossings.csv', 'places.csv'):
                with page.expect_download() as downloaded:
                    page.locator(f'a[download][href="{filename}"]').click()
                data = downloaded.value.path().read_bytes()
                assert hashlib.sha256(data).hexdigest() == info['files_sha256']['outer-r31/' + filename]
            page.locator('header a[href="plan.html"]').click()
            destinations['植被与建筑改进计划'] = page.url
            expect(page.locator('.zones article')).to_have_count(6)
            page.locator('figure img').evaluate('el => el.decode()')
            assert page.evaluate('document.documentElement.scrollWidth <= innerWidth + 1')
            target = out / f'{device}-outer-plan.png'
            page.locator('figure').screenshot(path=str(target), animations='disabled')
            shots[target.name] = hashlib.sha256(target.read_bytes()).hexdigest()
            page.locator('a[href="#temple"]').click()
            page.reload()
            expect(page.locator('#temple h3')).to_be_in_viewport()
            assert page.goto(base).ok
        if high:
            hero.get_by_role('link', name='调节研究图俯角').click()
            assert page.url.endswith('/' + high['page'])
            destinations['调节研究图俯角'] = page.url
            expect(page.locator('#choose option')).to_have_count(197)
            expect(page.locator('#records p')).to_have_count(115)
            expect(page.locator('#checks article')).to_have_count(3)
            for scope in ['city','court','temple','south','river','all']:
                page.locator(f'button[data-window="{scope}"]').click()
                expect(page.locator(f'button[data-window="{scope}"]')).to_have_attribute('aria-pressed','true')
                assert page.evaluate('document.documentElement.scrollWidth <= innerWidth + 1')
                if scope in ('city', 'river', 'temple'):
                    target = out / f'{device}-high-{scope}.png'
                    page.screenshot(path=str(target), animations='disabled')
                    shots[target.name] = hashlib.sha256(target.read_bytes()).hexdigest()
            page.locator('#flat').click()
            expect(page.locator('#tilt')).to_have_value('90')
            page.locator('#tilt').press('ArrowLeft')
            expect(page.locator('#angle')).to_have_text('89°')
            page.locator('#compare').click()
            page.reload()
            expect(page.locator('#choose')).to_have_value('SLW01')
            expect(page.locator('#angle')).to_have_text('89°')
            segment = page.locator('#map [data-id="SLW01"]').first
            expect(segment).to_have_count(1)
            page.locator('#water').uncheck()
            expect(segment).to_have_count(0)
            page.locator('#water').check()
            page.locator('#checks article button').first.click()
            expect(page.locator('#choose')).to_have_value('R01-P03')
            page.locator('#detail a').click()
            expect(page.locator('#pick')).to_have_value('R01')
            assert 'segment=R01-P03' in page.url
            page.goto(base + high['page'])
            for filename in ('plan.svg','aerial.svg','sections.csv','study.json'):
                with page.expect_download() as download:
                    page.locator(f'a[download][href="{filename}"]').click()
                data = download.value.path().read_bytes()
                assert hashlib.sha256(data).hexdigest() == info['files_sha256']['high-view-r30/' + filename]
            page.goto(base)
        if audit:
            link = hero.get_by_role('link', name='核心区空间校核')
            link.click()
            assert page.url.endswith('/' + audit['page'])
            destinations['核心区空间校核'] = page.url
            expect(page.locator('article')).to_have_count(5)
            for selector in ('.plan', '#art'):
                page.locator(selector).evaluate('el => el.decode()')
            for key, filename in [('old', 'prior.svg'), ('new', 'revised.svg')]:
                page.locator('#' + key).click()
                expect(page.locator('#art')).to_have_attribute('src', filename)
                expect(page.locator('#open-art')).to_have_attribute('href', filename)
                expect(page.locator('#' + key)).to_have_attribute('aria-pressed', 'true')
                page.locator('#art').evaluate('el => el.decode()')
            target = out / f'{device}-core-audit.png'
            page.locator('.compare').screenshot(path=str(target), animations='disabled')
            shots[target.name] = hashlib.sha256(target.read_bytes()).hexdigest()
            page.locator('.key a[href="#object-04"]').click()
            page.reload()
            expect(page.locator('#object-04 h3')).to_be_in_viewport()
            page.locator('#object-04 a[href="#src-YN"]').click()
            expect(page.locator('#src-YN')).to_be_in_viewport()
            page.locator('#segments summary').click()
            expect(page.locator('#segments tbody tr')).to_have_count(6)
            assert page.evaluate('document.documentElement.scrollWidth <= innerWidth + 1')
            for filename in ('atlas.pdf','audit.csv','audit.json'):
                with page.expect_download() as downloaded:
                    page.locator(f'a[download][href="{filename}"]').click()
                data = downloaded.value.path().read_bytes()
                assert hashlib.sha256(data).hexdigest() == info['files_sha256']['core-r29/' + filename]
        assert not errors, errors
        result = dict(status='passed', source_commit=info['source_commit'], device=device,
                      destinations=destinations, screenshots=shots, page_errors=errors)
        if has_bird:
            result['bird_r34'] = bird_report
        if 'study_r35' in info:
            result['study_r35'] = study_report
        if 'quarters_r353' in info:
            result['quarters_r353'] = quarters_report
        if 'seasons_r354' in info:
            result['seasons_r354'] = seasons_report
        if 'light_r356' in info:
            result['light_r356'] = light_report
        if 'axis_r36' in info:
            result['axis_r36'] = axis_report
        if 'places_r363' in info:
            result['places_r363'] = places_report
        if 'gates_r364' in info:
            result['gates_r364'] = gates_report
        if 'panorama_r37' in info:
            result['panorama_r37'] = panorama37_report
        if r40:
            result['river_r40'] = dict(river_report,views=3,primary=active['art_full'],entries=2,downloaded_sha256=download_hash)
        elif 'luo_home' in info:
            result['luo_home'] = dict(views=3, primary=active['art_full'], entries=2, downloaded_sha256=download_hash)
        if 'temples_r41' in info:
            result['temples_r41'] = dict(temples_report,views=3,primary=active['art_full'],entries=2,downloaded_sha256=download_hash)
        if 'qinglan_r431' in info:
            result['qinglan_r431'] = dict(views=3, primary=active['art_full'], entries=2, downloaded_sha256=download_hash)
        if 'crossings_r39' in info:
            result['crossings_r39'] = crossings39_report
        if 'route_r38' in info:
            result['route_r38'] = route38_report
        if 'explore_r44' in info:
            from browser_explore_r44 import exercise_44
            result['explore_r44'] = exercise_44(context, base, device, out, info)
        (out / f'{device}.json').write_text(json.dumps(result, ensure_ascii=False, indent=2))


if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('--base-url')
    parser.add_argument('--output', default='artifacts/homepage-r28-browser')
    parser.add_argument('--commit')
    options = parser.parse_args()
    out = Path(options.output)
    out.mkdir(parents=True, exist_ok=True)
    with base_url(options.base_url) as base, sync_playwright() as pw:
        browser = pw.chromium.launch()
        for device in SIZES:
            exercise(browser, base, device, out, options.commit)
        browser.close()
