"""Open both sources, each gap, the ledger and exports on the served edition."""
from hashlib import sha256
from playwright.sync_api import expect


def exercise_gates(page, base, device, out, info, shots, destinations):
    folder='gates-r364/'
    url=base+folder+'index.html'
    q=page.locator
    q('a[href="./gates-r364/index.html"]').click()
    destinations['城门与永桥']=url
    expect(q('h1')).to_have_text('城门与永桥')
    pictures,downloads={},{}
    def fit():
        assert page.evaluate('document.documentElement.scrollWidth <= innerWidth+1')

    def capture(loc,key):
        raw=loc.screenshot(animations='disabled',timeout=60000)
        digest=sha256(raw).hexdigest()
        assert len(raw)>1500 and digest not in pictures.values()
        name=f'{device}-r364-{key}.png'
        (out/name).write_bytes(raw)
        pictures[key]=shots[name]=digest

    def download(selector,name):
        with page.expect_download(timeout=60000) as wait:
            q(selector).click()
        result=wait.value
        raw=result.path().read_bytes()
        assert result.suggested_filename==name
        downloads[name]=sha256(raw).hexdigest()
        if name.endswith('.svg'):
            assert raw.count(b'<circle ')==4 and b'<image' not in raw
            from xml.etree.ElementTree import canonicalize
            assert canonicalize(raw)==canonicalize(q('#ink').inner_html())
        else:
            assert downloads[name]==info['files_sha256'][folder+name]

    pairs={'07':['D19','D03'],'08':['D17','D14'],'09':['D15','D16']}
    for key,ids in pairs.items():
        q('nav a[href="#'+key+'"]').click()
        expect(q('#eyebrow')).to_contain_text(key)
        expect(q('nav a[aria-current]')).to_have_attribute('href','#'+key)
        assert page.evaluate("""async()=>{const nodes=[...document.querySelectorAll('#tiles img')];
            await Promise.all(nodes.map(el=>el.decode()));
            return nodes.length>0 && nodes.every(n=>n.naturalWidth===1920 && n.naturalHeight===1080)}""")
        expect(q('#ink circle')).to_have_count(4)
        fit()
        capture(q('#plate'),key+'-layer')
        q('[data-mode="art"]').click()
        expect(q('#tiles img').first).to_be_visible()
        expect(q('#ink svg')).to_have_count(0)
        q('[data-mode="plan"]').click()
        expect(q('#tiles img')).to_have_count(0)
        expect(q('#ink [data-line]')).to_have_count({'07':6,'08':3,'09':7}[key])
        capture(q('#plate'),key+'-plan')
        download('#vector','luoyang-r364-'+key+'.svg')
        for gap in ids:
            q('[data-pair="'+gap+'"]').click()
            expect(q('#ink circle')).to_have_count(2)
            expect(q('#ink [data-gap]')).to_have_attribute('data-gap',gap)
        q('#reset').click()
        expect(q('#ink circle')).to_have_count(4)
        q('summary').click()
        expect(q('#sources ol')).to_be_visible()
        fit()
    assert page.reload().ok
    expect(q('#eyebrow')).to_contain_text('09')
    q('nav a[href="#all"]').click()
    expect(q('.entry')).to_have_count(16)
    assert q('.entry>a').evaluate_all('els=>els.map(el=>el.hash)')==[f'#audit-{n:02d}' for n in range(1,17)]
    fit()
    expect(q('#overview button')).to_have_count(16)
    q('#overview img').evaluate('img=>img.decode()')
    for i in (1,10,16,7):
        q('#overview button').nth(i-1).click()
        expect(q('#choice h3')).to_contain_text(f'{i:02d}')
    capture(q('#ledger'),'index')
    q('.entry div a[href="#08"]').click()
    expect(q('#eyebrow')).to_contain_text('08')
    download('a[download][href="guide.pdf"]','guide.pdf')
    download('a[href="ends.csv"]','ends.csv')
    download('a[href="review.json"]','review.json')
    q('.home').click()
    return dict(status='passed',device=device,source_commit=info['source_commit'],page=url,
                pairs=pairs,old_gaps=24,images=pictures,downloads=downloads,deep_link='09',
                views=['layer','art','plan'],ledger=16)
