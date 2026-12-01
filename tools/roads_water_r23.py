"""Publish and verify the full inventory and the source-figure evidence for G01–G03."""
import argparse
import hashlib
from html import escape
import json
from pathlib import Path

from r23_ledger import RESEARCH, ROOT, counts, csv_bytes, ledger, read_json
from r23_reader import render

SITE = ROOT / '_site'
PAGE = 'luoyang-roads-water-r23.html'
OLD_PAGE = 'luoyang-roads-water-r22.html'
FOLDER = 'roads-water-r23/'
META = FOLDER + 'metadata.json'
KEY = 'roads_water_r23'
VERSION = 'roads-water-r23.1'
ARCHIVE = FOLDER + 'archive/'
MUTABLE = ('index.html', 'v3.0-dual.html', OLD_PAGE, 'release.json')


def encode(value):
    return (json.dumps(value,ensure_ascii=False,indent=2)+'\n').encode()


def sha(raw):
    return hashlib.sha256(raw).hexdigest()


def study(commit):
    rows = ledger()
    source = {key:read_json(RESEARCH/(key+'.json')) for key in ('G01','G02','G03')}
    return dict(version=VERSION, source_commit=commit, target_years=[516,528], counts=counts(rows),
                ledger=rows, studies=read_json(RESEARCH/'readings.json'), sources=source,
                map_frame=read_json(RESEARCH/'local-map.json'),
                open_gaps=read_json(ROOT/'research/roads-water-r21/gaps.json')['gaps'],
                scope='118项按道路证据记录和水系索引分别登记。R22中83条为线段或接口记录。三种单位不可相减。实地新坐标为零，2022年渠系报告延期。')


def supplement(path, raw):
    if path=='release.json':
        previous=json.loads(raw)
        return encode({**previous, 'current_milestone':'R23 全城道路水系清点与原图局部核查',
                       'extensions':sorted(set(previous['extensions'])|{VERSION}), KEY:PAGE})
    if path==OLD_PAGE:
        anchor=b'<div id="atlas"'
        addition=('<p style="max-width:1100px;margin:12px auto"><a id="r22-to-r23" href="./'+PAGE+
                  '">查看全城道路与水系的完成清单、分区新证和局部图 →</a></p>').encode()
    else:
        anchor=b'<a id="home-r22-open"'
        addition=('<a id="home-r23-open" href="./'+PAGE+'">全城道路与水系还有多少待复原？</a>　').encode()
    if raw.count(anchor)!=1:
        raise ValueError(f'Cannot identify the single R23 entry position in {path}')
    return raw.replace(anchor,addition+anchor,1)


def restore(info, read):
    from roads_water_r24 import restore as restore_r23
    info,read=restore_r23(info,read)
    if KEY not in info:
        return info, read
    meta=info[KEY]
    hashes=info['files_sha256']
    assert json.loads(read(META))==meta and sha(read(META))==hashes[META]
    old=json.loads(read(ARCHIVE+'build-info.json'))
    assert KEY not in old and old['source_commit']==meta['source_commit']==info['source_commit']
    additions=meta['added_sha256']
    assert set(hashes)==set(old['files_sha256'])|set(additions)|{META}
    for path,digest in additions.items():
        assert (path.startswith(FOLDER) or path==PAGE) and sha(read(path))==hashes[path]==digest, path
    original={path:read(ARCHIVE+path) for path in MUTABLE}
    for path,digest in old['files_sha256'].items():
        if path in original:
            assert sha(original[path])==digest and supplement(path,original[path])==read(path) and sha(read(path))==hashes[path],path
        else:
            assert hashes[path]==digest,path
    original['build-info.json']=read(ARCHIVE+'build-info.json')
    return old,lambda path:original[path] if path in original else read(path)


def published_page(data):
    plate = ('<figure style="margin:0"><img src="./roads-water-r23/local-map.svg" alt="西阳门与建春门北门道局部原图复核" '
             'style="display:block;width:100%;height:auto"><figcaption>两幅各用原图自身的图框、指北与比例参照。'
             '图中可辨遗迹的时代、两端和连接状态见本页 G03 与下载数据。</figcaption></figure>')
    return render(data, plate).encode()


def build():
    info=read_json(SITE/'build-info.json')
    if KEY in info or 'roads_water_r22' not in info:
        raise ValueError('R23 must be built once after R22.')
    commit=info['source_commit']
    data=study(commit)
    out=SITE/FOLDER
    (out/'archive').mkdir(parents=True,exist_ok=True)
    for path in ('build-info.json',*MUTABLE):
        (SITE/(ARCHIVE+path)).write_bytes((SITE/path).read_bytes())
    for path in MUTABLE:
        (SITE/path).write_bytes(supplement(path,(SITE/path).read_bytes()))
    (SITE/PAGE).write_bytes(published_page(data))
    (out/'study.json').write_bytes(encode(data))
    (out/'ledger.csv').write_bytes(csv_bytes(data['ledger']))
    for name in ('local-map.svg','wenxuan-pages-5-6.pdf'):
        (out/name).write_bytes((RESEARCH/name).read_bytes())
    additions={p.relative_to(SITE).as_posix():sha(p.read_bytes()) for p in [SITE/PAGE,*sorted(out.rglob('*'))] if p.is_file() and p!=SITE/META}
    meta=dict(version=VERSION,source_commit=commit,page=PAGE,counts=data['counts'],added_sha256=additions)
    (SITE/META).write_bytes(encode(meta))
    info[KEY]=meta
    info['files_sha256'].update({**additions,META:sha((SITE/META).read_bytes()),**{p:sha((SITE/p).read_bytes()) for p in MUTABLE}})
    (SITE/'build-info.json').write_bytes(encode(info))
    return verify(info,lambda path:(SITE/path).read_bytes())


def verify(info,read):
    from roads_water_r24 import restore as restore_r23
    info,read=restore_r23(info,read)
    old,prior=restore(info,read)
    data=json.loads(read(FOLDER+'study.json'))
    assert data==study(info['source_commit']) and info[KEY]['counts']==data['counts']
    assert read(PAGE)==published_page(data) and read(FOLDER+'ledger.csv')==csv_bytes(data['ledger'])
    assert read(FOLDER+'local-map.svg')==(RESEARCH/'local-map.svg').read_bytes()
    assert read(FOLDER+'wenxuan-pages-5-6.pdf')==(RESEARCH/'wenxuan-pages-5-6.pdf').read_bytes()
    registered=json.loads(prior('roads-water-r22/atlas.json'))
    ids={s['id'] for s in registered['segments']}
    assert {s['gap'] for s in data['studies']}=={'G01','G02','G03'}
    assert all(s['url'] and s['locator'] and s['limit'] and set(s['record_ids'])<=ids for s in data['studies'])
    local=data['map_frame']
    frames={f['id']:f['frame_size_px'] for f in local['frames']}
    lines={line['id']:line for line in local['linework']}
    assert len(frames)==2 and len(lines)==5
    for line in lines.values():
        width,height=frames[line['frame']]
        assert len(line['xy'])>=2 and all(0<=x<width and 0<=y<height for x,y in line['xy'])
    for record in local['records']:
        assert record['parent_segment'] in ids and record['common_geometry'] is None
        assert all(lines[i]['frame']==record['frame'] for i in record['lines'])
    excerpt=data['sources']['G01']['public_domain_extract']
    assert sha(read(FOLDER+excerpt['filename']))==excerpt['sha256']
    assert old['roads_water_r21']['homepage_primary_artwork']['sha256']==info['roads_water_r21']['homepage_primary_artwork']['sha256']
    return dict(status='passed',version=VERSION,source_commit=info['source_commit'],counts=data['counts'])


if __name__=='__main__':
    parser=argparse.ArgumentParser()
    parser.add_argument('--verify',action='store_true')
    args=parser.parse_args()
    print(json.dumps(verify(read_json(SITE/'build-info.json'),lambda p:(SITE/p).read_bytes()) if args.verify else build(),ensure_ascii=False))
