from playwright.sync_api import sync_playwright,expect
from pathlib import Path
from tempfile import TemporaryDirectory
import zipfile,hashlib,json,os,sys
z=Path(sys.argv[1])
results={'sha256':hashlib.sha256(z.read_bytes()).hexdigest(),'tested':[]}
with TemporaryDirectory() as tmp, sync_playwright() as pw, zipfile.ZipFile(z) as archive:
 assert archive.testzip() is None
 assert all(not k.startswith('/') and '..' not in Path(k).parts for k in archive.namelist())
 archive.extractall(tmp)
 root=Path(tmp)
 for name,h in json.loads((root/'manifest.json').read_text()).items():
  assert hashlib.sha256((root/name).read_bytes()).hexdigest()==h
 results['archive_members']=len(archive.namelist())
 b=pw.chromium.launch(executable_path=os.getenv('CHROMIUM'),args=['--no-sandbox'])
 results['browser']=b.version
 for w,h,js in [(320,660,True),(390,844,True),(768,1024,True),(1440,970,True),(390,844,False),(1440,970,False)]:
  with b.new_context(viewport={'width':w,'height':h},is_mobile=w<1000,has_touch=w<1000,offline=True,java_script_enabled=js,reduced_motion='reduce') as c:
   errors=[];http=[]
   p=c.new_page();p.set_default_timeout(7000);p.on('pageerror',lambda e:errors.append(str(e)))
   p.on('request',lambda r:http.append(r.url) if r.url.startswith('http') else None)
   path=(root/'index.html').as_uri()
   p.goto(path+'#03')
   run={'width':w,'height':h,'javascript':js,'images':[],'errors':errors,'network_requests':http}
   if js:
    expect(p.locator('#counter')).to_have_text("03")
    p.locator('#eaves').click()
    expect(p.locator('#guides text')).to_have_count(9)
    p.locator('#zoom').click()
    expect(p.locator('dialog svg text')).to_have_count(9)
    p.locator('#close').click()
    for i in range(1,7):
     key=f'{i:02d}'
     p.locator('#entries a[href="#'+key+'"]').click()
     expect(p.locator('#counter')).to_have_text(key)
     im=p.locator('#plate')
     im.evaluate('(im)=>im.decode()')
     dim=im.evaluate('(im)=>[im.naturalWidth,im.naturalHeight]')
     assert dim==[1672,941]
     assert p.locator('.oops').is_hidden()
     assert p.locator('#original').get_attribute('href')=='art/'+key+'.jpg'
     p.locator('#layers').click()
     p.locator('.switches input[value="houses"]').uncheck()
     expect(p.locator('#cut [data-layer="houses"]')).to_be_visible()
     p.locator('#reset').click()
     assert p.locator('#cut').is_hidden()
     horizontal=p.evaluate('document.documentElement.scrollWidth - innerWidth')
     assert horizontal<=1,(w,key,horizontal)
     run['images'].append([key,dim,horizontal])
    p.keyboard.press('ArrowRight')
    expect(p.locator('#counter')).to_have_text('01')
    p.keyboard.press('ArrowLeft')
    expect(p.locator('#counter')).to_have_text('06')
   else:
    for i in range(1,7):
     key=f'{i:02d}'
     a=p.locator('noscript a[href="art/'+key+'.jpg"]')
     expect(a.first).to_be_visible()
     run['images'].append([key,'visible link'])
   assert not errors and not http, (errors,http)
   results['tested'].append(run)
   print(w,h,js,len(run['images']),'OK',flush=True)
 b.close()
results['status']='passed'
Path(sys.argv[2]).write_text(json.dumps(results,ensure_ascii=False,indent=2)+'\n')
