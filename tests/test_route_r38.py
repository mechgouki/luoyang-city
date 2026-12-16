"""R38 semantics, integrity of the full download and backwards compatibility."""
import json
import sys
from pathlib import Path
import subprocess
import unittest

sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'tools'))
import route_r38 as r
from plan_r33 import strip_home


def read(k):
    return (r.SITE/k).read_bytes()


class ImperialRoute(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.info=json.loads(read('build-info.json'))
        cls.record=json.loads(read('route-r38/register.json'))
        cls.guide=json.loads(read('route-r38/guide.js').decode().removeprefix('const Guide38=').rstrip(';\n'))

    def test_preserve(self):
        report=r.verify(self.info,read)
        self.assertEqual(report['master_bytes'],37757995)
        self.assertLess(report['new_bytes'],5650000)
        prior,before=r.restore(self.info,read)
        self.assertEqual(r.previous.verify(prior,before)['master_sha256'],r.previous.MASTER)
        self.assertEqual(prior,json.loads(before('build-info.json')))
        self.assertEqual(json.loads(read('release.json'))['current_milestone'],r.TITLE)
        for path in ['index.html','v3.0-dual.html']:
            self.assertEqual(read(path).count(r.NAV.encode()),1)
            self.assertEqual(strip_home(read(path)),strip_home(before(path)))
            self.assertIn(r.previous.NAV,read(path))

    def test_route(self):
        self.assertEqual([s[0] for s in self.guide['tour']],['tour'+str(i) for i in range(1,9)])
        self.assertEqual(self.guide['zones'][0][4:6],self.guide['zones'][1][4:6])
        self.assertCountEqual([n for z in self.guide['zones'] for n in z[8]],r.CHANGED)
        self.assertEqual(len(self.guide['reviews']),24)
        for k,record in self.guide['reviews'].items():
            self.assertFalse(record['join'])
            self.assertEqual(len(record['ends']),2)
            self.assertEqual(len(record['ids']),2)
            for s in record['ids']:
                self.assertTrue(all(self.guide['lines'][s][t] for t in ('frame','locator','period','url')))
        self.assertIn('宫城',self.guide['reviews']['D06']['reading'])
        self.assertIn('题签',self.guide['reviews']['D15']['reading'])
        self.assertIn('孝昌三年',self.guide['reviews']['D23']['reading'])
        self.assertEqual(self.guide['tour'][1][8],['D16','D15'])

    def test_catalogue(self):
        rows=self.guide['entries']
        self.assertEqual(len(rows),339)
        keys={p['id'] for p in json.loads(read('plan-r339/index.html').decode().split(
            'id="dataset">')[1].split('</script>')[0])['rows']}
        self.assertTrue(keys.issuperset(rows))
        for s in self.guide['tour']+self.guide['zones']:self.assertIn(s[7],keys)
        for k,v in rows.items():
            if v[4] in ('仅录文献','分期附记'):self.assertEqual(v[-2:],[None,None])
            if v[4]=='方位候选':self.assertIsNone(v[-1])
            if v[4]=='图源参照':self.assertEqual(v[-1] in r.SOURCE_KEYS,True)
        self.assertIsNone(rows['gate_xuanyang'][-2])
        self.assertEqual({k for k,v in rows.items() if v[4]=='方位候选' and not v[-2]},
            set('guan_jinling guan_yanran guan_fusang guan_yanzi li_guizheng li_guide li_muhua li_muyi'.split()))

    def test_download(self):
        subprocess.run(['node','-e',"""
const fs=require('fs'),S=require('./strips.js'),d=require('./register.json'),assert=require('assert/strict');
const read=f=>fs.readFileSync(f),sha=b=>require('crypto').createHash('sha256').update(b).digest('hex');
let parts=Array.from({length:90},(_,i)=>read('../panorama-r37/map/'+String(i).padStart(2,'0')+'.jpg'));
assert.equal(sha(S.city(parts)),d.base_sha256);
for(const {tile,rows:[start,n],sha256} of d.art){
  const p=S.split(parts[tile],1536,960),patch=S.split(read('cuts/'+tile+'.jpg'),1536,n*16);
  p.parts.splice(start,n,...patch.parts);parts[tile]=S.pack(p,p.parts,1536,960);
  assert.equal(sha(parts[tile]),sha256);
}
const city=S.city(parts);
assert.equal(sha(city),d.master_sha256);
assert.deepEqual(S.tiles(city).map(sha),parts.map(sha));
"""],cwd=r.SITE/r.FOLDER,check=True)
