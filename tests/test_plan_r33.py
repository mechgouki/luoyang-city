"""R33 invariants over the deployed asset tree."""
from pathlib import Path
import sys
import json
from collections import Counter
import unittest
from xml.etree import ElementTree as ET
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/'tools'))
import plan_r33 as app
from r33_model import at, WEST, EAST, YN

def read(k):return (ROOT/'_site'/k).read_bytes()

class Plan(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.info=json.loads(read('build-info.json'))
        cls.d=json.loads(read('plan-r33/study.json'))

    def test_round_trip(self):
        self.assertEqual(app.verify(self.info,read)['bundle_files'],26)
        prev,get=app.restore(self.info,read)
        self.assertIn('landscape_r32',prev)
        for k in app.MUTABLE[:2]:
            self.assertEqual(app.strip_home(read(k)),get(k))
            self.assertEqual(read(k).count(app.NAV),1)
            self.assertEqual(read(k).count(b'data-home-primary-image='),1)

    def test_base(self):
        old=json.loads(read('high-view-r30/study.json'))
        self.assertEqual({k:v['world'] for k,v in old['segments'].items()},
                         {k:v['world'] for k,v in self.d['segments'].items()})
        self.assertEqual(Counter(q['placement_group'] for q in self.d['catalog'].values()),
                         {'candidate':163,'unplaced':165,'source':11})
        self.assertEqual(Counter(r['disposition'] for r in self.d['water']),{'map':14,'point':9,'text':8})

    def test_lines_and_gates(self):
        self.assertEqual(len(set(g['key'] for g in self.d['gates'])),13)
        self.assertEqual([g['id'] for g in self.d['gates'] if g['grade']=='未定位'],['M06','M07','M09'])
        self.assertEqual(sum(len(g['gaps']) for g in self.d['gates']),10)
        self.assertEqual(sum(g['diff'] is not None for g in self.d['gates']),9)
        self.assertIsNone(at(self.d['segments'],'R01-P01 R01-P02',-901,1))
        self.assertIsNone(at(self.d['segments'],'R26-P73-H2-1 R26-P73-H2-2',1650))
        self.assertEqual([r['id'] for r in self.d['gaps'][-7:]],['D'+str(i) for i in range(13,20)])
        self.assertEqual(len([p for p in self.d['cross'] if p['spread'] is not None]),84)

    def test_layout(self):
        rows=self.d['catalog']
        self.assertEqual(Counter(r['placement_group'] for k,r in rows.items() if k.startswith('ic_')),
                         {'candidate':76,'unplaced':31,'source':4})
        self.assertEqual(len([r for r in rows.values() if r['label_xy']!=r['original']]),32)
        self.assertTrue(all(r['side']==r['now'] for r in self.d['sides']))
        self.assertEqual(sum(r['prior']!=r['side'] and r['prior']!='无笔' for r in self.d['sides']),18)
        self.assertEqual(sum(r['prior']=='无笔' for r in self.d['sides']),6)
        self.assertEqual(Counter(r['status'] for r in self.d['relations']),{'方向相符':56,'留待对读':29,'关系记录':26})
        for side in (WEST,EAST):
            coords=[rows['ic_'+k]['label_xy'][1] for k in side]
            self.assertTrue(all(a>b for a,b in zip(coords,coords[1:])))
        self.assertIsNone(rows['ic_duanhui_house']['label_xy'])
        self.assertEqual(rows['ic_jianzhong']['label_xy'],rows['ic_liuteng_house']['label_xy'])
        self.assertEqual(rows['ic_jianzhong']['family'],'宅第')

    def test_svg_evidence(self):
        keys={e.get('data-key') for e in ET.fromstring(read('plan-r33/temple.svg')).iter() if e.get('data-key')}
        self.assertEqual(len([k for k in keys if k.startswith(YN+'WALL-')]),7)
        self.assertNotIn(YN+'GATE-N',keys)
        self.assertIn(YN+'GATE-E-MARK',keys)
        self.assertFalse(any('ic_sanji_jinyang' in k for k in keys))
        for view in app.VIEWS:
            self.assertEqual(ET.fromstring(read('plan-r33/'+view[0]+'.svg')).get('data-view'),view[0])
