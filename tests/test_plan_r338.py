"""Regression, graph and evidence checks on the published R33.8 inventory."""
import csv,io,json,sys,unittest
from pathlib import Path
from collections import Counter
from xml.etree import ElementTree as ET
from zipfile import ZipFile
root=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(root/'tools'))
import plan_r338 as pub
import plan_r33 as previous
from r338_audit import crossing,locate
def read(path):return (root/'_site'/path).read_bytes()

class Districts(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.info=json.loads(read('build-info.json'))
        cls.d=json.loads(read('plan-r338/study.json'))
        cls.old=json.loads(read('plan-r33/study.json'))
        cls.cat=cls.d['catalog']
    def test_release(self):
        result=pub.verify(self.info,read)
        self.assertEqual((result['bundle_files'],result['pages'],result['tables']),(62,28,14))
        info,back=pub.restore(self.info,read)
        self.assertEqual(previous.verify(info,back)['plates'],12)
        for path in pub.MUTABLE[:2]:
            self.assertEqual(read(path).count(pub.NAV),1)
            self.assertEqual(read(path).replace(pub.NAV,b''),back(path))
        with ZipFile(io.BytesIO(read('plan-r338/offline.zip'))) as z:
            self.assertIn(b'href="inner/index.html"',z.read('index.html'))
            self.assertEqual(z.read('inner/index.html'),read('plan-r33/index.html'))
            self.assertEqual(z.read('inner/atlas.pdf'),read('plan-r33/atlas.pdf'))
    def test_coverage(self):
        for key in ['features','segments','water','axis','gates','sides']:
            self.assertEqual(self.d[key],self.old[key])
        self.assertEqual(set(self.cat),set(self.old['catalog']))
        self.assertEqual(sum(q['placement_group']=='unplaced' for q in self.cat.values()),165)
        for k,q in self.cat.items():
            before=self.old['catalog'][k]
            for field in ['original','feature_ids','source_ref','source_url','temporal_state','placement_group']:
                self.assertEqual(q[field],before[field])
            if k.startswith('ic_'):self.assertEqual(q['label_xy'],before['label_xy'])
            if q['placement_group']=='unplaced':self.assertIsNone(q['label_xy'])
        self.assertEqual(len(self.d['relations']),302)
        self.assertEqual(Counter(x['status'] for x in self.d['relations']),{'方向相符':129,'关系记录':96,'留待对读':77})
    def test_west_and_east(self):
        c=self.cat
        for k in ['w_baoguang','w_fayun']:
            self.assertLess(c[k]['original'][1],-900)
            self.assertGreater(c[k]['label_xy'][1],-820)
        self.assertLess(c['w_baima_xiyang']['label_xy'][1],-1000)
        self.assertIsNone(c['r_baima_chanjian']['label_xy'])
        self.assertEqual(c['w_yangu']['label_xy'],c['w_zhishang']['label_xy'])
        self.assertNotEqual(c['w_dajue']['label_xy'],c['w_yinian']['label_xy'])
        self.assertTrue(all(c[k]['label_xy'] is None for k in ['bridge_eaststone','bridge_jianchun','bridge_qili','w_changfenqiao','v2_horsemarket','w_qianjin']))
        self.assertEqual([self.d['local']['S26-H4-'+k]['raw'][0] for k in ['MKT-CROSS','B02','B03','QILI-OUT']],[[198,168],[196,199],[760,175],[747,208]])
        self.assertGreater(c['li_zhihuo']['label_xy'][1],c['market_small']['label_xy'][1])
    def test_south_north(self):
        c=self.cat
        self.assertEqual(c['market_fish']['region'],'城南与洛南')
        self.assertTrue(all(c[k]['label_xy'] is None for k in ['market_sitong','market_fish','v3_mingtang','v3_biyong','n_wenyi','mangshan','n_qixianwu']))
        self.assertEqual(c['bridge_yong']['carrier'],'S26-YONG-CROSS')
        self.assertEqual(c['n_ningxuan']['label_xy'],c['n_yongping']['label_xy'])
        self.assertEqual(c['n_qixianwu']['phase'],'仅存名号')
        self.assertEqual(len([q for q in c.values() if q['phase']=='宅在寺先']),7)
        self.assertEqual(len(set(tuple(c[k]['label_xy']) for k in c if k.startswith('guan_'))),1)
        for q in self.d['terrain']['profiles']:
            self.assertEqual(len(q['points']),121)
            self.assertEqual(q['points'][-1]['km'],21.6)
            self.assertTrue(all(p['lat']>r['lat'] for p,r in zip(q['points'],q['points'][1:])))
    def test_geometry(self):
        self.assertIsNone(crossing((0,0),(1,0),(1.001,0),(2,0)))
        self.assertEqual(crossing((0,0),(2,2),(0,2),(2,0)),('交叉',[1,1]))
        self.assertEqual(crossing((0,0),(3,0),(1,0),(2,0))[0],'共线重叠')
        self.assertEqual(locate([0,1],[[0,0],[1,0],[1,1],[0,1],[0,0]]),0)
        self.assertEqual(self.d['gaps'][:19],self.old['gaps'])
        self.assertEqual([p['id'] for p in self.d['gaps'][19:]],['D20','D21','D22','D23','D24'])
        graph=self.d['network']
        self.assertEqual(graph['tests'],{'路路':1094,'路水':439})
        self.assertEqual((len(graph['contacts']),len(graph['components'])),(23,127))
        self.assertEqual(sorted(k for comp in graph['components'] for k in comp['lines']),sorted(k for k,v in self.d['segments'].items() if v['domain']=='road' and len(v['world'])>1))
        for q in graph['contacts']:
            self.assertEqual(self.d['segments'][q['a']]['frame'],self.d['segments'][q['b']]['frame'])
        self.assertEqual(len(self.d['incursions']),16)
        self.assertEqual(len({tuple(sorted([p['a'],p['b']])) for p in self.d['pairs']}),136)
        self.assertEqual(Counter(p['kind'] for p in self.d['pairs']),{'重叠':9,'分离':127})
        self.assertEqual(sum(q['kind']=='尺度参照' for q in self.d['areas']),4)
    def test_sheets(self):
        d=self.d
        keys=set().union(*(d[k] for k in ('catalog','roads','segments','features','junctions','local')))
        keys.update(p['id'] for p in d['gates']+d['gaps']+d['network']['contacts'])
        shapes=0
        for v in d['views']:
            svg=ET.fromstring(read('plan-r338/'+v[0]+'.svg'))
            self.assertEqual(svg.get('data-view'),v[0])
            self.assertFalse(set(v[13].split())-keys)
            self.assertFalse(set(v[12].split())-set(d['sources']))
            self.assertFalse({e.get('data-key') for e in svg.iter() if e.get('data-key')}-keys)
            self.assertEqual(any(e.get('id')=='scale' for e in svg.iter()),bool(v[6]))
            shapes+=bool(v[6])
        self.assertEqual(shapes,12)
        for name,count in [('places',339),('relations',302),('side',129),('terrain',363),('conflicts',152),('junctions',72),('roads',84)]:
            data=read('plan-r338/'+name+'.csv').decode('utf-8-sig')
            self.assertEqual(len(list(csv.DictReader(io.StringIO(data)))),count)

