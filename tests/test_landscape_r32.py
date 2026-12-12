"""Replay the R32.2 review against R30/R31 and the archived homepage."""
import json
from pathlib import Path
import sys
import unittest
from xml.etree import ElementTree as ET

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT/'tools'))
import landscape_r32 as app


def read(path):
    return (ROOT/'_site'/path).read_bytes()


class LandscapeReview(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.d = json.loads(read('landscape-r32/study.json'))
        cls.guards = {g['id']:g for g in cls.d['guards']}

    def test_full_replay_and_single_home(self):
        info = json.loads(read('build-info.json'))
        actual = app.verify(info,read)
        self.assertEqual(actual['status'],'passed')
        self.assertEqual(actual['blocked_overlaps'],0)
        prior,old = app.restore(info,read)
        self.assertTrue('outer_r31' in prior and 'landscape_r32' not in prior)
        for path in app.MUTABLE[:2]:
            self.assertEqual(app.strip_home(read(path)),old(path))
            self.assertEqual(read(path).count(b'data-home-primary-image'),1)

    def test_complete_lines_and_gaps(self):
        high=json.loads(read('high-view-r30/study.json'))
        self.assertEqual(len(high['segments']),197)
        for k,v in high['segments'].items():
            self.assertEqual(self.guards[k]['path'],v['world'])
        for name in ('R01','R02'):
            parts=[self.guards[name+'-P0'+str(i)]['path'] for i in (1,2,3)]
            for a,b in zip(parts,parts[1:]):
                self.assertNotEqual(a[-1],b[0])
        self.assertEqual(len([k for k in self.guards if k.startswith(app.YN+'WALL-')]),7)
        self.assertFalse(any(k.startswith(app.YN+'GATE-N') for k in self.guards))

    def test_placement_clearances_and_boundary_cases(self):
        idx=app.make_index(self.d['guards'])
        for p in self.d['placements']:
            self.assertIsNone(app.collision(p['footprint'],idx),p['id'])
            self.assertEqual(p['grade'],'B' if p['group']=='P-HALL' else 'D')
        for x,y in [(502,-859),(138,-1595),(505,-901),(489,-1450),(236,-1619)]:
            self.assertIsNotNone(app.collision(app.rect(x,y,6,6),idx))
        box=app.rect(0,0,4,4)
        self.assertTrue(app.hit(box,[[-5,0],[5,0]],0,False))
        self.assertTrue(app.hit(box,[[3,0]],1,False))
        self.assertFalse(app.hit(box,[[3.1,0]],1,False))
        self.assertEqual({p['kind'] for p in self.d['placements'] if p['group'].startswith('T-')},
                         {'pine','broad','bamboo','herb','roof'})

    def test_tower_and_temple_markers(self):
        root=ET.fromstring(read('landscape-r32/temple.svg'))
        tower=next(el for el in root.iter() if el.get('data-key')==app.YN+'TOWER-PLINTH'
                   and el.get('data-layer')=='mass')
        self.assertEqual(sum('data-storey' in el.attrib for el in tower),9)
        east=[el for el in root.iter() if el.get('data-key')==app.YN+'GATE-E-MARK']
        self.assertEqual([el.get('data-layer') for el in east],['source'])
