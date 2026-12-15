#!/usr/bin/env python3
"""Verify Actions artifact digests and cross-check the independent capture.

python verify36/accept.py pr
python verify36/accept.py build <deployed 40-char SHA>
python verify36/accept.py all <deployed 40-char SHA>  # after public.py
"""
import argparse
import hashlib
import io
import json
import re
from pathlib import PurePosixPath
from zipfile import ZipFile
from PIL import Image
from independent import (ASSETS, CAPTURE_SHA, CONTROLS, DEVICES, HEAD, KEY, NEW,
                         OLD, OLD_KEY, OUT, PREFIXES, PREVIOUS, ROOT, SITE, SIZES,
                         check_build, check_commit, group, now, old, save, sha)

ARTIFACTS = {'pr':'homepage-r28-build-evidence','build':'homepage-r28-build-evidence',
             'live':'homepage-r28-live-evidence','http':'roads-water-r22-live-evidence'}
VIEWS = ['all','hall','gate','road','tower','audit']
SCREENS = {*VIEWS, 'old','split','eaves','issue','expanded'}
EXPORTS = ['axis.jpg','small.jpg','audit.jpg','atlas.pdf','street.jpg']
OLD_VIEWS = ['all','palace','gate','tower','road','market','bridge','dawn']
OLD_EXPORTS = ['master.jpg','offline.zip','mobile.jpg','finish.pdf']


def metadata(phase):
    data = json.loads((ROOT / (phase+'.meta.json')).read_bytes())
    if 'artifacts' in data:
        items = [x for x in data['artifacts'] if x['name'] == ARTIFACTS[phase]]
        assert len(items) == 1, (phase, len(items))
        data = items[0]
    if 'name' in data:
        assert data['name'] == ARTIFACTS[phase], data['name']
    target = ROOT / (phase+'.zip')
    assert int(data['size_in_bytes']) == target.stat().st_size > 0, phase
    digest = hashlib.sha256()
    with target.open('rb') as f:
        for chunk in iter(lambda:f.read(1 << 20), b''):
            digest.update(chunk)
    assert digest.hexdigest() == data['digest'].removeprefix('sha256:'), phase+' ZIP digest'
    run = data.get('workflow_run') or {}
    fields = {k:data[k] for k in ['id','created_at','updated_at','expires_at','size_in_bytes','digest',
                                  'run_id','head_sha','expired'] if k in data}
    if run:
        fields['run_id'] = run.get('id')
        fields['head_sha'] = run.get('head_sha')
    return {'name':ARTIFACTS[phase], **fields}


def members(zipfile):
    entries = [item.filename for item in zipfile.infolist() if not item.is_dir()]
    assert entries and len(set(entries)) == len(entries)
    for item in entries:
        path = PurePosixPath(item)
        assert not path.is_absolute() and '..' not in path.parts and '\\' not in item, item
    failed = zipfile.testzip()
    assert failed is None, failed
    return entries


def read(zipfile, entries, name):
    hits = [k for k in entries if k == name or k.endswith('/'+name)]
    assert len(hits) == 1, (name,hits)
    return zipfile.read(hits[0])


def same_fields(a, b, names):
    for k in names:
        assert a[k] == b[k], ('Mismatch', k)


def local_index():
    """Use the project manifest when present in addition to the incoming records."""
    path = ROOT.parent/'city/research/axis-r36/manifest.json'
    if path.is_file():
        index = json.loads(path.read_bytes())
        assert ASSETS <= set(index)
        return index
    return {}


def section(d, phase, key, old_hash, local):
    name = d['device']
    previous = key == OLD_KEY
    root, label = (OLD, '初秋全景') if previous else (NEW, '宫城与御道')
    code = 'r356' if previous else 'r36'
    area = d[key]
    same_fields(d, area, ('status','device','source_commit'))
    assert area['page'] == d['destinations'][label]
    assert area['page'].endswith('/'+root+'index.html'), (phase, label)
    if phase == 'live':
        assert area['page'] == SITE+root+'index.html'
    assert area['views'] == (OLD_VIEWS if previous else VIEWS)
    assert area['reloaded'] == ['tower'] and area['fullscreen'] is True
    assert len(area['zoom']) == 2 and area['zoom'][1] > area['zoom'][0] >= 1
    if name == 'desktop':
        assert area['dragged'] is True
    downloads = area['downloads']
    assert len(downloads) == len(set(downloads))
    assert set(downloads) == set(OLD_EXPORTS if previous else EXPORTS)
    screens = area['images']
    assert len(screens) == len(set(screens.values()))
    for target, digest in screens.items():
        assert d['screenshots'][f'{name}-{code}-{target}.png'] == digest, target
    if previous:
        assert set(OLD_VIEWS) | {'research','water-off','eaves','registered','zoom','expanded'} <= set(screens)
        assert area['switches'] == 10 and area['finish'] is True
        assert area['layers'] == old()[OLD_KEY]['layers']
        assert len(area['resources']) >= 22
    else:
        assert SCREENS <= set(screens)
        assert area['modes'] == ['new','split','old'] and area['eaves'] == 9
        assert area['anchors'] >= 3 and area['issues'] > 0
        assert ASSETS - {'index.html'} <= set(area['resources'])
    for item, row in area['resources'].items():
        assert row['bytes'] > 0 and re.fullmatch('[0-9a-f]{64}', row['sha256']), (item,name)
        if previous:
            assert row['sha256'] == old_hash[root+item], (item,name)
        elif local:
            assert row['sha256'] == local[item], (item,name)


def inspect_browser(phase, commit):
    meta = metadata(phase)
    prior, local = old()['files_sha256'], local_index()
    records, files, result = {}, {}, {}
    with ZipFile(ROOT/(phase+'.zip')) as z:
        entries = members(z)
        for device in DEVICES:
            record = read(z,entries,device+'.json')
            d = json.loads(record)
            assert d['status'] == 'passed' and d['device'] == device and d['page_errors'] == []
            recorded = check_commit(d['source_commit'])
            if phase != 'pr':
                assert recorded == commit, (phase, recorded, commit)
            assert {'初秋全景','宫城与御道','道路与水系','永宁寺'} <= set(d['destinations'])
            for key in (OLD_KEY, KEY):
                section(d, phase, key, prior, local)
            screenshots = d['screenshots']
            assert len(screenshots) >= 50 and f'{device}-opening.png' in screenshots
            topic = {}
            for path, digest in screenshots.items():
                assert PurePosixPath(path).name == path
                data = read(z,entries,path)
                assert sha(data) == digest and len(data), (phase,path)
                if path.startswith(device+'-r36-'):
                    assert path.endswith('.png')
                    with Image.open(io.BytesIO(data)) as shot:
                        assert shot.format == 'PNG' and shot.width > 200 and shot.height > 100
                        shot.load()
                        assert any(b-a > 25 for a,b in shot.getextrema()[:3]), path
                        topic[path] = list(shot.size)
                    files[path] = data
            assert len(topic) == len(d[KEY]['images'])
            files[device+'.json'] = record
            records[device] = d
            result[device] = dict(source_commit=recorded, status='passed',
                                 screenshots=len(screenshots), destinations=len(d['destinations']),
                                 topic_screens=len(topic), topic_files=len(d[KEY]['resources']),
                                 topic_downloads=len(d[KEY]['downloads']),
                                 prior_screens=len(d[OLD_KEY]['images']), prior_files=len(d[OLD_KEY]['resources']),
                                 issues=d[KEY]['issues'],anchors=d[KEY]['anchors'],eaves=d[KEY]['eaves'],
                                 dimensions=topic)
    assert records['desktop']['source_commit'] == records['mobile']['source_commit']
    for key in (OLD_KEY,KEY):
        required = ['resources','views','downloads'] + (['anchors','issues','eaves'] if key == KEY else [])
        same_fields(records['desktop'][key], records['mobile'][key], required)
    if phase != 'pr' and meta.get('head_sha'):
        assert meta['head_sha'] == commit, phase
    for path, data in files.items():
        save(phase+'/'+path, data)
    save(phase+'/artifact.json',meta)
    save(phase+'/checked.json',result)
    print(phase,records['desktop']['source_commit'], 'all screenshots',
          sum(s['screenshots'] for s in result.values()), 'R36',
          sum(s['topic_screens'] for s in result.values()), flush=True)
    return meta, result, records


def comparison(first, second, reports):
    result = {}
    for device in DEVICES:
        a, b = reports[first][device], reports[second][device]
        for key in (KEY,OLD_KEY):
            same_fields(a[key], b[key], ('resources','views','downloads'))
        left, right = a['screenshots'], b['screenshots']
        assert set(left) == set(right)
        assert set(a['destinations']) == set(b['destinations'])
        changed = {k:{first:left[k],second:right[k]} for k in sorted(left) if left[k] != right[k]}
        topic = {k for k in left if k.startswith(device+'-r36-')}
        result[device] = dict(common=len(left),same=len(left)-len(changed),changed=changed,
                              topic=len(topic),topic_same=len(topic-set(changed)),
                              topic_changed=sorted(topic.intersection(changed)))
    save(first+'-to-'+second+'.json', result)
    return result


def check_http(commit, reports):
    meta = metadata('http')
    if meta.get('head_sha'):
        assert meta['head_sha'] == commit
    with ZipFile(ROOT/'http.zip') as z:
        payload = read(z,members(z),'live-http.json')
    report = json.loads(payload)
    assert report['base_url'] == SITE and report['commit'] == commit and report['status'] == 'passed'
    assert report['build_control_not_published'] == ['.nojekyll']
    info_raw = (OUT/'live'/HEAD).read_bytes()
    info = json.loads(info_raw)
    frozen = check_build(info, commit)
    hashes = info['files_sha256']
    assert sha((OUT/'prior-build-info.json').read_bytes()) == CAPTURE_SHA
    rows = {r['path']:r for r in report['files']}
    assert report['checked_files'] == len(report['files']) == len(rows) == len(hashes)-1
    assert rows.keys() == hashes.keys()-{'.nojekyll'}
    for path, row in rows.items():
        assert row['status'] == 'passed' and row['bytes'] >= 0 and row['sha256'] == hashes[path], path
    direct = json.loads((OUT/'live/independent-https.json').read_bytes())
    assert direct['status'] == 'passed' and direct['source_commit'] == commit
    assert direct['base_url'] == SITE and direct['previous_commit'] == PREVIOUS
    assert direct['previous_build_info_sha256'] == CAPTURE_SHA
    assert len(direct['build_info']) == 2
    assert all(r['sha256'] == sha(info_raw) and r['status'] == 200 for r in direct['build_info'])
    required = set(group(hashes,OLD)) | set(group(hashes,NEW)) | set(CONTROLS)
    required.update(info['high_view_r30'][k] for k in ('art_full','art_small'))
    assert direct['checked_files'] == len(direct['files']) == len(required)
    assert required == {x['path'] for x in direct['files']}
    for item in direct['files']:
        assert item['status'] == 200
        same_fields(item,rows[item['path']],('bytes','sha256'))
    assert len(frozen) == direct['preserved_assets'] == 116
    baseline = OUT / 'baseline/previous-retrieval.json'
    if baseline.is_file():
        capture = json.loads(baseline.read_bytes())
        assert capture['source_commit'] == PREVIOUS and capture['status'] == 'passed'
        assert capture['info_sha256'] == CAPTURE_SHA
        saved = {v['path']: v for v in capture['files']}
        for path in [*frozen, *direct['homepage_art'].values()]:
            same_fields(rows[path],saved[path],('sha256','bytes'))
    assert direct['prior_controls_replayed'] == 4
    for k in ('manifest.json','register.json','audit.json'):
        assert sha((OUT/'live'/k).read_bytes()) == hashes[NEW+k]
    local = local_index()
    if local:
        assert local == json.loads((OUT/'live/manifest.json').read_bytes())
    for key in (KEY,OLD_KEY):
        assert report[key]['status'] == 'passed' and report[key]['source_commit'] == commit
        same_fields(report[key],info[key],info[key].keys())
    same_fields(report[KEY],direct[KEY],['issues','anchors','eaves','pages',
                'master_sha256','prior_master_sha256','atlas_sha256'])
    same_fields(report[KEY]['images'],SIZES,SIZES)
    same_fields(report[KEY]['images'],direct[KEY]['images'],report[KEY]['images'])
    assert 'street.jpg' in direct[KEY]['images'] and report[KEY]['pages'] == 9
    assert report[KEY]['eaves'] == 9 and direct[KEY]['archive_replay'] == 'passed'
    same_fields(report[OLD_KEY],direct[OLD_KEY],['bundle_files','tile_count','master_sha256','bundle_sha256'])
    assert report[OLD_KEY]['tile_count'] == 64
    assert report[OLD_KEY]['master_sha256'] == report[KEY]['prior_master_sha256']
    for phase in PREFIXES:
        for device in DEVICES:
            record = reports[phase][device]
            same_fields(record[KEY], report[KEY], ('anchors','issues','eaves'))
            for key,root in ((OLD_KEY,OLD),(KEY,NEW)):
                for name, data in record[key]['resources'].items():
                    same_fields(data, rows[root+name], ('sha256','bytes'))
    save('live/live-http.json', payload)
    save('live/axis.json', report[KEY])
    save('live/http-artifact.json',meta)
    return meta,dict(status='passed',source_commit=commit,base_url=SITE,checked_at=report['checked_at'],
                     checked_files=len(rows), public_bytes=sum(row['bytes'] for row in rows.values()),
                     topic_count=len(group(hashes,NEW)),topic_bytes=direct['topic_bytes'],
                     prior_count=len(group(hashes,OLD)),preserved_assets=len(frozen),
                     replayed_controls=direct['prior_controls_replayed'],
                     independent_downloads=len(required),independent_bytes=direct['checked_bytes'],
                     independent_at=direct['checked_at'],issues=report[KEY]['issues'],
                     anchors=report[KEY]['anchors'],pages=report[KEY]['pages'],
                     eaves=report[KEY]['eaves'],images=direct[KEY]['images'],
                     master_sha256=report[KEY]['master_sha256'],atlas_sha256=report[KEY]['atlas_sha256'])


def main(stage, commit):
    if stage != 'pr':
        check_commit(commit or '')
    phases = PREFIXES[:{'pr':1,'build':2,'all':3}[stage]]
    records, browser, proofs, changes = {}, {}, {}, {}
    for phase in phases:
        proofs[phase],browser[phase],records[phase] = inspect_browser(phase,commit)
    for a,b in zip(phases,phases[1:]):
        changes[a+'-to-'+b] = comparison(a,b,records)
    if stage == 'all':
        proofs['http'], live = check_http(commit,records)
        ids = [p.get('id') for p in proofs.values() if p.get('id')]
        assert len(set(ids)) == len(ids)
        production = {v['run_id'] for k,v in proofs.items() if k!='pr' and v.get('run_id')}
        assert len(production) <= 1
        if production and proofs['pr'].get('run_id'):
            assert proofs['pr']['run_id'] not in production
        final = dict(status='passed', checked_at=now(),source_commit=commit,previous_commit=PREVIOUS,
                     browser=browser,public=live,artifacts=proofs,comparisons=changes)
        save('acceptance.json',final)
        print(json.dumps(live,ensure_ascii=False))
    for name, change in changes.items():
        changed = sum(len(v['changed']) for v in change.values())
        topic_changed = sum(len(v['topic_changed']) for v in change.values())
        print(name, 'different PNGs', changed, 'different R36 PNGs', topic_changed)
    print('Evidence validated',stage)


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('phase',choices=['pr','build','all'])
    parser.add_argument('commit',nargs='?')
    args = parser.parse_args()
    main(args.phase,args.commit)
