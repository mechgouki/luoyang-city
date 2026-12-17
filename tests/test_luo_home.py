"""Only the landing artwork changes. Keep the validated R39 website recoverable."""
import io
import json
from pathlib import Path
import sys
import unittest

from PIL import Image
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'tools'))
import luo_home as home


def read(name):
    return (home.SITE / name).read_bytes()


class LandingView(unittest.TestCase):
    def test_approved_art(self):
        info = json.loads(read('build-info.json'))
        report = home.verify(info, read)
        self.assertEqual(report['png_sha256'], home.PNG)
        self.assertEqual(info['files_sha256'][home.QUICK], home.JPG)
        for name, dims in [(home.FULL, (1672, 941)), (home.SMALL, (960, 540)),
                           (home.MEDIUM, (1280, 720)), (home.QUICK, (1672, 941))]:
            with Image.open(io.BytesIO(read(name))) as frame:
                self.assertEqual(frame.size, dims)
                frame.verify()

    def test_prior_views(self):
        info = json.loads(read('build-info.json'))
        prior, before = home.restore(info, read)
        self.assertEqual(prior[home.r39.KEY], home.r39.metadata())
        self.assertEqual(json.loads(before('release.json'))['homepage_art_revision'], home.r39.ART)
        self.assertEqual(json.loads(read('release.json'))['current_milestone'], home.r39.TITLE)
        for path, digest in prior['files_sha256'].items():
            if path not in home.MUTABLE:
                self.assertEqual(info['files_sha256'][path], digest)
        for path in ['index.html', 'v3.0-dual.html']:
            page = read(path).decode()
            self.assertEqual(page.count('data-home-primary-image='), 1)
            self.assertIn(home.r39.NAV, page)
            self.assertNotIn(home.OLD_SCRIPT, page)
            for asset, data in home.ASSETS.items():
                self.assertTrue(asset.startswith('_assets/' + home.sha(data)[:20] + '-'))
                self.assertIn('./' + asset, page)
                self.assertEqual(read(asset), data)
                self.assertEqual(info['files_sha256'][asset], home.sha(data))
                self.assertNotIn(asset, prior['files_sha256'])
            self.assertIn('srcset="' + home.SOURCES + '"', page)
            self.assertIn('南城门位置、浮桥两端的上岸处及里坊细节均为推绘', page)
            for key, _, full, small, *_ in home.VIEWS:
                self.assertEqual(page.count(f'data-luo-view="{key}"'), 1)
                for asset in (full, small):
                    self.assertIn('./' + asset, page)
                    self.assertEqual(home.sha(read(asset)), info['files_sha256'][asset])
