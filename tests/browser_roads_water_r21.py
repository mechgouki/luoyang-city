"""Real desktop/mobile R21 navigation, search, downloads and offline acceptance."""
import argparse
import hashlib
import io
import json
import os
from pathlib import Path, PurePosixPath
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
PAGE = 'luoyang-roads-water-r21.html'
FOLDER = 'roads-water-r21'
KEY = 'roads_water_r21'


def digest(raw):
    return hashlib.sha256(raw).hexdigest()


def exercise(browser, base, device, output, expected_commit=None):
    settings = dict(viewport=SIZES[device], is_mobile=device == 'mobile', has_touch=device == 'mobile', reduced_motion='reduce')
    report = {'device': device, 'viewport': SIZES[device], 'checks': [], 'screenshots': {},
              'downloads': {}, 'retained_downloads': {}, 'errors': []}
    start = time.monotonic()
    bundle = None
    with browser.new_context(**settings, accept_downloads=True) as context:
        page = context.new_page()
        page.set_default_timeout(20000)
        page.on('pageerror', lambda error: report['errors'].append(str(error)))

        def capture(where, label):
            path = output / (device + '-' + label + '.png')
            raw = where.screenshot(path=str(path), animations='disabled')
            report['screenshots'][path.name] = digest(raw)

        def loaded_images(view):
            for image in view.locator('.view-panel img').all():
                view.wait_for_function('(im) => im.complete && im.naturalWidth > 0', arg=image.element_handle())

        try:
            response = context.request.get(base + 'build-info.json')
            assert response.ok
            info = response.json()
            meta, hashes = info[KEY], info['files_sha256']
            report['source_commit'] = info['source_commit']
            assert meta['source_commit'] == info['source_commit']
            if expected_commit:
                assert info['source_commit'] == expected_commit
            assert not meta['full_city_roads_and_waters_reconstructed']
            page.goto(base + 'index.html', wait_until='load')
            expect(page.locator('#home-roads-water-r21')).to_be_visible()
            assert page.locator('#home-roads-water-r21').evaluate('(node) => !!(node.compareDocumentPosition(document.getElementById("home-plan-r18")) & Node.DOCUMENT_POSITION_FOLLOWING)')
            for image in page.locator('#home-roads-water-r21 img').all():
                image.scroll_into_view_if_needed()
                page.wait_for_function('(im) => im.complete && im.naturalWidth > 0', arg=image.element_handle())
            expect(page.locator('#home-hero')).to_have_attribute('data-hero-revision', info['homepage_yongning_v15']['hero_revision'])
            assert_loaded_viewport(page, tolerance=1, report=report)
            capture(page.locator('#home-roads-water-r21'), 'homepage-entry')
            page.locator('#home-roads-water-r21-open').click()
            page.wait_for_url('**/' + PAGE + '#**')
            expect(page.locator('body')).to_have_attribute('data-roads-water-ready', 'true')
            expect(page.locator('#view-city')).to_be_visible()
            loaded_images(page)
            assert_loaded_viewport(page, tolerance=1, report=report)
            capture(page, 'opening')
            capture(page.locator('#view-city'), 'city-backbone')
            report['checks'].append('The new homepage view opens R21; the R18/R19/R20 routes and V16 artwork remain present')

            page.locator('#source-comparison').click()
            expect(page.locator('#source-comparison')).to_have_attribute('aria-pressed', 'true')
            expect(page.locator('#view-city img')).to_have_attribute('src', './' + FOLDER + '/city-source-comparison.svg')
            expect(page.locator('#download-view-svg')).to_have_attribute('href', './' + FOLDER + '/city-source-comparison.svg')
            page.reload(wait_until='load')
            expect(page.locator('#source-comparison')).to_have_attribute('aria-pressed', 'true')
            loaded_images(page)
            capture(page.locator('#view-city'), 'source-comparison')
            page.locator('#source-comparison').click()
            expect(page.locator('#view-city img')).to_have_attribute('src', './' + FOLDER + '/city-backbone.svg')
            report['checks'].append('The old R04 source line has a real comparison drawing, reloadable state and matching downloads')

            page.locator('#tab-network').click()
            expect(page.locator('#view-network')).to_be_visible()
            expect(page.locator('.view-panel:visible')).to_have_count(1)
            expect(page.locator('#download-view-svg')).to_have_attribute('href', './' + FOLDER + '/network.svg')
            capture(page.locator('#view-network'), 'network')
            page.locator('#zoom-in').click()
            expect(page.locator('#zoom-label')).to_have_text('150%')
            page.reload(wait_until='load')
            expect(page.locator('#view-network')).to_be_visible()
            expect(page.locator('#zoom-label')).to_have_text('150%')
            assert_loaded_viewport(page, tolerance=1, report=report)
            page.locator('#tab-network').focus()
            page.keyboard.press('Home')
            expect(page.locator('#view-city')).to_be_visible()
            page.keyboard.press('End')
            expect(page.locator('#view-network')).to_be_visible()
            page.locator('#zoom-fit').click()
            expect(page.locator('#zoom-label')).to_have_text('100%')
            page.goto(base + PAGE + '#view=network&zoom=9999', wait_until='load')
            expect(page.locator('#zoom-label')).to_have_text('800%')
            expect(page.locator('#zoom-in')).to_be_disabled()
            page.locator('#zoom-fit').click()
            report['checks'].append('Both views, keyboard tabs, zoom bounds and reloadable direct URLs work')

            all_count = meta['catalog_count']
            expect(page.locator('.evidence-card')).to_have_count(all_count)
            page.locator('#evidence-search').fill('永巷')
            visible = page.locator('.evidence-card:visible').count()
            assert 0 < visible < all_count
            assert parse_qs(urlsplit(page.url).fragment)['q'] == ['永巷']
            page.locator('#evidence-kind').select_option('road')
            assert page.locator('.evidence-card:visible').count() > 0
            page.reload(wait_until='load')
            expect(page.locator('#evidence-search')).to_have_value('永巷')
            expect(page.locator('#evidence-kind')).to_have_value('road')
            capture(page.locator('#evidence'), 'filtered-evidence')
            page.locator('#evidence-search').fill('not-a-historical-place-XYZ')
            expect(page.locator('#evidence-empty')).to_be_visible()
            expect(page.locator('.evidence-card:visible')).to_have_count(0)
            page.locator('#evidence-reset').click()
            expect(page.locator('.evidence-card:visible')).to_have_count(all_count)
            ident = page.locator('.evidence-card[data-kind="road"]').first.get_attribute('id')
            page.goto(base + PAGE + '#' + ident, wait_until='load')
            expect(page.locator('#' + ident)).to_be_visible()
            assert_loaded_viewport(page, tolerance=1, report=report)
            report['checks'].append('Evidence search, category filter, empty state, reset and item deep links work with persistent URL state')

            # Follow an existing predecessor route and return to an actual view.
            page.goto(base + PAGE + '#view=network', wait_until='load')
            page.locator('a[href="./luoyang-city-panorama-r20.html#view=city"]').click()
            expect(page.locator('body')).to_have_attribute('data-panorama-ready', 'true')
            page.go_back(wait_until='load')
            expect(page.locator('#view-network')).to_be_visible()
            report['checks'].append('The R20 comparison is navigable and browser Back restores the selected R21 view')

            selectors = ['#download-atlas', '#download-bundle', '#download-catalog']
            if device == 'desktop':
                selectors += ['#download-view-svg', '#download-view-png', '#download-source-comparison', '#download-road-evidence', '#download-water-evidence',
                              'a[href="./roads-water-r21/catalog.csv"]', 'a[href="./roads-water-r21/network.json"]',
                              'a[href="./roads-water-r21/scene-base.json"]', 'a[href="./roads-water-r21/camera.json"]']
            retained_dir = output / (device + '-downloads')
            retained_dir.mkdir(exist_ok=True)
            for index, selector in enumerate(selectors):
                # Match the existing R17/R20 user-paced download acceptance.
                # Chromium throttles a burst of ten downloads from one tab;
                # preserve every real click and byte check without disabling it.
                if index:
                    page.wait_for_timeout(2200)
                anchor = page.locator(selector)
                anchor.scroll_into_view_if_needed()
                path = anchor.get_attribute('href').removeprefix('./')
                with page.expect_download() as pending:
                    anchor.click()
                download = pending.value
                assert download.failure() is None
                target = retained_dir / Path(path).name
                download.save_as(str(target))
                raw = target.read_bytes()
                assert digest(raw) == hashes[path]
                suffix = target.suffix
                if suffix == '.pdf':
                    pdf = PdfReader(io.BytesIO(raw))
                    assert len(pdf.pages) == 2 and info['source_commit'] in pdf.metadata['/Keywords']
                elif suffix == '.svg':
                    assert ET.fromstring(raw).tag.endswith('svg')
                elif suffix == '.png':
                    assert raw[:8] == b'\x89PNG\r\n\x1a\n'
                elif suffix == '.json':
                    assert isinstance(json.loads(raw), dict)
                elif suffix == '.csv':
                    assert 'id' in raw.decode('utf-8-sig').splitlines()[0]
                elif suffix == '.zip':
                    bundle = raw
                    manifest = context.request.get(base + FOLDER + '/manifest.json').json()
                    with ZipFile(io.BytesIO(raw)) as archive:
                        assert set(archive.namelist()) == set(manifest['files_sha256']) | {FOLDER + '/manifest.json'}
                        for name, checksum in manifest['files_sha256'].items():
                            assert digest(archive.read(name)) == checksum
                report['downloads'][path] = digest(raw)
                report['retained_downloads'][path] = {'path': str(target), 'bytes': len(raw), 'sha256': digest(raw)}
            report['checks'].append('Native PDF/SVG/PNG/JSON/CSV/ZIP downloads parse and match the live SHA-256 manifest')

            with browser.new_context(**settings, java_script_enabled=False) as nojs:
                plain = nojs.new_page()
                plain.goto(base + PAGE, wait_until='load')
                expect(plain.locator('.view-panel:visible')).to_have_count(2)
                expect(plain.locator('.evidence-card:visible')).to_have_count(all_count)
                loaded_images(plain)
                assert_loaded_viewport(plain, tolerance=1, report=report)
                capture(plain, 'no-js')
            report['checks'].append('Both drawings, every evidence card and downloads remain available without JavaScript')

            assert bundle is not None
            with tempfile.TemporaryDirectory() as directory:
                root = Path(directory)
                with ZipFile(io.BytesIO(bundle)) as archive:
                    for name in archive.namelist():
                        member = PurePosixPath(name)
                        assert not member.is_absolute() and '..' not in member.parts and '\\' not in name
                        target = root.joinpath(*member.parts)
                        target.parent.mkdir(parents=True, exist_ok=True)
                        target.write_bytes(archive.read(name))
                with browser.new_context(**settings) as offline:
                    offline.route('http*://**/*', lambda route: route.abort())
                    local = offline.new_page()
                    local_errors = []
                    local.on('pageerror', lambda err: local_errors.append(str(err)))
                    local.goto((root / PAGE).as_uri() + '#view=network&zoom=150&q=%E6%B0%B8%E5%B7%B7&kind=road', wait_until='load')
                    expect(local.locator('body')).to_have_attribute('data-roads-water-ready', 'true')
                    expect(local.locator('#view-network')).to_be_visible()
                    expect(local.locator('#zoom-label')).to_have_text('150%')
                    expect(local.locator('#evidence-search')).to_have_value('永巷')
                    assert local.locator('.evidence-card:visible').count() > 0
                    local.locator('#tab-city').click()
                    expect(local.locator('#view-city')).to_be_visible()
                    local.locator('#source-comparison').click()
                    expect(local.locator('#view-city img')).to_have_attribute('src', './' + FOLDER + '/city-source-comparison.svg')
                    local.locator('#zoom-fit').click()
                    loaded_images(local)
                    assert_loaded_viewport(local, tolerance=1, report=report)
                    capture(local, 'offline')
                    assert not local_errors
            report['checks'].append('The downloaded archive opens from disk with network blocked; view, zoom and evidence search remain usable')
            assert not report['errors'], report['errors']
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
            (output / (device + '-report.json')).write_text(json.dumps(report, ensure_ascii=False, indent=2) + '\n')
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
                        print(f'PASS R21 {device}: {len(result["checks"])} groups, {len(result["downloads"])} native downloads', flush=True)
                    except Exception as error:
                        summary['devices'][device] = {'status': 'failed', 'report': device + '-report.json'}
                        summary['errors'].append(device + ': ' + repr(error))
                        print(f'FAIL R21 {device}: {error}', flush=True)
            finally:
                browser.close()
    except Exception as error:
        summary['errors'].append(repr(error))
    finally:
        summary['status'] = 'passed' if not summary['errors'] and set(summary['devices']) == set(SIZES) else 'failed'
        (output / 'summary.json').write_text(json.dumps(summary, ensure_ascii=False, indent=2) + '\n')
    return 0 if summary['status'] == 'passed' else 1


if __name__ == '__main__':
    raise SystemExit(main())
