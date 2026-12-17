"""R40 may change presentation, never the earlier research archive."""
import io
import json
import re
import sys
from pathlib import Path
import unittest

from PIL import Image

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'tools'))
import river_r40 as river


def read(path):
    return (river.SITE / path).read_bytes()


class RiverView(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.info = json.loads(read('build-info.json'))

    def test_art_and_controls(self):
        report = river.verify(self.info, read)
        self.assertEqual((report['regions'], report['protected']), (4, 5))
        page = read(river.DIR+'index.html').decode()
        self.assertNotIn('@@', page)
        self.assertEqual(page.count('data-box='), 5)
        for key in ('D14','D15','D16'):
            self.assertIn('crossings-r39/index.html#'+key, page)
        for key,_,(x,y,w,h),*rest in river.SCENES:
            self.assertIn('href="#'+key+'"', page)
            self.assertLessEqual(x+w,1672)
            self.assertLessEqual(y+h,941)
            self.assertGreater(min(w,h),0)
        for p in (river.QUICK,river.SMALL,river.MEDIUM,river.LARGE):
            with Image.open(io.BytesIO(read(p))) as asset:
                self.assertLess(abs(asset.width/asset.height - 1672/941), .002)
        self.assertLess(len(read(river.SMALL)), 300000)

    def test_entry_points(self):
        for name in ('index.html','v3.0-dual.html'):
            html = read(name).decode()
            self.assertEqual(html.count('data-home-primary-image='),1)
            self.assertEqual(html.count('data-luo-view='),3)
            self.assertIn('srcset="'+river.SETS+'"',html)
            self.assertIn(river.CAPTION,html)
            self.assertIn('./river-r40/index.html#tower',html)
            self.assertIn('./crossings-r39/index.html#compare',html)
            for k,data in river.ASSETS.items():
                self.assertTrue(k.startswith('_assets/'+river.sha(data)[:20]+'-'))
                self.assertIn('./'+k,html)
            self.assertNotIn('data-full="./luo-home/Luoyang-Study.png"',html)
            self.assertIn('data-width="3344" data-height="1882"',html)
            old = read(river.DIR+'archive/'+name).decode()
            then = old.split('class="r28-image-links">')[1].split('</span>')[0]
            now = html.split('<details class="river-past">')[1].split('</details>')[0]
            links = lambda s: sorted(re.findall('<a href="[^"]+">[^<]+</a>',s))
            self.assertEqual(len(links(now)),18)
            self.assertEqual(links(then),links(now))

    def test_no_research_changes(self):
        before, get = river.restore(self.info, read)
        for k,h in before['files_sha256'].items():
            if k not in river.prev.MUTABLE:
                self.assertEqual(self.info['files_sha256'][k],h,k)
        self.assertEqual(json.loads(get('release.json'))['current_milestone'], river.prev.r39.TITLE)
        self.assertEqual(river.sha(get(river.prev.FULL)),river.prev.PNG)
        for k in ('new_field_points','new_water_links','new_road_links'):
            self.assertEqual(self.info[river.KEY][k],0)
        self.assertEqual(self.info['crossings_r39'],before['crossings_r39'])
        self.assertEqual(len(json.loads(get('crossings-r39/register.json'))['pairs']),24)
        self.assertEqual(json.loads(read('release.json'))['current_milestone'],river.TITLE)

    def test_reject_damage(self):
        for name in (river.DIR+'archive/index.html',river.FULL,river.SCRIPT):
            with self.assertRaises(AssertionError):
                river.verify(self.info,lambda k:b'corrupt' if k==name else read(k))
