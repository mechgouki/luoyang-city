"""Exercise the actual R18 homepage plan, downloads and offline reading.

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
KEY = 'homepage_plan_r18'
PAGE = 'luoyang-homepage-plan-r18.html'
FOLDER = 'homepage-plan-r18'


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
            report.update(source_commit=info['source_commit'], core_object_count=meta['core_object_count'])

            page.goto(r27_url(base, 'index.html'), wait_until='load')
            home_image = page.locator('#home-plan-r18 img').first
            expect(home_image).to_be_visible()
            page.wait_for_function('(image) => image.complete && image.naturalWidth > 0',
                                   arg=home_image.element_handle())
            assert_loaded_viewport(page, tolerance=1, report=report)
            capture(page.locator('#home-plan-r18'), 'homepage-entry')
            page.locator('#home-plan-r18 [data-home-scroll="home-hero"]').click()
            expect(page.locator('#home-hero')).to_be_visible()
            expect(page.locator('#home-hero')).to_be_in_viewport()
            expect(page.locator('#home-plan-r18')).to_be_visible()
            page.locator('#home-plan-r18-open').click()
            page.wait_for_url('**/' + PAGE)
            expect(page.locator('body')).to_have_attribute('data-plan-ready', 'true')
            expect(page.locator('#view-all')).to_be_visible()
            expect(page.locator('#view-core')).to_be_hidden()
            expect(page.locator('[data-core-object]')).to_have_count(meta['core_object_count'])
            loaded_images(page)
            assert_loaded_viewport(page, tolerance=1, report=report)
            capture(page, 'opening')
            report['checks'].append('The homepage plan retains the working artwork scroll link and opens R18 with decoded images and all core evidence links')

            original = image_state(page)
            for view, filename in [('core', 'core-plan.svg'), ('all', 'homepage-plan.svg')]:
                page.locator('#tab-' + view).click()
                expect(page.locator('#view-' + view)).to_be_visible()
                expect(page.locator('.view-panel:visible')).to_have_count(1)
                assert parse_qs(urlsplit(page.url).fragment)['view'] == [view]
                expect(page.locator('#download-view-svg')).to_have_attribute('href', './' + FOLDER + '/' + filename)
            assert image_state(page) == original
            page.goto(base + PAGE + '#view=core', wait_until='load')
            expect(page.locator('#view-core')).to_be_visible()
            page.reload(wait_until='load')
            expect(page.locator('#view-core')).to_be_visible()
            page.locator('#tab-core').focus()
            page.keyboard.press('Home')
            expect(page.locator('#view-all')).to_be_visible()
            page.keyboard.press('End')
            expect(page.locator('#view-core')).to_be_visible()
            report['checks'].append('Both views, reloadable direct URLs and keyboard tabs work without changing either source image')

            page.locator('#zoom-in').click()
            expect(page.locator('#zoom-label')).to_have_text('150%')
            assert_loaded_viewport(page, tolerance=1, report=report)
            assert image_state(page) == original
            page.locator('#zoom-fit').click()
            expect(page.locator('#zoom-label')).to_have_text('100%')
            capture(page.locator('#view-core'), 'core-plan')
            # Check all link targets, then traverse one actual R17 object link.
            ids = []
            for anchor in page.locator('[data-core-object]').all():
                ident = anchor.get_attribute('data-core-object')
                ids.append(ident)
                target = anchor.get_attribute('href')
                assert target and 'luoyang-core-r17.html' in target
                assert parse_qs(urlsplit(target).fragment)['object'] == [ident]
            assert set(ids) == set(meta['object_ids'])
            page.locator('[data-core-object="r17-yongning-tower"]').click()
            page.wait_for_url('**/luoyang-core-r17.html#**')
            expect(page.locator('#evidence-r17-yongning-tower')).to_be_visible()
            page.go_back(wait_until='load')
            expect(page.locator('body')).to_have_attribute('data-plan-ready', 'true')
            expect(page.locator('#view-core')).to_be_visible()
            report['checks'].append('Enlargement stays inside the map viewport, and a real core evidence link opens the existing R17 tower record')

            downloads = [(FOLDER + '/core-plan.svg', '#download-view-svg')]
            if device == 'desktop':
                downloads += [(FOLDER + '/homepage-plan-r18-atlas.pdf', '#download-atlas'),
                              (FOLDER + '/plan.json', '#download-plan-json'),
                              (meta['bundle'], '#download-bundle')]
            for index, (path, selector) in enumerate(downloads):
                if index:
                    page.wait_for_timeout(2200)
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
                elif path.endswith('.pdf'):
                    pdf = PdfReader(io.BytesIO(raw))
                    assert len(pdf.pages) == meta['pdf']['pages']
                    assert info['source_commit'] in str((pdf.metadata or {}).get('/Keywords', ''))
                    for plate in pdf.pages:
                        assert sum('\u3400' <= c <= '\u9fff' for c in (plate.extract_text() or '')) >= 8
                elif path.endswith('.json'):
                    plan = json.loads(raw)
                    assert plan['frame']['id'] == 'r11-xian1980-source-local-aeqd'
                    assert len(plan['features']) == 237
                    assert len(plan['coverage']) == 339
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
            report['checks'].append('Native SVG/PDF/JSON/ZIP downloads have parseable content and match the exact published bytes')
            assert not report['errors'], report['errors']

            with browser.new_context(**settings, java_script_enabled=False) as nojs:
                plain = nojs.new_page()
                plain.goto(base + PAGE, wait_until='load')
                expect(plain.locator('.view-panel:visible')).to_have_count(2)
                expect(plain.locator('[data-core-object]')).to_have_count(meta['core_object_count'])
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
                        local = offline.new_page()
                        errors = []
                        local.on('pageerror', lambda error: errors.append(str(error)))
                        local.goto((root / PAGE).as_uri() + '#view=core', wait_until='load')
                        expect(local.locator('body')).to_have_attribute('data-plan-ready', 'true')
                        expect(local.locator('#view-core')).to_be_visible()
                        local.locator('#tab-all').click()
                        expect(local.locator('#view-all')).to_be_visible()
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
    parser.add_argument('--output', default='artifacts/homepage-plan-r18-browser')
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
                        print(f'PASS R18 {device}: {len(result["checks"])} groups, {len(result["downloads"])} real downloads', flush=True)
                    except Exception as error:
                        summary['devices'][device] = {'status': 'failed', 'report': device + '-report.json', 'error': repr(error)}
                        summary['errors'].append(device + ': ' + repr(error))
                        print(f'FAIL R18 {device}: {error}', flush=True)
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
