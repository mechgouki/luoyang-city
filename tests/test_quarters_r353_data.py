"""Lock the image-specific readings, embedded layers, and scope of the new index."""
import base64
import hashlib
import itertools
import json
import math
from pathlib import Path
import subprocess
import sys
import unittest
from xml.etree import ElementTree as ET

from PIL import Image
from pypdf import PdfReader

ROOT = Path(__file__).resolve().parents[1]
Q = ROOT / 'research' / 'quarters-r353'
X = '{http://www.w3.org/1999/xlink}href'


class Plates(unittest.TestCase):
    def test_source_identity_and_gaps(self):
        subprocess.run([sys.executable, str(Q/'map/build_index.py'), '--check'],check=True)
        idx=json.loads((Q/'map/index353.json').read_text())
        data=json.loads((Q/'scenes.json').read_text())
        self.assertEqual(idx['unchanged'],dict(original_gaps=24,new_field_points=0,new_water_links=0,new_estate_locations=0))
        self.assertEqual(len(idx['anchors']),17)
        self.assertEqual(sum(a['observed'] is not None for a in idx['anchors'].values()),7)
        self.assertEqual(set(idx['gaps']),{'D13','D14','D15','D16','D17','D18','D19'})
        self.assertEqual([s['id'] for s in data['scenes']],['01','02','03','04','05','06'])
        self.assertEqual(data['sources'].keys(),{s['id'] for s in json.loads((Q.parent/'study-r35/evidence/sources.json').read_text())})
        self.assertEqual((Q/'references/sources.json').read_bytes(),(Q.parent/'study-r35/evidence/sources.json').read_bytes())
        self.assertEqual((Q/'references/types.json').read_bytes(),(Q.parent/'study-r35/data/types.json').read_bytes())
        for s,z in zip(data['scenes'],idx['zones'],strict=True):
            self.assertEqual((s['focus'],s['gaps'],s['plan']),(z['focus'],z['gaps'],z['plan_url']))
            self.assertTrue(set(s['sources'])<=set(data['sources']))
            self.assertTrue(set(s['types'])<=set(data['names']))
            self.assertEqual(len(s['points']),3)
            self.assertEqual(len(s['qa']),4)
            jpg=(Q/s['image']).read_bytes()
            self.assertEqual(hashlib.sha256(jpg).hexdigest(),s['sha256'])
            self.assertIn(s['sha256'][:12], (Q/'review/history-check.md').read_text())
            with Image.open(Q/s['image']) as photo:
                self.assertEqual(photo.size,(1672,941))
            svg=ET.parse(Q/'layers'/(s['id']+'.svg')).getroot()
            self.assertEqual(base64.b64decode(svg.find('.//{*}image').get(X).split(',')[1]),jpg)
            self.assertEqual([g.get('id') for g in svg.findall('{*}g')],[l['id'] for l in s['layers']]+['reading'])
            self.assertEqual(len(s['layers']),6)
            self.assertAlmostEqual(sum(l['pixels'] for l in s['layers']),1672*941,delta=0.2)
            for group in s['layers']:
                self.assertIn(group['grade'],['C','D'])
                self.assertTrue(group['reason'])
                self.assertTrue(group['path'].startswith('M'))
        pdf=PdfReader(Q/'atlas.pdf')
        self.assertEqual(len(pdf.pages),10)
        self.assertGreaterEqual(len(pdf.pages[0]['/Annots']),6)

    def test_eaves_and_axis(self):
        # Colour runs in the validated final file, not a method of dating a roof.
        with Image.open(Q/'art/03.jpg') as im:
            labels=json.loads((Q/'scenes.json').read_text())['scenes'][2]['eaves']
            for a,b in [(749,792),(749,768),(775,793)]:
                def band(y):
                    r,g,blue=[sum(c)/(b-a+1) for c in zip(*(im.getpixel((x,y)) for x in range(a,b+1)))]
                    return r-blue<50 and g>=85
                bands=[list(group) for ok,group in itertools.groupby(range(90,605),key=band) if ok]
                ends=[g[-1] for g in bands if len(g)>=7]
                self.assertEqual(len(ends),9)
                self.assertEqual(len(labels),9)
                for (x,y),e in zip(labels,reversed(ends)):
                    self.assertLessEqual(abs(y-e),5)
        def offset(x,y):
            return abs((x-660)*(607-865)-(y-865)*(777-660))/math.hypot(x-660,y-865)
        self.assertGreater(offset(1056,294),45)
        self.assertLess(offset(918,298),4)
