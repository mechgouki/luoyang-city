"""Exercise the published R36.3 registration, pixel retention and reversible controls."""
import copy
import io
import json
from pathlib import Path
import subprocess
import sys
import unittest

from PIL import Image
import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'tools'))
import places_r363 as pub
import axis_r36 as axis
import plan_r33


def raw_read(path):
    return (pub.SITE/path).read_bytes()


class PlacesRelease(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        global read
        from gates_r364 import restore
        cls.info, read = restore(json.loads(raw_read('build-info.json')), raw_read)
        cls.data = json.loads(read(pub.FOLDER+'register.json'))
        cls.geom = json.loads(read('light-r356/geometry/anchors.json'))
        cls.audit = json.loads(read('axis-r36/audit.json'))

    def test_release_and_replay(self):
        result = pub.verify(self.info,read)
        self.assertEqual((result['pages'],result['regions'],result['gaps']),(12,10,24))
        self.assertEqual(result['issues'],list(map(str,range(10,17))))
        self.assertEqual(json.loads(read('release.json'))['current_milestone'],pub.TITLE)
        prior,reader = pub.restore(self.info,read)
        self.assertEqual(axis.verify(prior,reader)['eaves'],9)
        self.assertEqual(axis.restore(self.info,read)[0],axis.restore(prior,reader)[0])
        for path in ('index.html','v3.0-dual.html'):
            self.assertEqual(read(path).count(pub.NAV),1)
            self.assertEqual(read(path).replace(pub.NAV,b''),reader(path))
            self.assertEqual(plan_r33.strip_home(read(path)),plan_r33.strip_home(reader(path)))
        for path,digest in prior['files_sha256'].items():
            if path not in pub.MUTABLE:
                self.assertEqual(self.info['files_sha256'][path],digest,path)

    def test_actual_download(self):
        # Use the same bit stream reassembly as the download button. Checksums
        # bind every pixel, including the untouched controls, to both editions.
        result = subprocess.check_output(['node','-e',"""
const fs=require('node:fs'),codec=require('./places-r363/city.js');
process.stdout.write(codec.apply(fs.readFileSync('light-r356/master.jpg'),
                                 fs.readFileSync('places-r363/city.dat')));
"""],cwd=pub.SITE)
        self.assertEqual(pub.sha(result),pub.NEW)
        # Two large decodes; read one edition at a time and only keep the
        # 96 x 56 samples and 21 x 21 squares around the 48 recorded ends.
        def windows(data):
            self.assertIn(pub.sha(data), (pub.OLD,pub.NEW))
            with Image.open(io.BytesIO(data)) as image:
                self.assertEqual(image.size, (15360,8640))
                def crop(x,y,w,h):
                    return np.array(image.crop((x,y,x+w,y+h)))
                a=[(crop(*r['window']),crop(*r['peer'])) for r in self.data['regions'][:4]]
                b=[crop(round(x)-10,round(y)-10,21,21) for gap in self.geom['gaps'] for x,y in gap['ends']]
                return a,b
        old,ends = windows(read('light-r356/master.jpg'))
        new,later = windows(result)
        self.assertTrue(np.array_equal(ends,later))
        for i,((a,b),(c,d)) in enumerate(zip(old,new,strict=True)):
            self.assertTrue(np.array_equal(b,d))
            for label,patch in [('old',a),('new',c)]:
                r=np.corrcoef(patch[:,:,1].ravel(),b[:,:,1].ravel())[0,1]
                self.assertAlmostEqual(r,self.data['regions'][i]['correlation'][label],delta=.05)

    def test_reject_misplaced_frames_or_erased_gaps(self):
        for key,bad in [('focus',[0,0]),('crop',[0,0,720,480]),('id','07')]:
            record=copy.deepcopy(self.data)
            record['regions'][0][key]=bad
            with self.assertRaises(AssertionError):
                pub.verify_register(record,self.audit,self.geom)
        with self.assertRaises(AssertionError):
            pub.verify_register(self.data,self.audit,{**self.geom,'gaps':self.geom['gaps'][1:]})
        for path in ('index.html',pub.FOLDER+'city.dat',pub.FOLDER+'plates/13-new.webp',pub.ARCHIVE+'release.json'):
            modified={**self.info,'files_sha256':{**self.info['files_sha256'],path:pub.sha(b'bad')}}
            with self.assertRaises(AssertionError):
                pub.restore(modified,lambda k:b'bad' if k==path else read(k))


if __name__=='__main__':
    unittest.main()
