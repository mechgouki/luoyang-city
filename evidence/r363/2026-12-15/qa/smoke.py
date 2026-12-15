from playwright.sync_api import sync_playwright,expect
import sys
with sync_playwright() as pw:
 b=pw.chromium.launch(args=['--no-sandbox'])
 for w,h in [(1440,950),(390,844),(320,680),(820,1100),(1024,768)]:
  p=b.new_page(viewport={'width':w,'height':h},has_touch=w<900,is_mobile=w<900)
  p.on("pageerror", lambda exc: print('error',exc))
  p.goto((sys.argv[1] if len(sys.argv)>1 else 'http://127.0.0.1:8763/places-r363/index.html'))
  for k in ['11','10c','12']:
   p.evaluate("k=>location.hash='#'+k",k)
   expect(p.locator('#frame')).to_have_attribute('data-key',k)
   expect(p.locator('#frame')).to_have_attribute('data-ready','yes')
   if k=='12':p.locator('[data-mode="split"]').click()
   p.evaluate("window.scrollTo(0,0)")
   p.screenshot(path=f'qa/{w}-{k}.png',full_page=True)
   print(w,k,p.evaluate('''() => [document.documentElement.scrollWidth,window.innerWidth, document.querySelector('#locator').getBoundingClientRect().width]'''))
  p.close()
 b.close()
