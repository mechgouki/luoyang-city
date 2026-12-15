"""Check an existing offline ZIP against the preserved production files and exports."""
import argparse
from pathlib import Path
from hashlib import sha256
from zipfile import ZipFile
import json

ROOT = Path(__file__).resolve().parent
PREFIX = 'R36.1-R36.2/'

def check(bundle):
    files = json.loads((ROOT.parent/'verify36/archive/live/build-info.json').read_bytes())['files_sha256']
    exports = json.loads((ROOT/'exports.json').read_bytes())
    with ZipFile(bundle) as z:
        assert not z.testzip() and len(set(z.namelist())) == len(z.namelist()) == 22
        assert all(name.startswith(PREFIX) for name in z.namelist())
        rows = {}
        for name in z.namelist():
            local = name.removeprefix(PREFIX)
            raw = z.read(name)
            row = {'bytes':len(raw),'sha256':sha256(raw).hexdigest()}
            if local in exports:
                assert row == exports[local]
                row['export'] = local
            elif local.startswith('light-r356/'):
                assert files[local] == row['sha256']
                row['public'] = local
            elif local=='plates/layers.html':
                base = 'https://mechgouki.github.io/luoyang-city/axis-r36/'
                html = raw.decode()
                for local_text, web_text in (
                    ('<a href="study.html">复原考证', '<a href="'+base+'study.html">在线考证'),
                    ('<a href="index.html#audit">全城审图','<a href="'+base+'#audit">全城审图'),
                    ('<h1><a href="index.html#all" style="color:inherit;text-decoration:none" aria-label="返回中轴精绘">‹ 宫城与御道</a></h1>', '<h1>宫城与御道</h1>')):
                    assert html.count(local_text)==1
                    html = html.replace(local_text,web_text)
                original = html.encode()
                assert dict(bytes=len(original),sha256=sha256(original).hexdigest()) == exports['R36.2-分层审图.html']
                row['export_with_local_links']='R36.2-分层审图.html'
            elif local.startswith('plates/') and local not in ('plates/index.html','plates/study.html','plates/viewer.js'):
                path = 'axis-r36/'+local.removeprefix('plates/')
                assert row['sha256'] == files[path]
                row['public'] = path
            else:
                assert local in ('index.html','plates/index.html','plates/study.html','plates/viewer.js','读图说明.txt','SHA256SUMS')
                row['packaging'] = True
            rows[local]=row
        receipts = dict(line.split('  ',1)[::-1] for line in z.read(PREFIX+'SHA256SUMS').decode().splitlines())
        assert receipts == {name:r['sha256'] for name,r in rows.items() if name!='SHA256SUMS'}
        return rows

if __name__=='__main__':
    if not __debug__:
        raise SystemExit('Run without -O')
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('bundle',type=Path)
    parser.add_argument('--rebuilt',type=Path)
    args = parser.parse_args()
    data = check(args.bundle)
    if args.rebuilt:
        assert data == check(args.rebuilt)
    print(json.dumps(dict(status='passed',files=len(data),public_matches=sum('public' in d for d in data.values()),
                          export_matches=sum('export' in d for d in data.values()),
                          localized_export_matches=sum('export_with_local_links' in d for d in data.values()),contents=data),
                     indent=2,ensure_ascii=False))
