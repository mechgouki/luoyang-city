"""Check the new illustration against the archived formal plate and source controls."""
import sys,unittest
from pathlib import Path
from xml.etree import ElementTree as ET
from collections import Counter
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'tools'))
import bird_r34 as pub
import plan_r33,plan_r339
def read(k):return (pub.SITE/k).read_bytes()
class City(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.info=pub.json.loads(read('build-info.json'))
        cls.anchors=pub.json.loads(read(pub.FOLDER+'anchors.json'))
        cls.plan=pub.json.loads(read('plan-r338/study.json'))
    def test_reversible(self):
        b,old=pub.restore(self.info,read)
        self.assertEqual(b['source_commit'],self.info['source_commit'])
        self.assertNotIn(pub.KEY,b)
        for name in pub.MUTABLE:
            self.assertEqual(pub.sha(old(name)),b['files_sha256'][name])
        for path,h in b['files_sha256'].items():
            if path.startswith(('plan-r339/','landscape-r32/','high-view-r30/')):self.assertEqual(pub.sha(read(path)),h)
        oldest,earlier=plan_r33.restore(self.info,read)
        self.assertIn('landscape_r32',oldest)
        for home in pub.MUTABLE[:2]:
            self.assertEqual(plan_r33.strip_home(read(home)),earlier(home))
            self.assertEqual(read(home).count(pub.NAV),1)
        self.assertEqual(plan_r339.verify(b,old)['gaps'],24)
    def test_sources(self):
        result=pub.verify(self.info,read)
        self.assertEqual(result['status'],'passed')
        self.assertEqual(result['new_water_links'],0)
        self.assertEqual(result['new_field_points'],0)
        self.assertEqual(Counter(q['grade']for q in self.anchors.values()),{'A':13,'B':9,'C':5,'D':472})
        self.assertEqual(pub.json.loads(read('release.json'))[pub.KEY],pub.metadata())
        for k in pub.FILES:self.assertEqual(pub.sha(read(pub.FOLDER+k)),self.info['files_sha256'][pub.FOLDER+k])
    def test_order(self):
        a={k:q['world']for k,q in self.anchors.items()}
        self.assertLess(a['P-HALL-001'][0],a['geo-taiji-hall-reference'][0])
        self.assertLess(a['geo-taiji-hall-reference'][0],a['P-HALL-002'][0])
        for pair in [('geo-taiji-hall-reference','r11-gate3-surviving-scale','r11-gate2-scale','geo-changhe-palace-gate','xuan-corridor','bridge-N','bridge-S'),
                     ('r11-yongning-YN11-BUDDHA-HALL','geo-yongning-pagoda-reference','r11-yongning-YN11-GATE-S')]:
            values=[a[k][1] for k in pair]
            self.assertEqual(sorted(values,reverse=True),values)
        axis=self.plan['segments']['R01-P02']['world']
        x,y=a['geo-yongning-pagoda-reference']
        delta=[xx+(X-xx)*(y-yy)/(Y-yy)-x for (xx,yy),(X,Y)in zip(axis,axis[1:]) if yy>=y>=Y]
        self.assertEqual(len(delta),1);self.assertAlmostEqual(delta[0],352.1,delta=1)
        for k in ('market_small','w_dashi'):self.assertEqual(a[k],self.plan['catalog'][k]['label_xy'])
        self.assertEqual(a['bridge-N'],self.plan['segments']['S26-YONG-CROSS']['world'][0])
        self.assertEqual(a['bridge-S'],self.plan['segments']['S26-YONG-CROSS']['world'][-1])
    def test_editable(self):
        svg=pub.gzip.decompress((pub.SRC/'atlas.svgz').read_bytes())
        root=ET.fromstring(svg)
        self.assertEqual(root.attrib['viewBox'],'0 0 9600 5400')
        ids=[t.get('id')for t in root.iter() if t.get('id')]
        self.assertEqual(len(ids),len(set(ids)))
        self.assertEqual([t.get('id') for t in root if t.get('data-kind')],pub.LAYERS)
        refs=set(t.get('{http://www.w3.org/1999/xlink}href')for t in root.iter())-{None}
        self.assertTrue(all(x.startswith('#') and x[1:]in ids for x in refs))
        self.assertTrue(all(len(t)>0 for t in root.findall('.//*[@data-eave]')))
        self.assertEqual(len(root.findall('.//*[@data-storey]')),9)
if __name__=='__main__':unittest.main()
