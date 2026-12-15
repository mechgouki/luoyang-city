from pathlib import Path
from playwright.sync_api import sync_playwright,expect
import json,hashlib,sys,urllib.parse,os
from html.parser import HTMLParser
root=Path('qa/unpack/R36').resolve()
def check_links(p):
 class Links(HTMLParser):
  def handle_starttag(self,tag,attrs):
   for k,v in attrs:
    if k not in ('src','href') or not v or v.startswith(('#','data:','https:','http:','mailto:')):continue
    assert (p.parent/urllib.parse.unquote(v.split('#')[0])).is_file(),(p.name,v[:104])
 Links().feed(p.read_text())
for p in root.rglob('*.html'):
 check_links(p)
with sync_playwright() as pw:
 b=pw.chromium.launch(args=['--no-sandbox'])
 data={}
 for d,w in [('desktop',1440),('mobile',390)]:
  ctx=b.new_context(offline=True,viewport={'width':w,'height':880},is_mobile=d=='mobile',has_touch=d=='mobile')
  p=ctx.new_page();q=p.locator
  p.set_default_timeout(15000)
  errors=[];bad=[]
  p.on('pageerror',lambda e:errors.append(str(e)))
  p.on('requestfailed',lambda r:bad.append([r.url.split('R36/')[-1][:95],r.failure]))
  p.goto((root/'index.html').as_uri())
  p.screenshot(path='qa/off-'+d+'.png',full_page=True)
  assert p.evaluate('document.documentElement.scrollWidth<=innerWidth+1')
  q('a[href="gates-r364/index.html#all"]').click()
  expect(q('.entry')).to_have_count(16)
  links=q('.entry div>a').evaluate_all('nodes=>nodes.map(n=>n.href)')
  audits=q('.entry>a').evaluate_all('nodes=>nodes.map(n=>n.href)')
  results=[]
  for i,href in enumerate(links,1):
   p.goto(href)
   if i<=5:
    expect(q('#stage')).to_have_attribute('data-ready','yes')
    expect(q('#stage')).to_have_attribute('data-view',href.split('#')[-1])
    expect(q('#status')).to_have_text('')
    q('button[data-mode=split]').click()
    expect(q('#divider')).to_be_visible()
   elif i==6:
    assert p.evaluate('document.images[0].naturalWidth===756')
   elif i<=9:
    expect(q('#eyebrow')).to_contain_text(f'{i:02d}')
    for n in range(2):
     q('[data-pair]').nth(n).click()
     p.evaluate("""Promise.all([...document.querySelectorAll('#tiles img')].map(img=>img.decode()))""")
     expect(q('#ink circle')).to_have_count(2)
     q('[data-mode=plan]').click()
     expect(q('#tiles img')).to_have_count(0)
     selected=q('[data-pair][aria-pressed=true] b').inner_text()
     with p.expect_download() as wait:q('#vector').click()
     assert wait.value.path().read_bytes()==(root/'gates-r364'/f'{i:02d}-{selected}.svg').read_bytes()
     q('[data-mode=layer]').click()
    q('#reset').click()
    expect(q('#ink circle')).to_have_count(4)
   else:
    expect(q('#frame')).to_have_attribute('data-key',href.split('#')[-1])
    expect(q('#frame')).to_have_attribute('data-ready','yes')
    q('button[data-mode=split]').click()
    expect(q('#frame')).to_have_attribute('data-display','split')
   results.append(href.split('/R36/')[-1])
  print(d,len(results),'targets',flush=True)
  for i,href in enumerate(audits,1):
   p.goto(href)
   expect(q('#finding-title')).to_contain_text(f'{i:02d}')
   expect(q('#stage')).to_have_attribute('data-ready','yes')
  for suffix in ['a','b','c','d']:
   p.goto((root/'places-r363/index.html').as_uri()+'#10'+suffix)
   expect(q('#frame')).to_have_attribute('data-key','10'+suffix)
   expect(q('#frame')).to_have_attribute('data-ready','yes')
  p.goto((root/'places-r363/layers.html').as_uri()+'#11')
  q('#none').click()
  expect(q('#places input:checked')).to_have_count(0)
  q('#all').click()
  expect(q('#places input:checked')).to_have_count(10)
  p.goto((root/'axis-r36/layers.html').as_uri())
  q('#without').click()
  assert not q('input[value=spire]').is_checked()
  q('#picture').click()
  assert q('input[value=spire]').is_checked()
  print(d,'layers',errors,bad[:3],flush=True)
  assert not errors and not [x for x in bad if x[1]!='net::ERR_ABORTED']
  data[d]={'findings':results,'old_frames':len(audits),'residences':['10a','10b','10c','10d'],'focused_SVG_exports':6,'city_on_off':True,'tower_on_off':True,'network':False,'errors':errors}
  ctx.close()
 Path('qa/offline-check.json').write_text(json.dumps(data,ensure_ascii=False,indent=2))
