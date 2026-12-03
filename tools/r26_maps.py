"""Project the same features in both city views and publish separate evidence frames."""
import io
import json
import math
from html import escape
from urllib.parse import urlencode

from r22_maps import Viewport, bounds, padded, source_lines, label
from r25_plates import city_plates, frame_plate, load
from r26_data import RESEARCH

PAGE='luoyang-roads-water-r26.html'
FOLDER='roads-water-r26/'
GROUPS={'inner':'内城街道','outer':'外郭与里坊','text-roads':'文献道路','palace':'宫城门道','south':'洛南与桥梁','water':'河渠与水工','ponds':'池泉陂'}
def href(depth,**params):
    return '../'*depth+PAGE+'#'+escape(urlencode(params),quote=True)

def city_maps(d):
    rows=d['segments']
    plates=city_plates(rows)
    feats={f['id']:f for f in load('research/homepage-plan-r18/plan.json')['features']}
    city=padded(bounds(p for r in d['segments'].values() for p in r['world']),380)
    palace=padded(bounds(p for line in source_lines(feats['geo-palace-walls']) for p in line),140)
    camera=load('research/roads-water-r21/camera.json')['raw_projection_matrix']
    for mode in ('plan','aerial','palace'):
        view=Viewport(camera if mode=='aerial' else [[1,0,0],[0,-1,0]],palace if mode=='palace' else city,(38,86,1004,480))
        markers=[]
        for j in d['junctions'].values():
            positions=[(m['world'],m['name']) for m in j.get('pins',[])]
            if j.get('world'):positions.append((j['world'],j['name']))
            for world,name in positions:
                x,y=view.project(world)
                if not (38<=x<=1042 and 86<=y<=566):continue
                k=escape(j['id'],quote=True)
                markers.append(f'<a data-junction="{k}" href="{href(1,view=mode,junction=j["id"])}" tabindex="0"><title>{escape(name)}</title><circle cx="{x:.3f}" cy="{y:.3f}" r="5.0" fill="white" stroke="#87205c" stroke-width="1.7"/><circle cx="{x:.3f}" cy="{y:.3f}" r="1.5" fill="#87205c"/></a>')
        data=plates[mode+'.svg'].decode().replace('luoyang-roads-water-r25.html',PAGE)
        anchor='<g clip-path="url(#clip-'+mode+')">'
        assert anchor in data
        # Place markers after all ground lines but before the clipping group closes.
        # SVG includes nested reference groups. Find the end of the outer clipped group structurally.
        import re
        start=data.index(anchor)+len(anchor); depth=1
        for match in re.finditer(r'<g(?:\s[^>]*?)?>|</g>',data[start:]):
            depth+=-1 if match.group()=='</g>' else 1
            if not depth:
                idx=start+match.start();break
        assert depth==0
        data=(data[:idx]+''.join(markers)+data[idx:]).replace('本期候选：道路／水系','R25、R26 候选道路／水系')
        data=data.replace('线段保留原图断笔。独立图框的局部发现见「来源分图」，图面交叉的年代与接续须另核。','圈点为有读点的交会。点选线段可查相关对象；其他关系见交会索引，原图断口保留。')
        plates[mode+'.svg']=data.encode()
    return plates

def index_plates(d):
    out={}
    for group,name in GROUPS.items():
        items=[j for j in d['junctions'].values() if j['group']==group]
        if not items:continue
        height=110+len(items)*56
        body=[f'<svg xmlns="http://www.w3.org/2000/svg" width="1100" height="{height}" viewBox="0 0 1100 {height}" font-family="Noto Sans CJK SC,sans-serif"><title>{name}交会索引</title><rect width="1100" height="{height}" fill="#f7f8f2"/>',
            label(28,40,name+' · 道路与水系交会',27),label(28,70,'按证据关系排列。点击一行可查时期、资料页、原图与接续限制。',16)]
        for i,j in enumerate(items):
            y=98+56*i;k=escape(j['id'],quote=True)
            body.append(f'<a href="{href(1,view="index",junction=j["id"])}" data-junction="{k}" tabindex="0"><title>{escape(j["name"])}</title><rect x="16" y="{y-15}" width="1068" height="52" fill="{("#ffffff" if i%2==0 else "#edf2e9")}"/>')
            body.extend([label(28,y+5,' / '.join(j['record_ids'])[:54],14,'#415b54'),label(300,y+5,j['name'][:46],17,'#17392e'),label(300,y+27,str(j['status'])[:60],14,'#675c48'),'</a>'])
        body.append('</svg>');out['junctions-'+group+'.svg']=''.join(body).encode()
    return out

def render(d):
    plates={**city_maps(d),**index_plates(d)}
    for f in d['frames'].values():
        plates[f['file']]=frame_plate(f,d['segments']).replace(b'luoyang-roads-water-r25.html',PAGE.encode())
    compact={k:d[k] for k in ('records','segments','frames','junctions','counts','labels','reference_only')}
    compact['groups']=GROUPS
    compact['maps']={k:v.decode() for k,v in plates.items()}
    js=json.dumps(compact,ensure_ascii=False,separators=(',',':')).replace('<','\\u003c')
    src=(RESEARCH/'reader.html').read_text().replace('@@DATA@@',js)
    return src.encode(),plates

def atlas_pdf(plates,d):
    import cairosvg
    from pypdf import PdfReader,PdfWriter
    from pypdf.annotations import Link
    urls={f['file']:f['url'] for f in d['frames'].values()}
    writer=PdfWriter()
    for i,(k,b) in enumerate(plates.items()):
        writer.append(PdfReader(io.BytesIO(cairosvg.svg2pdf(bytestring=b))))
        # The title on each source page opens its publication.
        if urls.get(k):
            page=writer.pages[i];h=float(page.mediabox.height);w=float(page.mediabox.width)
            writer.add_annotation(i,Link(rect=(12,h-44,w-14,h-8),url=urls[k]))
    writer.compress_identical_objects(remove_identicals=True,remove_orphans=True)
    stream=io.BytesIO();writer.write(stream);return stream.getvalue()
