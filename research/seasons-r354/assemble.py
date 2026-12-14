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
    defs=[f'<image id="painting" x="0" y="0" width="1672" height="941" preserveAspectRatio="none" xlink:href="data:image/jpeg;base64,{encoded}"/>']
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
    for j,(x,y,name,_) in enumerate(d['points'],1):
        guides.append(f'<g transform="translate({x} {y})"><title>{name}</title><circle r="26"/><text y="10">{j}</text></g>')
    for j,(x,y) in enumerate(d.get('eaves',[]),1):
        guides.append(f'<g transform="translate({x} {y})"><path d="M-86 0H0"/><circle cx="-103" r="19"/><text x="-103" y="10">{j}</text></g>')
    svg=f'''<svg xmlns="http://www.w3.org/2000/svg" xmlns:xlink="http://www.w3.org/1999/xlink" xmlns:inkscape="http://www.inkscape.org/namespaces/inkscape" width="1672" height="941" viewBox="0 0 1672 941">
<title>R35.4　{d['title']}</title><desc>{escape(d['limit'])}</desc>
<defs>{''.join(defs)}</defs>
{''.join(art)}
<g id="reading" inkscape:groupmode="layer" inkscape:label="读图标记" fill="#234745" stroke="#fff7de" stroke-width="2" font-size="28" text-anchor="middle" style="display:none"><style>#reading text{{fill:white;stroke:none}}</style>{''.join(guides)}</g>
</svg>'''
    (HERE/'layers'/f"{d['id']}.svg").write_text(svg)
    d['layers']=items
    d['sha256']=digest(p)
    return ''.join(screen)


def make():
    import subprocess
    from PIL import Image
    refs=read('sources/weather.json')['records']+read('sources/flora.json')['records']
    assert len(refs)==len({r['id'] for r in refs})==59
    prior=json.loads((HERE.parent/'quarters-r353/scenes.json').read_text())['scenes']
    scenes=read('notes.json')
    names=['太极殿','阊阖门','永宁寺','铜驼街','洛阳大市','永桥','郊田']
    tabs=[];stills=[]
    for i,(d,r,name) in enumerate(zip(scenes,read('regions.json'),names,strict=True)):
        k=d['id']
        assert set(d['refs'])<={x['id'] for x in refs}
        d.update(image='art/'+k+'.jpg')
        if k!='field':
            assert prior[i]['id']==k
            d.update(prior='prior/'+k+'.jpg',plan=prior[i]['plan'],gaps=prior[i]['gaps'])
            assert digest(HERE/d['prior'])==prior[i]['sha256']
        d['dimensions']=list(Image.open(HERE/d['image']).size)
        if k=='03':
            d['eaves']=[[x,y] for x,y in zip((699,704,707,709,711,715,718,721,722),(557,492,434,379,326,275,229,183,131))]
        assemble(d,r)
        tabs.append(f'<a href="#{k}"><img src="{d["image"]}" alt=""><b>{name}</b></a>')
        stills.append(f'<a href="{d["image"]}"><img src="{d["image"]}" alt="{d["title"]}"></a>')
    data=dict(version='R35.4',site='seasons-r354.1',period=[516,528],season='合成初秋，旧历七月前后',frame=[1672,941],
        source_commit_r353='d88d57d84276493e029099811411daec95a3df7d',scenes=scenes[:6],field=scenes[6],records=refs)
    store('scenes.json',data)
    html=(HERE/'index.in.html').read_text().replace('@@tabs@@',''.join(tabs)).replace('@@stills@@',''.join(stills)).replace('@@data@@',json.dumps(data,ensure_ascii=False,separators=(',',':')).replace('<',r'\u003c'))
    (HERE/'index.html').write_text(html)
    docs=['weather','flora','ecology','city-review','farm-review']
    header='<!doctype html><html lang="zh-Hans"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>风雨、草木与农时 · 北魏洛阳</title><link rel="stylesheet" href="reader.css"></head><body class="doc"><nav class="bar"><a href="index.html">← 初秋城事</a>'
    header+=''.join(f'<a href="#{key}">{name}</a>' for key,name in zip(docs,['风雨','草木','农时','宫寺街巷','市郊水岸']))
    blocks=[]
    for name in docs:
        out=subprocess.check_output(['pandoc','--wrap=none','-f','gfm','-t','html5',str(HERE/'sources'/f'{name}.md')],text=True)
        out=out.replace('<table','<div class="table"><table').replace('</table>','</table></div>')
        for doc in docs:out=out.replace('href="'+doc+'.md"','href="#'+doc+'"')
        out=out.replace('href="flora.json"','href="sources/flora.json"')
        blocks.append(f'<section class="block" id="{name}">{out}</section>')
    (HERE/'study.html').write_text(header+'</nav>'+''.join(blocks)+'</body></html>')
    print('7 scenes / 42 visible regions / 59 evidence entries')

def freeze():
    assert (HERE / "atlas.pdf").is_file(), "Restore the atlas with tools/atlas_r354.py before freezing."
    roots={'layers','map','sources','art','prior'}
    files=[p for p in HERE.rglob('*') if p.is_file() and not any(a.startswith('.') or a=='__pycache__' for a in p.relative_to(HERE).parts) and (p.parent==HERE or p.relative_to(HERE).parts[0] in roots) and p.name not in ('manifest.json','offline.zip') and p.suffix in {'.md','.pdf','.json','.html','.svg','.jpg','.py','.js','.css'}]
    store('manifest.json',{p.relative_to(HERE).as_posix():digest(p) for p in sorted(files)})
    print('frozen',len(files))
if __name__=='__main__':
    import sys
    make()
    if '--freeze' in sys.argv:freeze()
