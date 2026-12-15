from playwright.sync_api import sync_playwright,expect
from pathlib import Path
import json,os,hashlib
base='https://mechgouki.github.io/luoyang-city/'
info=json.loads(Path('proof/reports/build-info.json').read_bytes())
prior=json.load(open('prior.json'))
result={'source_commit':info['source_commit'],'status':'passed'}
with sync_playwright() as pw:
 b=pw.chromium.launch(args=['--no-sandbox'],proxy={'server':os.environ['HTTPS_PROXY']})
 for w in [1440,390]:
  page=b.new_page(viewport={'width':w,'height':860},is_mobile=w==390,has_touch=w==390)
  req=[];err=[]
  page.on('pageerror',lambda e:err.append(str(e)))
  page.on('requestfailed',lambda r:print(r.url,r.failure,flush=True))
  page.on('response',lambda r:req.append(r) if r.url.endswith('.html') else None)
  assert page.goto(base+'prosperity-south-p466.html',wait_until='domcontentloaded').ok
  page.locator('#p467-entry a').click()
  page.wait_for_url('**/prosperity-water-p467.html*')
  page.wait_for_function("document.documentElement.dataset.water467Ready === 'true'")
  expect(page.locator('#p468-pool-correction')).to_contain_text('W20')
  page.locator('#p468-entry a').click()
  page.wait_for_url('**/prosperity-water-p468.html*')
  page.wait_for_function("document.documentElement.dataset.water468Ready === 'true'")
  expect(page.locator('h1')).to_be_visible()
  data=page.locator('#water-study-data').evaluate('n=>JSON.parse(n.textContent)')
  assert len(data['plates'])>=3
  expect(page.locator('[data-plate-choice]')).to_have_count(len(data['plates']))
  suffix='prosperity-water-p468.html'
  res=next(r for r in req if r.url==base+suffix)
  got=hashlib.sha256(res.body()).hexdigest()
  assert got==info['files_sha256'][suffix]
  assert not err,err
  result[str(w)]={'source':res.url,'sha256':got,'http_status':res.status,'plates':len(data['plates']),'navigation':['P4.6.6','P4.6.7','P4.6.8'],'water468Ready':True,'errors':err}
  print(w,res.status,len(data['plates']),got,flush=True)
  page.close()
Path('proof/reports/recheck-water.json').write_text(json.dumps(result,indent=2)+'\n')
