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
import temples_r41 as temple
import qinglan_r431 as art
import explore_r44 as explore
import r44_measure as geometry


def actual(path):
    return (river.SITE / path).read_bytes()


previous44, current = explore.restore(json.loads(actual("build-info.json")), actual)


def restored_temple():
    return art.restore(json.loads(current('build-info.json')), current)


def read(path):
    return RiverView.reader(path)


class RiverView(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        manifest, reader = restored_temple()
        cls.info, reader = temple.restore(manifest, reader)
        cls.reader = staticmethod(reader)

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


class TempleAtlas(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.info, reader = restored_temple()
        cls.reader = staticmethod(reader)
        register = json.loads(current(temple.DIR+'register.json'))
        cls.sites = {r['id']:r for r in register['records']}

    def test_rebuild_and_archive(self):
        report = temple.verify(self.info,self.reader)
        self.assertEqual((report['positions'],report['closeups']),(18,6))
        old,original = temple.restore(self.info,self.reader)
        self.assertEqual(json.loads(original('release.json'))['current_milestone'],river.TITLE)
        for path,value in old['files_sha256'].items():
            if path not in temple.MUTABLE:
                self.assertEqual(value,self.info['files_sha256'][path],path)
        self.assertEqual(self.info['crossings_r39'],old['crossings_r39'])
        for key in ['new_road_links','new_water_links','new_field_points']:
            self.assertEqual(self.info[temple.KEY][key],0)
        with self.assertRaises(AssertionError):
            temple.restore(self.info,lambda name:b'-' if name==temple.DIR+'archive/release.json' else self.reader(name))

    def test_register_scope(self):
        from collections import Counter
        from xml.etree import ElementTree as ET
        self.assertEqual(list(self.sites),[f'T{n:02}' for n in range(1,87)])
        rows = self.sites.values()
        self.assertEqual(Counter(r['period'] for r in rows),{0:30,1:47,2:7,3:2})
        located = {r['id'] for r in rows if r['frame']}
        self.assertEqual(len(located),18)
        self.assertEqual(Counter(self.sites[t]['role'] for t in located),{'图源参照':1,'方位候选':17})
        self.assertEqual(sum(r['phase']==temple.PHASES[0] and not r['frame'] for r in rows),12)
        xml = ET.fromstring(current(temple.DIR+'distribution.svg'))
        self.assertEqual(Counter(el.get('data-link') for el in xml.iter() if el.get('data-link')),Counter(located))
        for site in rows:
            self.assertTrue(site['choice'] and site['fact'] and site['ref'])
            self.assertTrue(set(site['see'])<=set(self.sites))
            if site['period']:
                for attr in ('xy','projected','frame','near'):
                    self.assertIsNone(site[attr])
        self.assertEqual(len(current(temple.DIR+'temples.csv').decode('utf-8-sig').splitlines()),87)

    def test_phases_and_towers(self):
        for num,expected in {1:'9',3:'3',4:'5',5:'0',7:'5',13:'3',30:'3',32:'5',34:'0',
                             38:'工7',41:'5',42:'5',55:'工5',57:'3',63:'5',64:'0',65:'0'}.items():
            self.assertEqual(self.sites[f'T{num:02}']['tower'],expected)
        self.assertIn('532',self.sites['T34']['choice'])
        self.assertIn('三池',self.sites['T38']['fact'])
        self.assertNotEqual(self.sites['T41']['key'],self.sites['T42']['key'])
        for entry in ['index.html','v3.0-dual.html']:
            page = self.reader(entry).decode()
            self.assertEqual(page.count('class="temple-launch"'),1)
            self.assertIn('./'+temple.FULL,page)
            self.assertIn('./'+temple.WIDE,page)
            self.assertIn('river-r40/index.html#tower',page)


class QinglanHomepage(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.info = json.loads(current('build-info.json'))

    def test_approved_original_and_previews(self):
        report = art.verify(self.info, current)
        self.assertEqual(report['png_sha256'], 'a496dcac08a79eeda3b098a69f89c8ae868c0ee7725d7fafc822fe6347ae139a')
        release = json.loads(current('release.json'))
        self.assertEqual(release['current_milestone'], art.TITLE)
        self.assertEqual(json.loads(current(release['homepage_primary_metadata'])), self.info[art.KEY])
        for entry in ('index.html', 'v3.0-dual.html'):
            page = current(entry).decode()
            self.assertIn(f'src="./{art.FULL}"', page)
            self.assertIn(f'download="{art.PNG}"', page)
            self.assertIn('width="1672" height="941"', page)
            self.assertEqual(page.count(art.SETS), 2)
            self.assertEqual(page.count(art.CAPTION), 2)
            self.assertIn('./' + temple.WIDE, page)
            self.assertIn('./temples-r41/index.html#T01', page)

    def test_preserves_atlas_and_older_entries(self):
        old, reader = restored_temple()
        self.assertEqual(json.loads(reader('release.json'))['current_milestone'], temple.TITLE)
        for path, digest in old['files_sha256'].items():
            if path not in temple.MUTABLE:
                self.assertEqual(self.info['files_sha256'][path], digest, path)
        self.assertEqual(self.info[temple.KEY], old[temple.KEY])
        for path in (art.FULL, art.DIR + 'archive/index.html'):
            with self.subTest(path=path), self.assertRaises(AssertionError):
                art.verify(self.info, lambda name: b'corrupt' if name == path else current(name))


class Exploration(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.info = json.loads(actual('build-info.json'))
        cls.data = json.loads(actual(explore.DIR+'study.json'))

    def test_stage_and_sealed_art(self):
        self.assertEqual(explore.verify(self.info, actual)['status'], 'passed')
        for name, digest in previous44['files_sha256'].items():
            if name not in explore.MUTABLE:
                self.assertEqual(digest, self.info['files_sha256'][name], name)
        for path in [art.FULL, explore.DIR+'archive/index.html', explore.DIR+'gaps.csv']:
            with self.subTest(path=path), self.assertRaises(AssertionError):
                explore.verify(self.info, lambda k: b'corrupt' if k == path else actual(k))
        for name in ('index.html', 'v3.0-dual.html'):
            s = actual(name).decode()
            self.assertEqual(s.count('id="walk-marks" hidden'), 1)
            self.assertEqual(s.count('data-home-primary-image='), 1)
            for path, body in explore.DEPENDENCIES.items():
                self.assertTrue(path.startswith('_assets/'+river.sha(body)[:20]+'-'))
                self.assertIn('./'+path, s)
                self.assertEqual(actual(path), body)
            self.assertNotIn('./explore-r44/home.', s)
            for key in self.info[explore.KEY]['guide']:
                self.assertIn('explore-r44/index.html#'+key+'"', s)
        rel = json.loads(actual('release.json'))
        self.assertEqual(rel['current_milestone'], explore.TITLE)
        self.assertEqual(rel['homepage_primary_metadata'], art.DIR+'art.json')

    def test_oriented_boundaries(self):
        import math
        a = geometry.rect(0, 0, 2, 2)
        for x,y,angle,expected in [(5,6,0,5),(2,0,0,0),(1,0,0,-1),(5,0,math.pi/4,4-math.sqrt(2))]:
            b = geometry.rect(x,y,2,2,angle)
            self.assertAlmostEqual(geometry.offset(a,b),expected)
            self.assertAlmostEqual(geometry.offset(b,a),expected)
        q = self.data
        self.assertEqual(len({frozenset(p[:2]) for p in q['pairs']}), 2278)
        self.assertEqual((q['columns'],q['hits'],q['pairs'][0][2]), (285,[],9))
        self.assertEqual(q['legs'][0][-1], 368.8141)
        self.assertEqual(q['legs'][-1][-1], 285)
        self.assertEqual(q['shift'], 113.894)
        self.assertEqual(len(q['errors']), 12)
        self.assertLess(max(q['errors'].values()), .1)

    def test_reconciliation(self):
        import csv
        rows = {r['id']:r for r in self.data['temples']}
        self.assertEqual(len(rows), 86)
        self.assertEqual(sum(r['mapped'] for r in rows.values()),18)
        self.assertEqual(sum(not r['mapped'] and r['period']==0 for r in rows.values()),12)
        self.assertFalse(any(r['mapped'] and r['period'] for r in rows.values()))
        self.assertIn('532',rows['T34']['towerStatus'])
        self.assertEqual({k for k,r in rows.items() if r['towerStatus']=='始造，完工待考'},{'T38','T55'})
        self.assertIn('未加庄严',rows['T13']['towerStatus'])
        for name, count in [('temples',86),('plots',68),('gaps',2278)]:
            decoded=actual(explore.DIR+name+'.csv').decode('utf-8-sig')
            self.assertEqual(len(list(csv.reader(io.StringIO(decoded)))), count+1)
