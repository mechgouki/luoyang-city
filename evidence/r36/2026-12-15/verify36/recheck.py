"""Cross-check the retained evidence without network access or expiring Actions ZIPs."""
import hashlib
import json
from independent import (CAPTURE_SHA, CONTROLS, DEVICES, KEY, NEW, OLD, OUT, PREFIXES, ROOT,
                         SITE, check_build, group, sha)

def read(file):
    return json.loads((OUT/file).read_bytes())

def digest(path):
    with path.open('rb') as f:
        return hashlib.file_digest(f,'sha256').hexdigest()

def main():
    base = ROOT.parent
    totals = (base/'SHA256SUMS').read_text().splitlines()
    for line in totals:
        expected, path = line.split('  ', 1)
        target = (base/path).resolve()
        assert target.is_relative_to(base) and digest(target) == expected, path
    checks = read('acceptance.json')
    source = checks['source_commit']
    assert checks['status'] == 'passed' and source == '330d9ca04067080c0fe25caf3f8181e57271fa53'
    run = read('actions.json')
    assert run['source_commit'] == source and run['run_id'] == 49520506671
    assert {j['name']:j['conclusion'] for j in run['jobs']} == {'build':'success', 'deploy':'success', 'verify-live':'success'}
    build = read('live/build-info.json')
    frozen = check_build(build,source)
    assert sha((OUT/'prior-build-info.json').read_bytes()) == CAPTURE_SHA
    archived = {r['path']: r['sha256'] for r in read('baseline/previous-retrieval.json')['files']}
    assert all(archived[k]==v for k,v in frozen.items())
    hashes = build['files_sha256']
    http = read('live/live-http.json')
    direct = read('live/independent-https.json')
    assert http['base_url'] == direct['base_url'] == SITE
    assert http['commit'] == direct['source_commit'] == source
    assert http['status'] == direct['status'] == 'passed'
    rows = {row['path']:row for row in http['files']}
    assert len(rows) == len(http['files']) == http['checked_files'] == checks['public']['checked_files']
    assert rows.keys() == hashes.keys()-{'.nojekyll'}
    assert all(r['status']=='passed' and r['sha256']==hashes[k] for k,r in rows.items())
    assert all(r['sha256']==digest(OUT/'live/build-info.json') for r in direct['build_info'])
    required = set(group(hashes,NEW)) | set(group(hashes,OLD)) | set(CONTROLS) | set(direct['homepage_art'].values())
    assert {r['path'] for r in direct['files']} == required
    assert len(direct['files']) == len(required) == 142
    for r in direct['files']:
        row = rows[r['path']]
        assert r['status']==200 and r['bytes']==row['bytes'] and r['sha256']==row['sha256']
    for file in ('manifest.json','register.json','audit.json'):
        assert digest(OUT/'live'/file) == hashes[NEW+file]
    assert {k:direct[KEY][k] for k in ('issues','anchors','eaves','pages')} == dict(issues=16,anchors=15,eaves=9,pages=9)
    assert direct[KEY]['groups'] == {'本轮精绘':6,'保留疑问':3,'后续处理':7}
    assert read('live/axis.json') == http[KEY]
    archived_images = read('live/unchanged-images.json')
    assert len(archived_images['prior_files_sha256'])==archived_images['matching']
    previous = read('prior-build-info.json')['files_sha256']
    assert all(hashes[k]==previous[k]==v for k,v in archived_images['prior_files_sha256'].items())
    for device in DEVICES:
        a=read(f'live/roads-water-r21/{device}-report.json')
        b=read(f'local/r21-public/{device}-report.json')
        assert a['source_commit']==b['source_commit']==source and a['status']==b['status']=='passed'
        assert a['downloads']==b['downloads'] and len(a['downloads'])==(16 if device=='desktop' else 3)
        assert all(hashes[k]==v for k,v in a['downloads'].items())
    shots = {}
    for phase in PREFIXES:
        assert read(phase+'/artifact.json') == checks['artifacts'][phase]
        assert read(phase+'/checked.json') == checks['browser'][phase]
        shots[phase] = {}
        for device in DEVICES:
            report = read(phase+'/'+device+'.json')
            assert report['status']=='passed' and not report['page_errors']
            if phase!='pr':
                assert report['source_commit']==source
            topic = report[KEY]
            for k, r in topic['resources'].items():
                assert hashes[NEW+k]==r['sha256'] and rows[NEW+k]['bytes']==r['bytes']
            for k, h in topic['images'].items():
                name = f'{device}-r36-{k}.png'
                assert digest(OUT/phase/name)==h==report['screenshots'][name]
            shots[phase].update(report['screenshots'])
            assert len(topic['images'])==11
        for saved in (OUT/phase).glob('*.png'):
            assert digest(saved)==shots[phase][saved.name]
    for a,b in zip(PREFIXES,PREFIXES[1:]):
        assert shots[a].keys()==shots[b].keys()
        changes = read(a+'-to-'+b+'.json')
        assert changes==checks['comparisons'][a+'-to-'+b]
        expected = {k for k in shots[a] if shots[a][k]!=shots[b][k]}
        assert expected == set().union(*(changes[d]['changed'] for d in DEVICES))
        for filename in expected:
            for phase in (a,b):
                assert digest(OUT/phase/filename)==shots[phase][filename]
        print(a,b,len(shots[a]),'screens compared, changed:',sorted(expected))
    assert read('live/http-artifact.json') == checks['artifacts']['http']
    details = read('live/details.json')
    assert details['status']=='passed' and details['location']==SITE and details['source_commit']==source
    assert [d['viewport'] for d in details['devices']]==[[1440,960],[390,844],[320,695]]
    for d in details['devices']:
        assert len(d['downloads'])==8 and not d['page_errors'] and d['eaves']==9
        assert d['issues']==[f'{i:02d}' for i in range(1,17)]
        assert all(hashes[NEW+k]==v['sha256'] and rows[NEW+k]['bytes']==v['bytes'] for k,v in d['downloads'].items())
    print('OK',len(totals),'archived files,',len(rows),'public records,',len(required),'cross-checked,',len(frozen),'unchanged')

if __name__ == '__main__':
    main()
