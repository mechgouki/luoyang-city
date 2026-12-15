"""Shared controls for the external R36 release audit. No imports from the city build."""
import hashlib
import json
import re
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parent
OUT = ROOT / 'archive'
SITE = 'https://mechgouki.github.io/luoyang-city/'
PREVIOUS = 'cc804e5e5a2a4e4c3d08391ff70b8a0ea23f9656'
CAPTURE_SHA = '0c2365aceec5cedd376b6a14b5366a5b73bda192aad5430931fa0b70a8260a93'
OLD_SHA = '993c03b076d3bf8f54587e57a8f8dc5e34731ce53a10cd680d3f50b2d1172d85'
OLD, NEW = 'light-r356/', 'axis-r36/'
KEY, OLD_KEY = 'axis_r36', 'light_r356'
HEAD = 'build-info.json'
CONTROLS = ('index.html', 'v3.0-dual.html', 'release.json')
PREFIXES = ('pr', 'build', 'live')
DEVICES = ('desktop', 'mobile')
CROP = [6830, 2440, 1650, 2200]
SIZES = {'axis.jpg': [3960, 5280], 'before.jpg': CROP[2:],
         'small.jpg': [1350, 1800], 'audit.jpg': [3840, 2160]}
ASSETS = set(SIZES) | {'street.jpg', 'index.html', 'viewer.js', 'style.css', 'study.html',
                       'audit.json', 'register.json', 'atlas.pdf'}
DOCUMENTS = set(CONTROLS) | {HEAD}
ELEMENTS = [NEW + k for k in ASSETS | {'manifest.json'}]
START = {
    'version': 'axis-r36.1', 'stages': ['R36.1', 'R36.2'], 'period': [516, 528],
    'input_commit': PREVIOUS, 'crop': CROP, 'dimensions': SIZES['axis.jpg'],
    'homepage_art': 'shengshi-r30.1', 'new_field_points': 0, 'new_water_links': 0,
    'previous': OLD + 'index.html',
    **{k: NEW + v for k, v in {'page': 'index.html', 'study': 'study.html',
        'audit': 'audit.jpg', 'findings': 'audit.json', 'register': 'register.json',
        'master': 'axis.jpg', 'before': 'before.jpg', 'mobile': 'small.jpg',
        'print': 'atlas.pdf'}.items()}
}
# The scripts rely on explicit assertions. Refuse python -O.
if not __debug__:
    raise SystemExit('Release validation requires Python without -O')


def sha(data):
    return hashlib.sha256(data).hexdigest()


def now():
    return datetime.now(timezone.utc).strftime('%Y-%m-%dT%H:%M:%SZ')


def save(path, data):
    path = OUT / path
    path.parent.mkdir(parents=True, exist_ok=True)
    if not isinstance(data, bytes):
        data = (json.dumps(data, ensure_ascii=False, indent=2) + '\n').encode()
    tmp = path.with_name('.' + path.name + '.pending')
    tmp.write_bytes(data)
    tmp.replace(path)


def old():
    data = (ROOT / 'prior.json').read_bytes()
    assert sha(data) == CAPTURE_SHA, 'The prior build-info capture changed'
    before = json.loads(data)
    assert before['source_commit'] == PREVIOUS and KEY not in before
    assert before[OLD_KEY]['version'] == 'light-r356.2'
    h = before['files_sha256']
    assert h[OLD + 'manifest.json'] == OLD_SHA
    assert len(h) == 1789 and sum(p.startswith(OLD) for p in h) == 120
    assert not any(p.startswith(NEW) for p in h)
    return before


def check_commit(value):
    assert re.fullmatch('[0-9a-f]{40}', value) and value != PREVIOUS, value
    return value


def group(files, root):
    return {path: digest for path, digest in files.items() if path.startswith(root)}


def check_build(info, commit):
    """Require the new inventory, historical art and all immutable R35.6 resources."""
    before = old()
    source = before['files_sha256']
    assert info['source_commit'] == check_commit(commit)
    assert info[OLD_KEY] == before[OLD_KEY]
    assert all(info[KEY].get(k) == v for k, v in START.items()), info[KEY]
    h = info['files_sha256']
    assert all(re.fullmatch('[0-9a-f]{64}', d) for d in h.values())
    assert '.nojekyll' in h and HEAD not in h
    assert group(h, OLD).keys() == group(source, OLD).keys()
    frozen = {p: d for p, d in group(source, OLD).items() if not p.startswith(OLD+'archive/')}
    assert len(frozen) == 116 and all(h[p] == d for p, d in frozen.items())
    for key in ('art_full', 'art_small'):
        filename = before['high_view_r30'][key]
        assert info['high_view_r30'][key] == filename and h[filename] == source[filename]
    assert set(ELEMENTS) | {NEW+'archive/'+k for k in DOCUMENTS} <= set(group(h, NEW))
    assert len(h) == len(source) + len(group(h, NEW))
    plates = {p for p in ASSETS if p.endswith('.jpg')}
    assert len({h[NEW + p] for p in plates}) == len(plates)
    return frozen
