"""Semantic and reversible R39 checks run after the complete R38 archive suite."""
import csv
import io
import json
from pathlib import Path
import sys
import unittest
import xml.etree.ElementTree as ET

sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'tools'))
import crossings_r39 as r


def read(key):
    return (r.SITE/key).read_bytes()


class Crossings(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.info = json.loads(read('build-info.json'))
        cls.rec = json.loads(read(r.FOLDER+'register.json'))
        cls.pairs = {p['id']:p for p in cls.rec['pairs']}

    def test_inventory_and_art(self):
        report = r.verify(self.info, read)
        self.assertLess(report['new_bytes'],9200000)
        old, reader = r.restore(self.info, read)
        self.assertEqual(r.prev.verify(old, reader)['master_sha256'],r.prev.MASTER)
        self.assertEqual(json.loads(read('release.json'))['current_milestone'],r.TITLE)
        self.assertEqual(len(self.rec['controls']),28)
        self.assertEqual(len(self.rec['eaves']),9)
        for key in ['index.html','v3.0-dual.html']:
            self.assertEqual(read(key).count(r.NAV.encode()),1)
            self.assertIn(r.prev.NAV.encode(),read(key))

    def test_finite_segments(self):
        self.assertEqual(r.intersection((0,0),(0,1),(-3,.5),(-1,.5)),(.5,1.5))
        self.assertIsNone(r.intersection((0,0),(0,1),(1,0),(1,1)))
        self.assertEqual(sum(p['intersects'] is True for p in self.pairs.values()),10)
        self.assertEqual({k:p['extension'] for k,p in self.pairs.items() if p['extension']},
                         {'D11':43.9,'D12':100.7})
        self.assertEqual(sum(p['intersects'] is None for p in self.pairs.values()),12)

    def test_identification(self):
        self.assertIn('北邙陵墓',self.rec['refs']['su'][0])
        self.assertIn('车辙',self.pairs['D18']['study'])
        self.assertIn('7.5',self.pairs['D07']['study'])
        self.assertIn('推测',self.pairs['D07']['study'])
        self.assertIn('东掖门',self.pairs['D19']['study'])
        self.assertIn('527',self.pairs['D01']['time'])
        self.assertIn('尚无把握',self.pairs['D24']['time'])
        self.assertEqual(len(self.rec['source_checks']),4)
        self.assertTrue(all(not p['join'] for p in self.pairs.values()))
        self.assertEqual(set(self.pairs),{f'D{i:02}' for i in range(1,25)})

    def test_plate_and_csv(self):
        plate = ET.fromstring(read(r.FOLDER+'sheet.svg'))
        self.assertEqual(plate.get('viewBox'),'0 0 3364 2376')
        for g in plate.findall('.//*[@data-gap]'):
            self.assertEqual([[float(a.get(k)) for k in ('cx','cy')] for a in g],
                             self.pairs[g.get('data-gap')]['plan'])
        labels = plate.findall('.//*[@data-label]')
        self.assertCountEqual([e.get('data-label') for e in labels],self.pairs)
        csv_rows = list(csv.DictReader(io.StringIO(read(r.FOLDER+'gaps.csv').decode('utf-8-sig'))))
        self.assertEqual([p['编号'] for p in csv_rows],list(self.pairs))
        self.assertTrue(all(p['R39 新增接线']=='无' and 'https://' in p['参读链接'] for p in csv_rows))
        old = ET.fromstring(read('plan-r339/plan.svg'))
        for name in ('layer-water','layer-roads','layer-sites','layer-walls'):
            xpath = './/*[@id="'+name+'"]/*[@data-panel="city"]'
            self.assertEqual(ET.tostring(old.find(xpath)),ET.tostring(plate.find(xpath)))
