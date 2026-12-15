from pathlib import Path
import os,sys,json,hashlib
root=Path(os.environ['REPO'])
sys.path.insert(0,str(root/'tests'))
from browser_city_west_p472 import base_url,SIZES
from browser_gates_r364 import exercise_gates
from playwright.sync_api import sync_playwright
live=len(sys.argv)>1
target='https://mechgouki.github.io/luoyang-city/' if live else None
out=Path('qa')/('public' if live else 'quick');out.mkdir(exist_ok=True)
with base_url(target) as base,sync_playwright() as pw:
 args={'proxy':{'server':os.environ['HTTPS_PROXY']}} if live else {}
 b=pw.chromium.launch(args=['--no-sandbox'],**args)
 for name,size in [*SIZES.items(),('narrow',dict(width=320,height=762))]:
  if os.getenv('VIEWPORT') and os.getenv('VIEWPORT')!=name:continue
  mobile=name!='desktop'
  errors=[];shots={};urls={}
  context=b.new_context(viewport=size,is_mobile=mobile,has_touch=mobile,reduced_motion='reduce')
  page=context.new_page()
  page.on('pageerror',lambda e:errors.append(str(e)))
  info=page.request.get(base+'build-info.json',max_retries=3,timeout=90000).json()
  if live:assert info['source_commit']==sys.argv[1]
  for p in ['v3.0-dual.html#home','']:
   assert page.goto(base+p,wait_until='domcontentloaded').ok
   a=page.locator('a[href="./gates-r364/index.html"]')
   assert a.is_visible() and a.evaluate('e=>e.getBoundingClientRect().right<=innerWidth')
  result=exercise_gates(page,base,name,out,info,shots,urls)
  page.goto(base+'gates-r364/index.html#all')
  assert page.locator('.entry').count()==16
  result['index']=page.locator('.entry div>a').evaluate_all('els=>els.map(el=>el.href)')
  for i in [7,8,9]:
   page.goto(base+'gates-r364/index.html#0'+str(i))
   page.wait_for_function("document.querySelector('nav a[aria-current]').hash==='#0"+str(i)+"'")
   page.evaluate("Promise.all([...document.querySelectorAll('#tiles img')].map(img=>img.decode()))")
   page.screenshot(path=out/f'{name}-0{i}-page.png',full_page=True)
  assert not errors,errors
  (out/(name+'.json')).write_text(json.dumps({**result,'viewport':size,'errors':errors,'screenshots':shots},ensure_ascii=False,indent=2))
  print(name,len(shots),list(result['downloads']),flush=True)
  context.close()
