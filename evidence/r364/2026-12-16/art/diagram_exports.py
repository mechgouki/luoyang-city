"""Run in the art directory with REPO pointing at the built project checkout."""
from pathlib import Path
import os
from playwright.sync_api import sync_playwright
P=Path(os.environ['REPO'])/'_site'/'gates-r364'
Path('work').mkdir(exist_ok=True)
with sync_playwright() as api:
    b=api.chromium.launch(args=['--no-sandbox'])
    page=b.new_page(viewport=dict(width=1310,height=920))
    page.goto((P/'index.html').as_uri())
    for key in ('07','08','09'):
        page.locator('nav a[href="#'+key+'"]').click()
        page.wait_for_function("document.querySelector('nav a[aria-current]').hash==='#"+key+"'")
        for mode in ('layer','plan'):
            page.locator('[data-mode='+mode+']').click()
            Path(f'work/{key}{mode}.svg').write_text(page.locator('#ink').inner_html())
