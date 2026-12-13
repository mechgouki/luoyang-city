"""Cross-check paper and GIS against the inherited source, including omissions."""
from pathlib import Path
import sys,sqlite3,struct,unittest,itertools,tempfile
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'tools'))
from plan_r339 import *
from r339_map import boxover

def read(k):return (SITE/k).read_bytes()
class Publication(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.info=json.loads(read('build-info.json'));cls.d=json.loads(read(PRIOR+'study.json'))
        cls.root=ET.fromstring(read(FOLDER+'plan.svg'))
        cls.drawing=Drawing(cls.d)
    def test_reversible(self):
        prior,old=restore(self.info,read)
        assert KEY not in prior and 'plan_r338' in prior
        for path,digest in prior['files_sha256'].items():
            if path.startswith(('plan-r33/','plan-r338/','high-view-r30/')):assert sha(read(path))==digest,path
        for k in MUTABLE:assert sha(old(k))==prior['files_sha256'][k]
        assert json.loads(read('release.json'))[KEY]==metadata()
        assert read('index.html').count(NAV)==read('v3.0-dual.html').count(NAV)==1
    def test_earlier_entrypoints(self):
        import plan_r33,plan_r338
        before,read_inner=plan_r338.restore(self.info,read)
        assert 'plan_r33' in before and 'plan_r338' not in before and KEY not in before
        oldest,read_landscape=plan_r33.restore(self.info,read)
        assert 'landscape_r32' in oldest and 'plan_r33' not in oldest
        for k in MUTABLE[:2]:
            assert NAV not in read_inner(k)
            assert plan_r33.strip_home(read(k))==read_landscape(k)
    def test_edition(self):
        q=verify(self.info,read)
        assert q['records']==616 and q['gaps']==24 and q['views']==9
        assert q['new_field_points']==q['new_water_links']==0
        for k in FILES:
            assert sha(read(FOLDER+k))==self.info['files_sha256'][FOLDER+k]
        assert not b'@@' in read(FOLDER+'index.html')
        assert read(FOLDER+'gaps.csv')==read(PRIOR+'gaps.csv')
    def test_coverage(self):
        records={p['id']:p for p in rows(self.d)}
        r=list(csv.reader(io.StringIO(read(FOLDER+'places.csv').decode('utf-8-sig'))))
        assert len(r)==340 and {q[0]for q in r[1:]}==set(records)
        assert {k for k,v in records.items() if v['role']=='方位候选' and k not in self.drawing.labels}=={'ic_zhaoyi_pool','ic_wangyi_house','ic_jingyang_hill'}
        ids={q.get('data-key') for q in self.root.iter() if q.get('data-key')}
        assert ids<=set(index(self.d))
        for k,p in records.items():
            if p['role'] in ('仅录文献','分期附记'):assert k not in ids and not p['xy'] and k not in self.drawing.labels
            if p['role']=='路水图段':assert set(p['carrier'])<=ids and not p['xy'],k
            if p['role']=='图源参照':assert k in ids
        assert len(self.drawing.checks)==150
        for p,q in itertools.combinations(self.drawing.checks,2):
            if p[0]==q[0]:assert not boxover(p[3],q[3],0),(p,q)
    def test_sheet(self):
        assert (self.root.get('width'),self.root.get('height'))==('841mm','594mm')
        assert len(self.root.findall('./{*}g'))==15
        assert not self.root.findall('.//{*}image')
        assert len(self.root.findall('.//{*}text'))>200
        gap=self.root.find(".//*[@id='layer-gaps']")
        assert gap.get('style')=='display:none'
        assert len(gap.findall('.//{*}circle'))==72 and not gap.findall('.//{*}polyline')
        assert {g.get('data-key')for g in gap.iter() if g.get('data-key')}=={q['id'] for q in self.d['gaps']}
        for q in self.root.iter():
            if q.get('data-also'):
                a=self.d['catalog'][q.get('data-key')]['label_xy']
                assert a and all(self.d['catalog'][k]['label_xy']==a for k in q.get('data-also').split())
    def test_qgis(self):
        with ZipFile(io.BytesIO(read(FOLDER+'gis.zip'))) as z,tempfile.TemporaryDirectory() as td:
            counts=json.loads(z.read('frame.json'))['counts']
            with ZipFile(io.BytesIO(z.read('Luoyang.qgz'))) as q:
                project=q.read('Luoyang.qgs')
                assert b'/workspace/' not in project and b'/tmp/' not in project
                assert project.count(b'./Luoyang.gpkg')>=23 and len(ET.fromstring(project).findall('.//projectlayers/maplayer'))==23
            db=Path(td)/'copy.gpkg';db.write_bytes(z.read('Luoyang.gpkg'))
            conn=sqlite3.connect(db)
            try:
                assert conn.execute('pragma integrity_check').fetchone()[0]=='ok'
                tables={r[0] for r in conn.execute('select table_name from gpkg_contents')}
                assert set(counts)==tables and len(tables)==23
                for k,n in counts.items():
                    assert k.isidentifier() and conn.execute('select count(*) from '+k).fetchone()[0]==n
                assert [counts[k] for k in ('candidate','source','old_signs','breaks','catalogue','relations')]==[135,14,148,48,339,302]
                def ids(k):return {v[0]for v in conn.execute('select uid from '+k)}
                def points(k):
                    return {uid:list(struct.unpack('<dd',g[13:]))for uid,g in conn.execute('select uid,geom from '+k)}
                assert ids('catalogue')==set(self.d['catalog'])
                assert ids('relations')=={r['id']for r in self.d['relations']}
                assert set.union(*(ids(k) for k in 'axis street gate bridge south localroad river ditch r_compare w_compare marks notes'.split()))==set(self.d['segments'])
                assert set.union(*(ids(k) for k in 'source parts detail wall edge scales old_signs'.split()))==set(self.d['features'])
                assert points('candidate')=={v['id']:v['xy'] for v in rows(self.d) if v['role']=='方位候选'}
                assert points('breaks')=={v['id']+'-'+a:p for v in self.d['gaps'] for a,p in zip('AB',v['points'])}
                wkt=conn.execute("select definition from gpkg_spatial_ref_sys where srs_id=(select srs_id from gpkg_contents where table_name='wall')").fetchone()[0]
                assert all(x in wkt for x in ['Azimuthal_Equidistant','6378140','298.257','34.7333333333','112.6166666667'])
            finally:conn.close()
if __name__=='__main__':unittest.main()
