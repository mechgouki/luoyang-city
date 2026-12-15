"""Check all findings including direct entries and every menu download on the released site.
Pass the 40-hex commit, an output JSON path and optionally --local PATH/TO/_site.
"""
import argparse, contextlib, functools, hashlib, http.server, json, os, re, threading
from pathlib import Path
from urllib.parse import urlsplit
from playwright.sync_api import expect, sync_playwright

PUBLIC='https://mechgouki.github.io/luoyang-city/'
FOLDER='axis-r36/'
SIZES=((1440,960),(390,844),(320,695))

@contextlib.contextmanager
def website(local):
    if not local:
        yield PUBLIC
        return
    class Handler(http.server.SimpleHTTPRequestHandler):
        def log_message(self,*args):
            pass
    factory=functools.partial(Handler,directory=str(local.resolve(strict=True)))
    with http.server.ThreadingHTTPServer(('127.0.0.1',0),factory) as server:
        t=threading.Thread(target=server.serve_forever,daemon=True)
        t.start()
        try:
            yield f'http://127.0.0.1:{server.server_port}/'
        finally:
            server.shutdown()
            t.join()

def inspect(browser,base,width,height,commit):
    mobile=width<600
    with browser.new_context(viewport={'width':width,'height':height}, is_mobile=mobile,
                             has_touch=mobile,reduced_motion='reduce',accept_downloads=True) as c:
        pg=c.new_page()
        pg.set_default_timeout(45000)
        expect.set_options(timeout=45000)
        errs=[]
        pg.on('pageerror',lambda exc:errs.append(str(exc)))
        def get(path,digest=None):
            meta=c.new_page()
            try:
                r=meta.goto(base+path,timeout=90000)
                assert r.status==200 and r.url==base+path, (path,r.status)
                payload=r.body()
                if digest: assert hashlib.sha256(payload).hexdigest()==digest,path
                return json.loads(payload)
            finally:
                meta.close()
        info=get('build-info.json')
        assert info['source_commit']==commit
        manifest=info['files_sha256']
        start=base+FOLDER+'index.html'
        rows=get(FOLDER+'audit.json',manifest[FOLDER+'audit.json'])['items']
        assert len(rows)==16
        q=pg.locator
        def go(locator):
            if mobile:locator.tap()
            else:locator.click()
        def ready(view):
            expect(q('#stage')).to_have_attribute('data-view',view)
            expect(q('#stage')).to_have_attribute('data-ready','yes')
            expect(q('#status')).to_be_empty()
            assert pg.evaluate('document.documentElement.scrollWidth<=innerWidth+1')
        def check(row):
            frag='#audit-'+row['id']
            expect(pg).to_have_url(start+frag)
            ready('audit')
            expect(q('#issues a[href="'+frag+'"]')).to_have_attribute('aria-current','true')
            expect(q('#hotspots [aria-pressed=true]')).to_have_attribute('title',row['id']+'　'+row['title'])
            expect(q('#finding-title')).to_contain_text(row['title'])
            expect(q('#observed')).to_have_text(row['finding'])
            expect(q('#response')).to_have_text(row['action'])
            if row['view'] or row['id']=='06':
                expect(q('#go')).to_be_visible()
                expect(q('#go')).to_have_attribute('href',('#'+row['view']) if row['view'] else 'street.jpg')
            else:
                expect(q('#go')).to_be_hidden()
        assert pg.goto(start+'#audit-09',timeout=90000).ok
        check(rows[8])
        for row in rows:
            go(q('#issues a[href="#audit-'+row['id']+'"]'))
            check(row)
        pg.go_back()
        check(rows[-2])
        pg.go_forward()
        check(rows[-1])
        assert pg.reload(timeout=90000).ok
        check(rows[-1])
        go(q('#issues a[href="#audit-05"]'))
        go(q('#go'))
        ready('tower')
        go(q('#count'))
        expect(q('#marks')).to_be_visible()
        assert q('#marks text').all_text_contents()==list('123456789')
        links=q('#downloads a[download]')
        assert links.count()==8
        collected={}
        for link in links.all():
            name=link.get_attribute('href')
            assert name not in collected
            go(q('#get'))
            with pg.expect_download(timeout=90000) as saved:
                go(link)
            raw=saved.value.path().read_bytes()
            digest=hashlib.sha256(raw).hexdigest()
            assert manifest[FOLDER+name]==digest
            collected[name]={'sha256':digest,'bytes':len(raw)}
            saved.value.delete()
        go(q('.quick a[href="study.html"]'))
        expect(q('#files')).to_be_attached()
        assert pg.evaluate('document.documentElement.scrollWidth<=innerWidth+1')
        sections=q('section[id]').evaluate_all('els=>els.map(e=>e.id)')
        assert set(['study','distance','palace','road','tower','bounds','files'])<=set(sections)
        assert not errs,errs
        return dict(viewport=[width,height],issues=[x['id'] for x in rows],
                    reload='audit-16',direct_entry='audit-09',history=['audit-15','audit-16'],
                    links_to_detail=6,eaves=9,downloads=collected,sections=sections,page_errors=errs)

def main():
    parser=argparse.ArgumentParser()
    parser.add_argument('commit')
    parser.add_argument('output',type=Path)
    parser.add_argument('--local',type=Path)
    a=parser.parse_args()
    assert __debug__ and re.fullmatch('[0-9a-f]{40}',a.commit)
    results=[]
    with website(a.local) as base, sync_playwright() as pw:
        proxy=os.environ.get('HTTPS_PROXY') if not a.local else None
        browser=pw.chromium.launch(proxy={'server':proxy} if proxy else None)
        for size in SIZES:
            row=inspect(browser,base,*size,a.commit)
            results.append(row)
            print(size,'16 audit records, direct entries, history, 9 eaves and 8 downloads passed',flush=True)
        browser.close()
    assert all(d['downloads']==results[0]['downloads'] for d in results)
    obj=dict(status='passed',source_commit=a.commit,location='local' if a.local else PUBLIC,devices=results)
    a.output.write_text(json.dumps(obj,ensure_ascii=False,indent=2)+'\n')

if __name__=='__main__':main()
