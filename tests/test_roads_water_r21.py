"""R21 acceptance against real SVG paths and the preserved publication bytes.

The auditor uses frozen R18 source coordinates and R20 camera matrices directly;
the R21 drawing generator is never imported. Mutations exercise the failures
that matter: translated geometry, bridged source gaps and invented solid water.
"""
import copy
from functools import lru_cache
import hashlib
import io
import json
from pathlib import Path
import sys
import unittest
import xml.etree.ElementTree as ET
from zipfile import ZipFile
from pypdf import PdfReader

ROOT = Path(__file__).resolve().parents[1]
SOURCE = ROOT / 'research/roads-water-r21'
SITE = ROOT / '_site'
NS = '{http://www.w3.org/2000/svg}'
sys.path.insert(0, str(ROOT / 'tools'))
import roads_water_r21 as publication


def load(path):
    return json.loads(Path(path).read_bytes())


def sha(raw):
    return hashlib.sha256(raw).hexdigest()


class DrawingAcceptance(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.study = load(SOURCE / 'study.json')
        cls.camera = load(SOURCE / 'camera.json')
        cls.plan = load(ROOT / 'research/homepage-plan-r18/plan.json')
        cls.scene = load(ROOT / 'research/city-panorama-r20/scene.json')
        cls.trees = {name: ET.parse(SOURCE / name).getroot() for name in publication.DRAWING_VIEWS}

    def audit(self, tree, filename='core-water-roads.svg'):
        return publication.audit_actual_svg(tree, publication.DRAWING_VIEWS[filename],
                                            self.study, self.camera, self.plan, self.scene)

    def test_all_actual_vertices_follow_frozen_source_geometry_and_camera(self):
        result = publication.validate_geometry()
        self.assertEqual(result['status'], 'passed')
        self.assertEqual(self.study['source_geometry_features'], self.plan['features'])
        self.assertEqual(len(self.study['core_geometry_ids']), 39)
        self.assertEqual(self.camera, load(ROOT / 'research/city-panorama-r20/camera.json'))
        for filename, tree in self.trees.items():
            with self.subTest(filename=filename):
                report = self.audit(tree, filename)
                self.assertGreater(report['source_paths'], 39)

    def test_actual_svg_shift_or_hidden_group_cannot_pass_by_retaining_labels(self):
        for mutation in ('point_shift', 'parent_transform', 'hidden_group'):
            tree = copy.deepcopy(self.trees['core-water-roads.svg'])
            node = next(item for item in tree.iter() if item.get('data-part') == 'source-geometry' and item.get('points'))
            if mutation == 'point_shift':
                points = node.get('points').split()
                x, y = map(float, points[0].split(','))
                points[0] = f'{x + .5},{y}'
                node.set('points', ' '.join(points))
            else:
                group = next(item for item in tree.iter() if item.get('data-layer') == 'source-ground')
                group.set('transform' if mutation == 'parent_transform' else 'display',
                          'translate(20 0)' if mutation == 'parent_transform' else 'none')
            with self.subTest(mutation=mutation), self.assertRaises(AssertionError):
                self.audit(tree)

    def test_separate_source_segments_cannot_be_joined_into_a_complete_road(self):
        tree = copy.deepcopy(self.trees['city-water-roads.svg'])
        nodes = [item for item in tree.iter() if item.get('data-feature-id') == 'geo-tongtuo-avenue'
                 and item.get('data-projection-view') == 'city' and item.get('data-part') == 'source-geometry']
        self.assertEqual(len(nodes), 3)
        # A fabricated connecting stroke is detectable even if its labels and
        # the rest of the source coordinate JSON remain plausible.
        nodes[0].set('points', nodes[0].get('points') + ' ' + nodes[1].get('points'))
        with self.assertRaises(AssertionError):
            self.audit(tree, 'city-water-roads.svg')

    def test_adding_untracked_water_or_a_new_source_vertex_is_rejected(self):
        for mutation in ('invented_line', 'changed_world'):
            tree = copy.deepcopy(self.trees['core-water-roads.svg'])
            group = next(item for item in tree.iter() if item.get('data-layer') == 'source-ground')
            if mutation == 'invented_line':
                ET.SubElement(group, NS + 'polyline', {'points': '120,400 900,700', 'stroke': '#408aa1', 'fill': 'none'})
            else:
                node = next(item for item in group.iter() if item.get('data-world-vertices'))
                vertices = json.loads(node.get('data-world-vertices'))
                vertices[0][0] += 1
                node.set('data-world-vertices', json.dumps(vertices))
            with self.subTest(mutation=mutation), self.assertRaises(AssertionError):
                self.audit(tree)

    def test_yongning_ditch_edges_restore_the_actual_published_line_style(self):
        tree = self.trees['core-water-roads.svg']
        nodes = [item for item in tree.iter() if item.get('data-feature-id') in publication.DITCHES
                 and item.get('data-part') == 'source-geometry']
        self.assertEqual(len(nodes), 4)  # Both edges, in plan and axonometric views.
        self.audit(tree)
        for mutation in ('solid', 'filled', 'closed', 'neutral_colour'):
            changed = copy.deepcopy(tree)
            node = next(item for item in changed.iter() if item.get('data-feature-id') in publication.DITCHES
                        and item.get('data-part') == 'source-geometry')
            if mutation == 'solid':
                node.attrib.pop('stroke-dasharray', None)
            elif mutation == 'filled':
                node.set('fill', '#80aaca')
            elif mutation == 'closed':
                node.tag = NS + 'polygon'
            else:
                node.set('stroke', '#666666')
            with self.subTest(mutation=mutation), self.assertRaises(AssertionError):
                self.audit(changed)

    def test_review_covers_every_actual_output_and_every_pdf_page(self):
        result = publication.validate_review()
        self.assertEqual(result['reviewed_output_count'], 9)
        self.assertGreaterEqual(result['reviewed_pdf_pages'], 2)
        self.assertEqual(result['auxiliary_audits_verified'], 3)
        replaced = (SOURCE / 'core-water-roads.svg').read_bytes() + b'\n'
        with self.assertRaises(AssertionError):
            publication.validate_review(lambda name: replaced if name == 'core-water-roads.svg'
                                        else (SOURCE / name).read_bytes())
        for audit in publication.AUXILIARY_SOURCES:
            replaced_audit = (SOURCE / audit).read_bytes() + b'\n'
            with self.subTest(audit=audit), self.assertRaises(AssertionError):
                publication.validate_review(lambda name: replaced_audit if name == audit
                                            else (SOURCE / name).read_bytes())


class PublicationAcceptance(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.info = load(SITE / 'build-info.json')
        cls.read = staticmethod(lru_cache(maxsize=None)(lambda path: (SITE / path).read_bytes()))
        from homepage_r28 import restore as restore_r27
        cls.info, historical_read = restore_r27(cls.info, cls.read)
        cls.read = staticmethod(historical_read)
        if publication.KEY not in cls.info:
            raise AssertionError('Build the actual R21 publication before PublicationAcceptance')

    def test_layer_is_exactly_reversible_and_preserves_every_prior_resource(self):
        before = json.loads(self.read(publication.PREVIOUS_INFO))
        self.assertIn('city_panorama_r20', before)
        self.assertNotIn(publication.KEY, before)
        protected = set(before['files_sha256']) - publication.MUTABLE
        self.assertGreater(len(protected), 1000)
        for path in protected:
            self.assertEqual(sha(self.read(path)), before['files_sha256'][path], path)
            self.assertEqual(self.info['files_sha256'][path], before['files_sha256'][path], path)
        report = publication.verify(self.info, self.read)
        self.assertEqual(report['status'], 'passed')
        self.assertEqual(report['actual_svg_geometry']['core_features'], 39)
        self.assertTrue(report['homepage_edits_exactly_reversible'])
        # The actual old validators must accept the new publication through the
        # unwrap chain, not by weakening their retained byte contracts.
        import city_panorama_r20
        self.assertEqual(city_panorama_r20.verify(self.info, self.read)['status'], 'passed')

    def test_every_download_and_offline_member_matches_its_actual_manifest(self):
        with ZipFile(io.BytesIO(self.read(publication.BUNDLE))) as package:
            manifest = json.loads(package.read(publication.MANIFEST))
            self.assertEqual(manifest['source_commit'], self.info['source_commit'])
            names = package.namelist()
            expected = set(manifest['files_sha256']) | {publication.MANIFEST}
            self.assertEqual(set(names), expected)
            self.assertEqual(len(names), len(expected))
            required = {publication.PAGE, publication.PDF} | {
                publication.FOLDER + '/' + name for name in (*publication.REQUIRED_SOURCE, *publication.AUXILIARY_SOURCES)}
            required.add(publication.FOLDER + '/roads-water-r21-research.md')
            self.assertTrue(required <= expected)
            for name, expected_hash in manifest['files_sha256'].items():
                self.assertNotIn('..', Path(name).parts)
                self.assertFalse(Path(name).is_absolute())
                self.assertEqual(package.read(name), self.read(name), name)
                self.assertEqual(sha(package.read(name)), expected_hash, name)
                self.assertEqual(expected_hash, self.info['files_sha256'][name], name)

    def test_publication_pdf_preserves_all_reviewed_pages_and_records_the_release_commit(self):
        source = PdfReader(io.BytesIO((SOURCE / publication.SOURCE_PDF).read_bytes()))
        public = PdfReader(io.BytesIO(self.read(publication.PDF)))
        self.assertEqual(len(public.pages), len(source.pages))
        for original, published in zip(source.pages, public.pages):
            self.assertEqual(original.mediabox, published.mediabox)
            self.assertEqual(original.get_contents().get_data(), published.get_contents().get_data())
            self.assertEqual(original.extract_text(), published.extract_text())
        keywords = str((public.metadata or {}).get('/Keywords', ''))
        self.assertEqual(keywords.split('source_commit=')[-1], self.info['source_commit'])

    def test_corrupt_drawing_or_previous_camera_fails_even_with_rewritten_hash(self):
        for path in ('roads-water-r21/core-water-roads.svg', 'city-panorama-r20/camera.json'):
            modified = self.read(path) + b'\n'
            info = copy.deepcopy(self.info)
            info['files_sha256'][path] = sha(modified)
            with self.subTest(path=path), self.assertRaises(AssertionError):
                publication.verify(info, lambda name: modified if name == path else self.read(name))


if __name__ == '__main__':
    unittest.main()
