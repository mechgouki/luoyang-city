import json,sys,unittest,io,csv,math
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'tools'))
import study_r35 as pub
import plan_r33

def read(k):return (pub.SITE/k).read_bytes()
def src(k):return read(pub.FOLDER+k)
class Study(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.info=json.loads(read('build-info.json'))
    def test_release(self):
        report=pub.verify(self.info,read)
        self.assertEqual(report['status'],'passed')
        self.assertGreaterEqual(report['architecture_layers'],120)
        self.assertEqual(report['outside'],['bridge_s'])
        self.assertEqual(json.loads(read('release.json'))[pub.KEY],pub.metadata())
        for k in pub.FILES:self.assertEqual(self.info['files_sha256'][pub.FOLDER+k],pub.sha(src(k)))
    def test_reverse(self):
        from quarters_r353 import restore as restore_quarters
        info,read_study=restore_quarters(self.info,read)
        prior,old=pub.restore(info,read_study)
        self.assertNotIn(pub.KEY,prior)
        self.assertIn('bird_r34',prior)
        for h in pub.MUTABLE[:2]:
            self.assertEqual(read(h).count(pub.NAV),1)
            self.assertEqual(read_study(h).replace(pub.NAV,b''),old(h))
            self.assertEqual(plan_r33.strip_home(read(h)),plan_r33.strip_home(old(h)))
        self.assertEqual(read('high-view-r30/shengshi.webp'),src('ref/home.webp'))
        for k,h in prior['files_sha256'].items():
            if k.startswith(('bird-r34/','plan-r339/','high-view-r30/','landscape-r32/')):self.assertEqual(pub.sha(read(k)),h)
    def test_ground_and_comparison(self):
        a=json.loads(src('data/frame.json'))
        points=a['points']
        self.assertEqual([q['id']for q in points[4:8]],['taiji_base','changhe','yongning_base','yongning_s_gate'])
        self.assertEqual(points[5]['observed'][1]-points[4]['observed'][1],193)
        self.assertAlmostEqual(points[5]['projected'][1]-points[4]['projected'][1],76.7,delta=.1)
        self.assertEqual(a['stats']['check_observed'],87.1)
        self.assertEqual(len(list(csv.DictReader(io.StringIO(src('data/residuals.csv').decode('utf-8-sig'))))),22)
        self.assertEqual(len(json.loads(src('ref/independent.json'))),16)
        self.assertGreater(points[-1]['projected'][1],941)
        self.assertEqual(points[-1]['role'],'scenario')
        self.assertLess(points[6]['world'][0],points[5]['world'][0])
        self.assertLess(points[7]['world'][1],points[6]['world'][1])
    def test_art(self):
        for k in ['paper','opacity','profiles','types','gaps']:
            self.assertIn(k.encode(),src('index.html'))
        self.assertEqual(src('draw/tower.svg').count(b'data-storey='),9)
        self.assertEqual(src('draw/tower.svg').count(b'data-eave='),9)
        self.assertIn(b'farm-workshop-',src('draw/farm.svg'))
        for item in json.loads(src('evidence/sources.json')):
            self.assertTrue(item['url'].startswith(('https://','http://')) and item['limit'] and item['supports'])
            self.assertIn(item['id'].encode(),src('evidence/sources.md'))
