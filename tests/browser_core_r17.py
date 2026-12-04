"""Check R17's real homepage journey, object evidence, downloads and offline view.

Uses the repository's pinned Playwright runtime. It never installs a browser,
changes launch security flags, or replaces an actual user download with fetch.
"""
from historical_home import r27_url
import argparse
import csv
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
KEY = 'core_r17'
PAGE = 'luoyang-core-r17.html'
FOLDER = 'core-r17'


def digest(raw):
    return hashlib.sha256(raw).hexdigest()


def geometry_snapshot(page):
    return page.locator('.core-map').evaluate_all('''nodes => nodes.map(svg => ({
        view: svg.dataset.coreView,
        viewBox: svg.getAttribute('viewBox'),
        shapes: [...svg.querySelectorAll('path,polygon,polyline,line,rect,circle,ellipse')].map(node => ({
            tag: node.tagName,
            geometry: ['d','points','x','y','x1','y1','x2','y2','width','height','cx','cy','r','rx','ry','transform']
                .map(key => [key,node.getAttribute(key)]).filter(pair => pair[1] !== null)
        }))
    }))''')


def safe_member(name):
    path = PurePosixPath(name)
    assert name and not path.is_absolute() and '..' not in path.parts and '\\' not in name, name
    return path


def exercise(browser, base, device, output, expected_commit=None):
    start = time.monotonic()
    settings = dict(viewport=SIZES[device], is_mobile=device == 'mobile', has_touch=device == 'mobile', reduced_motion='reduce')
    report = {'device': device, 'viewport': SIZES[device], 'checks': [], 'screenshots': {},
              'downloads': {}, 'retained_downloads': {}, 'errors': []}
    downloaded_bundle = None
    with browser.new_context(**settings, accept_downloads=True) as context:
        page = context.new_page()
        page.set_default_timeout(20000)
        page.on('pageerror', lambda error: report['errors'].append(str(error)))

        def capture(where, label):
            path = output / (device + '-' + label + '.png')
            raw = where.screenshot(path=str(path), animations='disabled')
            report['screenshots'][path.name] = digest(raw)

        try:
            response = context.request.get(base + 'build-info.json')
            assert response.ok
            info = response.json()
            meta = info[KEY]
            hashes = info['files_sha256']
            if expected_commit:
                assert info['source_commit'] == expected_commit
            assert meta['source_commit'] == info['source_commit']
            ids = meta['object_ids']
            report.update(source_commit=info['source_commit'], object_count=len(ids), material_count=meta['material_count'])
            page.goto(r27_url(base, 'index.html'), wait_until='load')
            page.locator('#home-core-r17 a').click()
            page.wait_for_url('**/' + PAGE)
            expect(page.locator('body')).to_have_attribute('data-core-ready', 'true')
            expect(page.locator('[data-object-target]')).to_have_count(len(ids))
            expect(page.locator('[data-evidence-object]:visible')).to_have_count(1)
            expect(page.locator('#view-tinted')).to_be_visible()
            expect(page.locator('#view-plan')).to_be_hidden()
            assert_loaded_viewport(page, tolerance=1, report=report)
            capture(page, 'opening')
            capture(page.locator('.workbench'), 'tinted-workbench')
            report['checks'].append('Real homepage entry opens the R17 page with all published object choices and one evidence card')

            before = geometry_snapshot(page)
            for view in ['plan', 'massing', 'tinted']:
                page.locator('#tab-' + view).click()
                expect(page.locator('#view-' + view)).to_be_visible()
                expect(page.locator('.view-panel:visible')).to_have_count(1)
                expect(page.locator('#download-view-svg')).to_have_attribute('href', './core-r17/' + view + '.svg')
                values = parse_qs(urlsplit(page.url).fragment)
                assert values['view'] == [view]
            # Choosing every catalog object must include relation-only subjects.
            for ident in ids:
                page.locator('[data-object-target="' + ident + '"]').click()
                expect(page.locator('[data-evidence-object="' + ident + '"]')).to_be_visible()
                expect(page.locator('[data-evidence-object]:visible')).to_have_count(1)
                assert parse_qs(urlsplit(page.url).fragment)['object'] == [ident]
            assert geometry_snapshot(page) == before, 'View/object selection changed model geometry'
            report['checks'].append('All views and every object, including unlocated entries, are selectable without changing SVG geometry')

            page.goto(base + PAGE + '#view=plan&object=r17-yongning-gate-n', wait_until='load')
            expect(page.locator('body')).to_have_attribute('data-core-ready', 'true')
            expect(page.locator('#evidence-r17-yongning-gate-n')).to_be_visible()
            expect(page.locator('#view-plan')).to_be_visible()
            page.reload(wait_until='load')
            expect(page.locator('#evidence-r17-yongning-gate-n')).to_be_visible()
            page.locator('#tab-plan').focus()
            page.keyboard.press('ArrowRight')
            expect(page.locator('#view-massing')).to_be_visible()
            page.keyboard.press('End')
            expect(page.locator('#view-tinted')).to_be_visible()
            # Exercise the SVG keyboard button rather than only the catalog.
            tower = page.locator('#view-tinted [data-object-id="r17-yongning-tower"]').first
            expect(tower).to_have_attribute('role', 'button')
            tower.focus()
            page.keyboard.press('Enter')
            expect(page.locator('#evidence-r17-yongning-tower')).to_be_visible()
            report['checks'].append('Direct URLs survive reload, tabs support arrow keys, and an SVG object opens its evidence through the keyboard')

            original_box = page.locator('#view-tinted svg').get_attribute('viewBox')
            page.locator('#zoom-in').click()
            expect(page.locator('#zoom-label')).to_have_text('150%')
            assert page.locator('#view-tinted svg').get_attribute('viewBox') == original_box
            assert_loaded_viewport(page, tolerance=1, report=report)
            page.locator('#zoom-fit').click()
            expect(page.locator('#zoom-label')).to_have_text('100%')
            capture(page.locator('.workbench'), 'selected-tower')
            report['checks'].append('Display enlargement is contained in the map scroller and leaves the geometric viewBox unchanged')

            # Native images must decode, not merely expose an img element.
            for image in page.locator('.detail-grid img').all():
                image.scroll_into_view_if_needed()
                expect(image).to_be_visible()
                page.wait_for_function('(image) => image.complete && image.naturalWidth > 0', arg=image.element_handle())
            assert page.locator('#materials tbody tr').count() == meta['material_count']
            expect(page.locator('#material-mat-stone-plinth')).to_have_attribute('data-render-status', 'rendered')
            expect(page.locator('#material-mat-stone-plinth .material-application')).to_contain_text('台壁')
            for ident in ['mat-lime-floor-local', 'mat-taiji-plaster-observed', 'mat-gate-polychromy-hypothesis']:
                expect(page.locator('#material-' + ident)).to_have_attribute('data-render-status', 'card_only')
                expect(page.locator('#material-' + ident + ' .material-status')).to_have_text('仅保留证据卡')
            capture(page.locator('#materials'), 'materials')
            assert_loaded_viewport(page, tolerance=1, report=report)
            report['checks'].append('Both detailed PNGs decode and the complete material table is available on the current viewport')

            downloads = [('core-r17/tinted.svg', '#download-view-svg')]
            if device == 'desktop':
                downloads += [('core-r17/materials.csv', '#materials a[download]'),
                              ('core-r17/core-r17-atlas.pdf', '#download-atlas'), (meta['bundle'], '#download-bundle')]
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
                assert digest(raw) == hashes[path], (path, 'Downloaded bytes differ from the published manifest')
                if path.endswith('.svg'):
                    assert ET.fromstring(raw).tag == '{http://www.w3.org/2000/svg}svg'
                elif path.endswith('.csv'):
                    rows = list(csv.DictReader(io.StringIO(raw.decode('utf-8-sig'))))
                    assert len(rows) == meta['material_count']
                elif path.endswith('.pdf'):
                    document = PdfReader(io.BytesIO(raw))
                    assert len(document.pages) == meta['pdf']['pages'] == 5
                    assert info['source_commit'] in str((document.metadata or {}).get('/Keywords', ''))
                    for plate in document.pages:
                        assert abs(float(plate.mediabox.width) - 420 * 72 / 25.4) < 1
                        assert abs(float(plate.mediabox.height) - 297 * 72 / 25.4) < 1
                        assert sum('\u3400' <= char <= '\u9fff' for char in (plate.extract_text() or '')) >= 8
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
            report['checks'].append('Native SVG/CSV/PDF/ZIP downloads retain parseable bytes matching the current published hashes; the PDF has five readable A3 vector sheets')
            assert not report['errors'], report['errors']

            with browser.new_context(**settings, java_script_enabled=False) as nojs:
                plain = nojs.new_page()
                plain.goto(base + PAGE, wait_until='load')
                expect(plain.locator('.view-panel:visible')).to_have_count(3)
                expect(plain.locator('[data-evidence-object]:visible')).to_have_count(len(ids))
                assert plain.locator('#materials tbody tr').count() == meta['material_count']
                expect(plain.locator('#download-bundle')).to_be_visible()
                assert_loaded_viewport(plain, tolerance=1, report=report)
                capture(plain, 'no-js')
            report['checks'].append('Without JavaScript, all three diagrams, every evidence card, material rows and downloads remain available')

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
                        local.goto((root / PAGE).as_uri() + '#view=massing&object=r17-yongning-gate-s', wait_until='load')
                        expect(local.locator('body')).to_have_attribute('data-core-ready', 'true')
                        expect(local.locator('#view-massing')).to_be_visible()
                        expect(local.locator('#evidence-r17-yongning-gate-s')).to_be_visible()
                        local.locator('#tab-tinted').click()
                        expect(local.locator('#view-tinted')).to_be_visible()
                        assert_loaded_viewport(local, tolerance=1, report=report)
                        assert not errors, errors
                        capture(local, 'offline-package')
                report['checks'].append('The actual downloaded ZIP opens from local files with functioning tabs and direct object selection')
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
    parser.add_argument('--output', default='artifacts/core-r17-browser')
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
                        print(f'PASS R17 {device}: {len(result["checks"])} groups, {len(result["downloads"])} real downloads', flush=True)
                    except Exception as error:
                        summary['devices'][device] = {'status': 'failed', 'report': device + '-report.json', 'error': repr(error)}
                        summary['errors'].append(device + ': ' + repr(error))
                        print(f'FAIL R17 {device}: {error}', flush=True)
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
