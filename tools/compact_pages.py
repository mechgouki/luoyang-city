"""Remove redundant files from the checked Pages staging directory only."""
from io import BytesIO
import json
import lzma
from pathlib import Path
import tarfile
from zipfile import ZipFile

from r339_data import SITE, encode, sha

KEY = 'pages_cleanup'
INDEX = 'build-info.json'
PACK = 'history/build-inventories.tar.xz'
# An explicit list prevents a new release or an ordinary download being pruned by a glob.
INVENTORIES = tuple(f'{folder}/archive/{INDEX}' for folder in """
homepage/v15 homepage/v16 core-r17 homepage-plan-r18 city-massing-r19 city-panorama-r20
roads-water-r21 roads-water-r22 roads-water-r23 roads-water-r24 roads-water-r25 roads-water-r26
homepage-r27 homepage-r28 core-r29 high-view-r30 outer-r31 landscape-r32 plan-r33 plan-r338
plan-r339 bird-r34 study-r35 quarters-r353 seasons-r354 light-r356 axis-r36 places-r363
""".split())
IN_ZIP = {
    'dual/modern-relative-height-1km.tif': 'downloads/dual-map-package.zip',
    'dual/modern-terrain-reading-classes.tif': 'downloads/dual-map-package.zip',
    'historical-frame/frame-summary.svg': 'downloads/dual-north-b4-package.zip',
    'dual/maps/T4-north.svg': 'downloads/dual-north-b4-package.zip',
}
RETIRED = set(INVENTORIES) | IN_ZIP.keys()
LIMIT = 48 * 1024**2


def require(valid, context):
    if not valid:
        raise ValueError(f'Pages cleanup verification failed: {context}')


def pack_inventories(read):
    data = BytesIO()
    with tarfile.open(fileobj=data, mode='w:xz', format=tarfile.USTAR_FORMAT, preset=5) as archive:
        for path in INVENTORIES:
            raw = read(path)
            entry = tarfile.TarInfo(path)
            entry.size = len(raw)
            archive.addfile(entry, BytesIO(raw))
    return data.getvalue()


def unpack_inventories(body):
    # No archive member is extracted to disk. Bound the stream and check each path.
    decoder = lzma.LZMADecompressor(format=lzma.FORMAT_XZ, memlimit=64 * 1024**2)
    raw = decoder.decompress(body, max_length=LIMIT)
    require(decoder.eof and not decoder.unused_data, PACK)
    with tarfile.open(fileobj=BytesIO(raw), mode='r:') as archive:
        result = {}
        for entry in archive:
            name = entry.name
            require(entry.isfile() and name in INVENTORIES and name not in result, name)
            require(0 < entry.size <= 2 * 1024**2, name)
            result[name] = archive.extractfile(entry).read()
        require(set(result) == set(INVENTORIES), 'missing inventory')
        return result


def restore(info, read):
    """Check published containers and recreate the exact pre-cleanup R38 verifier input."""
    record = info[KEY]
    digests = dict(info['files_sha256'])
    require(record['version'] == 1 and record['archive'] == PACK and record['zip_members'] == IN_ZIP,
            'container mapping')
    require(not RETIRED.intersection(digests), 'retired paths in public inventory')
    body = read(PACK)
    require(sha(body) == digests.pop(PACK), PACK)
    decoded = unpack_inventories(body)
    for filename in sorted(set(IN_ZIP.values())):
        data = read(filename)
        require(sha(data) == digests[filename], filename)
        with ZipFile(BytesIO(data)) as archive:
            for path, container in IN_ZIP.items():
                if container == filename:
                    require(archive.namelist().count(path) == 1, path)
                    require(archive.getinfo(path).file_size <= LIMIT, path)
                    decoded[path] = archive.read(path)
    recovered = {k: sha(v) for k, v in decoded.items()}
    require(recovered == record['recovered_sha256'], 'member hashes')
    original = dict(info, files_sha256={**digests, **recovered})
    del original[KEY]
    decoded[INDEX] = encode(original)
    require(sha(decoded[INDEX]) == record['original_inventory_sha256'], INDEX)
    report = dict(inventories=len(INVENTORIES), zip_members=len(IN_ZIP),
                  pack_bytes=len(body), removed_bytes=sum(len(decoded[k]) for k in RETIRED),
                  saved_bytes=sum(map(len, decoded.values())) - len(body) - len(encode(info)),
                  original_inventory_sha256=record['original_inventory_sha256'])
    require(report['saved_bytes'] > 0, 'no savings')
    return original, lambda k: decoded[k] if k in decoded else read(k), report


def check_tree(site, info):
    paths = {p.relative_to(site).as_posix() for p in site.rglob('*') if p.is_file()}
    require(paths == set(info['files_sha256']) | {INDEX}, 'staging inventory')
    for path, digest in info['files_sha256'].items():
        target = site / path
        require(target.resolve() == target and sha(target.read_bytes()) == digest, path)


def compact(site=SITE):
    site = site.resolve()
    index = site / INDEX
    read = lambda k: (site / k).read_bytes()
    raw = read(INDEX)
    original = json.loads(raw)
    check_tree(site, original)
    if KEY in original:
        return restore(original, read)[2]
    require(encode(original) == raw and 'route_r38' in original, 'expected full R38 build')
    target = site / PACK
    require(target.resolve() == target and not target.exists(), PACK)
    hashes = dict(original['files_sha256'])
    # Refuse to remove a path newly used by a page, its scripts or its styles.
    references = [b'archive/build-info.json', *(Path(k).name.encode() for k in IN_ZIP)]
    for k in hashes:
        if Path(k).suffix in ('.html', '.js', '.css', '.mjs', '.md'):
            content = read(k)
            require(not any(s in content for s in references), k)
    pack = pack_inventories(read)
    record = dict(version=1, archive=PACK, zip_members=IN_ZIP,
                  recovered_sha256={k: hashes.pop(k) for k in sorted(RETIRED)},
                  original_inventory_sha256=sha(raw))
    hashes[PACK] = sha(pack)
    public = {**original, KEY: record, 'files_sha256': hashes}
    # The round trip, including the existing ZIP members, must succeed before any removal.
    restored, before, report = restore(public, lambda k: pack if k == PACK else read(k))
    require(restored == original and all(before(k) == read(k) for k in RETIRED), 'round trip')
    target.parent.mkdir(parents=True, exist_ok=True)
    target.write_bytes(pack)
    require(read(PACK) == pack, 'archive write')
    tmp = index.with_suffix('.json.tmp')
    with tmp.open('xb') as stream:
        stream.write(encode(public))
    tmp.replace(index)
    for name in sorted(RETIRED):
        (site / name).unlink()
    check_tree(site, public)
    return restore(json.loads(read(INDEX)), read)[2]


if __name__ == '__main__':
    print(json.dumps(compact(), sort_keys=True))
