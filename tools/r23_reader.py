"""Render the R23 completion ledger and original-source readings as a static page."""

from html import escape
from urllib.parse import quote


ATLAS = './luoyang-roads-water-r22.html'
FOLDER = './roads-water-r23/'


def esc(value):
    return escape(str(value or ''), quote=True)


def link(href, label):
    return f'<a href="{esc(href)}">{esc(label)}</a>'


def atlas_link(segment_id):
    view = 'plan' if '-P' in segment_id and not segment_id.startswith('G') else 'relations'
    return link(f'{ATLAS}#v={view}&s={quote(segment_id)}', segment_id)


def ledger_entry(row):
    domain = '道路' if row['domain'] == 'road' else '水系'
    sid = esc(row['id'])
    href = row.get('source_href')
    links = [link('#row-' + row['id'], '本条链接')]
    if href:
        links.append(link(href, '查看来源记录 ↗'))
    source = '<p class="source">' + '　·　'.join(links) + '</p>'
    return f'''<details id="row-{sid}" class="record" data-domain="{esc(row['domain'])}" data-group="{esc(row['group'])}">
<summary><code>{sid}</code><span class="record-name">{esc(row['name'])}</span><span class="record-kind">{domain} · {esc(row['group'])}</span></summary>
<div class="detail"><dl><dt>当前进度</dt><dd>{esc(row['stage'])}</dd><dt>适用时期</dt><dd>{esc(row['period'])}</dd><dt>依据与待补</dt><dd>{esc(row['why'])}</dd></dl>{source}</div>
</details>'''


def source_readings(studies):
    groups = {}
    for entry in studies:
        groups.setdefault(entry['gap'], []).append(entry)
    result = []
    for gap, entries in groups.items():
        readings = []
        for entry in entries:
            source = link(entry['url'], entry['source']) if entry.get('url') else esc(entry['source'])
            locator = esc(entry.get('locator'))
            segment_links = ' · '.join(atlas_link(s) for s in dict.fromkeys(entry['record_ids']))
            related = f'<p class="related">连接图记录　{segment_links}</p>' if segment_links else ''
            readings.append(f'''<article class="reading"><h4>{esc(entry['title'])}</h4>
<p>{esc(entry['finding'])}</p><p class="limit"><strong>范围与未定处</strong> {esc(entry['limit'])}</p>
<p class="citation">{source}　{locator}</p>{related}</article>''')
        result.append(f'<section class="gap" id="{esc(gap)}" aria-labelledby="title-{esc(gap)}"><h3 id="title-{esc(gap)}">{esc(gap)}</h3><div>{"".join(readings)}</div></section>')
    return ''.join(result)


def render(data, plate_html=''):
    """Build one portable page. plate_html is trusted, already-rendered markup."""
    counts = data['counts']
    rows = data['ledger']
    row_html = '\n'.join(ledger_entry(row) for row in rows)
    groups = dict.fromkeys(row['group'] for row in rows)
    group_options = ''.join(f'<option value="{esc(group)}">{esc(group)}</option>' for group in groups)
    study_nav = ''.join(link('#' + gap, gap) for gap in dict.fromkeys(x['gap'] for x in data['studies']))
    plate = f'''<section id="local-map" aria-labelledby="plate-title"><div class="section-head"><h2 id="plate-title">原图局部</h2>
{link(FOLDER + 'local-map.svg', '打开矢量图 ↗')}</div><div class="plate">{plate_html}</div></section>''' if plate_html else ''
    return f'''<!doctype html>
<html lang="zh-CN"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>道路与水系复原进度 R23｜盛时洛阳</title><style>{STYLE}</style></head>
<body><a class="skip" href="#ledger">跳到逐项清单</a><header class="mast"><div class="mast-inner">
<a href="./index.html">← 盛时洛阳</a><a href="{ATLAS}">道路—水系连接图 ↗</a></div></header>
<main><div class="intro"><p class="period">北魏洛阳　·　公元 516—528 年　／　R23</p>
<h1>道路与水系复原进度</h1><p class="lead">从已登记的路迹、沟渠与池陂，查到各项的绘图进度和仍缺的依据。</p></div>
<nav class="contents" aria-label="本页目录"><a href="#progress">复原进度</a><a href="#sources">原件核读</a>{'<a href="#local-map">原图局部</a>' if plate_html else ''}<a href="#ledger">逐项清单</a></nav>
<section id="progress" aria-label="复原进度" class="metrics">
<article class="metric roads"><h2>道路</h2><p class="measure"><b>{counts['road_unmapped']}</b> 项尚缺全城图框线位</p>
<p>总录有 {counts['road_total']} 项道路证据，其中 {counts['road_common']} 项已能在共同图框绘出原图路迹。其中道路四类合计 65 项，57 项待接入。另有 14 项门道和 5 项桥及桥头待接入。跨期及同路异名仍须逐项核对。</p></article>
<article class="metric water"><h2>水系</h2><p class="measure"><b>{counts['water_target']}</b> 项待复原盛时线位或边界</p>
<p>含河渠壕等 {counts['water_courses']} 项、池泉陂组 {counts['water_ponds']} 项及水工 {counts['water_works']} 项。另列 {counts['water_references']} 项现代或前代参照。</p></article></section>
<p class="count-note">全城图框线位、原图里的局部路迹、文献记载的连接，分别记录。R22 连接图的 83 条按图上笔段和接口拆分，无法从这里的总录数直接相减。</p>
<section id="sources"><div class="section-head"><h2>原件核读</h2><nav class="gap-nav" aria-label="按研究区跳转">{study_nav}</nav></div>
{source_readings(data['studies'])}</section>{plate}
<aside class="count-note"><strong>仍待取得的图件</strong>　城南目标期河岸与探沟总图、2011 年城东勘察简报第 20—25 页、1993 年外郭勘查第 602—608 页原始附图。宫西暗渠、永宁寺沟口、华林园池群与坊内道路的跨区连接仍待核，见<a href="./luoyang-roads-water-r22.html#v=relations">七区接口图</a>。2022 年渠系报告继续延期。</aside>
<section id="ledger"><div class="section-head"><h2>逐项清单</h2><div class="downloads"><a download href="{FOLDER}ledger.csv">清单 CSV ↓</a><a download href="{FOLDER}study.json">完整数据 JSON ↓</a></div></div>
<p>点开编号查看时期、当前进度、缺证原因及原记录。记录编号可直接分享。</p>
<form id="filters" class="filters" hidden role="search"><label>检索记录<input id="query" type="search" placeholder="编号、地名或关键词"></label>
<label>对象<select id="domain"><option value="">全部对象</option><option value="road">道路</option><option value="water">水系</option></select></label>
<label>类别<select id="group"><option value="">全部类别</option>{group_options}</select></label><button type="reset">清除筛选</button></form>
<p class="results" id="results" role="status" aria-live="polite">共 {len(rows)} 项</p>
<div id="records">{row_html}</div><p id="empty" hidden>没有符合条件的记录。可更换关键词或清除筛选。</p></section>
</main><footer><span>盛时洛阳　／　道路与水系研究 R23</span><span>来源提交 <code>{esc(data['source_commit'])}</code></span></footer>
<script>{SCRIPT}</script></body></html>'''


STYLE = """
:root{color-scheme:light;--ink:#203d38;--muted:#51645e;--rule:#c9c9bb;--paper:#faf8ef;--water:#306571;--earth:#885232;font-family:"Noto Sans CJK SC","PingFang SC","Microsoft YaHei",sans-serif;color:var(--ink);background:var(--paper)}
*{box-sizing:border-box}body{margin:0;line-height:1.7}.skip{position:absolute;left:-100vw;top:0;background:#fff;padding:.5rem}.skip:focus{left:.5rem}a{color:#245951;text-decoration-thickness:1px;text-underline-offset:.2em}a:hover{color:#873f25}:focus-visible{outline:3px solid #996429;outline-offset:3px}[hidden]{display:none!important}.mast{border-bottom:1px solid var(--rule)}.mast-inner,main,footer{max-width:1100px;margin:auto;padding-inline:clamp(18px,4vw,56px)}.mast-inner,footer{display:flex;justify-content:space-between;gap:1rem;flex-wrap:wrap;align-items:center}.mast-inner{min-height:56px;font-size:.9rem}.intro{padding:clamp(2rem,6vw,4.3rem) 0 1.3rem}.period,.record-kind,.citation,.related,.results,.count-note,footer{color:var(--muted)}.period{margin:0 0 .5rem;font-size:.84rem;letter-spacing:.055em}h1,h2,h3,h4,p{margin:0}h1,h2,h4{font-family:"Noto Serif CJK SC","Songti SC","STSong",serif}h1{font-size:clamp(2rem,5vw,3.6rem);line-height:1.2;letter-spacing:.01em}.lead{margin-top:.8rem;font-size:1.05rem}.contents,.downloads,.gap-nav{display:flex;gap:.55rem 1.15rem;flex-wrap:wrap}.contents{padding:.7rem 0;border-top:1px solid var(--rule);border-bottom:1px solid var(--rule);margin-bottom:1.6rem}.metrics{display:grid;grid-template-columns:1fr 1fr;gap:clamp(.7rem,3vw,2rem)}.metric{border-top:3px solid var(--earth);padding:1rem 1.25rem;background:#eee9dc}.metric.water{border-color:var(--water);background:#e7eeea}.metric h2{font-size:1.14rem}.measure{display:flex;align-items:baseline;gap:.6rem;flex-wrap:wrap;font-weight:650}.measure b{font:600 clamp(2.5rem,6vw,4.4rem)/1.16 Georgia,serif;color:var(--earth);font-variant-numeric:tabular-nums}.water .measure b{color:var(--water)}.metric p+p{margin-top:.5rem}.count-note,.citation,.related,.results,.downloads,.gap-nav{font-size:.88rem}.count-note{margin-top:1rem;max-width:88ch}.section-head{display:flex;align-items:baseline;justify-content:space-between;gap:.7rem 1rem;flex-wrap:wrap;border-bottom:2px solid var(--ink);padding-bottom:.55rem;margin-bottom:.8rem}h2{font-size:clamp(1.45rem,3vw,2.05rem)}main>section:not(.metrics){margin-top:clamp(2.2rem,5vw,3.8rem)}.gap{display:grid;grid-template-columns:6rem minmax(0,1fr);border-bottom:1px solid var(--rule);padding:1.25rem 0;gap:1rem}.gap h3,code{font-family:ui-monospace,"SFMono-Regular",Consolas,monospace}.gap h3{font-size:1rem;letter-spacing:.04em}.reading+.reading{margin-top:1.3rem;border-top:1px dotted var(--rule);padding-top:1rem}.reading h4{font-size:1.18rem;margin-bottom:.25rem}.reading p+p{margin-top:.45rem}.limit strong{font-size:.88rem;color:var(--earth)}.reading,.detail,.plate{overflow-wrap:anywhere}.plate{border:1px solid var(--rule);padding:clamp(.5rem,2vw,1.2rem)}.plate figure{margin:0}.plate svg,.plate img{display:block;max-width:100%;height:auto}.filters{display:flex;align-items:end;gap:.6rem 1rem;flex-wrap:wrap;margin:1rem 0}.filters label{display:grid;gap:.22rem;font-size:.85rem}.filters label:first-child{flex:1 1 16rem}.filters button,.filters select,.filters input{font:inherit;color:var(--ink);border:1px solid #8e9a91;border-radius:3px;background:#fffef9;min-height:2.6rem;padding:.3rem .55rem}.filters button{cursor:pointer}.results{margin:.65rem 0 .35rem}.record{border-top:1px solid var(--rule);scroll-margin-top:1.2rem}.record:last-child{border-bottom:1px solid var(--rule)}.record summary{display:grid;grid-template-columns:6.5rem minmax(0,1fr) auto;align-items:baseline;column-gap:.45rem;position:relative;padding:.7rem 0 .7rem 1.4rem;cursor:pointer;list-style:none}.record summary::-webkit-details-marker{display:none}.record summary:before{content:"＋";position:absolute;left:0;top:.75rem;font:1rem sans-serif}.record[open] summary:before{content:"－"}.record code{font-size:.9rem;overflow-wrap:anywhere}.record-name{font-weight:650}.record-kind{font-size:.82rem;text-align:right}.record[open]{background:#f0efe4}.record:target{outline:2px solid #728c7c;outline-offset:1px}.detail{padding:0 1rem 1rem 1.4rem}.detail dl{display:grid;grid-template-columns:6em 1fr;gap:.3rem .6rem;margin:.25rem 0}.detail dt{color:var(--muted)}.detail dd{margin:0}.source{margin-top:.55rem}.gap:target h3{color:var(--earth)}footer{margin-top:3rem;padding-block:1.2rem;border-top:1px solid var(--rule);font-size:.8rem}footer code{overflow-wrap:anywhere}
@media(max-width:680px){.metrics{grid-template-columns:1fr}.gap{grid-template-columns:minmax(0,1fr);gap:.25rem}.record summary{grid-template-columns:4.5rem minmax(0,1fr)}.record-kind{grid-column:2;text-align:left}.record code{font-size:.81rem}.detail dl{grid-template-columns:minmax(0,1fr);gap:.15rem}.detail dd+dt{margin-top:.35rem}.filters label:first-child{flex-basis:100%}.filters label{min-width:0;max-width:100%}.filters select{max-width:100%}.mast-inner{gap:.5rem}}
"""


SCRIPT = """
(() => {
  const form = document.getElementById('filters');
  const query = document.getElementById('query');
  const domain = document.getElementById('domain');
  const group = document.getElementById('group');
  const results = document.getElementById('results');
  const records = Array.from(document.querySelectorAll('#records .record'));
  const text = records.map(row => row.textContent.toLowerCase());
  function filter() {
    const term = query.value.trim().toLowerCase();
    let count = 0;
    records.forEach((row, i) => {
      row.hidden = Boolean((domain.value && row.dataset.domain !== domain.value)
        || (group.value && row.dataset.group !== group.value) || !text[i].includes(term));
      if (!row.hidden) count++;
    });
    results.textContent = '显示 ' + count + ' / ' + records.length + ' 项';
    document.getElementById('empty').hidden = count !== 0;
  }
  function reveal() {
    if (!location.hash.startsWith('#row-')) return;
    const row = document.getElementById(location.hash.slice(1));
    if (!row || !row.classList.contains('record')) return;
    if (row.hidden) form.reset();
    row.hidden = false;
    row.open = true;
    row.scrollIntoView({block: 'start'});
  }
  form.hidden = false;
  form.addEventListener('input', filter);
  form.addEventListener('change', filter);
  form.addEventListener('submit', event => event.preventDefault());
  form.addEventListener('reset', () => setTimeout(filter, 0));
  window.addEventListener('hashchange', reveal);
  reveal();
})();
"""
