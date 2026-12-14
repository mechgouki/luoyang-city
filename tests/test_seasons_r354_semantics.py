"""Check actual paintings, including the unlocated field and the tower silhouette."""
import base64
import io
import itertools
import json
import unittest
from pathlib import Path
from xml.etree import ElementTree as ET

from PIL import Image

SITE = Path(__file__).resolve().parents[1] / '_site'
ROOT = SITE / 'seasons-r354'


class Research(unittest.TestCase):
    def test_paintings_and_provenance(self):
        book = json.loads((ROOT / 'scenes.json').read_bytes())
        ids = {item['id'] for item in book['records']}
        self.assertEqual(len(ids), 59)
        for group, count in (('weather', 30), ('flora', 29)):
            src = json.loads((ROOT / 'sources' / (group + '.json')).read_bytes())
            records = src['records']
            self.assertEqual(len(records), count)
            self.assertTrue({x['id'] for x in records} <= ids)
        self.assertNotIn('plan', book['field'])
        for row in [*book['scenes'], book['field']]:
            key = row['id']
            self.assertTrue(row['refs'] and set(row['refs']) <= ids, key)
            raw = (ROOT / row['image']).read_bytes()
            with Image.open(io.BytesIO(raw)) as im:
                self.assertEqual(list(im.size), row['dimensions'])
                # Visible region paths use the common SVG viewBox, even for the 1671px source.
                width, height = book['frame']
                area = width * height
            svg = ET.parse(ROOT / 'layers' / (key + '.svg'))
            self.assertEqual(svg.getroot().get('viewBox'), f'0 0 {width} {height}')
            node = svg.find('.//{http://www.w3.org/2000/svg}image')
            uri = node.get('{http://www.w3.org/1999/xlink}href')
            self.assertEqual(base64.b64decode(uri.split(',', 1)[1], validate=True), raw, key)
            if key != 'field':
                ref = SITE / 'quarters-r353' / 'art' / (key + '.jpg')
                self.assertEqual((ROOT / row['prior']).read_bytes(), ref.read_bytes())
            parts = row['layers']
            self.assertEqual({p['id'] for p in parts},
                             {'land', 'life', 'houses', 'secondary', 'core', 'ground'})
            self.assertAlmostEqual(sum(p['pixels'] for p in parts), area, delta=.1)
            for part in parts:
                self.assertTrue(part['grade'] and part['path'] and part['reason'])
                self.assertGreater(part['pixels'], 0)

    def test_eaves_contrast(self):
        # Pixel regression for this picture, independent of the numbered overlay.
        with Image.open(ROOT / 'art' / '03.jpg') as tower:
            for left, right in ((749, 768), (749, 792), (775, 793)):
                def tile(y):
                    line = [tower.getpixel((x, y)) for x in range(left, right + 1)]
                    r, g, b = (sum(c) / len(c) for c in zip(*line))
                    return r - b < 62 and g >= 75

                bands = [list(rows) for gray, rows in itertools.groupby(range(90, 605), tile) if gray]
                bands = [b for b in bands if len(b) >= 7]
                self.assertEqual(len(bands), 9)
                self.assertTrue(all(b[0] - a[-1] > 25 for a, b in zip(bands, bands[1:])))
