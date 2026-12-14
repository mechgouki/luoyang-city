"""Check the deposited edition's colour bands, vector layout, and links. From repository root."""
import json
import hashlib
import re
import itertools
import sys
from pathlib import Path
from PIL import Image
from xml.etree import ElementTree as ET
from pypdf import PdfReader

site = Path('_site/light-r356')
ledger = json.loads((site/'plates.json').read_bytes())
def bands(name,x0,x1,y0,y1,limit,green=0):
    p = site/name
    with Image.open(p) as im:
        pix = im.load()
        def tile(y):
            r,g,b = (sum(ch)/(x1-x0) for ch in zip(*(pix[x,y] for x in range(x0,x1))))
            return r-b < limit and g>green
        groups = []
        for k,it in itertools.groupby(range(y0,y1), key=tile):
            line = list(it)
            if k and len(line)>1:
                groups.append([line[0],line[-1]])
        return dict(source=name,sha256=hashlib.sha256(p.read_bytes()).hexdigest(),x=[x0,x1],y=[y0,y1],
                    red_less_blue_below=limit,green_above=green,bands=groups)

a = bands('master.jpg',7150,7172,4096,4350,22)
b = bands('dawn.jpg',738,765,384,555,62,75)
print(a['bands'],b['bands'],file=sys.stderr)
assert len(a['bands'])==len(b['bands'])==len(ledger['eaves'])==9
a['residual_px']=[round(z[1]-e[1],3) for z,e in zip(reversed(a['bands']),ledger['eaves'])]
assert max(abs(v) for v in a['residual_px'])<2
doc = PdfReader(site/'atlas.pdf')
assert len(doc.pages)==11
links = []
for page in doc.pages:
    for key in page.get('/Annots',[]):
        annot=key.get_object()
        uri=annot.get('/A',{}).get('/URI')
        if uri:
            if '/light-r356/' in uri:
                local,_,frag=uri.split('/light-r356/',1)[-1].partition('#')
                f=site/(local or 'index.html')
                assert f.is_file()
                if frag:
                    assert ('#'+frag+'"') in f.read_text() or ('id="'+frag+'"') in f.read_text(),uri
            links.append(uri)
geom=ET.parse(site/'geometry/control.svg')
counts={s:sum(s in n.attrib for n in geom.iter()) for s in ['data-gap','data-anchor','data-segment','data-wall']}
assert counts == {'data-gap':24,'data-anchor':28,'data-segment':89,'data-wall':36}
ids=[n.get('data-segment') for n in geom.iter() if n.get('data-segment')]
assert set(ledger['roads']).issubset(ids)
assert len(set(ledger['roads']))==62
print(json.dumps(dict(master=a,art=b,pdf_pages=len(doc.pages),pdf_links=links,vector_counts=counts,
                      road_strokes=len(ledger['roads']),gap_count=ledger['gaps']),indent=1,ensure_ascii=False))
