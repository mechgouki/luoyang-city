"""Publish the four painted details on the locked riverside camera after R39."""
import io
import json
import re
from html import escape

from PIL import Image
import luo_home as prev
from r339_data import ROOT, SITE, encode, sha

KEY = 'river_r40'
DIR = 'river-r40/'
SOURCE = ROOT / 'research' / 'river-r40'
FULL, QUICK = (DIR + 'Luoyang-R40.' + ext for ext in ('png', 'jpg'))
SMALL, MEDIUM, LARGE = (DIR + f'view-{w}.webp' for w in (960, 1440, 2200))
SETS = f'./{SMALL} 960w, ./{MEDIUM} 1440w, ./{LARGE} 2200w'
PNG = 'c243855c30b72226376e51fcf58245e7a19e8dfe09d734cb964cc3307a83d178'
JPG = 'e2b2d4f8434b9ceee0e5ec8ba5a2d87f544d22d68b2a8ac511fff7de559c87cf'
HOME_CSS = (SOURCE / 'home.css').read_bytes()
STYLE = f'_assets/{sha(HOME_CSS)[:20]}-river-r40.css'
FOLD_JS = (SOURCE / 'folds.js').read_bytes()
SCRIPT = f'_assets/{sha(FOLD_JS)[:20]}-river-r40.js'
ASSETS = {STYLE: HOME_CSS, SCRIPT: FOLD_JS}
CAPTION = '自洛水南岸北望。南城门位置、浮桥两端的上岸处及里坊细节均为推绘。'
TITLE = '北魏洛阳 · 洛水北望四处精绘 R40'
LIMIT = '以此前洛水北望为底，沿用 R39 路水合图。街景、交通、塔的构造和屋宇细部为推绘，未新增古代定点或补接道路水系。'
# x, y, w, h are viewing windows in the prior painting, not survey coordinates.
SCENES = (
    ('all', '全幅', (0,0,1672,941), '从南岸看进城里',
     '由浮桥入城，向北沿御道望去，西侧的木塔与深处的宫城相互映衬。两版采用同一视角，四处局部有变化。', '查看路水合图', ''),
    ('tower', '木塔', (375,238,268,407), '永宁寺的九层檐口',
     '从塔刹往下看，九层屋檐的轮廓逐渐舒展。对照树冠边缘、檐下暗面和最下层木柱，辨认塔与身后宫墙的前后关系。', '对照永宁寺全景', 'temple'),
    ('west', '西街', (12,302,336,318), '西街的十字路口',
     '沿斜向小街走到横街，临街挑檐下有顾客停步，驮货的牲口从铺前经过。转进侧巷，院墙和厢房把作坊与街面分开。', '查看全城精绘分区', 'scenes'),
    ('east', '东坊', (1174,323,447,286), '从横街走进内院',
     '街面有挑担行人和运货车，遮棚下能看到篮筐与布匹。往画面下方走，围墙内的两组人留出了通往正屋的路。', '查看全城精绘分区', 'scenes'),
    ('bridge', '浮桥', (948,599,540,300), '桥上的货车与行人',
     '桥面上，一辆载货车向城门行进，行人在两旁错开。城门外还有一辆带篷的车停在侧边。舟桥和上岸位置仅示意。', '查阅北岸桥头依据', 'D15'),
)
TOPICS = (
    ('城中街巷', ('宫城与御道', '街坊与山水', '城门与永桥', '叠合与建筑', '六区鸟瞰', '初秋城事')),
    ('城址与水系', ('核心区空间校核', '东西郭与水道', '内城平面图', '四郊与全城校核', '全城复原图', '景观评审')),
    ('历版全景', ('全城精绘', '对照原图', '旧版全景', '调节研究图俯角', '盛时鸟瞰', '初秋全景')),
)


def metadata():
    return dict(version='river-home-40.1', art_version='luo-south-40.1', title=TITLE,
                art_full=FULL, art_small=SMALL, art_medium=MEDIUM, art_large=LARGE, download=QUICK,
                dimensions=[3344,1882], basis_dimensions=[1672,941], page=DIR+'index.html',
                png_sha256=PNG, download_sha256=JPG, source_art=prev.FULL, source_sha256=prev.PNG,
                source_commit='d49b6819359e3f5a6a3df3a77d77b8291bd7ff43', research=prev.r39.TITLE,
                primary_view='luo_south', period='516—528 年河阴之变前', scope=LIMIT,
                scenes=[dict(id=k, label=label, window=list(box), title=title,
                             note=note, link=link, research_key=key)
                        for k,label,box,title,note,link,key in SCENES],
                groups=[name for name,_ in TOPICS], gaps=['D14','D15','D16'],
                new_field_points=0, new_water_links=0, new_road_links=0,
                camera=json.loads((SOURCE / 'camera.json').read_bytes()))


def archive_links(content):
    links = {name: link for link,name in re.findall(r'(<a href="[^"]+">([^<]+)</a>)', content)}
    assert len(links)==content.count('<a ')==18
    assert set(links) == {x for _,names in TOPICS for x in names}
    groups = ''.join(f'<div><h3>{title}</h3><div class="r28-image-links">' +
                     ''.join(links[name] for name in names) + '</div></div>' for title,names in TOPICS)
    return ('<details class="river-past"><summary>往期图集与研究<small>3 个主题 · 18 项</small></summary>'
            f'<nav class="river-folds" aria-label="往期图集与研究">{groups}</nav></details>')


def landing(original):
    s=original.decode()
    css=f'<link rel="stylesheet" href="./{prev.STYLE}">'
    assert s.count(css)==1
    s=s.replace(css, css+f'<link rel="stylesheet" href="./{STYLE}"><script src="./{SCRIPT}" defer></script>')
    start=s.index('<figure class="r28-panorama">')
    split=s.index('<nav class="main39"',start)
    end=s.index('</figure>',split)
    fig=s[start:split]
    for a,b in [(prev.SOURCES,SETS), (prev.FULL,FULL), (prev.QUICK,QUICK),
                ('download="Luoyang-Study.jpg"','download="Luoyang-R40.jpg"'),
                ('width="1672" height="941"','width="3344" height="1882"'),
                ('data-width="1672" data-height="941"','data-width="3344" data-height="1882"')]:
        assert a in fig
        fig=fig.replace(a,b,1 if a.startswith('data-width') else -1)
    fig=fig.replace('<div class="luo-files">', '<div class="luo-files">'
                    f'<a class="river-launch" href="./{DIR}index.html#tower"><small>R40</small>放大对照</a>')
    nav,caption=s[split:end].split('<figcaption>')
    visible,rest=caption.split('<span class="r28-image-links">')
    assert CAPTION in visible
    more=archive_links(rest.split('</span>')[0])
    return (s[:start]+fig+nav.strip()+'<figcaption>'+visible+'</figcaption>'+
            '</figure>'+more+s[end+len('</figure>'):]).encode()


def viewer():
    anchors=[]
    for k,label,box,title,note,link,key in SCENES:
        url = '../crossings-r39/index.html' + ('#'+key if key else '')
        anchors.append(f'<a href="#{k}" data-box="{",".join(map(str,box))}" data-title="{escape(title)}" '
                       f'data-note="{escape(note)}" data-link="{escape(link)}" data-url="{url}">'
                       f'<span aria-hidden="true" class="thumb {k}"></span>{label}</a>')
    return (SOURCE/'index.html').read_text().replace('@@LOCATIONS@@',''.join(anchors)).encode()


def publication(prior, read):
    assert KEY not in prior and prior[prev.KEY]==prev.META
    hashes=prior['files_sha256'].copy()
    assert not any(k.startswith(DIR) or k in ASSETS for k in hashes)
    assert sha(read(prev.FULL))==prev.PNG and sha(read(prev.QUICK))==prev.JPG
    media=SOURCE/'media'
    body=b''.join((media/('Luoyang-R40.png.part0'+i)).read_bytes() for i in ('0','1'))
    files={FULL:body, **ASSETS, DIR+'index.html':viewer(), DIR+'art.json':encode(metadata())}
    for name in (QUICK, SMALL, MEDIUM, LARGE):
        files[name]=(media/name.split('/')[-1]).read_bytes()
    for name in ('compare.js','compare.css'):
        files[DIR+name]=(SOURCE/name).read_bytes()
    assert sha(body)==PNG and sha(files[QUICK])==JPG
    for k in prev.MUTABLE:
        raw=read(k)
        assert sha(raw)==hashes[k]
        files[DIR+'archive/'+k]=raw
        if k=='release.json':
            rec=json.loads(raw)
            assert rec['homepage_art_revision']==prev.ART and rec['current_milestone']==prev.r39.TITLE
            rec.update(current_milestone=TITLE, homepage_art_revision=metadata()['art_version'],
                       homepage_primary_metadata=DIR+'art.json', **{KEY:metadata()})
            files[k]=encode(rec)
        else:
            files[k]=landing(raw)
    files[DIR+'previous.json']=encode(dict(inventory_sha256=sha(encode(prior))))
    hashes.update({k:sha(v) for k,v in files.items()})
    return {**prior,KEY:metadata(),'files_sha256':hashes},files


def restore(info,read):
    assert info[KEY]==metadata()
    old={k:read(DIR+'archive/'+k) for k in prev.MUTABLE}
    prior={k:v for k,v in info.items() if k!=KEY}
    hashes={k:v for k,v in info['files_sha256'].items() if not k.startswith(DIR) and k not in ASSETS}
    hashes.update({k:sha(v) for k,v in old.items()})
    prior['files_sha256']=hashes
    old['build-info.json']=encode(prior)
    assert sha(old['build-info.json'])==json.loads(read(DIR+'previous.json'))['inventory_sha256']
    return prior,lambda k:old[k] if k in old else read(k)


def verify(info,read):
    prior,before=restore(info,read)
    rebuilt,files=publication(prior,before)
    assert rebuilt==info
    for k,v in files.items():
        assert read(k)==v and sha(v)==info['files_sha256'][k], k
    sizes={FULL:(3344,1882),QUICK:(3344,1882),SMALL:(960,540),MEDIUM:(1440,810),LARGE:(2200,1238)}
    for file,dims in sizes.items():
        with Image.open(io.BytesIO(files[file])) as im:
            assert im.size==dims
            if file==FULL:
                for control in metadata()['camera']['protected'].values():
                    patch=im.crop(tuple(v*2 for v in control['box']))
                    assert sha(patch.convert('RGB').tobytes())==control['sha256']
            else:
                im.load()
    assert len(set(v[0] for v in SCENES))==5
    return dict(status='passed',version=metadata()['version'],art=metadata()['art_version'],
                source_commit=info['source_commit'],regions=len(SCENES)-1,protected=5,previous_sha256=prev.PNG,
                png_sha256=PNG,jpg_sha256=JPG,original_inventory_sha256=sha(encode(prior)))


if __name__=='__main__':
    def current(k):
        return (SITE/k).read_bytes()
    result,files=publication(json.loads(current('build-info.json')), current)
    for name,data in {**files,'build-info.json':encode(result)}.items():
        dest=SITE/name
        dest.parent.mkdir(parents=True,exist_ok=True)
        tmp=dest.with_suffix(dest.suffix+'.new')
        tmp.write_bytes(data)
        tmp.replace(dest)
    print(json.dumps(verify(result,current)))
    # Complete the preceding homepage and validate it before applying the next layer.
    from temples_r41 import build as build_temples
    build_temples()
    from qinglan_r431 import build as build_qinglan
    build_qinglan()
    from explore_r44 import build as build_explore
    build_explore()
