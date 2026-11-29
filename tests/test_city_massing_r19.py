"""Independent R19 ground/mesh checks, then the actual publication boundary.

Run the first two classes alone for the drawing milestone; no publisher or _site
is imported by those checks. Expectations come from frozen R18/R17 files and
independent arithmetic, never from the R19 renderer's audit flags.
"""
from collections import Counter, defaultdict
import copy
from functools import lru_cache
import hashlib
import io
import json
import math
from pathlib import Path
import re
import sys
import unittest
import xml.etree.ElementTree as ET
from zipfile import ZipFile

ROOT = Path(__file__).resolve().parents[1]
SOURCE = ROOT / 'research/city-massing-r19'
SITE = ROOT / '_site'
NS = '{http://www.w3.org/2000/svg}'
FROZEN_SOURCES = {
    'research/homepage-plan-r18/plan.json': '1b28a29f0220d7d9e6253d79f39209f4c38cef57c2e697aa3130c0aa307a20b7',
    'research/core-r17/scene.json': 'cc3c0d24e8d7e72c7a3ee6ece9fd4d0b16bef7ceae32d52670373c437aa05b9a',
    'research/core-r17/display-parameters.json': 'd30d09f1a9f417484081322136b66172bd0f06f735d2238462c8d00c06754dea',
    'research/core-r17/camera.json': 'c8be5106acf99baef2aac562bb8dbac226262979a92ff7826cca1b4c77b0bc4f',
}
DRAWINGS = ('city-massing.svg', 'core-comparison.svg')
MODEL_PARAMETER_KEYS = (
    'object_id', 'geometry_id', 'kind', 'storeys', 'body_height_display_units',
    'roof_rise_display_units', 'storey_advance_display_units', 'body_inside_base_ratio',
    'base_elevation_display_units', 'linear_taper_per_storey', 'eave_overhang_body_ratio',
    'storey_count_basis', 'upper_geometry_status', 'z_unit', 'historical_height_m',
    'upper_footprint_method', 'source_geometry_role', 'source_placement_status',
    'ground_source_geometry_unchanged', 'upper_proxy_quad_xy_m',
)


def read_json(path):
    return json.loads(Path(path).read_bytes())


def encoded(value):
    return (json.dumps(value, ensure_ascii=False, indent=2) + '\n').encode('utf-8')


def xyz_paths(geometry):
    kind = geometry['type']
    coordinates = geometry['coordinates']
    paths = [coordinates] if kind in ('LineString', 'Point') else coordinates
    if kind == 'Point':
        paths = [[coordinates]]
    return [[[x, y, 0] for x, y in path] for path in paths]


def open_polygon(points):
    return points[:-1] if len(points) > 1 and points[0] == points[-1] else points


def canonical(points):
    return tuple(tuple(round(float(value), 8) for value in point) for point in points)


def assert_points(case, actual, expected, message, tolerance=1e-8):
    case.assertEqual(len(actual), len(expected), message)
    for index, (point, wanted) in enumerate(zip(actual, expected)):
        case.assertEqual(len(point), len(wanted), message)
        for value, target in zip(point, wanted):
            case.assertTrue(math.isfinite(float(value)), message)
            case.assertAlmostEqual(float(value), float(target), delta=tolerance,
                                   msg=f'{message}; vertex {index}: {point} != {wanted}')


def independent_matrix(kind):
    if kind in ('plan', 'orthographic', 'orthographic_plan'):
        return [[1, 0, 0], [0, -1, 0]]
    azimuth, elevation = math.radians(15), math.radians(35)
    return [[math.cos(azimuth), math.sin(azimuth), 0],
            [math.sin(azimuth) * math.sin(elevation),
             -math.cos(azimuth) * math.sin(elevation), -math.cos(elevation)]]


def project(points, view):
    matrix = independent_matrix(view['kind'])
    return [[sum(row[k] * point[k] for k in range(3)) * view['uniform_scale']
             + view['translation_px'][axis] for axis, row in enumerate(matrix)]
            for point in points]


def actual_svg_points(node):
    if node.tag == NS + 'circle':
        return [[float(node.get('cx')), float(node.get('cy'))]]
    if node.tag not in (NS + 'polygon', NS + 'polyline'):
        raise AssertionError(f'Unexpected source/model shape: {node.tag}')
    values = [float(item) for item in re.findall(r'[-+]?(?:\d*\.\d+|\d+\.?\d*)(?:[eE][-+]?\d+)?', node.get('points', ''))]
    if len(values) % 2:
        raise AssertionError('Odd SVG coordinate count')
    return [values[index:index + 2] for index in range(0, len(values), 2)]


def audit_svg_projection(case, root, views):
    parents = {child: parent for parent in root.iter() for child in parent}
    for group in root.iter():
        layer = group.get('data-layer')
        if layer not in ('source-ground', 'conditional-upper-display'):
            continue
        for node in group.iter():
            if node.tag.rsplit('}', 1)[-1] in ('circle', 'polygon', 'polyline', 'path', 'rect', 'line', 'ellipse'):
                case.assertIsNotNone(node.get('data-world-vertices'), 'Untracked geometry added to the actual drawing')
                case.assertIsNotNone(node.get('data-feature-id'))
                if layer == 'conditional-upper-display':
                    case.assertIsNotNone(node.get('data-mesh-id'), 'Untracked upper geometry')
    count = 0
    for node in root.iter():
        world = node.get('data-world-vertices')
        if world is None:
            continue
        count += 1
        view_id = node.get('data-projection-view')
        case.assertIn(view_id, views)
        expected = project(json.loads(world), views[view_id])
        assert_points(case, actual_svg_points(node), expected,
                      f'{view_id}/{node.get("data-feature-id")}/{node.get("data-part")}', 1e-5)
        ancestor = node
        while ancestor is not None:
            case.assertIsNone(ancestor.get('transform'), 'Already-projected geometry has another transform')
            case.assertNotIn('transform', ancestor.get('style', ''), 'CSS transform modifies geometry')
            ancestor = parents.get(ancestor)
        for attribute in ('fill', 'stroke'):
            colour = node.get(attribute)
            if colour in (None, 'none', 'transparent'):
                continue
            match = re.fullmatch(r'#([0-9a-fA-F]{6})', colour)
            case.assertIsNotNone(match, f'Geometry colour must be explicit RGB neutral: {colour}')
            r, g, b = (int(match.group(1)[index:index + 2], 16) for index in (0, 2, 4))
            case.assertEqual((r, g, b), (r, r, r), f'Material hue retained: {colour}')
        case.assertIsNone(node.get('data-material-id'))
    case.assertGreater(count, 34, 'No real source/model vertices inspected')


def audit_mesh_provenance(case, scene, original_models, original_walls, features):
    models = {model['geometry_id']: model for model in original_models}
    walls = {wall['geometry_id']: wall for wall in original_walls}
    allowed = set(models) | set(walls)
    seen = set()
    for mesh in scene['surface_meshes']:
        ident = mesh['geometry_id']
        case.assertIn(ident, allowed, f'Unsupported upper geometry: {ident}')
        case.assertEqual(mesh['feature_id'], ident)
        case.assertIsNot(features[ident].get('default_visible'), False, ident)
        case.assertNotEqual(features[ident]['geometry']['type'], 'Point', ident)
        case.assertEqual(mesh['object_id'], models[ident]['object_id'] if ident in models else 'r17-yongning-walls')
        seen.add(ident)
    case.assertEqual(seen, allowed, 'Missing or additional upper sources')


def expected_upper_vertices(original_models, original_walls, features, original_parameters):
    """Recompute the earlier parameterized solid faces, without renderer code.

    Ordering is irrelevant: mesh keys denote the source, storey, and face. All
    lower/upper edge points must still be the independently calculated values.
    """
    expected = {}

    def store(fid, part, storey, vertices, primitive='polygon'):
        key = (fid, part, storey)
        if key in expected:
            raise AssertionError(f'Duplicate expected face: {key}')
        expected[key] = (primitive, vertices)

    def scale(ring, ratio):
        centroid = [sum(point[axis] for point in ring) / len(ring) for axis in range(2)]
        return [[point[axis] * ratio + centroid[axis] * (1 - ratio) for axis in range(2)] for point in ring]

    def prism(fid, prefix, storey, ring, lower, upper):
        for index in range(len(ring)):
            a, b = ring[index], ring[(index + 1) % len(ring)]
            store(fid, f'{prefix}-side-{index}', storey,
                  [[a[0], a[1], lower], [b[0], b[1], lower],
                   [b[0], b[1], upper], [a[0], a[1], upper]])
        store(fid, prefix + '-top', storey, [[x, y, upper] for x, y in ring])

    for model in original_models:
        fid = model['geometry_id']
        proxy = model['upper_proxy_quad_xy_m']
        if model['kind'] == 'scale_box':
            prism(fid, 'scale-box', 1, scale(proxy, model['body_inside_base_ratio']),
                  model['base_elevation_display_units'], model['body_height_display_units'])
            continue
        if 'plinth' in model:
            plinth = model['plinth']
            prism(fid, 'plinth', None, open_polygon(features[fid]['geometry']['coordinates'][0]),
                  plinth['bottom_z_display_units'], plinth['top_z_display_units'])
        for level in range(model['storeys']):
            lower = model['base_elevation_display_units'] + level * model['storey_advance_display_units']
            upper = lower + model['body_height_display_units']
            ratio = model['body_inside_base_ratio'] * (1 - level * model['linear_taper_per_storey'])
            body = scale(proxy, ratio)
            prism(fid, 'body', level + 1, body, lower, upper)
            roof = scale(body, model['eave_overhang_body_ratio'])
            west = [(roof[0][axis] + roof[3][axis]) / 2 for axis in range(2)]
            east = [(roof[1][axis] + roof[2][axis]) / 2 for axis in range(2)]
            ridge = [[west[axis] * (1 - fraction) + east[axis] * fraction for axis in range(2)]
                     + [upper + model['roof_rise_display_units']] for fraction in (.24, .76)]
            eaves = [[x, y, upper] for x, y in roof]
            faces = [[eaves[0], eaves[1], ridge[1], ridge[0]], [eaves[1], eaves[2], ridge[1]],
                     [eaves[2], eaves[3], ridge[0], ridge[1]], [eaves[3], eaves[0], ridge[0]]]
            for index, face in enumerate(faces):
                store(fid, f'roof-face-{index}', level + 1, face)
            store(fid, 'roof-ridge', level + 1, ridge, 'polyline')
        if model['object_id'] == 'r17-yongning-tower':
            ring = open_polygon(features[fid]['geometry']['coordinates'][0])
            center = [sum(point[axis] for point in ring) / len(ring) for axis in range(2)]
            top = (model['storeys'] - 1) * model['storey_advance_display_units'] \
                + model['base_elevation_display_units'] + model['body_height_display_units'] \
                + model['roof_rise_display_units']
            finial = original_parameters['tower_finial']
            store(fid, 'finial-axis', None, [center + [top], center + [top + finial['extension_display_units']]], 'polyline')
            for index in range(finial['drawn_disks']):
                radius, height = 2.2 - index * .08, top + 2 + index * .7
                store(fid, f'finial-disc-{index + 1}', None,
                      [[center[0] - radius, center[1], height], [center[0] + radius, center[1], height]], 'polyline')
            last_ring = scale(proxy, model['body_inside_base_ratio']
                              * (1 - model['linear_taper_per_storey'] * (model['storeys'] - 1))
                              * model['eave_overhang_body_ratio'])
            for index, (x, y) in enumerate(last_ring, 1):
                store(fid, f'finial-chain-{index}', None,
                      [center + [top + 7], [x, y, top - model['roof_rise_display_units']]], 'polyline')
    for wall in original_walls:
        fid, height = wall['geometry_id'], wall['height_display_units']
        line = features[fid]['geometry']['coordinates']
        for index, (a, b) in enumerate(zip(line, line[1:])):
            store(fid, f'wall-plane-segment-{index}', None,
                  [[a[0], a[1], 0], [b[0], b[1], 0], [b[0], b[1], height], [a[0], a[1], height]])
            store(fid, f'wall-top-segment-{index}', None, [[a[0], a[1], height], [b[0], b[1], height]], 'polyline')
    return expected


class SourceGeometryAcceptance(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.plan = read_json(ROOT / 'research/homepage-plan-r18/plan.json')
        cls.r17 = read_json(ROOT / 'research/core-r17/scene.json')
        cls.original_parameters = read_json(ROOT / 'research/core-r17/display-parameters.json')
        cls.scene = read_json(SOURCE / 'scene.json')
        cls.parameters = read_json(SOURCE / 'display-parameters.json')
        cls.features = {feature['id']: feature for feature in cls.plan['features']}
        cls.original_walls = [wall for obj in cls.r17['objects'] for wall in obj['conditional_wall_planes']]

    def test_frozen_inputs_and_complete_ground_catalog_are_preserved(self):
        for path, digest in FROZEN_SOURCES.items():
            self.assertEqual(hashlib.sha256((ROOT / path).read_bytes()).hexdigest(), digest, path)
        self.assertEqual(len(self.plan['features']), 237)
        self.assertEqual(len(self.plan['coverage']), 339)
        self.assertEqual(self.scene['source_geometry_features'], self.plan['features'])
        self.assertEqual(self.scene['frame'], self.plan['frame'])
        for path, digest in self.scene['source_inputs_sha256'].items():
            self.assertEqual(hashlib.sha256((ROOT / path).read_bytes()).hexdigest(), digest, path)
        self.assertEqual(self.scene['unknown_relations'], self.r17['unknown_relations'])
        self.assertEqual(Counter(item['geometry']['type'] for item in self.plan['features']),
                         {'Point': 166, 'Polygon': 29, 'MultiLineString': 23, 'LineString': 19})
        self.assertEqual(sum(item.get('default_visible') is False for item in self.plan['features']), 25)
        for feature in self.r17['source_geometry_features']:
            self.assertEqual(feature['geometry'], self.features[feature['id']]['geometry'], feature['id'])

    def test_existing_objects_and_height_parameters_are_not_new_reconstructions(self):
        objects = {obj['id']: obj for obj in self.scene['objects']}
        original_objects = {obj['id']: obj for obj in self.r17['objects']}
        self.assertEqual(set(objects), set(original_objects))
        self.assertEqual(len(objects), 15)
        self.assertEqual(len(self.plan['core_geometry_ids']), 34)
        for ident, original in original_objects.items():
            current = objects[ident]
            self.assertEqual(set(current['r11_geometry_ids']), set(original['r11_geometry_ids']), ident)
            self.assertEqual(current['render_mode'], original['render_mode'], ident)
            self.assertEqual(current['source_roles'], original['source_roles'], ident)
            self.assertIsNone(current['historical_height_m'], ident)
            self.assertEqual(current['conditional_wall_planes'], original['conditional_wall_planes'], ident)
        models = {model['geometry_id']: model for model in self.scene['models']}
        original_models = {model['geometry_id']: model for model in self.original_parameters['models']}
        self.assertEqual(set(models), set(original_models))
        self.assertEqual(len(models), 7)
        self.assertEqual(self.parameters['models'], self.scene['models'])
        for ident, original in original_objects.items():
            self.assertEqual(objects[ident]['model_parts'],
                             [models[part['geometry_id']] for part in original['model_parts']], ident)
        for ident, original in original_models.items():
            current = models[ident]
            for key in MODEL_PARAMETER_KEYS:
                self.assertEqual(current[key], original[key], f'{ident}/{key}')
            if 'plinth' in original:
                for key in ('geometry_id', 'bottom_z_display_units', 'top_z_display_units',
                            'height_display_units', 'z_unit', 'historical_height_m',
                            'source_reported_height_m', 'source_height_used_as_display_height',
                            'subsurface_foundation_extruded'):
                    self.assertEqual(current['plinth'][key], original['plinth'][key], f'{ident}/plinth/{key}')
        self.assertEqual(len(self.scene['conditional_wall_planes']), 7)
        self.assertEqual({p['geometry_id'] for p in self.scene['conditional_wall_planes']},
                         {p['geometry_id'] for p in self.original_walls})
        for obj in ('r17-taiji-east', 'r17-taiji-west', 'r17-yongning-gate-n'):
            self.assertEqual(objects[obj]['r11_geometry_ids'], [])
            self.assertEqual(objects[obj]['model_parts'], [])
        self.assertEqual(models['r11-gate2-scale']['kind'], 'scale_box')
        self.assertEqual(models['r11-gate2-scale']['roof_rise_display_units'], 0)
        self.assertEqual(self.features['r11-yongning-YN11-GATE-E-MARK']['geometry']['type'], 'Point')

    def test_actual_mesh_vertices_retain_the_original_storeys_taper_roofs_and_wall_gaps(self):
        expected = expected_upper_vertices(self.original_parameters['models'], self.original_walls,
                                           self.features, self.original_parameters)
        actual = {}
        ids = set()
        for mesh in self.scene['surface_meshes']:
            key = (mesh['geometry_id'], mesh['part'], mesh['storey'])
            self.assertNotIn(key, actual, f'Duplicate solid face {key}')
            self.assertNotIn(mesh['id'], ids)
            self.assertEqual(mesh['z_unit'], 'display_unit_not_metre')
            actual[key] = mesh
            ids.add(mesh['id'])
        self.assertEqual(set(actual), set(expected))
        self.assertEqual(len(actual), 230)
        for key, (primitive, vertices) in expected.items():
            self.assertEqual(actual[key]['primitive'], primitive, key)
            assert_points(self, actual[key]['world_vertices'], vertices, str(key))
        for mesh in actual.values():
            if mesh['geometry_id'] == 'r11-gate2-scale':
                self.assertTrue(mesh['part'].startswith('scale-box-'))
                self.assertGreater(mesh['opacity'], 0)
                self.assertLess(mesh['opacity'], 1)
                self.assertTrue(mesh['stroke_dasharray'])

    def test_actual_upper_sources_cannot_include_points_hidden_or_unlocated_geometry(self):
        audit_mesh_provenance(self, self.scene, self.original_parameters['models'],
                              self.original_walls, self.features)
        for forbidden in ('r11-yongning-YN11-GATE-E-MARK', 'geo-palace-layout-envelope',
                          'r11-gate3-surviving-scale', 'r11-yongning-YN11-TOWER-FOUNDATION'):
            changed = copy.deepcopy(self.scene)
            changed['surface_meshes'][0]['geometry_id'] = forbidden
            with self.subTest(forbidden=forbidden), self.assertRaises(AssertionError):
                audit_mesh_provenance(self, changed, self.original_parameters['models'],
                                      self.original_walls, self.features)


class ProjectionAcceptance(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.plan = read_json(ROOT / 'research/homepage-plan-r18/plan.json')
        cls.scene = read_json(SOURCE / 'scene.json')
        cls.camera = read_json(SOURCE / 'camera.json')
        cls.views = {view['id']: view for view in cls.camera['views']}
        cls.features = {feature['id']: feature for feature in cls.plan['features']}
        cls.trees = {name: ET.parse(SOURCE / name).getroot() for name in DRAWINGS}

    def test_views_share_the_fixed_direction_and_cover_the_original_city(self):
        self.assertGreaterEqual(len(self.views), 3)
        self.assertEqual(self.camera['ground_frame_id'], self.plan['frame']['id'])
        self.assertEqual(self.camera['xy_unit'], 'source_frame_metre')
        self.assertEqual(self.camera['z_unit'], 'display_unit_not_metre')
        axonometric = []
        for view in self.views.values():
            self.assertGreater(view['uniform_scale'], 0)
            x0, y0, x1, y1 = view['world_bounds_xy_m']
            samples = [[x0, y0, 0], [x1, y0, 0], [x1, y1, 0], [x0, y1, 0]]
            if view['kind'] != 'plan':
                samples.extend(point for mesh in self.scene['surface_meshes'] for point in mesh['world_vertices']
                               if x0 <= point[0] <= x1 and y0 <= point[1] <= y1)
            raw = [[sum(value * coordinate for value, coordinate in zip(row, point))
                    for row in independent_matrix(view['kind'])] for point in samples]
            raw_bounds = [min(p[0] for p in raw), min(p[1] for p in raw),
                          max(p[0] for p in raw), max(p[1] for p in raw)]
            assert_points(self, [view['raw_projected_bounds']], [raw_bounds], view['id'])
            vx, vy, width, height = view['pixel_viewport']
            wanted_scale = min(width / (raw_bounds[2] - raw_bounds[0]), height / (raw_bounds[3] - raw_bounds[1]))
            wanted_translation = [vx + width / 2 - wanted_scale * (raw_bounds[0] + raw_bounds[2]) / 2,
                                  vy + height / 2 - wanted_scale * (raw_bounds[1] + raw_bounds[3]) / 2]
            self.assertAlmostEqual(view['uniform_scale'], wanted_scale, places=12)
            assert_points(self, [view['translation_px']], [wanted_translation], view['id'])
            matrix = [[value * wanted_scale for value in row] + [wanted_translation[axis]]
                      for axis, row in enumerate(independent_matrix(view['kind']))] + [[0, 0, 0, 1]]
            assert_points(self, view['world_xyz_to_svg_matrix'], matrix, view['id'])
            assert_points(self, view['raw_projection_matrix'], independent_matrix(view['kind']), view['id'], 1e-12)
            if view['kind'] not in ('plan', 'orthographic', 'orthographic_plan'):
                axonometric.append(view)
        self.assertGreaterEqual(len(axonometric), 2)
        for view in axonometric[1:]:
            self.assertEqual(axonometric[0]['raw_projection_matrix'], view['raw_projection_matrix'])
        city = next(view for ident, view in self.views.items()
                    if view.get('scope') == 'city' or ident == 'city')
        x0, y0, x1, y1 = city['world_bounds_xy_m']
        for feature in self.plan['features']:
            if feature.get('default_visible') is False:
                continue
            for path in xyz_paths(feature['geometry']):
                for x, y, z in path:
                    self.assertTrue(x0 <= x <= x1 and y0 <= y <= y1, feature['id'])

    def test_every_real_svg_vertex_uses_the_recorded_uniform_projection_and_gray(self):
        for filename, tree in self.trees.items():
            with self.subTest(filename=filename):
                audit_svg_projection(self, tree, self.views)
        changed = copy.deepcopy(self.trees[DRAWINGS[0]])
        node = next(item for item in changed.iter() if item.get('data-world-vertices') is not None
                    and item.tag in (NS + 'polygon', NS + 'polyline'))
        points = actual_svg_points(node)
        points[0][0] += 0.5
        node.set('points', ' '.join(f'{x},{y}' for x, y in points))
        with self.assertRaises(AssertionError, msg='A corrupt actual drawing must fail even with correct metadata'):
            audit_svg_projection(self, changed, self.views)

    def test_all_axonometric_windows_render_the_identical_world_meshes(self):
        meshes = {mesh['id']: mesh for mesh in self.scene['surface_meshes']}
        rendered = defaultdict(list)
        for tree in self.trees.values():
            for node in tree.iter():
                ident = node.get('data-mesh-id')
                if ident is None:
                    continue
                self.assertIn(ident, meshes)
                mesh = meshes[ident]
                self.assertEqual(node.get('data-feature-id'), mesh['geometry_id'])
                self.assertEqual(node.get('data-object-id'), mesh['object_id'])
                self.assertEqual(node.get('data-part'), mesh['part'])
                self.assertEqual(node.get('data-z-unit'), 'display_unit_not_metre')
                self.assertEqual(node.tag, NS + mesh['primitive'])
                assert_points(self, json.loads(node.get('data-world-vertices')), mesh['world_vertices'], ident)
                rendered[node.get('data-projection-view')].append(ident)
        for ident, view in self.views.items():
            if view['kind'] == 'plan':
                self.assertEqual(rendered[ident], [])
            else:
                self.assertEqual(Counter(rendered[ident]), Counter(meshes.keys()), ident)

    def test_rendered_ground_vertices_match_the_original_source_with_no_closed_gaps(self):
        drawn = defaultdict(lambda: defaultdict(list))
        for tree in self.trees.values():
            for node in tree.iter():
                if node.get('data-part') != 'source-geometry':
                    continue
                ident, view_id = node.get('data-feature-id'), node.get('data-projection-view')
                self.assertIn(ident, self.features)
                feature = self.features[ident]
                self.assertIsNot(feature.get('default_visible'), False, ident)
                self.assertEqual(node.get('data-source-role'), feature['geometry_role'], ident)
                world = json.loads(node.get('data-world-vertices'))
                kind = feature['geometry']['type']
                expected_tag = 'circle' if kind == 'Point' else 'polygon' if kind == 'Polygon' else 'polyline'
                self.assertEqual(node.tag, NS + expected_tag, ident)
                drawn[view_id][ident].append(canonical(open_polygon(world) if kind == 'Polygon' else world))
        self.assertEqual(set(drawn), set(self.views))
        visible = {ident for ident, feature in self.features.items() if feature.get('default_visible') is not False}
        core = set(self.plan['core_geometry_ids'])
        for view_id, feature_paths in drawn.items():
            expected_ids = visible if self.views[view_id].get('scope') == 'city' or view_id == 'city' else core
            self.assertEqual(set(feature_paths), expected_ids, view_id)
            for ident, paths in feature_paths.items():
                feature = self.features[ident]
                expected = xyz_paths(feature['geometry'])
                if feature['geometry']['type'] == 'Polygon':
                    expected = [open_polygon(path) for path in expected]
                self.assertEqual(Counter(paths), Counter(canonical(path) for path in expected), f'{view_id}/{ident}')


class PublicationAcceptance(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        sys.path.insert(0, str(ROOT / 'tools'))
        import city_massing_r19
        cls.publisher = city_massing_r19
        cls.info = read_json(SITE / 'build-info.json')
        cls.read = staticmethod(lru_cache(maxsize=None)(lambda name: (SITE / name).read_bytes()))
        if cls.publisher.KEY not in cls.info:
            raise AssertionError('Build the actual R19 publication before PublicationAcceptance')
        cls.report = cls.publisher.verify(cls.info, cls.read)

    def test_published_resources_restore_the_previous_release_without_mutating_sources(self):
        p = self.publisher
        self.assertEqual(self.report['status'], 'passed')
        previous_info, previous_read = p.restore_homepage_plan_r18_context(self.info, self.read)
        self.assertIn('homepage_plan_r18', previous_info)
        self.assertNotIn(p.KEY, previous_info)
        for path in ('homepage-plan-r18/plan.json', 'core-r17/scene.json', 'core-r17/display-parameters.json'):
            self.assertEqual(self.read(path), previous_read(path), path)
            self.assertEqual(self.info['files_sha256'][path], previous_info['files_sha256'][path], path)
        for path in p.PAGES:
            self.assertEqual(p.strip_home(self.read(path)), previous_read(path), path)

    def test_offline_bundle_contains_actual_published_drawings_and_every_manifest_byte(self):
        p = self.publisher
        with ZipFile(io.BytesIO(self.read(p.BUNDLE))) as archive:
            manifest = json.loads(archive.read(p.MANIFEST))
            self.assertEqual(manifest['source_commit'], self.info['source_commit'])
            self.assertEqual(set(archive.namelist()), set(manifest['files_sha256']) | {p.MANIFEST})
            for name, digest in manifest['files_sha256'].items():
                self.assertEqual(hashlib.sha256(archive.read(name)).hexdigest(), digest, name)
                self.assertEqual(archive.read(name), self.read(name), name)
            for name in (*DRAWINGS, 'city-massing.png', 'core-comparison.png', 'scene.json', 'camera.json',
                         'display-parameters.json', 'sources.json', 'review.json', 'city-massing-r19-atlas.pdf'):
                self.assertIn(p.FOLDER + '/' + name, archive.namelist())

    def test_corrupt_resource_or_incomplete_manifest_cannot_pass_publication(self):
        p = self.publisher
        for mutation in ('changed_svg', 'old_geometry', 'missing_drawing'):
            info = copy.deepcopy(self.info)
            path = 'homepage-plan-r18/plan.json' if mutation == 'old_geometry' else p.FOLDER + '/core-comparison.svg'
            replacement = self.read(path) + b'\n'
            if mutation == 'old_geometry':
                info['files_sha256'][path] = hashlib.sha256(replacement).hexdigest()
            elif mutation == 'missing_drawing':
                del info['files_sha256'][path]

            def read(name):
                return replacement if name == path and mutation != 'missing_drawing' else self.read(name)

            with self.subTest(mutation=mutation), self.assertRaises(AssertionError):
                p.verify(info, read)


if __name__ == '__main__':
    unittest.main()
