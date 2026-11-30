"""Static, offline-readable segment dossiers and linked atlas views."""
from html import escape
from pathlib import Path

PAGE = 'luoyang-roads-water-r22.html'
FOLDER = 'roads-water-r22'


def esc(value):
    return escape(str(value), quote=True)


def text(value):
    if isinstance(value, dict):
        return ' · '.join(text(v) for v in value.values() if v is not None)
    if isinstance(value, (list, tuple)):
        return '；'.join(map(text, value))
    return '' if value is None else str(value)


def endpoint(v):
    if not isinstance(v, dict):
        return text(v) or '位置未定'
    if 'note' not in v:
        return text(v)
    pair = ', '.join(f'{x:.4f}' for x in v['raw'])
    return f"{v['id']} · {v['type']}（原图 {pair}）。{v['note']}"


def link(url, title):
    return f'<a href="{esc(url)}">{esc(title)}</a>'


def field(label, value):
    return f'<dt>{esc(label)}</dt><dd>{value}</dd>'


def source_links(record, data):
    source = data['sources'][record['source_id']]
    url = source.get('url')
    title = source['title']
    parts = [link(url, title) if url else esc(title), esc(source.get('locator', '')), esc(source.get('access', source.get('acquisition','')))]
    if record.get('locator') and record['locator'] != source.get('locator'):
        parts.append(esc(record['locator']))
    if record['source_id'] == 'SJZ16-25':
        parts.append(link('./'+FOLDER+'/sjz-juan16-leaf25.pdf','查看核读影叶'))
    return ' · '.join(x for x in parts if x)


def dossier(r, data):
    frame = data['frames'][r['frame_id']]
    frame_text = ' · '.join(esc(text(frame[k])) for k in ('name','unit','origin','scale','north','mapping','binding') if frame.get(k))
    grades = r['grades']
    evidence = ' / '.join(esc(text(grades.get(k,'详见来源记录'))) for k in ('source','location','period','connection'))
    parts = [field('来源页图', source_links(r, data)), field('原图框', f'<code>{esc(r["frame_id"])}</code> · {frame_text}'),
             field('使用时期', esc(r['period'])), field('起点',esc(endpoint(r['start']))), field('终点',esc(endpoint(r['end'])))]
    connections = []
    for c in r['connections']:
        target = c.get('target')
        other = esc(text(target))
        if target in data['_ids']:
            other = f'<a data-segment="{esc(target)}" href="#{esc(target)}">{other}</a>'
        refs = []
        for ref in c.get('source_refs', []):
            src = data['sources'].get(ref, {})
            if src.get('url'):
                refs.append(link(src['url'], src.get('title',ref)))
        connections.append(f'{other} · {esc(text(c.get("relation")))} · <b>{esc(text(c["status"]))}</b> {esc(text(c.get("evidence")))} ' + '、'.join(refs))
    parts.extend([field('连接对象与状态','<br>'.join(connections)),field('四项证据',evidence),
                  field('未定原因',esc(r['reason'])),field('补证目标',esc(r.get('next') or r['reason'])),
                  field('原记录','、'.join(esc(x) for x in r.get('record_ids',[])) or esc(r['source_id']))])
    if r.get('source_pointer'):
        parts.append(field('原路径',f'<code>{esc(r["source_pointer"])}</code> · {esc(r["feature_id"])}'))
    return '<div class="dossier"><dl>'+''.join(parts)+'</dl></div>'


def record_html(r, data):
    rid = esc(r['id'])
    mapped = 'true' if r.get('points') else 'false'
    label = '在平面定位' if r.get('points') else '在接口图定位'
    return (f'<details class="record" id="{rid}" data-mapped="{mapped}"><summary><code>{rid}</code> {esc(r["name"])}</summary>'
            + dossier(r,data) + f'<a class="locate" data-segment="{rid}" href="#{rid}">{label} ↗</a></details>')


def independent_plate(records):
    lines = [r for r in records if r['id'].startswith('G01-') and r.get('raw_points')]
    if not lines:
        return ''
    points = [p for r in lines for p in r['raw_points']]
    x0,y0 = [min(p[i] for p in points)-15 for i in (0,1)]
    x1,y1 = [max(p[i] for p in points)+15 for i in (0,1)]
    paths=[]
    colors = ['#8e5735','#4e4548','#28797d','#558b97']
    for r,color in zip(lines,colors):
        coords=' '.join(f'{x},{y}' for x,y in r['raw_points'])
        paths.append(f'<a data-segment="{esc(r["id"])}" href="#{esc(r["id"])}"><title>{esc(r["name"])}</title><polyline points="{coords}" fill="none" stroke="{color}" stroke-width="3"/></a>')
    legend=' · '.join(f'<a data-segment="{esc(r["id"])}" href="#{esc(r["id"])}">{esc(r["name"])}</a>' for r in lines)
    return f'<div class="frameplate"><h3>城南独立图框</h3><p>钱国祥复原图的四条图示，保留原图的相对位置。桥符两端与岸线各自登记。</p><svg aria-label="城南原图像素摘绘" viewBox="{x0} {y0} {x1-x0} {y1-y0}">{"".join(paths)}</svg><p>{legend}</p></div>'


def gate_plate(members):
    parts=[]
    for r in members:
        points=r.get('raw_points')
        if not points:
            continue
        if r['geometry_type']=='MultiPoint':
            glyph=''.join(f'<circle cx="{x}" cy="{y}" r="8" fill="#fffdf3" stroke="#976643" stroke-width="3"/>' for x,y in points)
        else:
            coords=' '.join(f'{x},{y}' for x,y in points)
            glyph=f'<polyline points="{coords}" fill="none" stroke="#326757" stroke-width="5"/>'
        parts.append(f'<a href="#{r["id"]}" data-segment="{r["id"]}"><title>{esc(r["name"])}</title>{glyph}</a>')
    return '<div class="frameplate"><h3>外郭御道 · 原图读点与截绘段</h3><p>朱岩石重刊钱国祥复原图，图6原框 1145 × 951 像素。空心圆只标两端读点，绿线为原图摘绘，现场末测点待核。</p><svg viewBox="0 0 1145 951" aria-label="外郭御道独立框摘绘">' + ''.join(parts)+'</svg></div>'


def relation_groups(data):
    groups = []
    for gap in data['gaps']:
        members = [r for r in data['segments'] if gap['id'] in r['gaps'] and not r.get('points')]
        rows = []
        for r in members:
            c = r['connections'][0]
            rows.append(f'<a class="relrow" data-segment="{esc(r["id"])}" href="#{esc(r["id"])}"><code>{esc(r["id"])}</code> <b>{esc(r["name"])}</b><small>{esc(endpoint(r["start"]))} <span class="joint">〔{esc(text(c["relation"]))}〕</span> {esc(endpoint(r["end"]))}</small>{esc(text(c["status"]))}</a>')
        groups.append(f'<section class="relgroup" id="group-{gap["id"]}"><h3>{gap["id"]}　{esc(gap["title"])}</h3><p>{esc(gap["next_step"])}</p>'
                      + (independent_plate(members) if gap['id']=='G01' else gate_plate(members) if gap['id']=='G03' else '') + ''.join(rows)+'</section>')
    return ''.join(groups)


def reader(root, data, maps):
    data['_ids'] = {r['id'] for r in data['segments']}
    rows = ''.join(record_html(r,data) for r in data['segments'])
    groups = relation_groups(data)
    del data['_ids']
    gapnav = ''.join(f'<a data-gap="{g["id"]}" href="#group-{g["id"]}">{g["id"]} {esc(g["title"].split("—")[0])}</a>' for g in data['gaps'])
    panels = ''.join(f'<section data-panel="{key}" aria-label="{title}"><div class="mapframe">{maps[key]}</div></section>' for key,title in [('plan','平面连接图'),('axon','研究鸟瞰')])
    downloads = [('plan.svg','平面 SVG'),('axon.svg','鸟瞰 SVG'),('atlas.pdf','两页图册 PDF'),('segments.csv','逐段依据 CSV'),('atlas.json','完整数据 JSON'),('offline.zip','离线图表 ZIP'),('manifest.json','文件校验清单')]
    dl = ''.join(f'<a href="./{FOLDER}/{name}" download>{title} ↓</a>' for name,title in downloads)
    index = ''.join(f'<li><code>{esc(k)}</code>　{link(s["url"],s["title"]) if s.get("url") else esc(s["title"])}　{esc(s.get("locator",""))}</li>' for k,s in data['sources'].items())
    css = (root/'web/roads-water-r22.css').read_text()
    js = (root/'web/roads-water-r22.js').read_text()
    return f'''<!doctype html><html lang="zh-CN"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>道路—水系连接图｜北魏洛阳</title><style>{css}</style></head><body>
<header><nav><a href="./index.html">← 盛时洛阳</a><span>洛阳文献地图　/　R22.1</span></nav><p class="over">北魏 · 公元 516—528 年</p><h1>道路—水系连接图</h1><p class="intro">从一笔路迹读到原图，从一处接口查到文献。全城与永宁寺采用同一套线段；城南桥头、城东渠池和外郭御道另列可核关系。</p></header><main>
<div id="atlas" class="viewbar"><nav class="tabs" aria-label="切换图面"><a data-view="plan" href="#v=plan">平面连接图</a><a data-view="axon" href="#v=axon">研究鸟瞰</a><a data-view="relations" href="#v=relations">分区接口图</a></nav><div class="actions"><button id="zoom" aria-pressed="false">放大图面</button><a href="#register">逐段依据表 ↓</a></div></div>
{panels}<section data-panel="relations"><h2>分区接口与独立图框</h2><p>行内顺序用于对读两端。关系类型和证据状态逐条注明，只有文献或报告明确记载时才判定方向。</p><nav class="gaps">{gapnav}</nav>{groups}</section>
<div class="readout" aria-live="polite"></div><p class="hint">点选线段或接口可展开依据；在依据表点“定位”可返回对应图面。四项证据依次为来源、线位、年代、连接。</p>
<h2 id="register">逐段依据表</h2><label>检索编号、地名或出处　<input id="filter" type="search" placeholder="例如 R01、宣阳门、图二"></label> <span id="matches">{len(data['segments'])} 条</span><div class="register">{rows}</div>
<details class="sources"><summary>来源与原图框索引</summary><ul>{index}</ul><p>图框的图幅、原点、坐标变换、来源文件校验值及本轮取得状态详见完整数据。</p></details>
<h2>下载与版本差异</h2><div class="downloads">{dl}</div><p>{esc(data["changes"])}</p><p class="endnote">研究 R22 · 实现 roads-water-r22.1 · 来源提交 <code>{esc(data["source_commit"])}</code>。2022 年渠系报告延期。</p></main><script>{js}</script></body></html>'''
