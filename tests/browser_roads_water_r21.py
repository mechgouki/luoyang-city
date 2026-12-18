"""Exercise the actual R21 road and water views, downloads and offline reading.

The existing pinned CI browser is reused. Native downloads are retained and
compared with the live manifest, rather than substituted with HTTP requests.
"""
from historical_home import r27_url
import argparse
import hashlib
import io
import json
import os
from pathlib import Path, PurePosixPath
import struct
import tempfile
import time
from urllib.parse import parse_qs, urlsplit
from zipfile import ZipFile
import xml.etree.ElementTree as ET

from playwright.sync_api import expect, sync_playwright
from pypdf import PdfReader
from browser_city_west_p472 import SIZES, base_url
from browser_layout import assert_loaded_viewport

ROOT = Path(__file__).resolve().parents[1]
KEY = 'roads_water_r21'
PAGE = 'luoyang-roads-water-r21.html'
FOLDER = 'roads-water-r21'
ARTWORK_FULL = '_assets/6465657667ba740d3fc9-luoyang-panorama-approved-v9.webp'
ARTWORK_SMALL = '_assets/98459529d0a2d8210aaf-luoyang-panorama-approved-v9-small.webp'
ARTWORK_ASSETS = {
    ARTWORK_FULL: {'width': 1672, 'height': 941, 'bytes': 742398,
                   'sha256': '6465657667ba740d3fc99cde2495a864d3a8a446e2086c25984c0c547eed5825'},
    ARTWORK_SMALL: {'width': 960, 'height': 540, 'bytes': 274354,
                    'sha256': '98459529d0a2d8210aaf2728b0c1673ca38b46df2f7b761c9064f1c21fe053b6'},
}


def digest(raw):
    return hashlib.sha256(raw).hexdigest()


def safe_member(name):
    path = PurePosixPath(name)
    assert name and not path.is_absolute() and '..' not in path.parts and '\\' not in name, name
    return path


def image_state(page):
    return page.locator('.view-panel img').evaluate_all('''images => images.map(image => ({
        src: image.getAttribute('src'), width: image.naturalWidth, height: image.naturalHeight
    }))''')


def exercise(browser, base, device, output, expected_commit=None):
    start = time.monotonic()
    settings = dict(viewport=SIZES[device], is_mobile=device == 'mobile',
                    has_touch=device == 'mobile', reduced_motion='reduce')
    report = {'device': device, 'viewport': SIZES[device], 'checks': [],
              'screenshots': {}, 'downloads': {}, 'retained_downloads': {}, 'errors': []}
    downloaded_bundle = None
    with browser.new_context(**settings, accept_downloads=True) as context:
        page = context.new_page()
        page.set_default_timeout(20000)
        page.on('pageerror', lambda error: report['errors'].append(str(error)))
        artwork_responses = {}
        artwork_assets = ARTWORK_ASSETS

        def remember_artwork_response(response):
            if response.url in {base + path for path in artwork_assets}:
                artwork_responses[response.url] = response

        page.on('response', remember_artwork_response)

        def capture(where, label):
            path = output / (device + '-' + label + '.png')
            raw = where.screenshot(path=str(path), animations='disabled')
            report['screenshots'][path.name] = digest(raw)

        def loaded_images(where):
            for image in where.locator('.view-panel img').all():
                page.wait_for_function('(image) => image.complete && image.naturalWidth > 0',
                                       arg=image.element_handle())

        try:
            response = context.request.get(base + 'build-info.json')
            assert response.ok
            info = response.json()
            meta = info[KEY]
            hashes = info['files_sha256']
            if expected_commit:
                assert info['source_commit'] == expected_commit
            assert meta['source_commit'] == info['source_commit']
            assert meta['homepage_revision'] == 'r21-home-3'
            release_response = context.request.get(base + 'release.json')
            assert release_response.ok
            release = release_response.json()
            assert release['source_commit'] == info['source_commit']
            for key, folder in [('explore_r44', 'explore-r44'), ('qinglan_r431', 'qinglan-r431'), ('temples_r41', 'temples-r41')]:
                if key not in info:
                    continue
                stage = info[key]
                assert release['current_milestone'] == stage['title']
                assert release['homepage_primary_view'] == 'luo_south'
                assert release['homepage_art_revision'] == stage['art_version']
                archive = folder + '/archive/release.json'
                previous = context.request.get(base + archive)
                assert previous.ok and digest(previous.body()) == hashes[archive]
                release = previous.json()
                assert release['source_commit'] == info['source_commit']
            if 'river_r40' in info:
                stage = info['river_r40']
                assert release['current_milestone'] == stage['title']
                assert release['homepage_primary_view'] == 'luo_south'
                assert release['homepage_art_revision'] == stage['art_version']
                archive = 'river-r40/archive/release.json'
                previous = context.request.get(base + archive)
                assert previous.ok and digest(previous.body()) == hashes[archive]
                release = previous.json()
                assert release['source_commit'] == info['source_commit']
            if 'luo_home' in info:
                assert release['homepage_primary_view'] == 'luo_south'
                assert release['homepage_art_revision'] == info['luo_home']['art_version']
                archive = 'luo-home/archive/release.json'
                previous = context.request.get(base + archive)
                assert previous.ok and digest(previous.body()) == hashes[archive]
                release = previous.json()
                assert release['source_commit'] == info['source_commit']
            if 'crossings_r39' in info:
                assert release['homepage_primary_view'] == 'shengshi_high_view'
                assert release['homepage_art_revision'] == info['crossings_r39']['art_version']
                archive = 'crossings-r39/archive/release.json'
                previous = context.request.get(base + archive)
                assert previous.ok and digest(previous.body()) == hashes[archive]
                release = previous.json()
                assert release['source_commit'] == info['source_commit']
            if 'route_r38' in info:
                assert release['homepage_primary_view'] == 'shengshi_high_view'
                assert release['homepage_art_revision'] == info['route_r38']['art_version']
                archive = 'route-r38/archive/release.json'
                previous = context.request.get(base + archive)
                assert previous.ok and digest(previous.body()) == hashes[archive]
                release = previous.json()
                assert release['source_commit'] == info['source_commit']
            if 'panorama_r37' in info:
                assert release['homepage_primary_view'] == 'shengshi_high_view'
                assert release['homepage_art_revision'] == info['panorama_r37']['art_version']
                archive = 'panorama-r37/archive/release.json'
                previous = context.request.get(base + archive)
                assert previous.ok and digest(previous.body()) == hashes[archive]
                release = previous.json()
                assert release['source_commit'] == info['source_commit']
            if 'high_view_r30' in info:
                assert release['homepage_primary_view'] == 'shengshi_high_view'
                assert release['homepage_art_revision'] == info['high_view_r30']['art_version']
                # The archived R27 homepage below has its own release identity.
                archive = 'high-view-r30/archive/release.json'
                previous = context.request.get(base + archive)
                assert previous.ok and digest(previous.body()) == hashes[archive]
                release = previous.json()
                assert release['source_commit'] == info['source_commit']
            assert meta['homepage_primary_view'] == 'shengshi_luoyang_approved_v9'
            revision, full, small = meta['homepage_revision'], ARTWORK_FULL, ARTWORK_SMALL
            if 'homepage_r27' in info:
                artwork = json.loads((ROOT / 'research/homepage-r27/artwork.json').read_bytes())
                assert info['homepage_r27'] == {**artwork, 'source_commit': info['source_commit']}
                assert release['homepage_primary_view'] == artwork['primary_view']
                revision = artwork['homepage_revision']
                full, small = (artwork['assets'][name]['path'] for name in ('full','small'))
                artwork_assets = {a['path']:a for a in artwork['assets'].values()}
            else:
                assert release['homepage_primary_view'] == meta['homepage_primary_view']
            assert release['roads_water_homepage_revision'] == revision
            for path, expected in ARTWORK_ASSETS.items():
                assert hashes[path] == expected['sha256'], (path, 'Approved artwork identity changed')
            report.update(source_commit=info['source_commit'], homepage_revision=revision,
                          highlighted_features=len(meta['highlight_feature_ids']),
                          source_count=meta['source_count'], gap_count=meta['gap_count'])

            page.goto(r27_url(base, 'index.html'), wait_until='load')
            home = page.locator('#home-roads-water-r21')
            expect(home).to_have_attribute('data-homepage-revision', revision)
            expect(home.locator('img')).to_have_count(2)
            art_figure = home.locator('figure.r21-home-artfigure')
            expect(art_figure).to_have_count(1)
            home_image = art_figure.locator('img[data-home-primary-image="shengshi-luoyang"]')
            expect(home_image).to_have_count(1)
            expect(home_image).to_have_attribute('src', './' + full)
            expect(home_image).to_have_attribute('width', '1672')
            expect(home_image).to_have_attribute('height', '941')
            candidates = dict(candidate.strip().split() for candidate in home_image.get_attribute('srcset').split(','))
            assert candidates == {'./' + small: '960w', './' + full: '1672w'}, candidates
            assert home_image.get_attribute('sizes'), 'Responsive artwork requires an explicit sizes declaration'
            expect(home_image).to_have_attribute('loading', 'eager')
            expect(home_image).to_have_attribute('fetchpriority', 'high')
            expect(home_image).to_be_visible()
            page.wait_for_function('(image) => image.complete && image.naturalWidth > 0',
                                   arg=home_image.element_handle())
            expect(home_image).to_be_in_viewport(ratio=.5)
            rendering = home_image.evaluate('''image => {
                const box = image.getBoundingClientRect();
                const clipped = [];
                for (let parent = image; parent; parent = parent.parentElement) {
                    const style = getComputedStyle(parent);
                    const bounds = parent.getBoundingClientRect();
                    const clipsX = ['hidden', 'clip'].includes(style.overflowX);
                    const clipsY = ['hidden', 'clip'].includes(style.overflowY);
                    if ((clipsX && (box.left < bounds.left - 1 || box.right > bounds.right + 1)) ||
                        (clipsY && (box.top < bounds.top - 1 || box.bottom > bounds.bottom + 1)) ||
                        style.clipPath !== 'none' || style.maskImage !== 'none') {
                        clipped.push(parent.id || parent.className || parent.tagName);
                    }
                }
                const visibleWidth = Math.max(0, Math.min(box.right, innerWidth) - Math.max(box.left, 0));
                const visibleHeight = Math.max(0, Math.min(box.bottom, innerHeight) - Math.max(box.top, 0));
                return {src: image.getAttribute('src'), current_src: image.currentSrc,
                    srcset: image.getAttribute('srcset'), sizes: image.getAttribute('sizes'),
                    natural_width: image.naturalWidth,
                    natural_height: image.naturalHeight, rendered_width: box.width,
                    rendered_height: box.height, device_pixel_ratio: devicePixelRatio,
                    opening_scroll_y: scrollY, opening_visible_fraction: visibleWidth * visibleHeight / (box.width * box.height),
                    clipped_by_ancestor: clipped};
            }''')
            selected_path = next((path for path in artwork_assets if base + path == rendering['current_src']), None)
            assert selected_path is not None, ('Unexpected homepage artwork', rendering)
            expected_artwork = artwork_assets[selected_path]
            loaded_response = artwork_responses.get(rendering['current_src'])
            assert loaded_response is not None and loaded_response.ok, 'No successful browser response for the displayed artwork'
            artwork_bytes = loaded_response.body()
            assert len(artwork_bytes) == expected_artwork['bytes']
            assert digest(artwork_bytes) == expected_artwork['sha256'] == hashes[selected_path]
            # Width-descriptor srcset candidates can make naturalWidth density-corrected.
            # Decode the selected cached URL without srcset to check its actual pixels.
            decoded = home_image.evaluate('''image => new Promise((resolve, reject) => {
                const probe = new Image();
                probe.onload = () => resolve({width: probe.naturalWidth, height: probe.naturalHeight});
                probe.onerror = () => reject(new Error('Selected artwork failed to decode'));
                probe.src = image.currentSrc;
            })''')
            assert decoded == {key: expected_artwork[key] for key in ('width', 'height')}, decoded
            assert decoded['width'] >= min(rendering['rendered_width'] * rendering['device_pixel_ratio'], 1672) * .95, (
                'Responsive sizes selected an undersized artwork', rendering, decoded)
            natural_ratio = decoded['width'] / decoded['height']
            actual_ratio = rendering['rendered_width'] / rendering['rendered_height']
            assert abs(actual_ratio / natural_ratio - 1) < .01, 'The homepage artwork must retain its full aspect ratio'
            assert rendering['opening_scroll_y'] <= 1 and rendering['opening_visible_fraction'] >= .5, rendering
            assert not rendering['clipped_by_ancestor'], rendering
            rendering.update(asset=selected_path, asset_sha256=digest(artwork_bytes),
                             asset_bytes=len(artwork_bytes), decoded_pixels=decoded)
            report['homepage_primary_image'] = rendering
            if 'homepage_r27' in info:
                expect(art_figure.locator('[data-r27-original]')).to_have_attribute('href', './' + ARTWORK_FULL)
                assert digest(context.request.get(base + ARTWORK_FULL).body()) == ARTWORK_ASSETS[ARTWORK_FULL]['sha256']
                for item in artwork['evidence_links']:
                    target = f'./luoyang-roads-water-r26.html#view=plan&{item["kind"]}={item["id"]}'
                    art_figure.get_by_role('link', name=item['label']).click()
                    expect(page.locator('#pick')).to_have_value(item['id'])
                    page.go_back(wait_until='load')
                    expect(art_figure.get_by_role('link', name=item['label'])).to_have_attribute('href', target)
                page.goto(r27_url(base, 'v3.0-dual.html#home'), wait_until='load')
                expect(home_image).to_have_attribute('src', './' + full)
                page.goto(r27_url(base, 'index.html'), wait_until='load')
            assert_loaded_viewport(page, tolerance=1, report=report)
            capture(page, 'homepage-opening')
            research_grid = home.locator('.r21-home-grid')
            expect(research_grid).to_have_count(1)
            assert art_figure.evaluate('''figure => !!(figure.compareDocumentPosition(
                document.querySelector('#home-roads-water-r21 .r21-home-grid')) & Node.DOCUMENT_POSITION_FOLLOWING)''')
            research_image = research_grid.locator('img[data-home-research-image="roads-water-r21"]')
            expect(research_image).to_have_count(1)
            expect(research_image).to_have_attribute('src', './' + FOLDER + '/city-water-roads.png')
            research_image.scroll_into_view_if_needed()
            expect(research_image).to_be_visible()
            page.wait_for_function('(image) => image.complete && image.naturalWidth > 0',
                                   arg=research_image.element_handle())
            research_rendering = research_image.evaluate('''image => ({src: image.getAttribute('src'),
                current_src: image.currentSrc, natural_width: image.naturalWidth, natural_height: image.naturalHeight})''')
            assert research_rendering['current_src'] == base + FOLDER + '/city-water-roads.png'
            assert (research_rendering['natural_width'], research_rendering['natural_height']) == (3200, 2100)
            report['homepage_retained_research_image'] = research_rendering
            home_sections = ['home-roads-water-r21', 'home-plan-r18', 'home-panorama-r20',
                             'home-massing-r19', 'home-hero']
            for ident in home_sections:
                expect(page.locator('#' + ident)).to_have_count(1)
            assert home.evaluate('''(entry, ids) => ids.every((id, index) => index === 0 ||
                !!(document.getElementById(ids[index - 1]).compareDocumentPosition(
                    document.getElementById(id)) & Node.DOCUMENT_POSITION_FOLLOWING))''', home_sections)
            report['homepage_section_order'] = home_sections
            previous_image = page.locator('#home-plan-r18 img').first
            expect(previous_image).to_be_visible()
            page.wait_for_function('(image) => image.complete && image.naturalWidth > 0',
                                   arg=previous_image.element_handle())
            expect(page.locator('#home-plan-r18-open')).to_be_visible()
            expect(page.locator('#home-panorama-r20-open')).to_be_visible()
            expect(page.locator('#home-massing-r19-open')).to_be_visible()
            expect(page.locator('#home-hero img').first).to_be_visible()
            expect(home.locator('#home-r21-handoff')).to_have_attribute('href', './' + meta['handoff'])
            priorities = home.locator('[data-home-priority]')
            expect(priorities).to_have_count(3)
            assert priorities.evaluate_all('(links) => links.map(link => link.dataset.homePriority)') == ['G01', 'G02', 'G03']
            capture(home, 'homepage-entry')
            report['homepage_priority_links'] = []
            for ident in ['G01', 'G02', 'G03']:
                priority = home.locator('[data-home-priority="' + ident + '"]')
                destination = './' + PAGE + '#gap-' + ident
                expect(priority).to_have_attribute('href', destination)
                priority.click()
                page.wait_for_url('**/' + PAGE + '#gap-' + ident)
                expect(page.locator('body')).to_have_attribute('data-roads-water-ready', 'true')
                target = page.locator('#gap-' + ident)
                expect(target).to_have_attribute('data-gap-id', ident)
                expect(target).to_be_visible()
                expect(target).to_be_in_viewport()
                assert_loaded_viewport(page, tolerance=1, report=report)
                report['homepage_priority_links'].append({'id': ident, 'href': destination,
                                                          'url': page.url, 'target_in_viewport': True})
                page.go_back(wait_until='load')
                expect(home).to_have_attribute('data-homepage-revision', revision)
            page.locator('#home-roads-water-r21-open').click()
            page.wait_for_url('**/' + PAGE + '#**')
            expect(page.locator('body')).to_have_attribute('data-roads-water-ready', 'true')
            expect(page.locator('#view-city')).to_be_visible()
            expect(page.locator('#view-core')).to_be_hidden()
            expect(page.locator('[data-feature-id]')).to_have_count(13)
            loaded_images(page)
            assert_loaded_viewport(page, tolerance=1, report=report)
            capture(page, 'opening')
            capture(page.locator('#view-city'), 'city-water-roads')
            report['checks'].append('The active artwork leads the initial viewport without cropping, its browser-selected WebP bytes and dimensions match the reviewed release, the R21 research image and prior views remain available, all three priority links reach visible gap cards, and the main entry opens the city study')

            original = image_state(page)
            for view, filename in [('core', 'core-water-roads.svg'), ('city', 'city-water-roads.svg')]:
                page.locator('#tab-' + view).click()
                expect(page.locator('#view-' + view)).to_be_visible()
                expect(page.locator('.view-panel:visible')).to_have_count(1)
                assert parse_qs(urlsplit(page.url).fragment)['view'] == [view]
                expect(page.locator('#download-view-svg')).to_have_attribute('href', './' + FOLDER + '/' + filename)
            assert image_state(page) == original
            page.goto(base + PAGE + '#view=core&zoom=150', wait_until='load')
            expect(page.locator('#view-core')).to_be_visible()
            expect(page.locator('#zoom-label')).to_have_text('150%')
            page.reload(wait_until='load')
            expect(page.locator('#view-core')).to_be_visible()
            expect(page.locator('#zoom-label')).to_have_text('150%')
            page.locator('#tab-core').focus()
            page.keyboard.press('Home')
            expect(page.locator('#view-city')).to_be_visible()
            page.keyboard.press('End')
            expect(page.locator('#view-core')).to_be_visible()
            report['checks'].append('Both views, reloadable direct URLs and keyboard tabs work without changing either source image')

            page.locator('#zoom-in').click()
            expect(page.locator('#zoom-label')).to_have_text('200%')
            assert parse_qs(urlsplit(page.url).fragment)['zoom'] == ['200']
            assert_loaded_viewport(page, tolerance=1, report=report)
            assert image_state(page) == original
            page.goto(base + PAGE + '#view=core&zoom=800', wait_until='load')
            expect(page.locator('#zoom-label')).to_have_text('800%')
            expect(page.locator('#zoom-in')).to_be_disabled()
            assert_loaded_viewport(page, tolerance=1, report=report)
            page.locator('#zoom-out').click()
            expect(page.locator('#zoom-label')).to_have_text('750%')
            page.locator('#zoom-fit').click()
            expect(page.locator('#zoom-label')).to_have_text('100%')
            expect(page.locator('#zoom-out')).to_be_disabled()
            capture(page.locator('#view-core'), 'core-water-roads')
            expect(page.locator('[data-source-id]')).to_have_count(meta['source_count'])
            expect(page.locator('[data-gap-id]')).to_have_count(meta['gap_count'])
            feature = page.locator('[data-feature-id="r11-yongning-YN11-DITCH-E-W"]')
            feature.locator('summary').click()
            expect(feature.locator('.feature-detail')).to_be_visible()
            assert '东阳渠' in feature.inner_text()
            assert feature.locator('a[href^="https://"]').count() >= 1
            feature.locator('summary').click()
            report['checks'].append('All 13 source-line cards, source audit and open interfaces remain readable, including the actual Yongning ditch evidence')

            page.locator('#road-register > summary').click()
            expect(page.locator('[data-road-record]')).to_have_count(84)
            expect(page.locator('[data-road-record="R01"]')).to_be_visible()
            page.locator('#water-register > summary').click()
            expect(page.locator('[data-water-record]')).to_have_count(34)
            expect(page.locator('[data-water-record="W01"]')).to_be_visible()
            assert_loaded_viewport(page, tolerance=1, report=report)
            if device == 'mobile':
                for selector in ('#road-register .register-scroll', '#water-register .register-scroll'):
                    assert page.locator(selector).evaluate('(box) => box.scrollWidth > box.clientWidth')
                    page.locator(selector).evaluate('(box) => { box.scrollLeft = box.scrollWidth; }')
                    assert page.locator(selector).evaluate('(box) => box.scrollLeft > 0')
            capture(page.locator('#water-register'), 'water-register')
            page.locator('#road-register .register-scroll').evaluate('(box) => { box.scrollLeft = 0; box.scrollTop = 0; }')
            page.locator('[data-road-record="R01"] a').click()
            page.wait_for_url('**/luoyang-all-roads.html#R01')
            expect(page.locator('#R01 .road-body')).to_be_visible()
            page.go_back(wait_until='load')
            expect(page.locator('body')).to_have_attribute('data-roads-water-ready', 'true')
            expect(page.locator('#view-core')).to_be_visible()
            report['checks'].append('All 84 road and 34 water records are readable without JSON; tables scroll within mobile viewports and the real R01 evidence link opens')

            page.locator('#compare-panorama-link').click()
            page.wait_for_url('**/luoyang-city-panorama-r20.html#**')
            expect(page.locator('body')).to_have_attribute('data-panorama-ready', 'true')
            expect(page.locator('#view-core')).to_be_visible()
            page.go_back(wait_until='load')
            expect(page.locator('body')).to_have_attribute('data-roads-water-ready', 'true')
            expect(page.locator('#view-core')).to_be_visible()
            report['checks'].append('The actual R20 panorama opens at the core view and browser Back restores the R21 reading state')

            downloads = [(FOLDER + '/core-water-roads.svg', '#download-view-svg', 'core'),
                         (FOLDER + '/core-water-roads.png', '#download-view-png', 'core'),
                         (meta['handoff'], '#download-handoff', None)]
            if device == 'desktop':
                downloads += [(FOLDER + '/city-water-roads.svg', '#download-view-svg', 'city'),
                              (FOLDER + '/city-water-roads.png', '#download-view-png', 'city'),
                              (FOLDER + '/luoyang-roads-water-r21-atlas.pdf', '#download-atlas', None),
                              (FOLDER + '/study.json', '#download-study-json', None),
                              (FOLDER + '/camera.json', '#download-camera-json', None),
                              (FOLDER + '/source-audit.json', '#download-sources-json', None),
                              (FOLDER + '/gaps.json', '#download-gaps-json', None),
                              (FOLDER + '/review.json', '#download-review-json', None),
                              (FOLDER + '/renderer-audit.json', '#download-renderer-audit-json', None),
                              (FOLDER + '/road-acquisition-audit.json', '#download-road-audit-json', None),
                              (FOLDER + '/water-acquisition-audit.json', '#download-water-audit-json', None),
                              (FOLDER + '/roads-water-r21-research.md', '#download-research-notes', None),
                              (meta['bundle'], '#download-bundle', None)]
            for index, (path, selector, view) in enumerate(downloads):
                if index:
                    page.wait_for_timeout(2200)
                if view:
                    page.locator('#tab-' + view).click()
                anchor = page.locator(selector)
                anchor.scroll_into_view_if_needed()
                with page.expect_download(timeout=30000) as event:
                    anchor.click()
                download = event.value
                assert download.failure() is None
                retained = output / (device + '-download-' + PurePosixPath(path).name)
                download.save_as(str(retained))
                raw = retained.read_bytes()
                assert digest(raw) == hashes[path], (path, 'Download differs from the current public manifest')
                if path.endswith('.svg'):
                    assert ET.fromstring(raw).tag == '{http://www.w3.org/2000/svg}svg'
                elif path.endswith('.png'):
                    assert raw.startswith(b'\x89PNG\r\n\x1a\n')
                    width, height = struct.unpack('>II', raw[16:24])
                    assert width > 1000 and height > 700
                elif path.endswith('.pdf'):
                    pdf = PdfReader(io.BytesIO(raw))
                    assert len(pdf.pages) == meta['pdf']['pages']
                    assert info['source_commit'] in str((pdf.metadata or {}).get('/Keywords', ''))
                    for plate in pdf.pages:
                        assert sum('\u3400' <= c <= '\u9fff' for c in (plate.extract_text() or '')) >= 8
                elif path.endswith('.json'):
                    data = json.loads(raw)
                    assert isinstance(data, dict) and data
                    if path.endswith('/study.json'):
                        assert data['frame']['id'] == 'r11-xian1980-source-local-aeqd'
                        assert len(data['source_geometry_features']) == 237
                        assert data['highlight_feature_ids'] == meta['highlight_feature_ids']
                        assert len(data['core_geometry_ids']) == 39
                elif path.endswith('.md'):
                    document = raw.decode('utf-8')
                    assert len(document) > 100
                    if path == meta['handoff']:
                        assert '来源、使用时期、端点和连接状态' in document and '2022' in document
                else:
                    downloaded_bundle = raw
                    with ZipFile(io.BytesIO(raw)) as archive:
                        manifest = json.loads(archive.read(FOLDER + '/manifest.json'))
                        assert manifest['source_commit'] == info['source_commit']
                        assert set(archive.namelist()) == set(manifest['files_sha256']) | {FOLDER + '/manifest.json'}
                        for member, expected in manifest['files_sha256'].items():
                            safe_member(member)
                            assert digest(archive.read(member)) == expected == hashes[member]
                report['downloads'][path] = digest(raw)
                report['retained_downloads'][path] = {'path': str(retained), 'bytes': len(raw), 'sha256': digest(raw)}
            report['checks'].append('Native SVG/PNG/PDF/JSON/Markdown/ZIP downloads, including the next-session handoff, have parseable content and match the exact published bytes')
            assert not report['errors'], report['errors']

            with browser.new_context(**settings, java_script_enabled=False) as nojs:
                plain = nojs.new_page()
                plain.goto(base + PAGE, wait_until='load')
                expect(plain.locator('.view-panel:visible')).to_have_count(2)
                expect(plain.locator('[data-feature-id]')).to_have_count(13)
                expect(plain.locator('[data-source-id]')).to_have_count(meta['source_count'])
                expect(plain.locator('[data-gap-id]')).to_have_count(meta['gap_count'])
                plain.locator('#water-register > summary').click()
                expect(plain.locator('[data-water-record="W01"]')).to_be_visible()
                expect(plain.locator('[data-road-record]')).to_have_count(84)
                expect(plain.locator('[data-water-record]')).to_have_count(34)
                expect(plain.locator('#download-atlas')).to_be_visible()
                expect(plain.locator('#download-bundle')).to_be_visible()
                for image in plain.locator('.view-panel img').all():
                    plain.wait_for_function('(image) => image.complete && image.naturalWidth > 0',
                                            arg=image.element_handle())
                assert_loaded_viewport(plain, tolerance=1, report=report)
                capture(plain, 'no-js')
            report['checks'].append('Without JavaScript both drawings, all evidence links and downloads remain readable')

            if downloaded_bundle:
                with tempfile.TemporaryDirectory() as directory:
                    root = Path(directory)
                    with ZipFile(io.BytesIO(downloaded_bundle)) as archive:
                        for name in archive.namelist():
                            target = root.joinpath(*safe_member(name).parts)
                            target.parent.mkdir(parents=True, exist_ok=True)
                            target.write_bytes(archive.read(name))
                    with browser.new_context(**settings) as offline:
                        offline.route('http*://**/*', lambda route: route.abort())
                        local = offline.new_page()
                        errors = []
                        local.on('pageerror', lambda error: errors.append(str(error)))
                        local.goto((root / PAGE).as_uri() + '#view=core&zoom=150', wait_until='load')
                        expect(local.locator('body')).to_have_attribute('data-roads-water-ready', 'true')
                        expect(local.locator('#view-core')).to_be_visible()
                        expect(local.locator('#zoom-label')).to_have_text('150%')
                        local.locator('#tab-city').click()
                        expect(local.locator('#view-city')).to_be_visible()
                        local.locator('#zoom-in').click()
                        expect(local.locator('#zoom-label')).to_have_text('200%')
                        local.locator('#zoom-fit').click()
                        expect(local.locator('#zoom-label')).to_have_text('100%')
                        for image in local.locator('.view-panel img').all():
                            local.wait_for_function('(image) => image.complete && image.naturalWidth > 0',
                                                    arg=image.element_handle())
                        assert_loaded_viewport(local, tolerance=1, report=report)
                        assert not errors, errors
                        capture(local, 'offline-package')
                report['checks'].append('The actual downloaded ZIP opens locally with both drawings and working view controls')
            report['status'] = 'passed'
        except Exception as error:
            report.update(status='failed', error=repr(error), url=page.url)
            try:
                capture(page, 'failure')
            except Exception:
                pass
            raise
        finally:
            report['elapsed_seconds'] = round(time.monotonic() - start, 3)
            (output / (device + '-report.json')).write_text(json.dumps(report, ensure_ascii=False, indent=2) + '\n', encoding='utf-8')
    return report


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--base-url')
    parser.add_argument('--commit')
    parser.add_argument('--output', default='artifacts/roads-water-r21-browser')
    parser.add_argument('--browser-executable')
    args = parser.parse_args()
    output = ROOT / args.output
    output.mkdir(parents=True, exist_ok=True)
    summary = {'status': 'running', 'devices': {}, 'errors': []}
    try:
        with base_url(args.base_url) as base, sync_playwright() as playwright:
            summary['base_url'] = base
            executable = args.browser_executable or os.environ.get('CHROMIUM_PATH')
            browser = playwright.chromium.launch(**({'executable_path': executable} if executable else {}))
            try:
                for device in SIZES:
                    try:
                        result = exercise(browser, base, device, output, args.commit)
                        summary['devices'][device] = {'status': 'passed', 'report': device + '-report.json'}
                        print(f'PASS R21 {device}: {len(result["checks"])} groups, {len(result["downloads"])} real downloads', flush=True)
                    except Exception as error:
                        summary['devices'][device] = {'status': 'failed', 'report': device + '-report.json', 'error': repr(error)}
                        summary['errors'].append(device + ': ' + repr(error))
                        print(f'FAIL R21 {device}: {error}', flush=True)
            finally:
                browser.close()
    except Exception as error:
        summary['errors'].append(repr(error))
    finally:
        summary['status'] = 'passed' if not summary['errors'] and set(summary['devices']) == set(SIZES) else 'failed'
        (output / 'summary.json').write_text(json.dumps(summary, ensure_ascii=False, indent=2) + '\n', encoding='utf-8')
    return 0 if summary['status'] == 'passed' else 1


if __name__ == '__main__':
    raise SystemExit(main())
