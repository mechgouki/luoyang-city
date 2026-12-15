from pathlib import Path
import json,tempfile,hashlib,os,sys,subprocess,zipfile
from playwright.sync_api import sync_playwright,expect
from xml.etree import ElementTree as ET
digest=lambda p:hashlib.sha256(Path(p).read_bytes()).hexdigest()
z=next(Path('delivery').glob('*R36.3*zip'))
path=Path('qa/standalone');path.mkdir(exist_ok=True)
with tempfile.TemporaryDirectory() as tmp:
 with zipfile.ZipFile(z) as zip:
  assert zip.testzip() is None
  assert all('..' not in Path(s).parts and s.startswith('R36.3/') for s in zip.namelist())
  zip.extractall(tmp)
 d=Path(tmp)/'R36.3'
 files=(d/'SHA256SUMS').read_text().splitlines()
 for line in files:
  sig,fn=line.split('  '); assert digest(d/fn)==sig
 svg=ET.parse(d/'全城分层.svg')
 images=svg.findall('.//{http://www.w3.org/2000/svg}image')
 assert len(images)==11 and all((d/p.get('{http://www.w3.org/1999/xlink}href')).is_file() for p in images)
 data=json.loads((d/'register.json').read_bytes())
 assert digest(d/'city.jpg')==data['new_sha256']
 report=dict(zip_sha256=digest(z),verified_files=len(files),linked_images=len(images),runs={})
 with sync_playwright() as pw:
  b=pw.chromium.launch(args=['--no-sandbox'])
  for w,h in ((1440,980),(390,844),(320,700),(820,960)):
   c=b.new_context(viewport={'width':w,'height':h},is_mobile=w<900,has_touch=w<900,accept_downloads=True,offline=True)
   p=c.new_page();p.set_default_timeout(60000)
   errors=[];external=[];files_opened={}
   p.on('pageerror',lambda e:errors.append(str(e)))
   p.on('request',lambda r:external.append(r.url) if r.url.startswith('http') else None)
   def width_ok():assert p.evaluate('document.documentElement.scrollWidth<=innerWidth+1'),(p.url,w,p.evaluate('document.documentElement.scrollWidth'))
   def shot(name):p.screenshot(path=path/(str(w)+'-'+name+'.png'),full_page=True)
   try:
    p.goto((d/'index.html').as_uri())
    ids=[r['id'] for r in data['regions']]
    for key in ids:
     p.evaluate("k=>location.hash=k",key)
     expect(p.locator('#frame')).to_have_attribute('data-key',key)
     expect(p.locator('#frame')).to_have_attribute('data-ready','yes')
     for name in ('old','split','new'):
      p.locator('[data-mode="'+name+'"]').click()
      expect(p.locator('#frame')).to_have_attribute('data-display',name)
     width_ok()
    for button,target in (('#atlas','atlas.pdf'),('#detail','plates/16-new.webp')):
     assert p.locator(button).evaluate('el=>el.href')==(d/target).as_uri()
     if target.endswith('.pdf'):
      assert (d/target).read_bytes().startswith(b'%PDF-')
      import pypdf
      assert len(pypdf.PdfReader(d/target).pages)==12
     else:
      with p.expect_popup() as req:p.locator(button).click()
      pic=req.value
      pic.wait_for_load_state()
      assert pic.url==(d/target).as_uri(),pic.url
      assert pic.evaluate('document.images[0].naturalWidth')==1350
      pic.close()
     files_opened[target]=digest(d/target)
    with p.expect_popup() as req:p.locator('#city').click()
    clean=req.value;clean.wait_for_load_state()
    assert clean.url.endswith('layers.html#clean') and clean.locator('.spot:visible').count()==0
    assert clean.evaluate("document.querySelector('#mainimg').naturalWidth")==3840
    clean.close()
    p.locator('#where').click()
    p.wait_for_url('**/layers.html#16')
    p.evaluate('Promise.all([...document.images].map(i=>i.decode()))')
    assert p.evaluate("document.getElementById('mainimg').naturalWidth")==3840
    assert p.locator('#places input').count()==10 and p.locator('#guide input').count()==7
    expect(p.locator('#places .active')).to_have_attribute('data-id','16')
    width_ok()
    p.locator('#fit').click()
    p.evaluate('window.scrollTo(0,0)');shot('all')
    assert p.evaluate("['width','height','x','y'].every(k=>Math.abs(document.querySelector('#mainimg').getBoundingClientRect()[k]-document.querySelector('#baseguide').getBoundingClientRect()[k])<.1)")
    p.locator('#none').click()
    assert p.locator('#plane>img:visible').count()==11
    p.locator('#all').click()
    assert p.locator('#plane>img:visible').count()==1
    for i,key in enumerate(ids):
     loc=p.locator('#places>div').nth(i)
     loc.locator('button').click()
     expect(p.locator('#places .active')).to_have_attribute('data-id',key)
     p.evaluate('Promise.all([...document.images].map(i=>i.decode()))')
     assert p.locator('#tiles img').count()>0
     loc.locator('input').uncheck()
     expect(p.locator('#plane>img').nth(i+1)).to_be_visible()
     assert p.evaluate('''i=>{const box=[...document.querySelectorAll('.spot')][i].getBoundingClientRect(),stage=document.querySelector('#stage').getBoundingClientRect();return box.width>0&&box.height>0&&box.left>=stage.left-2&&box.right<=stage.right+2&&box.top>=stage.top-2&&box.bottom<=stage.bottom+2}''',i),key
     loc.locator('input').check()
    p.locator('#places button').nth(4).click()
    p.evaluate('window.scrollTo(0,0)');shot('market')
    p.locator('#fit').click()
    for i in range(7):p.locator('#guide input').nth(i).click()
    assert p.locator('.spot:visible').count()==0
    assert p.evaluate("['roads','water','walls','bridge','points','detail','labels','gaps','gap-labels'].every(k=>getComputedStyle(document.getElementById('geo-'+k)).display!=='none')")
    p.evaluate('window.scrollTo(0,0)');shot('guide')
    initial=p.locator('#plane').bounding_box()['width']
    p.locator('#max').click()
    assert p.locator('#plane').bounding_box()['width']>initial
    p.locator('#min').click()
    p.locator('#places a').nth(5).click()
    expect(p.locator('#frame')).to_have_attribute('data-key','12')
    expect(p.locator('#frame')).to_have_attribute('data-ready','yes')
    assert not errors and not external,(errors,external)
    report['runs'][str(w)]=dict(height=h,frames=ids,displays=['old','split','new'],files_opened=files_opened,controls=7,layers=10,external=external,errors=errors)
    print(w,'verified',flush=True)
   except Exception:
    print(w,p.url,errors,external,flush=True);raise
   finally:c.close()
  b.close()
 (path/'report.json').write_text(json.dumps(report,ensure_ascii=False,indent=2)+'\n')
