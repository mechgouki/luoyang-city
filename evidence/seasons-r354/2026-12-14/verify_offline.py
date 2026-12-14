from playwright.sync_api import sync_playwright,expect
from pathlib import Path
import json,sys,tempfile,zipfile,hashlib
with tempfile.TemporaryDirectory() as tmp,sync_playwright() as pw:
 doc={'cases':[]}
 root=Path('proof354/site').resolve()
 if len(sys.argv)>1:
  file=Path(sys.argv[1])
  doc['archive_sha256']=hashlib.sha256(file.read_bytes()).hexdigest()
  with zipfile.ZipFile(file) as z:
   assert z.testzip() is None and all(not k.startswith('/') and '..' not in Path(k).parts for k in z.namelist())
   doc['members']=len(z.namelist());z.extractall(tmp)
  root=Path(tmp)
 url=(root/'index.html').as_uri()
 b=pw.chromium.launch(executable_path='/tmp/chromium',args=['--no-sandbox'])
 for width,height,js in [(1440,940,True),(390,844,True),(320,690,True),(768,1024,True),(1120,860,True),(390,844,False)]:
  with b.new_context(viewport=dict(width=width,height=height),is_mobile=width<990,has_touch=width<990,offline=True,java_script_enabled=js,reduced_motion='reduce') as c:
   p=c.new_page();p.set_default_timeout(4000);errors=[];network=[]
   p.on('pageerror',lambda e:errors.append(str(e)))
   p.on('request',lambda r:network.append(r.url) if r.url.startswith("http") else None)
   p.goto(url+'#03')
   print(width,errors,network,flush=True)
   p.screenshot(path='proof354/w'+str(width)+str(js)+'.png')
   q=p.locator
   entries=[]
   if js:
    expect(q('#title')).to_have_text('永宁寺与九层木塔')
    q('#eaves').click()
    expect(q('#mount .markers text')).to_have_count(9)
    q('#zoom').click();expect(q('dialog .markers text')).to_have_count(9);q('#close').click()
    for k in ['01','02','03','04','05','06','field']:
     q('#entries a[href="#'+k+'"]').click()
     expect(q('#plate')).to_have_attribute('src','art/'+k+'.jpg')
     q('#plate').evaluate('i=>i.decode()')
     if k!='field':
      q('#compare').click();q('#mount .prior img').evaluate('i=>i.decode()')
      q('#compare').click()
     q('#layers').click()
     expect(q('#choices input')).to_have_count(6)
     q('#choices input[value="life"]').uncheck()
     expect(q('#mount .cut [data-layer="life"]')).to_be_visible()
     q('#reset').click()
     assert p.evaluate('document.documentElement.scrollWidth <=innerWidth+1'),(width,k)
     entries.append(k)
    p.goto(url+'#F07')
    expect(q('#record-F07[open]')).to_be_visible()
    q('#more').click()
    expect(q('#cards details')).to_have_count(59)
    q('#query').fill('京师')
    expect(q('#record-W03')).to_be_visible()
    p.goto((root/'study.html').as_uri())
    expect(q('#weather')).to_be_visible()
    assert p.evaluate('document.documentElement.scrollWidth <=innerWidth+1')
   else:
    for k in ['01','02','03','04','05','06','field']:
     expect(q('noscript a[href="art/'+k+'.jpg"]')).to_be_visible()
     entries.append(k)
   assert not errors and not network,(errors,network)
   doc['cases'].append(dict(width=width,height=height,javascript=js,entries=entries,page_errors=errors,http=network))
 b.close()
 doc['status']='passed'
 Path('proof354/offline.json').write_text(json.dumps(doc,indent=2))
 print('PASS')
