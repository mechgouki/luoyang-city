"""Check R18's unchanged source plane and its real publication boundary.

The previous R11/R17 data remain the independent reference. SVG path vertices
are compared with that reference, so a correct metadata hash cannot hide a
shifted or completed outline in the actual drawing.
"""
import copy
from functools import lru_cache
import hashlib
import io
import json
from pathlib import Path
import re
import sys
import unittest
import xml.etree.ElementTree as ET
from zipfile import ZipFile

from pypdf import PdfReader

ROOT = Path(__file__).resolve().parents[1]
SOURCE = ROOT / 'research/homepage-plan-r18'
SITE = ROOT / '_site'
sys.path.insert(0, str(ROOT / 'tools'))
from city_plan_r11 import build_data
from city_plan_r11_maps import bounds, geom_hash, path_data
import homepage_plan_r18 as publisher

BASELINE = '664f3423b592389af73f697978bd3a8d39368928'
NS = '{http://www.w3.org/2000/svg}'


def read_json(path):
    return json.loads(Path(path).read_bytes())


def encoded(value):
    return (json.dumps(value, ensure_ascii=False, indent=2) + '\n').encode('utf-8')


class CommonPlaneAcceptance(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.plan = read_json(SOURCE / 'plan.json')
        cls.r11 = build_data(BASELINE)
        cls.core = read_json(ROOT / 'research/core-r17/scene.json')
        cls.features = {feature['id']: feature for feature in cls.plan['features']}
        cls.original = {feature['id']: feature for feature in cls.r11['features']}

    def test_complete_catalog_and_source_geometry_are_unchanged(self):
        self.assertEqual(len(self.plan['features']), 237)
        self.assertEqual(set(self.features), set(self.original))
        self.assertEqual(self.plan['frame'], self.r11['frame'])
        self.assertEqual(self.plan['coverage'], self.r11['coverage'])
        self.assertEqual(len(self.plan['coverage']), 339)
        for ident, feature in self.features.items():
            for key in ('geometry', 'geometry_role', 'placement_status', 'default_visible', 'source_refs'):
                with self.subTest(feature=ident, field=key):
                    self.assertEqual(feature.get(key), self.original[ident].get(key))
        contract = self.plan['coordinate_contract']
        for key in ('frame_is_wgs84', 'field_registration_verified', 'hypothesis_coordinates_are_measurements',
                    'all_entities_have_footprints', 'unknown_boundaries_filled',
                    'legacy_display_rectangles_reused_as_buildings', 'modern_river_used_as_northern_wei_bank'):
            self.assertIs(contract[key], False, key)
        self.assertEqual(contract['new_field_coordinates'], 0)
        self.assertEqual(contract['verified_shared_controls'], 0)

    def test_core_is_the_same_34_geometries_with_unlocated_objects_retained(self):
        original_objects = {item['id']: item for item in self.core['objects']}
        objects = {item['id']: item for item in self.plan['core_objects']}
        self.assertEqual(set(objects), set(original_objects))
        self.assertEqual(len(objects), 15)
        for ident, item in objects.items():
            self.assertEqual(set(item['r11_geometry_ids']), set(original_objects[ident]['r11_geometry_ids']), ident)
        references = {ident for item in objects.values() for ident in item['r11_geometry_ids']}
        self.assertEqual(references, {feature['id'] for feature in self.core['source_geometry_features']})
        self.assertEqual(len(references), 34)
        for feature in self.core['source_geometry_features']:
            self.assertEqual(self.features[feature['id']]['geometry'], feature['geometry'], feature['id'])
        for ident in ('r17-taiji-east', 'r17-taiji-west', 'r17-yongning-gate-n'):
            self.assertEqual(objects[ident]['r11_geometry_ids'], [], ident)
        east = self.features['r11-yongning-YN11-GATE-E-MARK']
        self.assertEqual(east['geometry']['type'], 'Point')
        self.assertEqual(self.features['r11-gate3-surviving-scale']['geometry_role'],
                         self.original['r11-gate3-surviving-scale']['geometry_role'])

    def test_actual_svg_source_paths_and_point_positions_match_the_mother_plan(self):
        rendered = {}
        for filename in ('homepage-plan.svg', 'core-plan.svg'):
            tree = ET.parse(SOURCE / filename)
            checked = []
            for node in tree.iter():
                ident = node.get('data-feature-id')
                if ident is None or node.get('data-geometry-sha256') is None:
                    continue
                self.assertIn(ident, self.original)
                feature = self.original[ident]
                self.assertEqual(node.get('data-geometry-sha256'), geom_hash(feature), (filename, ident))
                shapes = [shape for shape in node.iter() if shape.get('data-source-shape') == 'true']
                self.assertEqual(len(shapes), 1, (filename, ident, 'one explicit source shape expected'))
                shape = shapes[0]
                geometry = feature['geometry']
                if geometry['type'] == 'Point':
                    self.assertEqual(shape.tag, NS + 'circle')
                    x, y = geometry['coordinates']
                    self.assertAlmostEqual(float(shape.get('cx')), x, places=5)
                    self.assertAlmostEqual(float(shape.get('cy')), -y, places=5)
                else:
                    self.assertEqual(shape.tag, NS + 'path')
                    self.assertEqual(shape.get('d'), path_data(geometry), (filename, ident))
                self.assertIsNone(shape.get('transform'), (filename, ident, 'source shape has an independent transform'))
                self.assertIsNone(node.get('transform'), (filename, ident, 'source object has an independent transform'))
                checked.append(ident)
            self.assertGreater(len(checked), 30, filename)
            rendered[filename] = set(checked)
        core_ids = {feature['id'] for feature in self.core['source_geometry_features']}
        self.assertTrue(core_ids.issubset(rendered['core-plan.svg']))
        self.assertTrue(core_ids.issubset(rendered['homepage-plan.svg']))
        source_ids = {ident for ident, feature in self.original.items()
                      if feature['layer'] == 'source' and feature.get('default_visible') is not False}
        self.assertTrue(source_ids.issubset(rendered['homepage-plan.svg']))

    def test_both_views_use_uniform_global_transforms_and_the_city_view_is_complete(self):
        views = {view['id']: view for view in self.plan['publication_views']}
        self.assertEqual(set(views), {'all', 'core'})
        full = bounds([feature for feature in self.r11['features'] if feature.get('default_visible') is not False])
        box = views['all']['world_bounds_xy_m']
        self.assertLessEqual(box[0], full[0])
        self.assertLessEqual(box[1], full[1])
        self.assertGreaterEqual(box[2], full[2])
        self.assertGreaterEqual(box[3], full[3])
        for view in views.values():
            svg = ET.parse(SOURCE / view['svg'])
            groups = {node.get('data-viewport-id'): node for node in svg.iter() if node.get('data-viewport-id')}
            self.assertEqual(set(groups), {item['id'] for item in view['viewport_matrices']})
            for item in view['viewport_matrices']:
                ident = item['id']
                x0, y0, x1, y1 = item['world_bounds_xy_m']
                sx, sy, sw, sh = item['screen_box_px']
                scale = sw / (x1 - x0)
                self.assertAlmostEqual(scale, sh / (y1 - y0), places=10)
                expected = [[scale, 0, sx - scale * x0], [0, -scale, sy + scale * y1], [0, 0, 1]]
                for actual_row, expected_row in zip(item['world_xy_to_svg_matrix'], expected):
                    for actual, wanted in zip(actual_row, expected_row):
                        self.assertAlmostEqual(actual, wanted, places=9)
                self.assertIs(item['per_object_transforms'], False)
                node = groups[ident]
                match = re.fullmatch(r'translate\(([-+\d.eE]+) ([-+\d.eE]+)\) scale\(([-+\d.eE]+)\)', node.get('transform', ''))
                self.assertIsNotNone(match, ident)
                tx, ty, actual_scale = map(float, match.groups())
                self.assertAlmostEqual(tx, expected[0][2], places=8)
                self.assertAlmostEqual(ty, expected[1][2], places=8)
                self.assertAlmostEqual(actual_scale, scale, places=10)
                drawn = [child.get('data-feature-id') for child in node.iter() if child.get('data-feature-id')]
                self.assertEqual(set(drawn), set(item['drawn_feature_ids']))
                self.assertEqual(len(drawn), len(set(drawn)), (ident, 'duplicated geometry within a viewport'))


class DrawingReviewAcceptance(unittest.TestCase):
    def test_a_pending_visual_review_cannot_be_published(self):
        review = read_json(SOURCE / 'review.json')
        review['visual_review']['status'] = 'pending_actual_render_review'

        def read(name):
            return encoded(review) if name == 'review.json' else (SOURCE / name).read_bytes()

        with self.assertRaisesRegex(AssertionError, 'visual review is not complete'):
            publisher.validate_review(read)

    def test_changed_drawing_bytes_invalidate_the_previous_review(self):
        for filename in ('homepage-plan.svg', 'core-plan.png'):
            original = (SOURCE / filename).read_bytes()

            def read(name):
                return original + b'\n' if name == filename else (SOURCE / name).read_bytes()

            with self.subTest(filename=filename), self.assertRaisesRegex(AssertionError, 'changed after visual review'):
                publisher.validate_review(read)


class PublicationAcceptance(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.info = read_json(SITE / 'build-info.json')
        cls.read = staticmethod(lru_cache(maxsize=None)(lambda name: (SITE / name).read_bytes()))
        from homepage_r28 import restore as restore_r27
        cls.info, historical_read = restore_r27(cls.info, cls.read)
        cls.read = staticmethod(historical_read)
        if publisher.KEY not in cls.info:
            raise AssertionError('Build the actual R18 publication before acceptance testing')
        cls.report = publisher.verify(cls.info, cls.read)

    def test_publication_restores_the_exact_previous_home_and_source_resources(self):
        self.assertEqual(self.report['status'], 'passed')
        previous_info, previous_read = publisher.restore_core_r17_context(self.info, self.read)
        self.assertIn('core_r17', previous_info)
        self.assertNotIn(publisher.KEY, previous_info)
        for path in ('index.html', 'v3.0-dual.html'):
            self.assertEqual(publisher.strip_home(self.read(path)), previous_read(path))
            self.assertIn(b'id="home-plan-r18"', self.read(path))
        for path in ('city-plan-r11/plan.json', 'core-r17/scene.json', 'core-r17/materials.json'):
            self.assertEqual(self.info['files_sha256'][path], previous_info['files_sha256'][path])
            self.assertEqual(self.read(path), previous_read(path))

    def test_homepage_dependencies_remain_fingerprinted(self):
        from city_nodes_r7_verify import Document
        meta = self.info[publisher.KEY]
        stylesheet = meta['homepage_stylesheet']
        expected = self.read(publisher.FOLDER + '/topic.css')
        self.assertEqual(stylesheet, publisher.style_asset(expected))
        self.assertEqual(self.read(stylesheet), expected)
        self.assertEqual(self.info['files_sha256'][stylesheet], hashlib.sha256(expected).hexdigest())
        for page in publisher.PAGES:
            document = Document(self.read(page))
            dependencies = [attrs.get('src') or attrs.get('href') for tag, attrs in document.elements
                            if tag == 'script' and attrs.get('src')
                            or tag == 'link' and attrs.get('rel') == 'stylesheet']
            self.assertTrue(dependencies)
            self.assertTrue(all(path.startswith('./_assets/') for path in dependencies), (page, dependencies))
            self.assertEqual(dependencies.count('./' + stylesheet), 1)

    def test_pdf_and_offline_bundle_contain_the_published_drawings(self):
        meta = self.info[publisher.KEY]
        pdf = PdfReader(io.BytesIO(self.read(publisher.PDF)))
        self.assertEqual(len(pdf.pages), meta['pdf']['pages'])
        self.assertIn(self.info['source_commit'], str((pdf.metadata or {}).get('/Keywords', '')))
        self.assertGreaterEqual(len(pdf.pages), 2)
        for page in pdf.pages:
            self.assertGreaterEqual(sum('\u3400' <= char <= '\u9fff' for char in (page.extract_text() or '')), 8)
        with ZipFile(io.BytesIO(self.read(publisher.BUNDLE))) as archive:
            manifest = json.loads(archive.read(publisher.MANIFEST))
            self.assertEqual(manifest['source_commit'], self.info['source_commit'])
            self.assertEqual(set(archive.namelist()), set(manifest['files_sha256']) | {publisher.MANIFEST})
            for path, expected in manifest['files_sha256'].items():
                self.assertEqual(hashlib.sha256(archive.read(path)).hexdigest(), expected)
                self.assertEqual(expected, self.info['files_sha256'][path])
            for name in ('homepage-plan.svg', 'core-plan.svg', 'plan.json', 'view-contract.json'):
                self.assertIn(publisher.FOLDER + '/' + name, archive.namelist())

    def test_an_old_resource_change_or_removed_drawing_is_not_a_valid_release(self):
        for mutation in ('old_geometry', 'missing_drawing'):
            info = copy.deepcopy(self.info)
            path = 'city-plan-r11/plan.json' if mutation == 'old_geometry' else publisher.FOLDER + '/core-plan.svg'
            replacement = self.read(path) + b'\n'
            if mutation == 'old_geometry':
                info['files_sha256'][path] = hashlib.sha256(replacement).hexdigest()
            else:
                del info['files_sha256'][path]

            def read(name):
                return replacement if name == path and mutation == 'old_geometry' else self.read(name)

            with self.subTest(mutation=mutation), self.assertRaises(AssertionError):
                publisher.verify(info, read)


if __name__ == '__main__':
    unittest.main()
