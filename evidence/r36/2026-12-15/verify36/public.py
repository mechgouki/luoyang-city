#!/usr/bin/env python3
"""Read-only HTTPS review. Usage: python verify36/public.py <deployed 40-char SHA>."""
import argparse
import io
import json
import os
import re
import shutil
import subprocess
import tempfile
import time
from concurrent.futures import ThreadPoolExecutor, as_completed
from http.client import HTTPException
from urllib.parse import quote
from urllib.request import Request, HTTPRedirectHandler, build_opener
from zipfile import ZipFile
from PIL import Image
from independent import (ASSETS, CAPTURE_SHA, CONTROLS, CROP, DOCUMENTS, HEAD,
                         KEY, NEW, OLD, OLD_KEY, OLD_SHA, PREVIOUS, ROOT, SITE, SIZES,
                         check_build, check_commit, group, now, old, save, sha)

if os.environ.get('CODEX_PROXY_CERT'):
    os.environ.setdefault('SSL_CERT_FILE', os.environ['CODEX_PROXY_CERT'])
Image.MAX_IMAGE_PIXELS = 140_000_000
MAX_FILE = 100_000_000
OLD_NAV = '<a href="./light-r356/index.html">初秋全景</a>'.encode()
NEW_NAV = '<a href="./axis-r36/index.html">宫城与御道</a>'.encode()
PRIOR_NAV = '<a href="./seasons-r354/index.html">初秋城事</a>'.encode()


class NoRedirect(HTTPRedirectHandler):
    def redirect_request(self, *args, **kwargs):
        raise ValueError('Unexpected redirect on Pages')


def fetch(path, commit, digest=None):
    assert re.fullmatch(r'[\w.-]+(?:/[\w.-]+)*', path) and not set(path.split('/')) & {'.', '..'}, path
    base = SITE + quote(path)
    retries = []
    for i, pause in enumerate((0, 2, 5, 9, 15)):
        if pause:
            time.sleep(pause)
        url = base if not i else base + f'?rev={commit}&attempt={i}'
        try:
            req = Request(url, headers={'User-Agent': 'Luoyang-R36-Acceptance/1',
                                        'Accept-Encoding': 'identity', 'Cache-Control': 'no-cache'})
            with build_opener(NoRedirect()).open(req, timeout=100) as response:
                if response.status != 200 or response.geturl() != url:
                    raise ValueError('Unexpected response ' + str(response.status))
                body = response.read(MAX_FILE + 1)
            if not 0 < len(body) <= MAX_FILE:
                raise ValueError(f'Invalid size {len(body)}')
            actual = sha(body)
            if digest and actual != digest:
                raise ValueError('SHA-256 mismatch ' + actual)
            if path == HEAD and json.loads(body)['source_commit'] != commit:
                raise ValueError('Published revision differs from ' + commit)
            return body, dict(path=path, url=url, bytes=len(body), sha256=actual, status=200,
                              attempts=i+1, retries=retries)
        except (ValueError, OSError, HTTPException, KeyError) as exc:
            retries.append(str(exc))
    raise RuntimeError((path, retries))


def collect(paths, info):
    paths = sorted(set(paths))
    rows, blobs = {}, {}
    with ThreadPoolExecutor(max_workers=6) as pool:
        futures = {pool.submit(fetch, path, info['source_commit'], info['files_sha256'][path]): path
                   for path in paths}
        for job in as_completed(futures):
            path = futures[job]
            blobs[path], rows[path] = job.result()
            if len(rows) % 20 == 0 or len(rows) == len(paths):
                print(f'HTTPS {len(rows)}/{len(paths)}', flush=True)
    return blobs, [rows[k] for k in paths]


def restore(info, blobs, root, key, earlier_link, link):
    """Recover the immediate previous build and replay just the announced changes."""
    saved = {p: blobs[root+'archive/'+p] for p in DOCUMENTS}
    prev = json.loads(saved[HEAD])
    assert key not in prev and prev['source_commit'] == info['source_commit']
    oldhash = prev['files_sha256']
    assert not group(oldhash, root)
    assert all(sha(saved[k]) == oldhash[k] for k in CONTROLS)
    updated = {**oldhash, **group(info['files_sha256'], root),
               **{p: sha(blobs[p]) for p in CONTROLS}}
    assert info == {**prev, key: info[key], 'files_sha256': updated}
    for p in CONTROLS[:2]:
        assert saved[p].count(earlier_link) == 1 and link not in saved[p]
        assert blobs[p] == saved[p].replace(earlier_link, earlier_link + link), p
    release = json.loads(blobs['release.json'])
    base = json.loads(saved['release.json'])
    assert key not in base and info[key]['stages'][-1] in release['current_milestone']
    assert release == {**base, key: info[key], 'current_milestone': release['current_milestone']}
    return prev, {**blobs, **saved}


def manifest_check(info, files, root):
    index = json.loads(files[root+'manifest.json'])
    expected = set(index) | {'manifest.json'} | {'archive/'+p for p in DOCUMENTS}
    if root == OLD:
        assert sha(files[root+'manifest.json']) == OLD_SHA and len(index) == 114
        expected.add('offline.zip')
    else:
        assert ASSETS <= set(index)
    assert set(group(info['files_sha256'], root)) == {root+k for k in expected}
    for k, digest in index.items():
        assert digest == info['files_sha256'][root+k] == sha(files[root+k]), root+k
    return index


def image_check(raw, name, expected):
    fmt = 'WEBP' if name.endswith('.webp') else 'JPEG'
    with Image.open(io.BytesIO(raw)) as img:
        assert img.format == fmt and img.size == tuple(expected), (name, img.size)
        if fmt == 'JPEG':
            assert img.mode == 'RGB', name
        img.load()


def previous_checks(info, files):
    index = manifest_check(info, files, OLD)
    previous, _ = restore(info, files, OLD, OLD_KEY, PRIOR_NAV, OLD_NAV)
    assert 'seasons_r354' in previous
    offline = {k: digest for k, digest in index.items()
               if k != 'master.jpg' and not k.startswith('zoom/')}
    offline['manifest.json'] = OLD_SHA
    with ZipFile(io.BytesIO(files[OLD+'offline.zip'])) as archive:
        assert set(archive.namelist()) == set(offline) and len(archive.namelist()) == len(offline)
        assert all(sha(archive.read(k)) == v for k, v in offline.items())
    tiles = [f'zoom/{i:02d}.webp' for i in range(64)]
    assert len({index[k] for k in tiles}) == len(tiles)
    for k in tiles + ['mobile.jpg']:
        image_check(files[OLD+k], k, [1920, 1080])
    for k in ['preview.jpg'] + ['layers/'+p+'.webp' for p in info[OLD_KEY]['layers']]:
        image_check(files[OLD+k], k, [3840, 2160])
    finish = json.loads(files[OLD+'finish.json'])
    assert finish['master_sha256'] == index['master.jpg'] and finish['version'] == 'light-r356.2'
    assert finish['dimensions'] == [15360, 8640]
    return dict(tile_count=len(tiles), bundle_files=len(offline), layer_count=len(info[OLD_KEY]['layers']),
                master_sha256=index['master.jpg'], manifest_sha256=OLD_SHA,
                bundle_sha256=sha(files[OLD+'offline.zip']), archive_replay='passed')


def pdf_checks(data):
    """Verify every page with pypdf and a separate rendering engine."""
    from pypdf import PdfReader
    assert data.startswith(b'%PDF-') and data.rstrip().endswith(b'%%EOF')
    doc = PdfReader(io.BytesIO(data))
    assert not doc.is_encrypted and len(doc.pages) == 9
    pages = []
    all_text = []
    internal = set()
    for n, page in enumerate(doc.pages, start=1):
        text = page.extract_text().strip()
        assert text and '\ufffd' not in text, n
        all_text.append(text)
        links = [a.get_object() for a in page.get('/Annots', []) if a.get_object()['/Subtype'] == '/Link']
        assert links, n
        for link in links:
            action = link.get('/A')
            if action:
                uri = action.get_object().get('/URI', '')
                if uri.startswith(SITE):
                    internal.add(uri.removeprefix(SITE))
        assert page.mediabox.width > page.mediabox.height > 0
        pages.append({'page': n, 'chars': len(text), 'links': len(links),
                      'points': [round(float(v), 2) for v in (page.mediabox.width, page.mediabox.height)]})
    text = re.sub(r'\s+', '', ''.join(all_text))
    for expected in ['R36.1', 'R36.2', '太极殿', '阊阖门', '永宁寺']:
        assert expected in text, expected
    for slug in ['#hall','#gate','#road','#tower','#audit','study.html','audit.json']:
        assert NEW+slug in internal, slug
    if shutil.which('pdftoppm'):
        with tempfile.TemporaryDirectory(dir=ROOT) as d:
            subprocess.run(['pdftoppm', '-scale-to', '450', '-png', '-', d+'/audit'],
                           input=data, check=True, timeout=120, capture_output=True)
            rendered = sorted((ROOT / d).glob('audit-*.png'))
            assert len(rendered) == len(pages)
            for row, path in zip(pages, rendered):
                with Image.open(path) as image:
                    image.load()
                    assert max(hi-lo for lo, hi in image.getextrema()) > 40
                    row['raster'] = list(image.size)
        engine = 'pdftoppm'
    else:
        import fitz
        with fitz.open(stream=data, filetype='pdf') as rendered:
            assert len(rendered) == len(pages)
            for row, page in zip(pages, rendered):
                pix = page.get_pixmap(matrix=fitz.Matrix(.35, .35))
                colors = pix.samples
                assert max(colors) - min(colors) > 40
                row['raster'] = [pix.width, pix.height]
        engine = 'PyMuPDF'
    return {'pages': len(pages), 'renderer': engine, 'sha256': sha(data),
            'site_links':sorted(internal), 'checks': pages}


def samples(img, box=None):
    """Sample many equal relative windows without writing adjusted images."""
    x, y, w, h = box or [0, 0, *img.size]
    pixels = img.load()
    result = []
    for i in range(19):
        for j in range(27):
            x1, x2 = [x+round((i+delta)*w/19) for delta in (.27, .73)]
            y1, y2 = [y+round((j+delta)*h/27) for delta in (.27, .73)]
            colors = (pixels[a, b] for a in range(x1, x2) for b in range(y1, y2))
            result.extend(sum(chan)/len(chan) for chan in zip(*colors))
    return result


def prior_eaves(img):
    px = img.load()
    bands = []
    for y in range(4090, 4351):
        value = sum(px[x, y][0] - px[x, y][2] for x in range(7156,7168)) / 12
        if value < 14:
            if not bands or y > bands[-1][1] + 1:
                bands.append([y, y])
            bands[-1][1] = y
    assert len(bands) == 9, bands
    return bands


def picture_checks(files):
    with Image.open(io.BytesIO(files[OLD+'master.jpg'])) as master:
        assert master.format == 'JPEG' and master.size == (15360, 8640) and master.mode == 'RGB'
        master.load()
        source = samples(master, CROP)
        bands = prior_eaves(master)
    regions, dimensions = {}, {}
    for filename in sorted(p for p in ASSETS if p.endswith('.jpg')):
        with Image.open(io.BytesIO(files[NEW+filename])) as img:
            assert img.format == 'JPEG' and img.mode == 'RGB', filename
            dimensions[filename] = list(img.size)
            if filename in SIZES:
                assert dimensions[filename] == SIZES[filename], filename
            img.load()
            assert all(b-a > 50 for a,b in img.getextrema())
            if filename in ('before.jpg','small.jpg','axis.jpg'):
                regions[filename] = samples(img)
    errors = {}
    for key, ref in [('before.jpg', source), ('small.jpg', regions['axis.jpg'])]:
        assert len(ref) == len(regions[key])
        err = sum(abs(a-b) for a,b in zip(ref, regions[key])) / len(ref)
        assert err < 5, (key,err)
        errors[key] = round(err, 4)
    return {'images': dimensions, 'sample_grid': [19,27], 'rgb_mae': errors,
            'prior_cool_bands_y': bands, 'prior_profile_x': [7156,7167], 'prior_max_R_minus_B': 14}


def spatial_checks(files):
    source = json.loads(files[OLD+'geometry/anchors.json'])
    register = json.loads(files[NEW+'register.json'])
    audit = json.loads(files[NEW+'audit.json'])
    assert source['version'] == 'R35.6' and source['size'] == [15360,8640]
    assert register['version'] == 'R36.2' and register['input_commit'] == PREVIOUS
    assert register['crop'] == CROP and register['dimensions'] == SIZES['axis.jpg']
    assert audit['version'] == 'R36.1'
    items = audit['items']
    assert len(items) and len({x['id'] for x in items}) == len(items)
    assert any(row['id']=='06' for row in items)
    assert b'street.jpg' in files[NEW+'index.html'] and b'street.jpg' in files[NEW+'viewer.js']
    groups = {}
    for row in items:
        x, y = row['pixel']
        assert 0 <= x < source['size'][0] and 0 <= y < source['size'][1]
        assert all(row[k].strip() for k in ('id','title','grade','finding','action'))
        assert row['view'] in {'hall','gate','road','tower',None}
        assert row['group'] in {'本轮精绘','后续处理','保留疑问'}
        groups[row['group']] = groups.get(row['group'],0)+1
    points = {item['id']: item for item in register['anchors']}
    tower = 'geo-yongning-pagoda-reference'
    assert len(points) == len(register['anchors'])
    assert {'geo-taiji-hall-reference','geo-changhe-palace-gate',tower} <= points.keys()
    discrepancies = []
    for key, point in points.items():
        prior = source['anchors'][key]['pixel']
        for i in (0,1):
            assert abs(point['source'][i]-prior[i]) <= .01 and point['name'] and point['grade']
            assert 0 <= point['pixel'][i] < SIZES['axis.jpg'][i]
            discrepancies.append(abs(point['pixel'][i] - (prior[i]-CROP[i])*2.4))
    assert max(discrepancies) <= .02
    x0,y0 = points[tower]['pixel']
    data = register['eaves']
    assert len(data) == 9
    for x,y in data:
        assert 0 <= y < y0 and abs(x-x0) < SIZES['axis.jpg'][0]*.05
        y0 = y
    return {'anchors':len(points), 'issues':len(items), 'groups':groups, 'eaves':len(data),
            'eave_marks':data, 'max_anchor_error_px':round(max(discrepancies),6)}


def verify(info, files, commit):
    frozen = check_build(info, commit)
    index = manifest_check(info, files, NEW)
    assert b'R36.1' in files[NEW+'index.html'] and b'R36.2' in files[NEW+'index.html']
    prior, prior_files = restore(info, files, NEW, KEY, OLD_NAV, NEW_NAV)
    preserved = previous_checks(prior, prior_files)
    for p, d in frozen.items():
        assert sha(files[p]) == d
    pdf = pdf_checks(files[NEW+'atlas.pdf'])
    for ref in pdf['site_links']:
        path = ref.split('#')[0]
        if path.endswith('/'):
            path += 'index.html'
        assert path in info['files_sha256'], path
    study = {**info[KEY], 'source_commit':commit,'status':'passed',
             **picture_checks(files), **spatial_checks(files), 'pages':pdf['pages'],
             'pdf':pdf, 'archive_replay':'passed', 'manifest_entries':len(index),
             'master_sha256':index['axis.jpg'], 'prior_master_sha256':preserved['master_sha256'],
             'atlas_sha256':pdf['sha256']}
    frozen_controls = {p:sha(files[p]) == d for p,d in group(old()['files_sha256'],OLD+'archive/').items()}
    assert len(frozen_controls)==4
    return {KEY:study, OLD_KEY:preserved, 'preserved_assets':len(frozen),
            'prior_archive_byte_matches':frozen_controls, 'prior_controls_replayed':4,
            'homepage_art':{k: info['high_view_r30'][k] for k in ('art_full','art_small')}}


def main(commit):
    check_commit(commit)
    before = old()
    start = now()
    data, record = fetch(HEAD, commit)
    info = json.loads(data)
    check_build(info, commit)
    hashes = info['files_sha256']
    needed = set(CONTROLS) | set(group(hashes,NEW)) | set(group(hashes,OLD))
    needed.update(before['high_view_r30'][k] for k in ('art_full','art_small'))
    print('Checked revision', commit, 'retrieving', len(needed), 'assets', flush=True)
    files, rows = collect(needed, info)
    review = verify(info, files, commit)
    # A second read excludes mixed deployments during the download window.
    _, final = fetch(HEAD, commit, record['sha256'])
    overview = {'status':'passed','base_url':SITE,'source_commit':commit,
                'previous_commit':PREVIOUS, 'previous_build_info_sha256':CAPTURE_SHA,
                'started_at':start,'checked_at':now(),'checked_files':len(rows),
                'checked_bytes':sum(r['bytes'] for r in rows),
                'topic_count':len(group(hashes,NEW)), 'prior_count':len(group(hashes,OLD)),
                'topic_bytes':sum(r['bytes'] for r in rows if r['path'].startswith(NEW)),
                'build_info':[record,final], **review, 'files':rows}
    save('prior-build-info.json',(ROOT/'prior.json').read_bytes())
    save('live/build-info.json', data)
    for name in ('manifest.json','audit.json','register.json'):
        save('live/'+name, files[NEW+name])
    save('live/independent-https.json',overview)
    print(json.dumps({k:overview[k] for k in ('status','source_commit','checked_files','checked_bytes',
                    'preserved_assets','topic_count','prior_count','checked_at')},ensure_ascii=False))
    print('R36', {k:overview[KEY][k] for k in ('pages','issues','anchors','eaves','rgb_mae','max_anchor_error_px')})


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('commit')
    main(parser.parse_args().commit)
