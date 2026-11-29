"""Independent geometry/claim checks and real-publication regression tests.

Run after build_all. Mutations must fail even when current metadata hashes are
rewritten; a successful checksum alone cannot confer historical certainty.
"""
import copy
from functools import lru_cache
import hashlib
import io
import json
from pathlib import Path
import sys
import unittest
from unittest.mock import patch
import xml.etree.ElementTree as ET
from zipfile import ZipFile, ZIP_DEFLATED

ROOT = Path(__file__).resolve().parents[1]
SITE = ROOT / '_site'
sys.path.insert(0, str(ROOT / 'tools'))
import core_r17 as publisher
import core_r17_validate as validator


def encoded(value):
    return (json.dumps(value, ensure_ascii=False, indent=2) + '\n').encode('utf-8')


class SceneAcceptance(unittest.TestCase):
    def assert_json_rejected(self, changes):
        original = validator.read

        def read(path):
            name = Path(path).relative_to(ROOT).as_posix()
            return copy.deepcopy(changes[name]) if name in changes else original(path)

        with patch.object(validator, 'read', side_effect=read), self.assertRaises(AssertionError):
            validator.validate_scene()

    def test_saved_sources_material_scopes_and_rendered_vertices(self):
        self.assertEqual(validator.validate_evidence()['resolved_source_pointers'], 84)
        result = validator.validate_scene()
        self.assertEqual(result['source_geometries'], 34)
        self.assertGreater(result['ground_vertices_checked'], 900)
        self.assertGreater(result['shared_camera_vertices_checked'], 3000)

    def test_shifted_source_geometry_is_rejected(self):
        scene = validator.read(ROOT / 'research/core-r17/scene.json')
        feature = next(f for f in scene['source_geometry_features'] if f['id'] == 'r11-taiji-scale')
        feature['geometry']['coordinates'][0][0][0] += 20
        self.assert_json_rejected({'research/core-r17/scene.json': scene})

    def test_partial_source_promoted_to_complete_outline_is_rejected(self):
        scene = validator.read(ROOT / 'research/core-r17/scene.json')
        feature = next(f for f in scene['source_geometry_features'] if f['id'] == 'r11-gate3-surviving-scale')
        feature['geometry_role'] = 'complete_excavated_gate_outline'
        self.assert_json_rejected({'research/core-r17/scene.json': scene})

    def test_tower_colour_spread_to_palace_is_rejected(self):
        scene = validator.read(ROOT / 'research/core-r17/scene.json')
        display = validator.read(ROOT / 'research/core-r17/display-parameters.json')
        model = next(m for m in display['models'] if m['object_id'] == 'r17-taiji-main')
        model['material_bindings']['wall'] = 'mat-upperwall-hypothesis'
        next(o for o in scene['objects'] if o['id'] == 'r17-taiji-main')['model_parts'] = [copy.deepcopy(model)]
        self.assert_json_rejected({'research/core-r17/scene.json': scene,
                                  'research/core-r17/display-parameters.json': display})

    def test_east_gate_point_cannot_receive_west_gate_massing(self):
        scene = validator.read(ROOT / 'research/core-r17/scene.json')
        display = validator.read(ROOT / 'research/core-r17/display-parameters.json')
        model = next(m for m in display['models'] if m['object_id'] == 'r17-yongning-gates-ew')
        model['geometry_id'] = 'r11-yongning-YN11-GATE-E-MARK'
        next(o for o in scene['objects'] if o['id'] == 'r17-yongning-gates-ew')['model_parts'] = [copy.deepcopy(model)]
        self.assert_json_rejected({'research/core-r17/scene.json': scene,
                                  'research/core-r17/display-parameters.json': display})

    def test_svg_only_extra_storey_and_moved_geometry_are_rejected(self):
        original = ET.parse
        target = ROOT / 'research/core-r17/tinted.svg'
        for mutation in ('extra_storey', 'moved_ground_vertex'):
            tree = original(target)
            if mutation == 'extra_storey':
                tower = next(e for e in tree.iter() if e.attrib.get('id', '').endswith('TOWER-PLINTH-upper'))
                ET.SubElement(tower, '{http://www.w3.org/2000/svg}g', {'data-storey': '10'})
            else:
                group = next(e for e in tree.iter() if e.attrib.get('id') == 'tinted-r11-taiji-scale')
                shape = next(e for e in group if 'points' in e.attrib)
                points = shape.attrib['points'].split()
                x, y = map(float, points[0].split(','))
                points[0] = f'{x+15},{y}'
                shape.set('points', ' '.join(points))

            def parse(path, *args, **kwargs):
                return tree if Path(path) == target else original(path, *args, **kwargs)

            with self.subTest(mutation=mutation), patch.object(validator.ET, 'parse', side_effect=parse):
                with self.assertRaises(AssertionError):
                    validator.validate_scene()


class PublicationAcceptance(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.info = json.loads((SITE / 'build-info.json').read_bytes())
        cls.read = staticmethod(lru_cache(maxsize=None)(lambda name: (SITE / name).read_bytes()))
        if publisher.KEY not in cls.info:
            raise AssertionError('Build the real R17 publication before acceptance testing')
        cls.baseline = publisher.verify(cls.info, cls.read)

    def assert_rejected(self, replacements=None, metadata_changes=None, removed_paths=()):
        info, changes = copy.deepcopy(self.info), dict(replacements or {})
        meta = info[publisher.KEY]
        for name in removed_paths:
            del info['files_sha256'][name]
            del meta['files_sha256'][name]
        for name, raw in changes.items():
            value = hashlib.sha256(raw).hexdigest()
            info['files_sha256'][name] = value
            if name in meta['files_sha256']:
                meta['files_sha256'][name] = value
            if name in meta['homepage_after_sha256']:
                meta['homepage_after_sha256'][name] = value
        meta.update(metadata_changes or {})
        changes[publisher.META] = encoded(meta)
        info['files_sha256'][publisher.META] = hashlib.sha256(changes[publisher.META]).hexdigest()

        def read(name):
            return changes[name] if name in changes else self.read(name)

        with self.assertRaises(AssertionError):
            publisher.verify(info, read)

    def test_real_publication_preserves_hero_and_supports_offline_downloads(self):
        self.assertEqual(self.baseline['status'], 'passed')
        self.assertEqual(self.baseline['objects'], 15)
        self.assertEqual(self.baseline['materials'], 14)
        self.assertEqual(self.baseline['pdf_pages'], 5)
        self.assertTrue(self.baseline['offline_files_match_publication'])
        old, previous = publisher.restore_v16_context(self.info, self.read)
        hero = next(path for path in old['files_sha256'] if path.endswith('-luoyang-panorama-yongning-v16.webp'))
        self.assertEqual(self.info['files_sha256'][hero], old['files_sha256'][hero])
        for page in publisher.PAGES:
            self.assertEqual(publisher.strip_home(self.read(page)), previous(page))
            self.assertIn(b'luoyang-core-r17.html', self.read(page))

    def test_old_geometry_cannot_be_rehashed_into_acceptance(self):
        path = 'city-plan-r11/plan.json'
        self.assert_rejected({path: self.read(path) + b'\n'})

    def test_homepage_and_research_warning_cannot_be_changed(self):
        path = 'index.html'
        changed = self.read(path).replace('逐项回查位置、形制和材料依据'.encode(), '已经精确恢复全部历史颜色'.encode())
        self.assertNotEqual(changed, self.read(path))
        self.assert_rejected({path: changed})

    def test_false_precision_or_safe_structure_metadata_is_rejected(self):
        for claim in ({'new_ancient_coordinates': 1}, {'historical_ground_truth_upgraded': True},
                      {'structural_feasibility': 'established'}):
            with self.subTest(claim=claim):
                self.assert_rejected(metadata_changes=claim)

    def test_current_diagram_and_material_substitutions_are_rejected(self):
        for name in ('plan.svg', 'tinted.png', 'materials.json'):
            path = 'core-r17/' + name
            with self.subTest(path=path):
                self.assert_rejected({path: self.read(path) + b'\n'})

    def test_offline_bundle_substitution_is_rejected(self):
        changed = io.BytesIO()
        with ZipFile(io.BytesIO(self.read(publisher.BUNDLE))) as old, ZipFile(changed, 'w', ZIP_DEFLATED) as new:
            for name in old.namelist():
                raw = old.read(name)
                if name == publisher.PAGE:
                    raw = raw.replace('太极'.encode(), '替换'.encode())
                new.writestr(name, raw)
        self.assert_rejected({publisher.BUNDLE: changed.getvalue()})

    def test_coherently_removed_offline_material_file_is_rejected(self):
        manifest = json.loads(self.read(publisher.MANIFEST))
        omitted = 'core-r17/materials.csv'
        del manifest['files_sha256'][omitted]
        manifest_raw = encoded(manifest)
        changed = io.BytesIO()
        with ZipFile(io.BytesIO(self.read(publisher.BUNDLE))) as old, ZipFile(changed, 'w', ZIP_DEFLATED) as new:
            for name in old.namelist():
                if name != omitted:
                    new.writestr(name, manifest_raw if name == publisher.MANIFEST else old.read(name))
        self.assert_rejected({publisher.BUNDLE: changed.getvalue(), publisher.MANIFEST: manifest_raw})

    def test_required_camera_cannot_disappear_from_all_manifests(self):
        manifest = json.loads(self.read(publisher.MANIFEST))
        omitted = 'core-r17/camera.json'
        del manifest['files_sha256'][omitted]
        manifest_raw = encoded(manifest)
        changed = io.BytesIO()
        with ZipFile(io.BytesIO(self.read(publisher.BUNDLE))) as old, ZipFile(changed, 'w', ZIP_DEFLATED) as new:
            for name in old.namelist():
                if name != omitted:
                    new.writestr(name, manifest_raw if name == publisher.MANIFEST else old.read(name))
        self.assert_rejected({publisher.BUNDLE: changed.getvalue(), publisher.MANIFEST: manifest_raw},
                             removed_paths=[omitted])


if __name__ == '__main__':
    unittest.main()
