"""Check the published images, reproducible download, and reversible R35.3 entry."""
import json
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'tools'))
import plan_r33
import quarters_r353 as pub
import study_r35


def read(path):
    return (pub.SITE / path).read_bytes()


class Publication(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.info = json.loads(read('build-info.json'))

    def test_download_and_reader(self):
        report = pub.verify(self.info, read)
        self.assertEqual(report['status'], 'passed')
        self.assertEqual(len(report['images']), 6)
        self.assertEqual(report['new_field_points'], 0)
        self.assertEqual(report['new_water_links'], 0)
        self.assertEqual(json.loads(read('release.json'))[pub.KEY], pub.metadata())
        raw, entries = pub.manifest()
        files = {k: (pub.SRC / k).read_bytes() for k in entries}
        self.assertEqual({k: pub.sha(v) for k, v in files.items()}, entries)
        files['manifest.json'] = raw
        self.assertEqual(read(pub.FOLDER + 'offline.zip'), pub.bundle(files))

    def test_undo_only_the_new_entry(self):
        prior, old = pub.restore(self.info, read)
        self.assertNotIn(pub.KEY, prior)
        self.assertEqual(prior[study_r35.KEY], study_r35.metadata())
        self.assertEqual(json.loads(old('build-info.json')), prior)
        for k in pub.MUTABLE[:2]:
            self.assertEqual(read(k).count(pub.NAV), 1)
            self.assertEqual(read(k).count(pub.MOBILE), 1)
            self.assertEqual(read(k).replace(pub.NAV, b'').replace(pub.MOBILE, b''), old(k))
            self.assertEqual(plan_r33.strip_home(read(k)), plan_r33.strip_home(old(k)))
        for k, digest in prior['files_sha256'].items():
            if k.startswith(('study-r35/', 'bird-r34/', 'high-view-r30/', 'plan-r339/')):
                self.assertEqual(pub.sha(read(k)), digest, k)
        self.assertEqual(study_r35.restore(self.info, read)[0], study_r35.restore(prior, old)[0])

    def test_inconsistent_content_even_with_updated_hash(self):
        # A top-level digest must never stand in for the image manifest, the
        # one-link homepage change, or the offline copy of each public file.
        cases = {
            'index.html': read('index.html').replace(pub.NAV, b''),
            pub.FOLDER + 'art/01.jpg': read(pub.FOLDER + 'art/02.jpg'),
            pub.FOLDER + 'offline.zip': pub.bundle({'index.html': read(pub.FOLDER + 'index.html')}),
        }
        for path, data in cases.items():
            with self.subTest(path=path):
                changed = {**self.info, 'files_sha256': {**self.info['files_sha256'], path: pub.sha(data)}}
                with self.assertRaises(AssertionError):
                    pub.verify(changed, lambda k: data if k == path else read(k))


if __name__ == '__main__':
    unittest.main()
