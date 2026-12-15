from pathlib import Path
import json,os,sys
sys.path.insert(0,os.environ['REPO']+'/tests')
from playwright.sync_api import sync_playwright
from browser_city_west_p472 import base_url
from browser_places_r363 import exercise_places
url=sys.argv[1] if len(sys.argv)>1 else None
dest=Path('qa/live' if url else 'qa/local'); dest.mkdir(exist_ok=True,parents=True)
with base_url(url) as base,sync_playwright() as pw:
 b=pw.chromium.launch(args=['--no-sandbox'],proxy={'server':os.environ['HTTPS_PROXY']} if url and os.getenv('HTTPS_PROXY') else None)
 for w,h,device in [(390,844,'mobile'),(1440,960,'desktop'),(320,690,'compact')]:
  if len(sys.argv)>3 and device not in sys.argv[3:]:continue
  p=b.new_page(viewport=dict(width=w,height=h),is_mobile=w<500,has_touch=w<500,ignore_https_errors=False)
  p.set_default_timeout(90000 if url else 10000)
  errors=[]
  p.on('pageerror',lambda x:errors.append(str(x)))
  try:
   info=p.request.get(base+'build-info.json').json()
   if url:assert info['source_commit']==sys.argv[2]
   shots={}; links={}
   for path in ['v3.0-dual.html#home','']:
    p.goto(base+path,wait_until='domcontentloaded')
    assert p.evaluate("document.documentElement.scrollWidth <= innerWidth+1")
    assert p.locator('a[href="./places-r363/index.html"]').is_visible()
   report=exercise_places(p,base,device,dest,info,shots,links)
   assert not errors,errors
   print(w,'OK',len(shots),report['downloads'],flush=True)
   (dest/(device+'.json')).write_text(json.dumps(report,indent=2,ensure_ascii=False))
  except Exception as e:
   print(p.url,errors,p.locator('body').inner_text()[:500],flush=True)
   p.screenshot(path=str(dest/'failure.png'))
   raise
  finally:p.close()
 b.close()
