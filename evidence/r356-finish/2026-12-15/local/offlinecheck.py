import json,hashlib,sys
from pathlib import Path
from zipfile import ZipFile
from playwright.sync_api import sync_playwright,expect
src=Path(sys.argv[1] if len(sys.argv)>1 else "city/_site/light-r356/offline.zip")
target=Path('offlinecheck').resolve()
target.mkdir(exist_ok=True)
with ZipFile(src) as f:
 assert f.testzip() is None and all(not (p.startswith("/") or '..' in p.split('/')) for p in f.namelist())
 f.extractall(target)
 index=json.loads((target/'manifest.json').read_text())
 for key in f.namelist():
  if key!='manifest.json':
   assert index[key]==hashlib.sha256((target/key).read_bytes()).hexdigest()
log={"archive":hashlib.sha256(src.read_bytes()).hexdigest(),"members":len(f.namelist()),"devices":{}}
with sync_playwright() as pw:
 b=pw.chromium.launch(args=['--disable-dev-shm-usage','--no-sandbox'])
 for name,w,h in [('desktop',1440,960),('mobile',390,844)]:
  with b.new_context(viewport=dict(width=w,height=h),has_touch=(name=='mobile'),is_mobile=(name=='mobile'),offline=True,reduced_motion='reduce') as c:
   p=c.new_page()
   errors=[];online=[]
   p.on("pageerror",lambda e:errors.append(str(e)))
   p.on("request",lambda r: online.append(r.url.split('?')[0]) if r.url.startswith('http') else None)
   p.goto((target/'index.html').as_uri()+'#tower')
   q=p.locator
   expect(q("#stage")).to_have_attribute("data-ready","yes",timeout=50000)
   expect(q("#stage")).to_have_attribute("data-view","tower")
   expect(q("#art")).to_be_visible()
   q("#count").click()
   expect(q("#marks")).to_be_visible()
   expect(q("#numerals text")).to_have_count(9)
   q("#layers").click()
   q("#finish").click()
   expect(q("#stack")).to_be_visible(timeout=45000)
   expect(q("#stage")).to_have_attribute("data-ready","yes",timeout=50000)
   n=p.evaluate("[...document.querySelectorAll('#stack img')].filter(i=>i.naturalWidth===3840&&i.naturalHeight===2160).length")
   assert n==11,n
   q('#checks input[value="tower"]').uncheck()
   expect(q('#layer-tower')).to_be_hidden()
   q('#restore').click()
   expect(q('#art')).to_be_visible()
   q('#layers').click()
   q('#places a[href="#dawn"]').click()
   expect(q('#dawnImg')).to_be_visible(timeout=15000)
   q('#places a[href="#all"]').click()
   expect(q('#art')).to_be_visible()
   assert p.evaluate('document.documentElement.scrollWidth<=window.innerWidth')
   assert not errors and not online, (errors,online)
   log['devices'][name]=dict(size=[w,h],remote_requests=online,page_errors=errors,entry='index.html#tower',eaves=9,layers=n,tower_off=True,restore=True,old_composition=True,all=True)
 b.close()
print(json.dumps(log,indent=2))
Path('qa/offline-result.json').write_text(json.dumps(log,indent=2)+'\n')
