"""R35.4 release, deterministic archive, source bytes and prior-site replay."""
import io
import json
import sys
import unittest
from pathlib import Path
from zipfile import ZipFile

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'tools'))
import atlas_r354
import plan_r33
import quarters_r353 as previous
import seasons_r354 as pub


def read(path):
    return (pub.SITE / path).read_bytes()


class Seasons(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.info = json.loads(read('build-info.json'))

    def test_release(self):
        result = pub.verify(self.info, read)
        self.assertEqual(result['status'], 'passed')
        self.assertEqual(result['source_commit'], self.info['source_commit'])
        self.assertEqual(result['version'], 'seasons-r354.1')
        self.assertEqual(len(result['images']), 7)
        self.assertEqual(result['pages'], 14)
        self.assertEqual((result['new_field_points'], result['new_water_links']), (0, 0))
        release = json.loads(read('release.json'))
        self.assertEqual(release[pub.KEY], pub.metadata())
        self.assertEqual(release[previous.KEY], previous.metadata())
        self.assertEqual(release['current_milestone'], '北魏洛阳 · 初秋城事 R35.4')

    def test_source_public_offline_identity(self):
        raw, index = pub.manifest()
        self.assertTrue(pub.REQUIRED <= index.keys())
        self.assertEqual(read(pub.FOLDER + 'manifest.json'), raw)
        with ZipFile(io.BytesIO(read(pub.FOLDER + 'offline.zip'))) as bundle:
            self.assertEqual(bundle.namelist(), sorted([*index, 'manifest.json']))
            self.assertEqual(bundle.read('manifest.json'), raw)
            for name, digest in index.items():
                if name == 'atlas.pdf':
                    local = atlas_r354.book()
                    self.assertEqual(atlas_r354.pack(local), (pub.SRC / 'atlas.layout').read_bytes())
                else:
                    local = (pub.SRC / name).read_bytes()
                self.assertEqual(pub.sha(local), digest, name)
                self.assertEqual(bundle.read(name), local, name)
                self.assertEqual(read(pub.FOLDER + name), local, name)

    def test_reverse(self):
        prior, old = pub.restore(self.info, read)
        self.assertNotIn(pub.KEY, prior)
        self.assertEqual(prior[previous.KEY], previous.metadata())
        self.assertEqual(json.loads(old('build-info.json')), prior)
        for k in ('index.html', 'v3.0-dual.html'):
            self.assertEqual(read(k).count(previous.NAV + pub.NAV), 1)
            self.assertEqual(read(k).replace(pub.NAV, b''), old(k))
            self.assertEqual(plan_r33.strip_home(read(k)), plan_r33.strip_home(old(k)))
        self.assertEqual(previous.restore(self.info, read)[0], previous.restore(prior, old)[0])
        for k, digest in prior['files_sha256'].items():
            if k.startswith(('quarters-r353/', 'study-r35/', 'bird-r34/', 'high-view-r30/',
                             'plan-r339/', 'landscape-r32/')):
                self.assertEqual(pub.sha(read(k)), digest, k)

    def test_tampering_even_if_top_level_digest_changed(self):
        cases = {
            'index.html': read('index.html').replace(pub.NAV, b''),
            pub.FOLDER + 'art/01.jpg': read(pub.FOLDER + 'art/02.jpg'),
            pub.FOLDER + 'layers/03.svg': b'<svg/>',
            pub.FOLDER + 'offline.zip': read(pub.FOLDER + 'offline.zip') + b'unlisted',
            pub.ARCHIVE + 'release.json': read('release.json'),
        }
        for path, bad in cases.items():
            with self.subTest(path=path):
                hashes = {**self.info['files_sha256'], path: pub.sha(bad)}
                with self.assertRaises(AssertionError):
                    pub.verify({**self.info, 'files_sha256': hashes}, lambda k: bad if k == path else read(k))


if __name__ == '__main__':
    unittest.main()
