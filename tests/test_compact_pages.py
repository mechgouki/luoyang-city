"""Round trip, deletion boundaries and failure cases for the Pages copy."""
import json
from pathlib import Path
import sys
import tempfile
import unittest
from zipfile import ZipFile

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'tools'))
import compact_pages as pages


class CompactPagesTest(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name)
        for name in pages.INVENTORIES:
            self.write(name, pages.encode({'path': name, 'common': 'A' * 3000}))
        for path, package in pages.IN_ZIP.items():
            self.write(path, path.encode())
            target = self.root / package
            target.parent.mkdir(exist_ok=True)
            with ZipFile(target, 'a') as archive:
                archive.writestr(path, self.read(path))
        self.write('index.html', b'<a href="./route-r38/index.html">R38</a>')
        self.write('route-r38/index.html', b'<h1>R38</h1>')
        self.write('route-r38/archive/release.json', b'{}')
        self.write('another/archive/build-info.json', b'{}')
        self.seal()

    def read(self, name):
        return (self.root / name).read_bytes()

    def write(self, name, data):
        path = self.root / name
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_bytes(data)

    def files(self):
        return {p.relative_to(self.root).as_posix(): p.read_bytes()
                for p in self.root.rglob('*') if p.is_file()}

    def seal(self):
        sums = {k: pages.sha(v) for k, v in self.files().items() if k != pages.INDEX}
        self.write(pages.INDEX, pages.encode({'route_r38': {}, 'files_sha256': sums}))

    def test_only_explicit_copies_removed_and_every_byte_recoverable(self):
        old = self.files()
        report = pages.compact(self.root)
        public = self.files()
        self.assertEqual(set(old) - set(public), pages.RETIRED)
        self.assertEqual(set(public) - set(old), {pages.PACK})
        for k in set(old) & set(public) - {pages.INDEX}:
            self.assertEqual(public[k], old[k])
        self.assertEqual(report['saved_bytes'], sum(map(len, old.values())) - sum(map(len, public.values())))
        _, read, _ = pages.restore(json.loads(public[pages.INDEX]), self.read)
        self.assertEqual({k: read(k) for k in old}, old)
        self.assertEqual(report, pages.compact(self.root))
        self.assertEqual(public, self.files())

    def test_disagreeing_duplicate_blocks_all_deletions(self):
        self.write(next(iter(pages.IN_ZIP)), b'new source')
        self.seal()
        old = self.files()
        with self.assertRaises(ValueError):
            pages.compact(self.root)
        self.assertEqual(old, self.files())

    def test_new_link_blocks_all_deletions(self):
        self.write('route-r38/index.html', pages.INVENTORIES[0].encode())
        self.seal()
        old = self.files()
        with self.assertRaises(ValueError):
            pages.compact(self.root)
        self.assertEqual(old, self.files())

    def test_corrupt_pack_or_changed_digests_fail_live_verification(self):
        pages.compact(self.root)
        info = json.loads(self.read(pages.INDEX))
        with self.assertRaises(ValueError):
            pages.restore(info, lambda k: b'bad' if k == pages.PACK else self.read(k))
        info[pages.KEY]['recovered_sha256'][pages.INVENTORIES[0]] = '0' * 64
        with self.assertRaises(ValueError):
            pages.restore(info, self.read)
