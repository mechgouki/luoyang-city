from pathlib import Path
import hashlib,json,re,sys,zipfile
from urllib.parse import unquote,urlsplit
from xml.etree import ElementTree as ET
from playwright.sync_api import sync_playwright,expect
from html.parser import HTMLParser
def sha(data):return hashlib.sha256(data).hexdigest()
bundle=Path('北魏洛阳_R36.1-R36.2_离线图集.zip')
extract=Path('work/查验 离线')
with zipfile.ZipFile(bundle) as z:
    assert z.testzip() is None
    assert all(not Path(p).is_absolute() and '..' not in Path(p).parts and p.startswith('R36.1-R36.2/') for p in z.namelist())
    extract.mkdir(parents=True,exist_ok=False)
    z.extractall(extract)
root=(extract/'R36.1-R36.2').absolute()
folder=root/'plates'
for line in (root/'SHA256SUMS').read_text().splitlines():
    h,name=line.split('  ',1)
    assert sha((root/name).read_bytes())==h,name
class Links(HTMLParser):
    def __init__(self,f):
        super().__init__(); self.f=f; self.local=set(); self.online=set(); self.anchors=set();self.ids=set()
    def handle_starttag(self,t,a):
        d=dict(a)
        if d.get('id'):self.ids.add(d['id'])
        for k in ('href','src'):
            if k not in d:continue
            url=d[k]
            if url.startswith('data:'):continue
            p=urlsplit(url)
            if p.scheme=='https':
                assert k=='href'
                self.online.add(url);continue
            assert not p.scheme and not p.netloc, url
            if p.path:
                f=(self.f.parent/unquote(p.path)).resolve()
                assert f.is_relative_to(root) and f.is_file(), (f,url)
                self.local.add(url)
            elif p.fragment:self.anchors.add(p.fragment)
pages={}
for x in root.rglob('*.html'):
    t=Links(x);t.feed(x.read_text());t.close()
    if x.name=='study.html':assert t.anchors<=t.ids,(t.anchors-t.ids)
    pages[str(x.relative_to(root))]=[len(t.local),len(t.online)]
rows=json.loads((folder/'audit.json').read_text())['items']
reg=json.loads((folder/'register.json').read_text())
stats={'zip_sha256':sha(bundle.read_bytes()),'size':bundle.stat().st_size,'files':len([p for p in root.rglob('*') if p.is_file()]),'links_local_and_online':pages,'devices':{}}
print(pages,flush=True)
with sync_playwright() as pw:
    b=pw.chromium.launch()
    for w,h in [(1440,960),(390,844),(320,695)]:
        with b.new_context(viewport={'width':w,'height':h},is_mobile=w<600,has_touch=w<600,offline=True) as c:
            p=c.new_page();p.set_default_timeout(12000);issues=[]
            p.on('pageerror',lambda x:issues.append(str(x)))
            p.on('request',lambda r:issues.append(r.url) if r.url.startswith(('http:','https:')) else None)
            def ready(view):
                expect(p.locator('#stage')).to_have_attribute('data-view',view)
                expect(p.locator('#stage')).to_have_attribute('data-ready','yes')
                expect(p.locator('#status')).to_be_empty()
                assert p.evaluate('document.documentElement.scrollWidth<=innerWidth+1'),(w,view)
            p.goto((root/'index.html').as_uri())
            ready('audit')
            assert p.locator('#issues a').count()==len(rows)==16
            p.screenshot(path=f'work/{w}_audit.png')
            for row in rows:
                p.locator('#issues a[href="#audit-'+row['id']+'"]').click()
                ready('audit')
                expect(p.locator('#observed')).to_have_text(row['finding'])
                expect(p.locator('#response')).to_have_text(row['action'])
                if row['view'] or row['id']=='06':
                    expect(p.locator('#go')).to_have_attribute('href','street.jpg' if row['id']=='06' else '#'+row['view'])
                else:expect(p.locator('#go')).to_be_hidden()
            p.reload();ready('audit');expect(p.locator('#observed')).to_have_text(rows[-1]['finding'])
            p.locator('#axis-tab').click();ready('all')
            p.locator('#pin').click()
            expect(p.locator('#anchors button')).to_have_count(15)
            for a in ['hall','gate','road','tower']:
                p.locator('#views a[href="#'+a+'"]').click()
                ready(a)
            p.reload();ready('tower');p.locator('#count').click()
            assert p.locator('#marks text').all_text_contents()==list('123456789')
            p.screenshot(path=f'work/{w}_eaves.png')
            p.locator('#count').click()
            for m in ['old','split','new']:
                p.locator('[data-mode="'+m+'"][aria-pressed]').click()
                ready('tower')
                if m=='split':
                    p.locator('#divider').press('ArrowRight')
                    expect(p.locator('#divider')).to_have_attribute('aria-valuenow','54')
            p.locator('#get').click()
            links=p.locator('#downloads a')
            assert links.count()==10
            for link in links.all():
                f=folder/link.get_attribute('href')
                assert f.is_file() and f.stat().st_size>0
            p.locator('#close').click()
            p.locator('.quick a[href="study.html"]').click()
            expect(p.locator('h1')).to_have_text('宫城与御道复原考证')
            assert p.evaluate('document.documentElement.scrollWidth<=innerWidth+1')
            p.locator('a[href="layers.html"]').first.click()
            expect(p.locator('#folio')).to_be_visible()
            p.wait_for_load_state('load')
            expect(p.locator('input')).to_have_count(21)
            p.locator('#without').click()
            expect(p.locator('#L-spire')).to_be_hidden()
            p.locator('input[value=edges]').check()
            expect(p.locator('#L-spire')).to_be_visible()
            p.locator('#sketch').click()
            p.locator('input[value=houses]').uncheck()
            p.locator('#picture').click()
            p.locator('input[value=pins]').check()
            assert p.evaluate('document.documentElement.scrollWidth<=innerWidth+1')
            with p.expect_download() as dl:p.locator('#save').click()
            s=ET.fromstring(dl.value.path().read_bytes())
            groups=[n for n in s if n.tag.endswith('}g')]
            assert len(groups)==21 and len([x for x in s.iter() if x.tag.endswith('}image')])==11
            p.locator('header h1 a').click();ready('all')
            p.locator('#local-layers').click();expect(p.locator('#folio')).to_be_visible()
            assert not issues,issues
            stats['devices'][str(w)]={'size':[w,h],'issues':len(rows),'views':6,'modes':3,'marks':9,'anchors':15,'layers':len(groups),'downloads':10,'errors':issues,'offline':True}
            print(w,'passed',flush=True)
    b.close()
Path('work/pack-check.json').write_text(json.dumps(stats,ensure_ascii=False,indent=2)+'\n')
