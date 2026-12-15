"""Exercise the R36.1 audit and R36.2 measured crop on the actual publication."""
import json
from pathlib import Path
import sys
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'tools'))
import axis_r36 as pub
import light_r356 as previous
import plan_r33


def read(path):
    return (pub.SITE / path).read_bytes()


class AxisRelease(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        # Replay the archived R36.2 pages on a later build without relaxing
        # any of the original release or tamper checks.
        import places_r363
        cls.info, controls = places_r363.restore(json.loads(read('build-info.json')), read)
        cls.controls = staticmethod(controls)

    def test_release(self):
        result = pub.verify(self.info, self.controls)
        self.assertEqual(result['status'], 'passed')
        self.assertEqual(result['source_commit'], self.info['source_commit'])
        self.assertEqual(result['version'], 'axis-r36.1')
        self.assertEqual(result['input_commit'], 'cc804e5e5a2a4e4c3d08391ff70b8a0ea23f9656')
        self.assertEqual(result['stages'], ['R36.1', 'R36.2'])
        self.assertEqual((result['new_field_points'], result['new_water_links']), (0, 0))
        self.assertEqual(result['crop'], [6830, 2440, 1650, 2200])
        self.assertEqual(result['street'], 'axis-r36/street.jpg')
        self.assertEqual(result['street_crop'], [7260, 4510, 756, 2570])
        self.assertEqual(result['images'], {
            'audit.jpg': [3840, 2160], 'before.jpg': [1650, 2200],
            'street.jpg': [756, 2570],
            'axis.jpg': [3960, 5280], 'small.jpg': [1350, 1800]})
        self.assertEqual(result['eaves'], 9)
        self.assertGreaterEqual(result['anchors'], 3)
        self.assertGreater(result['issues'], 0)
        self.assertEqual(result['pages'], 9)
        self.assertEqual(result['prior_master_sha256'],
                         '6079a4304cded3b962437f365de06c7a6ef7fba431aeff9e225180115418b901')
        release = json.loads(self.controls('release.json'))
        self.assertEqual(release[pub.KEY], pub.metadata())
        self.assertEqual(release[previous.KEY], previous.metadata())
        self.assertEqual(release['current_milestone'], pub.TITLE)

    def test_published_files_and_archive(self):
        read = self.controls
        prior, old = pub.restore(self.info, read)
        source = pub.assets()
        published = {k.removeprefix(pub.FOLDER) for k in self.info['files_sha256']
                     if k.startswith(pub.FOLDER)}
        self.assertTrue(pub.REQUIRED <= source.keys())
        self.assertEqual(published, {*source, *('archive/' + k for k in (*pub.MUTABLE, 'build-info.json'))})
        for name, data in source.items():
            self.assertEqual(read(pub.FOLDER + name), data, name)
        self.assertNotIn(pub.KEY, prior)
        self.assertEqual(prior[previous.KEY], previous.metadata())
        self.assertEqual(json.loads(old('build-info.json')), prior)
        self.assertEqual(json.loads(old('release.json'))['current_milestone'], previous.TITLE)
        for k in ('index.html', 'v3.0-dual.html'):
            self.assertEqual(read(k).count(previous.NAV + pub.NAV), 1)
            self.assertEqual(read(k).replace(pub.NAV, b''), old(k))
            self.assertEqual(plan_r33.strip_home(read(k)), plan_r33.strip_home(old(k)))
        for name, digest in prior['files_sha256'].items():
            if name not in pub.MUTABLE:
                self.assertEqual(self.info['files_sha256'][name], digest, name)
            if name.startswith((previous.FOLDER, 'high-view-r30/')):
                self.assertEqual(pub.sha(read(name)), digest, name)
        # Entering the existing rollback chain through R35.6 must be identical
        # to first removing R36 explicitly and then removing R35.6.
        baseline, baseline_read = previous.restore(prior, old)
        replay, replay_read = previous.restore(self.info, read)
        self.assertEqual(replay, baseline)
        for path in (*pub.MUTABLE, 'build-info.json'):
            self.assertEqual(replay_read(path), baseline_read(path), path)

    def test_misaligned_coordinates_and_eaves(self):
        audit = json.loads(read(pub.FOLDER + 'audit.json'))
        register = json.loads(read(pub.FOLDER + 'register.json'))
        source = json.loads(read(previous.FOLDER + 'geometry/anchors.json'))
        first = register['anchors'][0]
        for field, bad in [
                ('crop', [6831, 2440, 1650, 2200]),
                ('eaves', register['eaves'][1:]),
                ('eaves', [register['eaves'][0]] * 9),
                ('anchors', [{**first, 'pixel': first['source']}, *register['anchors'][1:]]),
                ('anchors', [{**first, 'source': [1, 1]}, *register['anchors'][1:]])]:
            with self.subTest(field=field), self.assertRaises(AssertionError):
                pub.verify_records(audit, {**register, field: bad}, source)
        bad = {**audit['items'][0], 'pixel': [15360, 8640]}
        with self.assertRaises(AssertionError):
            pub.verify_records({**audit, 'items': [bad, *audit['items'][1:]]}, register, source)
        without_street = [item for item in audit['items'] if item['id'] != '06']
        with self.assertRaises(AssertionError):
            pub.verify_records({**audit, 'items': without_street}, register, source)

    def test_reject_tampering_even_with_recalculated_digest(self):
        read = self.controls
        for path, bad in {
            'index.html': read('index.html').replace(pub.NAV, b''),
            pub.FOLDER + 'axis.jpg': read(pub.FOLDER + 'before.jpg'),
            pub.FOLDER + 'street.jpg': read(pub.FOLDER + 'small.jpg'),
            pub.FOLDER + 'audit.json': b'{}',
            pub.FOLDER + 'register.json': b'{}',
            pub.FOLDER + 'manifest.json': b'{}',
            pub.ARCHIVE + 'release.json': read('release.json'),
        }.items():
            with self.subTest(path=path):
                hashes = {**self.info['files_sha256'], path: pub.sha(bad)}
                with self.assertRaises(AssertionError):
                    pub.restore({**self.info, 'files_sha256': hashes}, lambda k: bad if k == path else read(k))


if __name__ == '__main__':
    unittest.main()
