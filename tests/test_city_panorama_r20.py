"""Independent R20 checks against frozen R18/R19 geometry and R17 materials.

The drawing-stage classes read actual SVG attributes. They neither import the
R20 renderer nor use its material mapping as an expected answer. Publication
checks additionally read real public files and every offline archive member.
"""
from collections import Counter, defaultdict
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


ROOT = Path(__file__).resolve().parents[1]
SOURCE = ROOT / 'research/city-panorama-r20'
PREDECESSOR = ROOT / 'research/city-massing-r19'
SITE = ROOT / '_site'
NS = '{http://www.w3.org/2000/svg}'
DRAWINGS = {'city-panorama.svg': 'city-massing.svg', 'core-panorama.svg': 'core-comparison.svg'}
FROZEN = {
    'research/homepage-plan-r18/plan.json': '1b28a29f0220d7d9e6253d79f39209f4c38cef57c2e697aa3130c0aa307a20b7',
    'research/city-massing-r19/scene.json': '8ae632ecc0015813dac69391348a1df7e1459e1427b75e2f1cf31a9e77c87209',
    'research/city-massing-r19/camera.json': 'a126e4ba9914f18ece2304f417a5745d24d139a7324ac7a30aab6ceee6d2b79d',
    'research/city-massing-r19/city-massing.svg': '70695e95d366ebef8f9eeb24a1110dd2955f54e1feb90b724e89d3260202fd67',
    'research/city-massing-r19/core-comparison.svg': '1a8c0cfe5e5f614c5e5b9944c9724ffd8b16cb62ee257d6011b98f07aeb7b20e',
    'research/core-r17/materials.json': '37c12b8ef9e13b883326aa5893656e36e1a626730596cf1dd048052bf6c1238f',
}
WEST_WALLS = {'r11-yongning-YN11-WALL-W-N', 'r11-yongning-YN11-WALL-W-S'}
TEMPLE_ROOFS = {'r17-yongning-tower', 'r17-yongning-hall', 'r17-yongning-gate-s', 'r17-yongning-gates-ew'}
COMPARATIVE_ROOFS = {'r17-taiji-main', 'r17-changhe-main'}
CARD_ONLY = {'mat-lime-floor-local', 'mat-gate-polychromy-hypothesis', 'mat-taiji-plaster-observed'}


def load(path):
    return json.loads(Path(path).read_bytes())


def sha(raw):
    return hashlib.sha256(raw).hexdigest()


def tracked_nodes(tree):
    return [node for node in tree.iter() if node.get('data-world-vertices') is not None]


def geometry_signature(node):
    """Include actual screen coordinates and source identity, not audit flags."""
    keys = ('points', 'cx', 'cy', 'r', 'data-world-vertices', 'data-feature-id',
            'data-object-id', 'data-mesh-id', 'data-projection-view', 'data-part',
            'data-storey', 'data-source-role', 'data-z-unit', 'opacity', 'stroke-dasharray')
    return (node.tag, tuple((key, node.get(key)) for key in keys))


def audit_actual_geometry(case, tree, predecessor):
    expected = Counter(geometry_signature(node) for node in tracked_nodes(predecessor))
    actual = Counter(geometry_signature(node) for node in tracked_nodes(tree))
    case.assertEqual(actual, expected, 'Actual R20 vertices, visibility or source identities changed')
    parents = {child: parent for parent in tree.iter() for child in parent}
    shapes = {'circle', 'polygon', 'polyline', 'path', 'rect', 'line', 'ellipse', 'image', 'use'}
    for group in tree.iter():
        if group.get('data-layer') not in ('source-ground', 'conditional-upper-display'):
            continue
        for node in group.iter():
            if node.tag.rsplit('}', 1)[-1] in shapes:
                case.assertIsNotNone(node.get('data-world-vertices'), 'Untracked geometry or texture added')
    for node in tracked_nodes(tree):
        parent = node
        while parent is not None:
            case.assertIsNone(parent.get('transform'), 'An extra transform moves frozen geometry')
            case.assertIsNone(parent.get('filter'), 'A filter changes controlled scene rendering')
            case.assertNotIn('transform', parent.get('style', ''))
            parent = parents.get(parent)


def expected_binding(mesh):
    """Apply the frozen R17 evidence limits to R19's already-reviewed parts.

    This decision table is deliberately independent of material-application.json
    and of every R20 implementation function.
    """
    part, obj, fid = mesh['part'], mesh['object_id'], mesh['geometry_id']
    if part.startswith('body-side-'):
        material = ('mat-vermillion' if mesh['storey'] == 1 else 'mat-upperwall-hypothesis') \
            if obj == 'r17-yongning-tower' else 'mat-unknown-neutral'
        return material, 'wall', 'mat-wood-hypothesis', 'exposed-edge'
    if part in ('body-top', 'plinth-top'):
        return 'mat-unknown-neutral', part, None, None
    if part.startswith('plinth-side-'):
        return 'mat-stone-plinth', 'plinth-side', None, None
    if part.startswith('scale-box-'):
        return 'mat-unknown-neutral', 'scale-box-top' if part == 'scale-box-top' else 'scale-box-side', None, None
    if part.startswith('roof-'):
        if obj not in TEMPLE_ROOFS | COMPARATIVE_ROOFS:
            raise AssertionError(f'Unapproved roof object: {obj}')
        return ('mat-roof-grey' if obj in TEMPLE_ROOFS else 'mat-roof-comparison'), 'roof', None, None
    if part.startswith('finial-chain-'):
        return 'mat-iron', 'iron-chain', None, None
    if part.startswith('finial-'):
        return 'mat-gold', 'finial', None, None
    if part.startswith(('wall-plane-', 'wall-top-')):
        return ('mat-westwall-white' if fid in WEST_WALLS else 'mat-earth'), \
            ('wall-plane' if part.startswith('wall-plane-') else 'wall-top-edge'), None, None
    raise AssertionError(f'Unreviewed mesh part: {part}')


def actual_colour(material, mesh):
    """Independent arithmetic for the declared pale display, not a historic RGB."""
    base = material['display']['base_color_hex'].lstrip('#')
    source_rgb = [int(base[index:index + 2], 16) for index in (0, 2, 4)]
    paper_rgb = (255, 253, 248)
    mixed = [round(colour * .82 + paper * .18) for colour, paper in zip(source_rgb, paper_rgb)]
    factor = mesh['schematic_shading_factor']
    return '#' + ''.join(f'{max(0, min(255, round(value * factor))):02x}' for value in mixed)


def audit_materials(case, tree, meshes, materials):
    seen = set()
    for node in tracked_nodes(tree):
        mesh_id = node.get('data-mesh-id')
        if mesh_id is None:
            case.assertIsNone(node.get('data-material-id'), 'A source point/line was given a material surface')
            case.assertIsNone(node.get('data-stroke-material-id'))
            continue
        case.assertIn(mesh_id, meshes)
        mesh = meshes[mesh_id]
        expected = expected_binding(mesh)
        actual = (node.get('data-material-id'), node.get('data-material-part'),
                  node.get('data-stroke-material-id'), node.get('data-stroke-material-part'))
        case.assertEqual(actual, expected, f'{mesh_id}/{mesh["part"]}: material escaped its evidence scope')
        for material_id, part in (expected[:2], expected[2:]):
            if material_id is None:
                continue
            record = materials[material_id]
            seen.add(material_id)
            case.assertEqual(record['rendering']['status'], 'rendered')
            case.assertIn(mesh['object_id'], record['object_ids'])
            case.assertIn(part, record['rendering']['parts'])
            if record.get('geometry_ids'):
                case.assertIn(mesh['geometry_id'], record['geometry_ids'])
        paint_attribute = 'fill' if mesh['primitive'] == 'polygon' else 'stroke'
        case.assertEqual(node.get(paint_attribute).lower(), actual_colour(materials[expected[0]], mesh),
                         f'{mesh_id}: visible {paint_attribute} differs from the declared material')
        if expected[2] is not None:
            case.assertEqual(node.get('stroke').lower(), actual_colour(materials[expected[2]], mesh))
        case.assertNotRegex(node.get('style', ''), r'(?i)(?:fill|stroke|color)\s*:',
                            'CSS overrides the audited visible material')
    case.assertEqual(seen, {mid for mid, record in materials.items() if record['rendering']['status'] == 'rendered'})
    case.assertEqual(len(seen), 11)
    case.assertFalse(seen & CARD_ONLY)


class SourceGeometryAcceptance(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.plan = load(ROOT / 'research/homepage-plan-r18/plan.json')
        cls.old_scene = load(PREDECESSOR / 'scene.json')
        cls.scene = load(SOURCE / 'scene.json')
        cls.old_camera = load(PREDECESSOR / 'camera.json')
        cls.camera = load(SOURCE / 'camera.json')

    def test_frozen_ground_ids_meshes_and_unresolved_positions_are_preserved(self):
        for path, expected in FROZEN.items():
            self.assertEqual(sha((ROOT / path).read_bytes()), expected, path)
        self.assertEqual(len(self.plan['features']), 237)
        self.assertEqual(self.scene['source_geometry_features'], self.plan['features'])
        for key in ('frame', 'objects', 'models', 'conditional_wall_planes', 'core_geometry_ids',
                    'core_geometry_to_objects', 'surface_meshes', 'unknown_relations'):
            self.assertEqual(self.scene[key], self.old_scene[key], key)
        self.assertEqual(len(self.scene['surface_meshes']), 230)
        self.assertEqual(len(self.scene['core_geometry_ids']), 34)
        self.assertEqual(len(self.scene['objects']), 15)
        for key in ('new_historical_coordinates', 'new_shoreline_geometries', 'evidence_grade_upgrades'):
            self.assertEqual(self.scene[key], 0, key)
        self.assertEqual(self.scene['coordinate_contract']['z_unit'], 'display_unit_not_metre')
        self.assertTrue(all(mesh['z_unit'] == 'display_unit_not_metre' for mesh in self.scene['surface_meshes']))

    def test_all_four_cameras_retain_the_original_numbers_and_ground_crops(self):
        self.assertEqual(len(self.camera['views']), 4)
        old_views = {view['id']: view for view in self.old_camera['views']}
        views = {view['id']: view for view in self.camera['views']}
        self.assertEqual(set(views), set(old_views))
        for ident, previous in old_views.items():
            current = views[ident]
            for key, value in previous.items():
                if key != 'svg_file':
                    self.assertEqual(current[key], value, f'{ident}/{key}')
            self.assertEqual(DRAWINGS[current['svg_file']], previous['svg_file'])
        for key in ('ground_frame_id', 'azimuth_deg', 'elevation_deg', 'xy_unit', 'z_unit', 'raw_projection_matrix'):
            self.assertEqual(self.camera[key], self.old_camera[key], key)

    def test_actual_svg_geometry_is_unchanged_and_corrupt_vertices_are_rejected(self):
        for filename, predecessor in DRAWINGS.items():
            tree, previous = ET.parse(SOURCE / filename).getroot(), ET.parse(PREDECESSOR / predecessor).getroot()
            with self.subTest(file=filename):
                audit_actual_geometry(self, tree, previous)
                changed = copy.deepcopy(tree)
                node = next(item for item in tracked_nodes(changed) if item.get('points'))
                coordinates = node.get('points').split()
                x, y = map(float, coordinates[0].split(','))
                coordinates[0] = f'{x + .5},{y}'
                node.set('points', ' '.join(coordinates))
                with self.assertRaises(AssertionError):
                    audit_actual_geometry(self, changed, previous)
                changed = copy.deepcopy(tree)
                group = next(item for item in changed.iter() if item.get('data-layer') == 'conditional-upper-display')
                ET.SubElement(group, NS + 'polygon', {'points': '0,0 10,0 0,10', 'fill': '#aaa'})
                with self.assertRaises(AssertionError):
                    audit_actual_geometry(self, changed, previous)

    def test_axis_diagnostics_cover_every_actual_multiline_segment(self):
        report = load(SOURCE / 'composition-review.json')
        trees = [ET.parse(SOURCE / filename).getroot() for filename in DRAWINGS]
        nodes = [node for tree in trees for node in tracked_nodes(tree)]
        features = {feature['id']: feature for feature in self.plan['features']}
        self.assertEqual({view['view_id'] for view in report['views']},
                         {view['id'] for view in self.camera['views']})
        for view in report['views']:
            self.assertEqual({axis['feature_id'] for axis in view['axes']},
                             {'geo-tongtuo-avenue', 'geo-tongtuo-cross-street'})
            for axis in view['axes']:
                fid = axis['feature_id']
                self.assertEqual(axis['source_world_paths_xy'], features[fid]['geometry']['coordinates'])
                actual_nodes = [node for node in nodes if node.get('data-projection-view') == view['view_id']
                                and node.get('data-feature-id') == fid and node.get('data-part') == 'source-geometry']
                projected = axis['projected_paths_px']
                self.assertEqual(len(projected), len(axis['source_world_paths_xy']))
                self.assertEqual(len(actual_nodes), len(projected))
                for path, node in zip(projected, actual_nodes):
                    actual = [[float(value) for value in pair.split(',')] for pair in node.get('points').split()]
                    self.assertEqual(len(path), len(actual))
                    for expected_point, actual_point in zip(path, actual):
                        for expected_value, actual_value in zip(expected_point, actual_point):
                            self.assertAlmostEqual(expected_value, actual_value, delta=1e-5)


class MaterialApplicationAcceptance(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.meshes = {mesh['id']: mesh for mesh in load(PREDECESSOR / 'scene.json')['surface_meshes']}
        cls.materials = {record['id']: record for record in load(ROOT / 'research/core-r17/materials.json')['materials']}
        cls.trees = {filename: ET.parse(SOURCE / filename).getroot() for filename in DRAWINGS}

    def test_actual_faces_and_strokes_follow_scoped_materials_and_rgb(self):
        self.assertEqual({mid for mid, item in self.materials.items() if item['rendering']['status'] == 'card_only'}, CARD_ONLY)
        for filename, tree in self.trees.items():
            with self.subTest(file=filename):
                audit_materials(self, tree, self.meshes, self.materials)

    def test_downloadable_material_mapping_agrees_with_independent_scope_and_paint(self):
        records = load(SOURCE / 'material-application.json')['mesh_materials']
        self.assertEqual(len(records), 230)
        self.assertEqual(Counter(record['mesh_id'] for record in records), Counter(self.meshes.keys()))
        for record in records:
            mesh = self.meshes[record['mesh_id']]
            expected = expected_binding(mesh)
            self.assertEqual((record['material_id'], record['material_part'],
                              record.get('stroke_material_id'), record.get('stroke_material_part')), expected)
            material = self.materials[expected[0]]
            self.assertEqual(record['base_color_hex'].lower(), material['display']['base_color_hex'].lower())
            self.assertEqual(record['paper_mix'], .18)
            self.assertEqual(record['display_color_hex'].lower(), actual_colour(material, {**mesh, 'schematic_shading_factor': 1}))
            self.assertEqual(record['shaded_color_hex'].lower(), actual_colour(material, mesh))

    def test_actual_critical_material_face_counts_are_not_widened(self):
        counts = defaultdict(Counter)
        for tree in self.trees.values():
            for node in tracked_nodes(tree):
                if node.get('data-mesh-id'):
                    counts[node.get('data-projection-view')][node.get('data-material-id')] += 1
        self.assertEqual(set(counts), {'city', 'city-core-axon', 'core-axon'})
        for view, counter in counts.items():
            with self.subTest(view=view):
                self.assertEqual(sum(counter.values()), 230)
                self.assertEqual(counter['mat-vermillion'], 4)
                self.assertEqual(counter['mat-upperwall-hypothesis'], 32)
                self.assertEqual(counter['mat-stone-plinth'], 4)
                self.assertEqual(counter['mat-westwall-white'], 4)  # two planes plus their two edge lines
                self.assertEqual(counter['mat-earth'], 10)  # remaining five planes and five edge lines
                self.assertEqual(counter['mat-iron'], 4)

    def test_false_material_labels_and_visible_paint_cannot_pass(self):
        original = self.trees['core-panorama.svg']
        mutations = ('upper_red', 'plinth_top_stone', 'east_wall_white', 'card_only', 'paint_without_metadata')
        for mutation in mutations:
            tree = copy.deepcopy(original)
            nodes = [node for node in tracked_nodes(tree) if node.get('data-mesh-id')]
            if mutation == 'upper_red':
                node = next(n for n in nodes if n.get('data-material-id') == 'mat-upperwall-hypothesis')
                node.set('data-material-id', 'mat-vermillion')
            elif mutation == 'plinth_top_stone':
                node = next(n for n in nodes if n.get('data-part') == 'plinth-top')
                node.set('data-material-id', 'mat-stone-plinth')
            elif mutation == 'east_wall_white':
                node = next(n for n in nodes if n.get('data-material-id') == 'mat-earth')
                node.set('data-material-id', 'mat-westwall-white')
            elif mutation == 'card_only':
                nodes[0].set('data-material-id', 'mat-taiji-plaster-observed')
            else:
                node = next(n for n in nodes if n.get('data-material-id') == 'mat-upperwall-hypothesis')
                node.set('fill', '#ff0000')
            with self.subTest(mutation=mutation), self.assertRaises(AssertionError):
                audit_materials(self, tree, self.meshes, self.materials)


class PublicationAcceptance(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        sys.path.insert(0, str(ROOT / 'tools'))
        import city_panorama_r20
        cls.publisher = city_panorama_r20
        cls.info = load(SITE / 'build-info.json')
        cls.read = staticmethod(lru_cache(maxsize=None)(lambda path: (SITE / path).read_bytes()))
        from homepage_r28 import restore as restore_r27
        cls.info, historical_read = restore_r27(cls.info, cls.read)
        cls.read = staticmethod(historical_read)
        if 'city_panorama_r20' not in cls.info:
            raise AssertionError('Build the real R20 publication before PublicationAcceptance')

    def test_actual_predecessor_resources_keep_their_original_bytes(self):
        before = json.loads(self.read('city-panorama-r20/archive/build-info.json'))
        self.assertIn('city_massing_r19', before)
        self.assertNotIn('city_panorama_r20', before)
        protected = set(before['files_sha256']) - {'index.html', 'v3.0-dual.html', 'release.json'}
        self.assertGreater(len(protected), 1000)
        for path in protected:
            self.assertEqual(sha(self.read(path)), before['files_sha256'][path], path)
            self.assertEqual(self.info['files_sha256'][path], before['files_sha256'][path], path)
        self.assertEqual(self.read('homepage-plan-r18/plan.json'), (ROOT / 'research/homepage-plan-r18/plan.json').read_bytes())
        self.assertEqual(self.read('city-massing-r19/scene.json'), (PREDECESSOR / 'scene.json').read_bytes())
        self.assertEqual(self.publisher.verify(self.info, self.read)['status'], 'passed')

    def test_offline_bundle_has_exact_manifest_and_actual_public_bytes(self):
        folder = 'city-panorama-r20/'
        with ZipFile(io.BytesIO(self.read(folder + 'city-panorama-r20-offline.zip'))) as archive:
            manifest_name = folder + 'manifest.json'
            manifest = json.loads(archive.read(manifest_name))
            names = archive.namelist()
            self.assertEqual(len(names), len(set(names)), 'Duplicate archive names can shadow checked files')
            self.assertEqual(set(names), set(manifest['files_sha256']) | {manifest_name})
            self.assertEqual(manifest['source_commit'], self.info['source_commit'])
            required = {'luoyang-city-panorama-r20.html'} | {
                folder + name for name in (*DRAWINGS, 'city-panorama.png', 'core-panorama.png',
                                          'scene.json', 'camera.json', 'display-parameters.json',
                                          'material-application.json', 'composition-review.json',
                                          'sources.json', 'review.json', 'city-panorama-r20-atlas.pdf')}
            self.assertTrue(required <= set(names))
            for name, expected in manifest['files_sha256'].items():
                self.assertEqual(sha(archive.read(name)), expected, name)
                self.assertEqual(archive.read(name), self.read(name), name)
                self.assertEqual(sha(self.read(name)), self.info['files_sha256'][name], name)

    def test_corrupt_drawing_or_protected_ground_cannot_pass_publication(self):
        for path in ('city-panorama-r20/core-panorama.svg', 'homepage-plan-r18/plan.json'):
            info = copy.deepcopy(self.info)
            replacement = self.read(path) + b'\n'
            if path.startswith('homepage-plan-r18/'):
                info['files_sha256'][path] = sha(replacement)

            def read(name):
                return replacement if name == path else self.read(name)

            with self.subTest(path=path), self.assertRaises(AssertionError):
                self.publisher.verify(info, read)


if __name__ == '__main__':
    unittest.main()
