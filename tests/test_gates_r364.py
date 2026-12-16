"""Case, provenance and reversible publication tests on the material actually served."""
import csv
import io
import json
import math
from pathlib import Path
import sys
import unittest

sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'tools'))
import gates_r364 as pub
import plan_r33


def raw_read(k):
    return (pub.SITE/k).read_bytes()


class Gates(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        global read
        from panorama_r37 import restore
        cls.info,read=restore(json.loads(raw_read('build-info.json')),raw_read)
        cls.data=json.loads(read(pub.FOLDER+'review.json'))

    def test_release(self):
        report=pub.verify(self.info,read)
        self.assertEqual((report['pages'],report['endpoints'],report['ledger']),(7,12,16))
        self.assertEqual(json.loads(read('release.json'))['current_milestone'],pub.TITLE)
        earlier,old=pub.restore(self.info,read)
        self.assertEqual(pub.previous.verify(earlier,old)['regions'],10)
        self.assertEqual(earlier,json.loads(old('build-info.json')))
        self.assertEqual(pub.previous.restore(self.info,read)[0],pub.previous.restore(earlier,old)[0])
        immutable=set(earlier['files_sha256'])-set(pub.MUTABLE)
        for k in immutable:
            self.assertEqual(earlier['files_sha256'][k],self.info['files_sha256'][k])
        for k in ('index.html','v3.0-dual.html'):
            self.assertEqual(read(k).replace(pub.NAV,b''),old(k))
            self.assertEqual(plan_r33.strip_home(read(k)),plan_r33.strip_home(old(k)))

    def test_geometry(self):
        geom=json.loads(read(pub.GEOM))
        original={g['id']:g for g in geom['gaps']}
        self.assertEqual(len(original),24)
        pairs=[p for r in self.data['cases'].values() for p in r['gaps']]
        self.assertEqual([g['map_distance'] for g in pairs],[48.93,103.48,25.24,395.81,36.15,209.83])
        self.assertEqual(self.data['unresolved_coordinates'],['07','08','09'])
        self.assertNotIn('mark',self.data['cases']['08'])
        self.assertNotIn('mark',self.data['cases']['09'])
        self.assertEqual(self.data['cases']['08']['picture_only'],geom['anchors']['xuan-corridor']['pixel'])
        for r in self.data['cases'].values():
            by_id={s['id']:s for s in r['lines']}
            for g in r['gaps']:
                self.assertEqual(original[g['id']]['ends'],g['pixel'])
                self.assertEqual(original[g['id']]['source_ids'],g['segments'])
                self.assertAlmostEqual(math.dist(*g['ground']),g['map_distance'],delta=.0051)
                for space in ('ground','pixel'):
                    for i,pt in enumerate(g[space]):
                        path=by_id[g['segments'][i]][space]
                        self.assertIn(pt,[path[0],path[-1]])
                        self.assertNotIn(g[space][1-i],path)
        rows=list(csv.reader(io.StringIO(read(pub.FOLDER+'ends.csv').decode('utf-8-sig'))))
        self.assertEqual(len(rows),13)
        self.assertEqual([r[1] for r in rows[1:]],[g for g in pub.GAPS for _ in range(2)])

    def test_sources_and_index(self):
        d=self.data
        self.assertEqual([x['id'] for x in d['ledger']],[f'{i:02d}' for i in range(1,17)])
        self.assertEqual([x['version'] for x in d['ledger']],['36.2']*6+['36.4']*3+['36.3']*7)
        self.assertEqual({code for r in d['cases'].values() for _,_,refs in r['evidence'] for code in refs},set(d['sources']))
        self.assertTrue(all(v[2].startswith('http') for v in d['sources'].values()))
        self.assertEqual(d['new_gate_coordinates']+d['new_water_links']+d['new_crossings'],0)

    def test_corruption(self):
        for path in ('index.html','release.json',pub.GEOM,pub.FOLDER+'review.json',pub.FOLDER+'ends.csv',pub.FOLDER+'guide.pdf'):
            data=read(path)+b' '
            info={**self.info,'files_sha256':{**self.info['files_sha256'],path:pub.sha(data)}}
            with self.assertRaises(AssertionError):
                pub.verify(info,lambda k:data if k==path else read(k))
