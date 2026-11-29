"""Retain a focused, independent R20 HTTPS receipt after deployment."""
import argparse
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime, timezone
import hashlib
import json
from pathlib import Path
import urllib.request

p = argparse.ArgumentParser()
p.add_argument('--commit', required=True)
p.add_argument('--output', required=True)
a = p.parse_args()
base = 'https://mechgouki.github.io/luoyang-city/'
out = Path(a.output)
out.mkdir(parents=True, exist_ok=True)

def get(path):
    request = urllib.request.Request(base + path, headers={'Cache-Control': 'no-cache'})
    with urllib.request.urlopen(request, timeout=45) as response:
        assert response.status == 200, (path, response.status)
        return response.read()

raw_info = get('build-info.json')
info = json.loads(raw_info)
assert info['source_commit'] == a.commit, info['source_commit']
meta = info['city_panorama_r20']
assert meta['source_commit'] == a.commit
expected = dict(meta['files_sha256'])
for path in ('index.html', 'v3.0-dual.html', 'release.json', meta['metadata']):
    expected[path] = info['files_sha256'][path]
assert all(info['files_sha256'][path] == sha for path, sha in expected.items())

def verify(item):
    path, expected_sha = item
    raw = get(path)
    actual = hashlib.sha256(raw).hexdigest()
    assert actual == expected_sha, (path, actual, expected_sha)
    return path, raw, {'path': path, 'bytes': len(raw), 'sha256': actual}

with ThreadPoolExecutor(max_workers=8) as pool:
    checked = list(pool.map(verify, sorted(expected.items())))
raws = {path: raw for path, raw, row in checked}
manifest = json.loads(raws[meta['manifest']])
metadata = json.loads(raws[meta['metadata']])
release = json.loads(raws['release.json'])
assert manifest['source_commit'] == metadata['source_commit'] == release['source_commit'] == a.commit
assert all(info['files_sha256'][path] == sha for path, sha in manifest['files_sha256'].items())
for name, raw in (
    ('build-info.json', raw_info),
    ('metadata.json', raws[meta['metadata']]),
    ('manifest.json', raws[meta['manifest']]),
    ('release.json', raws['release.json']),
):
    (out / name).write_bytes(raw)
receipt = {
    'status': 'passed', 'base_url': base, 'source_commit': a.commit,
    'checked_at': datetime.now(timezone.utc).isoformat(),
    'checked_resources': len(checked), 'public_manifest_count': len(info['files_sha256']),
    'metadata_matches_source_commit': True,
    'files': [row for path, raw, row in checked],
}
(out / 'root-http-verification.json').write_text(json.dumps(receipt, ensure_ascii=False, indent=2) + '\n')
print(json.dumps({k: v for k, v in receipt.items() if k != 'files'}, ensure_ascii=False))
