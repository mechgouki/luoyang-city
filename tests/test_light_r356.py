"""R35.5–6: preserve R35.4 controls, verify the master and the smaller offline edition."""
import io
import json
from pathlib import Path
import sys
import unittest
from zipfile import ZipFile

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'tools'))
import axis_r36 as later
import high_view_r30
import light_r356 as pub
import plan_r33
import seasons_r354 as previous


def read(path):
    return (pub.SITE / path).read_bytes()


class LightRelease(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.info = json.loads(read('build-info.json'))
        # Keep the R35.6 control-page assertions usable both in the ordered
        # pipeline and on a complete site where the next release is installed.
        _, controls = later.restore(cls.info, read)
        cls.controls = staticmethod(controls)

    def test_release(self):
        result = pub.verify(self.info, read)
        self.assertEqual(result['status'], 'passed')
        self.assertEqual(result['source_commit'], self.info['source_commit'])
        self.assertEqual(result['version'], 'light-r356.2')
        self.assertEqual(result['input_commit'], '2e0f1c3fa7396a5e32d4cc29eac24519edda73b6')
        self.assertEqual(result['mobile'], pub.FOLDER + 'mobile.jpg')
        self.assertEqual(result['finish'], pub.FOLDER + 'finish.json')
        self.assertEqual(result['finish_print'], pub.FOLDER + 'finish.pdf')
        self.assertEqual(result['stages'], ['R35.5', 'R35.6'])
        self.assertEqual((result['new_field_points'], result['new_water_links']), (0, 0))
        self.assertEqual(result['images']['master.jpg'], [15360, 8640])
        self.assertEqual(result['images']['preview.jpg'], [3840, 2160])
        self.assertEqual(result['images']['mobile.jpg'], [1920, 1080])
        self.assertEqual(result['tile_count'], 64)
        self.assertEqual(set(result['max_tile_rgb_mae']), {'tile', 'preview', 'mobile'})
        self.assertGreaterEqual(result['finish_pages'], 4)
        self.assertEqual(len(result['layers']), 11)
        self.assertGreaterEqual(result['pages'], 4)
        release = json.loads(self.controls('release.json'))
        self.assertEqual(release[pub.KEY], pub.metadata())
        self.assertEqual(release[previous.KEY], previous.metadata())
        self.assertEqual(release['current_milestone'], pub.TITLE)

    def test_preserve_research_and_reject_stale_or_repeated_tiles(self):
        _, index = pub.manifest()
        v1 = json.loads((pub.ROOT / 'tools' / 'light_r356_v1.json').read_bytes())
        self.assertEqual(len(v1), 105)
        for path in ('dawn.jpg', 'atlas.pdf', 'zoom/drawing.svgz', 'geometry/control.svg',
                     *(f'layers/{name}.webp' for name in pub.LAYERS)):
            self.assertEqual(index[path], v1[path], path)
        for path, digest in [('zoom/00.webp', v1['zoom/00.webp']),
                             ('zoom/01.webp', index['zoom/00.webp']),
                             ('master.jpg', v1['master.jpg']),
                             ('layers/tower.webp', index['layers/trees.webp']),
                             ('geometry/anchors.json', index['finish.json'])]:
            with self.subTest(path=path):
                with self.assertRaises(AssertionError):
                    pub.check_edition({**index, path: digest})

    def test_source_public_offline_identity(self):
        raw, index = pub.manifest()
        self.assertTrue(pub.REQUIRED <= index.keys())
        expected = {k for k in index if k != 'master.jpg' and not k.startswith('zoom/')}
        expected.add('manifest.json')
        assets = pub.assets()
        self.assertEqual(set(assets), {*index, 'manifest.json'})
        with ZipFile(io.BytesIO(read(pub.FOLDER + 'offline.zip'))) as archive:
            self.assertEqual(archive.namelist(), sorted(expected))
            self.assertEqual(archive.read('manifest.json'), raw)
            for name, data in assets.items():
                self.assertEqual(read(pub.FOLDER + name), data, name)
                if name in expected:
                    self.assertEqual(archive.read(name), data, name)

    def test_reverse_and_preserve_prior_views(self):
        prior, old = pub.restore(self.info, read)
        self.assertNotIn(pub.KEY, prior)
        self.assertEqual(prior[previous.KEY], previous.metadata())
        self.assertEqual(json.loads(old('build-info.json')), prior)
        for k in ('index.html', 'v3.0-dual.html'):
            self.assertEqual(read(k).count(previous.NAV + pub.NAV), 1)
            self.assertEqual(self.controls(k).replace(pub.NAV, b''), old(k))
            self.assertEqual(plan_r33.strip_home(read(k)), plan_r33.strip_home(old(k)))
        self.assertEqual(previous.restore(self.info, read)[0], previous.restore(prior, old)[0])
        # This exercises the complete R35, R34, R33, R32, R31 and R30 rollback chain.
        baseline, baseline_read = high_view_r30.restore(prior, old)
        replay, replay_read = high_view_r30.restore(self.info, read)
        self.assertEqual(replay, baseline)
        for k in (*pub.MUTABLE, 'build-info.json'):
            self.assertEqual(replay_read(k), baseline_read(k), k)
        for k, digest in prior['files_sha256'].items():
            if k.startswith(('seasons-r354/', 'quarters-r353/', 'study-r35/', 'bird-r34/',
                             'high-view-r30/', 'plan-r339/', 'landscape-r32/')):
                self.assertEqual(pub.sha(read(k)), digest, k)

    def test_tampering_even_if_outer_digest_changed(self):
        cases = {
            'index.html': read('index.html').replace(pub.NAV, b''),
            pub.FOLDER + 'master.jpg': read(pub.FOLDER + 'preview.jpg'),
            pub.FOLDER + 'layers/tower.webp': read(pub.FOLDER + 'layers/trees.webp'),
            pub.FOLDER + 'manifest.json': b'{}',
            pub.FOLDER + 'offline.zip': read(pub.FOLDER + 'offline.zip') + b'changed',
            pub.ARCHIVE + 'release.json': read('release.json'),
        }
        for path, bad in cases.items():
            with self.subTest(path=path):
                hashes = {**self.info['files_sha256'], path: pub.sha(bad)}
                with self.assertRaises(AssertionError):
                    pub.restore({**self.info, 'files_sha256': hashes}, lambda k: bad if k == path else read(k))


if __name__ == '__main__':
    unittest.main()
