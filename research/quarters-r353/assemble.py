"""Assemble the local plates and offline reader. The artwork itself is a frozen input."""
import base64
import hashlib
import json
import re
from pathlib import Path
from xml.sax.saxutils import escape
from shapely.geometry import Polygon, box
from shapely.ops import unary_union

HERE=Path(__file__).resolve().parent
NAMES=('life','core','secondary','land','ground','houses')
def read(k):
    return json.loads((HERE/k).read_text())
def store(k,d,indent=2):
    (HERE/k).write_text(json.dumps(d,ensure_ascii=False,indent=indent)+'\n')
def digest(p):
    return hashlib.sha256(p.read_bytes()).hexdigest()
def shape(s):
    parts=[]
    for txt in s.split('|'):
        numbers=list(map(int,txt.split()))
        assert len(numbers)%2==0
        parts.append(Polygon(list(zip(numbers[::2],numbers[1::2]))).buffer(0))
    return unary_union(parts)
def path(geom):
    def ring(r):
        return 'M'+' '.join(f'{round(x,2):g},{round(y,2):g}' for x,y in list(r.coords)[:-1])+'Z'
    if geom.geom_type!='Polygon':
        return ''.join(path(p) for p in geom.geoms if p.area>0.01)
    return ''.join(ring(r) for r in (geom.exterior,*geom.interiors))

def assemble(d,regions):
    p=HERE/d['image']
    encoded=base64.b64encode(p.read_bytes()).decode('ascii')
    unused=box(0,0,1672,941)
    defs=[f'<image id="painting" x="0" y="0" width="1672" height="941" xlink:href="data:image/jpeg;base64,{encoded}"/>']
    screen=[];art=[];items=[]
    for key,(name,grade,why,coords) in zip(NAMES,regions,strict=True):
        g=unused if coords=='*' else unused.intersection(shape(coords))
        unused=unused.difference(g)
        assert g.area>1000,key
        shape_d=path(g)
        defs.append(f'<clipPath id="area-{key}"><path d="{shape_d}" clip-rule="evenodd" fill-rule="evenodd"/></clipPath>')
        # All ranges have disjoint interiors. Disabling one reveals paper.
        screen.append(f'<path data-layer="{key}" d="{shape_d}" fill="#ede8dc" fill-rule="evenodd" style="display:none"/>')
        art.append(f'<g id="{key}" inkscape:groupmode="layer" inkscape:label="{grade} · {name}"><desc>{escape(why)}</desc><use xlink:href="#painting" clip-path="url(#area-{key})"/></g>')
        items.append(dict(id=key,name=name,grade=grade,reason=why,pixels=round(g.area,2),path=shape_d))
    assert unused.area<.01
    assert abs(sum(x['pixels'] for x in items)-1672*941)<.2
    guides=[]
    for j,(x,y,name,grade,_) in enumerate(d['points'],1):
        guides.append(f'<g transform="translate({x} {y})"><title>{name} · {grade}</title><circle r="26"/><text y="10">{j}</text></g>')
    for j,(x,y) in enumerate(d.get('eaves',[]),1):
        guides.append(f'<g transform="translate({x} {y})"><path d="M-86 0H0"/><circle cx="-103" r="19"/><text x="-103" y="10">{j}</text></g>')
    svg=f'''<svg xmlns="http://www.w3.org/2000/svg" xmlns:xlink="http://www.w3.org/1999/xlink" xmlns:inkscape="http://www.inkscape.org/namespaces/inkscape" width="1672" height="941" viewBox="0 0 1672 941">
<title>R35.3　{d['title']}</title><desc>{escape(d['limit'])}</desc>
<defs>{''.join(defs)}</defs>
{''.join(art)}
<g id="reading" inkscape:groupmode="layer" inkscape:label="读图标记" fill="#234745" stroke="#fff7de" stroke-width="2" font-size="28" text-anchor="middle" style="display:none"><style>#reading text{{fill:white;stroke:none}}</style>{''.join(guides)}</g>
</svg>'''
    (HERE/'layers'/f"{d['id']}.svg").write_text(svg)
    d['layers']=items
    d['sha256']=digest(p)
    return ''.join(screen)

def build():
    data=read('map/index353.json')
    refs=read('references/sources.json')
    names={x['id']:x['title'] for x in read('references/types.json')}
    sources={x['id']:dict(title=x['title'],url=x['url']) for x in refs}
    header=dict(version='R35.3',site='quarters-r353.1',date='2026-12-14',period=[516,528],
                frame=[1672,941],basis='map/index353.json',unchanged=data['unchanged'],
                names=names,sources=sources)
    browser=[];scenes=[];entries=[];stills=[]
    for n,r,z in zip(read('notes.json'),read('regions.json'),data['zones'],strict=True):
        k=z['id']
        d={**n,'title':z['title'],'id':k,'image':f'art/{k}.jpg','plan':z['plan_url'],'gaps':z['gaps'],'focus':z['focus']}
        mask=assemble(d,r)
        scenes.append(d)
        browser.append({**d,'mask':mask,'layers':[{a:v for a,v in l.items() if a!='path'} for l in d['layers']]})
        entries.append(f'<a href="#{k}" aria-label="{k} {d["title"]}"><img src="{d["image"]}" width="116" height="66" alt=""><span><small>{k}</small><b>{d["short"]}</b></span></a>')
        stills.append(f'<a href="{d["image"]}">{d["title"]}<img src="{d["image"]}" alt="{d["title"]}"></a>')
    store('scenes.json',{**header,'scenes':scenes})
    page=(HERE/'index.in.html').read_text().replace('@@ENTRIES@@','\n'.join(entries)).replace('@@STILLS@@',''.join(stills))
    payload=json.dumps({**header,'scenes':browser},ensure_ascii=False,separators=(',',':')).replace('<',r'\u003c')
    page=page.replace('@@DATA@@',payload)
    assert '@@' not in page
    (HERE/'index.html').write_text(page)
    assert len(re.findall('data-layer=',page))==36

def freeze():
    ready={p.relative_to(HERE).as_posix():digest(p) for p in sorted(HERE.rglob('*')) if p.is_file()
           and '__pycache__' not in p.parts and not p.name.startswith('.') and p.name not in ('manifest.json','offline.zip')}
    assert 'atlas.pdf' in ready
    store('manifest.json',ready)

if __name__=='__main__':
    import sys
    if '--freeze' in sys.argv:freeze()
    else:build()
