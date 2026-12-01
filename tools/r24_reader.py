"""Generate the portable, searchable Chinese evidence atlas; no runtime API required."""
from html import escape
from pathlib import Path

WEB = Path(__file__).resolve().parents[1] / 'web'
BASE = 'https://mechgouki.github.io/luoyang-city/'


def plain(value):
    if isinstance(value, list):
        return '、'.join(plain(v) for v in value)
    if isinstance(value, dict):
        return '；'.join(plain(v) for v in value.values() if v is not None)
    return str(value) if value is not None else ''


def h(value):
    return escape(plain(value),quote=True)


def link(url, label):
    if not isinstance(url,str) or not url.startswith(('https://','http://','#','./')):
        return h(label)
    return f'<a href="{h(url)}">{h(label)}</a>'


def fields(pairs):
    return '<dl class="meta">'+''.join(f'<dt>{h(k)}</dt><dd>{h(v)}</dd>' for k,v in pairs if v)+'</dl>'


def local_plate(geo):
    if not geo or not isinstance(geo,dict):
        return ''
    paths = [p if isinstance(p,dict) else {'id':str(i+1),'name':geo.get('endpoints') or '图示河段','points':p} for i,p in enumerate(geo.get('paths',[]))]
    paths = [p for p in paths if p.get('points')]
    if not paths and geo.get('label_window_xyxy_px'):
        x,y,u,v = geo['label_window_xyxy_px']
        paths = [{'id':'题签','name':'原图文字范围','points':[(x,y),(u,y),(u,v),(x,v),(x,y)]}]
    if not paths:
        return ''
    palette=['#235e69','#9b4c2e','#685c87','#496d37','#ae6d21','#585455']
    coords = [pt for p in paths for pt in p['points']]
    lo=[min(p[i] for p in coords) for i in (0,1)]
    hi=[max(p[i] for p in coords) for i in (0,1)]
    w,ht=[max(1,b-a) for a,b in zip(lo,hi)]
    pad=max(w,ht)*.065 + .12
    svg=[f'<svg role="img" aria-label="独立图框局部描迹" height="230" viewBox="{lo[0]-pad} {lo[1]-pad} {w+2*pad} {ht+2*pad}">']
    legend=[]
    for i,p in enumerate(paths):
        colour=palette[i%len(palette)]
        name=p.get('name') or p['id']
        pts=' '.join(f'{x},{y}' for x,y in p['points'])
        dash='stroke-dasharray="5 4"' if p.get('style')=='dashed' else ''
        if len(p['points'])==1:
            x,y=p['points'][0]
            svg.append(f'<circle cx="{x}" cy="{y}" r="{max(w,ht)*.012}" fill="{colour}"><title>{h(name)}</title></circle>')
        else:
            svg.append(f'<polyline fill="none" vector-effect="non-scaling-stroke" stroke-width="3" stroke="{colour}" {dash} points="{pts}"><title>{h(name)}</title></polyline>')
        legend.append(f'<li><b style="color:{colour}">━</b> {h(name)} <small>{h(p.get("id"))}</small></li>')
    svg.append('</svg>')
    return '<figure class="local-plate">'+''.join(svg)+'<figcaption>'+h(geo.get('locator') or geo['frame'])+'<ol>'+''.join(legend)+'</ol>'+h(geo.get('note') or geo.get('limits'))+' '+link(geo.get('image_url') or geo.get('source_url'),'回查图源')+'</figcaption></figure>'


def finding(f):
    return (f'<section class="find"><h4>{h(f["title"])}</h4><p>{h(f["conclusion"])}</p>'+
            fields([('时相',f.get('period')),('限度',f['limits'])])+link(f.get('source_url'),f.get('locator') or '来源')+
            local_plate(f.get('geometry'))+'</section>')


def entry(r,related,lines,domain,landmarks):
    base=BASE+('luoyang-all-roads.html#' if domain=='road' else 'luoyang-water-atlas.html#')+r['id']
    edges=[]
    for e in r['relations']:
        edges.append(f'<div class="edge"><span>{h(e["from"])}</span><em>{h(e["kind"])}</em><span>{h(e["to"])}</span></div><p class="note">{h(e["basis"])} '+h(e.get('period'))+' '+h(e.get('limit'))+' '+link(e.get('source_url'), e.get('locator') or ('出处' if e.get('source_url') else ''))+'</p>')
    route=' '.join(link('#seg-'+s['id'],s['name']) for s in lines)
    return (f'<details class="entry" id="{h(r["id"])}" data-domain="{domain}"><summary>{h(r["id"])}　{h(r["name"])}</summary>'+
            fields([('可定地段',r.get('segment')),('起点',r.get('start')),('终点',r.get('end')),('时期',r['period']),('路侧地标',[m['name']+'（'+m['note']+'）' for m in landmarks]),('待核',r['limits'])])+
            ('<p>全城对读　'+route+'</p>' if route else '')+''.join(edges)+
            local_plate(r.get('geometry'))+''.join(local_plate(g) for g in (r.get('supplementary_geometry',[])+r.get('additional_geometries',[])))+
            ''.join(finding(f) for f in related)+'<p>'+link(r.get('source_url'),r.get('source') or '来源')+'　'+link(base,'旧编号出处')+'</p></details>')


def render(data, plates, gallery):
    rows=data['records']; ids={r['id'] for r in rows}; reg=data['regional']; segs=reg['segments']+data['southern_model']['segments']
    groups=data['scope']; findings=data['findings']
    item_tables=[]
    for r in rows:
        rid=r['id']; domain='water' if rid.startswith('W') else 'road'
        item_tables.append(entry(r,[f for f in findings if rid in f['record_ids']],
                                 [s for s in segs if rid in s['record_ids']],domain,[m for m in reg['textual_landmarks'] if m['record_id']==rid]))
    line_index=[]
    for s in segs:
        refs='　'.join(link('#'+i,i) if i in ids else link(BASE+'luoyang-all-roads.html#'+i,i) for i in s['record_ids'])
        line_index.append(f'<details id="seg-{h(s["id"])}"><summary>{h(s["id"])}　{h(s["name"])}</summary>'+
                          fields([('图示起点',s.get('start')),('图示终点',s.get('end')),('说明',s.get('role')),('时相',s.get('period')),('判读',s.get('limit') or s.get('limits'))])+
                          '<p>'+refs+'　'+link(data['southern_model']['source']['pdf_url'] if s['id'].startswith('SLW') else reg['source']['url'],'出处原图')+'</p></details>')
    return ('''<!DOCTYPE html><html lang="zh-CN"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>北魏洛阳 · 全城道路与水系研究图</title><style>'''+
      (WEB/'roads-water-r24.css').read_text()+'''</style><main><header><nav><a href="./index.html">盛时洛阳首页</a><a href="./luoyang-roads-water-r22.html">原图逐笔依据</a><a href="./luoyang-roads-water-r23.html">上版清单</a><a href="#records">道路与水系逐项查阅</a></nav><h1>洛阳的道路与水系</h1><p>从外郭御道到宫门铺砖路，从阳渠到园池。以公元 516—528 年为目标，将发表的全城复原图、局部考古图及文献所记地段放在一起对读。</p></header>
      <h2>全城走向</h2><div class="toolbar"><button type="button" id="plan" aria-pressed="true">平面</button><button type="button" id="aerial" aria-pressed="false">研究鸟瞰</button><label><input id="south-toggle" type="checkbox" checked> 洛水、伊水候选走向</label><a href="#segments">逐段起讫与来源</a></div>
      <figure><div id="maps"><div id="plan-map">'''+plates['plan'].decode()+'''</div><div id="aerial-map" hidden>'''+plates['aerial'].decode()+'''</div></div><figcaption>两图共用相同折点。点选虚线可查起讫与来源。手机上可横向查看大图。</figcaption></figure>'''+
      '<p><strong>22 段道路、21 段水系</strong>进入两张全城对读图。原缺线位的道路中有 16 项首次可在这一层查看候选走向；13 项河渠壕沟均可找到全城或独立资料图中的对照线。每项的全程、两端及同期使用情况仍须分别核查。</p><p>'+h(groups)+'</p><p>全城比对选用内城五座门符拟合，三座门符留出检验。留出图符的均方根差为 '+h(reg['fit']['holdout_rms_m'])+' 米。此数只描述两幅图在内城的吻合程度，外郭与洛南另有外推误差。</p><p>'+link(reg['source']['url'],'李诗琪《北魏洛阳城空间研究》印页51图11、PDF第58页')+'　'+link('./roads-water-r24/regional.json','原图读点、配准方法与逐点残差')+'</p>'+
      '<p>洛水、伊水取自另一幅研究图，另用四座门名旁的城墙位置对位。三座留出门的图面均方根差达 540 米；南部河道只供比较走向，不能据此定位永桥或判定古岸。　'+link(data['southern_model']['source']['pdf_url'],'Sun 与 Liu，2025，图4')+'　'+link('./roads-water-r24/southern-model.json','南部河道配准与折点')+'</p>'+
      '<details id="segments"><summary>全城图的 '+str(len(segs))+' 段读图记录</summary>'+''.join(line_index)+'</details>'+
      '<h2>鸿池陂的两处渠口</h2><p>2011 年勘察附图的正式转载显示，西段阳渠从陂的西北方向入陂，北缘另有两处自然沟口。东段渠西口前横过一条岸线，图上保留这一阻隔。南部陂岸已受洛水改道破坏，现有资料不足以闭合池界或认定盛时全线通航。　'+link('#W30','查看 W30 原图描迹、年代与出处')+'</p>'+
      '<h2>局部图与各家复原</h2><p>每幅只叠合同一原图中的笔迹。选择图名可对看道路、渠线和设施在该图中的位置。</p>'+''.join('<details><summary>'+h(g['title'])+' · '+str(g['count'])+' 笔</summary><figure>'+g['svg'].decode()+'<figcaption>'+link(g['source_url'],'查阅发表原图')+'</figcaption></figure></details>' for g in gallery)+
      '''<section id="records"><h2>逐项查阅</h2><p>76 项道路、31 项水系。展开条目可见地段、分期、连接与局部图。13 项河渠已计入水系，六条坊街与未分条的坊间路集合分别著录。</p><div class="toolbar"><label>查找 <input id="query" type="search" placeholder="地名、编号或出处"></label><label>范围 <select id="domain"><option value="">全部</option><option value="road">道路</option><option value="water">水系</option></select></label><span id="total" aria-live="polite"></span></div>'''+''.join(item_tables)+'</section>'+
      '<details><summary>另列的跨期与已上图对照</summary>'+''.join(finding(f) for f in findings if not set(f['record_ids'])&ids)+'</details>'+
      '''<h2>下载研究成果</h2><nav class="download"><a download href="./roads-water-r24/atlas.zip">离线图集与全部数据</a><a download href="./roads-water-r24/atlas.pdf">平面、鸟瞰与局部图 PDF</a><a download href="./roads-water-r24/records.csv">逐项明细 CSV</a><a download href="./roads-water-r24/relations.csv">关系表 CSV</a><a download href="./roads-water-r24/study.json">完整数据 JSON</a></nav></main><script>'''+(WEB/'roads-water-r24.js').read_text()+'</script></html>').encode()
