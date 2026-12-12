"""R31 keeps graph observations, local panels and regional placements distinct."""
import json
from pathlib import Path
import sys
import unittest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT/'tools'))
import outer_r31 as publication


def read(path):
    return (ROOT/'_site'/path).read_bytes()


class OuterStudy(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.data = json.loads(read('outer-r31/study.json'))

    def test_published_reproduction(self):
        info = json.loads(read('build-info.json'))
        report = publication.verify(info, read)
        self.assertEqual(report['status'], 'passed')
        prior, old = publication.restore(info, read)
        for path in publication.MUTABLE[:2]:
            self.assertEqual(old(path), publication.strip_home(read(path)))
            self.assertEqual(read(path).count(b'data-home-primary-image'), 1)
        self.assertEqual(prior['high_view_r30']['art_version'], info['outer_r31']['art_version'])

    def test_source_space_audit(self):
        f = publication.intersects
        self.assertTrue(f((0, 1), (4, 1), (2, 0), (2, 2)))
        self.assertTrue(f((0, 1), (4, 1), (4, 1), (6, 1)))
        self.assertFalse(f((0, 1), (4, 1), (5, 1), (6, 1)))
        self.assertFalse(publication.offset((6, 1), [[0, 1], [4, 1]])['inside'])
        d = self.data
        self.assertEqual({g['road'] for g in d['tests']}, {k for rows in d['roads'].values()
                         for k in rows if k.startswith('LR')})
        self.assertEqual({g['water'] for g in d['tests']}, {k for k in d['groups']['water'] if k.startswith('LW')})
        for g in d['tests']:
            for k in ('road', 'water'):
                self.assertEqual(g['frame'], d['segments'][g[k]]['frame'])
        self.assertEqual([g['left'] for g in d['gaps'] if '超出' in g['status']], ['LW01', 'LW02'])

    def test_local_panels(self):
        d = self.data
        for area in ('pond', 'east', 'west', 'canal'):
            self.assertFalse(any(d['segments'][k]['world'] for k in d['groups'][area]))
        for a, b, delta in [('B02', 'MKT-CROSS', 31), ('QILI-OUT', 'B03', 33)]:
            y = lambda key: d['segments']['S26-H4-'+key]['raw'][0][1]
            self.assertEqual(y(a)-y(b), delta)
        self.assertEqual(sum(k.startswith('H4-R31-') for k in d['segments']), 8)
        self.assertIn([433, 78], [s['xy'] for s in d['shared']])
        self.assertFalse(any(s['raw'][0] == s['raw'][-1] for k, s in d['segments'].items()
                             if k in d['groups']['pond']))

    def test_group_markers_do_not_locate_members(self):
        places = self.data['places']
        self.assertIsNone(places['object-w_dahuo']['point'])
        self.assertIsNone(places['object-w_tongshang']['point'])
        self.assertIsNotNone(places['group-market-east-wards']['point'])
        self.assertEqual(places['object-w_dajue']['point'], places['object-w_yinian']['point'])
        self.assertEqual(sum(p['kind'] == 'market' and p['point'] is not None for p in places.values()), 2)
        self.assertEqual(sum(p['kind'] == 'temple' and p['point'] is not None for p in places.values()), 17)
        self.assertEqual(sum(p['kind'] == 'ward' and p['point'] is not None for p in places.values()), 13)
