from playwright.sync_api import sync_playwright,expect
from pathlib import Path
import os,json,hashlib
base='https://mechgouki.github.io/luoyang-city/'
focus='bird-r34/all/pagoda.webp'
info=json.loads(Path('proof/reports/build-info.json').read_bytes())
expected=info['files_sha256'][focus]
assert expected==json.loads(Path('prior.json').read_bytes())['files_sha256'][focus]
r={'page':base+'bird-r34/index.html','image':focus,'sha256':expected,'commit':info['source_commit']}
with sync_playwright() as pw:
 b=pw.chromium.launch(args=['--no-sandbox'],proxy={'server':os.environ['HTTPS_PROXY']})
 for w in [1440,390]:
  p=b.new_page(viewport={'width':w,'height':860},is_mobile=w==390,has_touch=w==390)
  seen={}
  def collect(response):
   if response.status!=200:print(response.url,response.status,flush=True)
   if response.url==base+focus:
    seen['status']=response.status;seen['hash']=hashlib.sha256(response.body()).hexdigest()
  p.on('response',collect)
  p.on('requestfailed',lambda r:print(r.url,r.failure,flush=True))
  assert p.goto(r['page'],timeout=90000).ok
  a=p.locator('#atlas')
  expect(a).to_have_attribute('data-view','all')
  expect(a).to_have_attribute('aria-busy','false',timeout=60000)
  dims=a.evaluate("""async el => {
    const imgs=[...el.querySelectorAll('img')].filter(i=>i.getClientRects().length&&getComputedStyle(i).visibility!=='hidden');
    await Promise.all(imgs.map(async img=>{try{await img.decode()}catch(e){throw Error(img.src+" "+String(e))}}));
    return imgs.map(i=>[i.currentSrc,i.naturalWidth,i.naturalHeight]);
  }""")
  assert seen=={'status':200,'hash':expected} and [base+focus,3072,1728] in dims
  r[str(w)]={'decoded':len(dims),**seen,'dimensions':[3072,1728]}
  print(w,r[str(w)],flush=True);p.close()
Path('proof/reports/recheck-r34.json').write_text(json.dumps(r,indent=2)+'\n')
