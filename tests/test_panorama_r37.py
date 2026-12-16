"""The served R37 release must preserve R36 and reproduce the whole JPEG."""
import json
from pathlib import Path
import subprocess
import sys
import unittest
from zipfile import ZipFile

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'tools'))
import panorama_r37 as pub
import plan_r33


def read(path):
    return (pub.SITE/path).read_bytes()


class Panorama(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.info = json.loads(read('build-info.json'))
        cls.data = json.loads(read(pub.FOLDER + 'register.json'))

    def test_reversible(self):
        report = pub.verify(self.info, read)
        self.assertEqual(report['master_bytes'], 37325323)
        self.assertEqual(len(report['stages']), 8)
        self.assertEqual(json.loads(read('release.json'))['current_milestone'], pub.TITLE)
        earlier, old = pub.restore(self.info, read)
        self.assertEqual(earlier, json.loads(old('build-info.json')))
        self.assertEqual(pub.previous.verify(earlier, old)['ledger'], 16)
        self.assertEqual(pub.previous.restore(self.info, read)[0], pub.previous.restore(earlier, old)[0])
        for k in set(earlier['files_sha256']) - set(pub.MUTABLE):
            self.assertEqual(earlier['files_sha256'][k], self.info['files_sha256'][k])
        for k in ('index.html', 'v3.0-dual.html'):
            self.assertEqual(read(k).count(pub.NAV), 1)
            self.assertEqual(pub.homepage(read(k), True), old(k))
            self.assertEqual(plan_r33.strip_home(read(k)), plan_r33.strip_home(old(k)))

    def test_status(self):
        with ZipFile(pub.SITE/'study-r35/data/QGIS.zip') as z:
            cat = json.loads(z.read('rebuild/inputs/plan.json'))['catalog']
        self.assertEqual([cat[k]['placement_group'] for k in self.data['separate_studies']], ['candidate']*2)
        self.assertIn('五层塔无独立落成年', cat['ic_yaoguang']['temporal_note'])
        self.assertIn('始造七层塔', cat['v3_jingming']['temporal_note'])
        scenes = read(pub.FOLDER+'scenes.js').decode()
        for s in ('卷一', '始造七层塔', '具体进度未定', '大市南缘', 'D15', 'D16'):
            self.assertIn(s, scenes)
        self.assertEqual(len(self.data['eaves']), 9)
        self.assertEqual(len(self.data['protected_disks']), 48)
        self.assertEqual(len({r[2] for r in self.data['protected_disks']}), 48)
        self.assertEqual({w['name'] for w in self.data['art']}, set(
            'mang westwater bend shoals fields craft mansions dashi western gardens street axis yaoguang jingming'.split()))
        for a in self.data['art']:
            x,y,w,h = a['frame']
            l,t,r,b = a['mask_bbox']
            self.assertTrue(0 <= x <= l < r <= x+w <= 15360)
            self.assertTrue(0 <= y <= t < b <= y+h <= 8640)
            self.assertTrue(0 < a['covered'] <= (r-l)*(b-t))

    def test_browser_codec(self):
        subprocess.run(['node', '-e', """
          const fs=require('fs'), assert=require('assert').strict, {createHash}=require('crypto')
          const {tiles,city}=require('./strips.js')
          const files=fs.readdirSync('map').sort().map(k=>fs.readFileSync('map/'+k))
          assert.throws(()=>city(files.slice(1)))
          const jpeg=city(files)
          assert.equal(createHash('sha256').update(jpeg).digest('hex'),require('./register.json').master.sha256)
          assert(tiles(jpeg).every((v,i)=>files[i].equals(v)))
          assert.equal(require('vm').runInNewContext(fs.readFileSync('scenes.js','utf8')+';new Set(scenes37.map(x=>x[0])).size'),20)
        """], cwd=pub.SITE/pub.FOLDER, check=True)

    def test_restore_reads_all_declared_assets(self):
        seen = set()
        def tracking_reader(k):
            seen.add(k)
            return read(k)
        pub.restore(self.info, tracking_reader)
        announced = {k for k in self.info['files_sha256'] if k.startswith(pub.FOLDER)}
        self.assertEqual(seen, announced | set(pub.MUTABLE))
        target = pub.FOLDER+'axis/02.webp'
        with self.assertRaises(AssertionError):
            pub.restore(self.info, lambda k: read(k) + (b'!' if k == target else b''))

    def test_tampering(self):
        for path in ('index.html','release.json',pub.FOLDER+'archive/release.json',pub.FOLDER+'map/31.jpg'):
            bad = read(path)+b' '
            with self.assertRaises(AssertionError):
                loader = lambda k: bad if k == path else read(k)
                if path.endswith('jpg'):
                    pub.check_tiles(loader)
                else:
                    pub.restore(self.info,loader)
