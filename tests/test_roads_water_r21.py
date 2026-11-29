"""R21 道路独立验收：旧来源、显示裁切及关系图的证据边界。

本测试直接读取冻结的 R18/R20、实际 SVG 和 R6.2 目录，不导入 R21
生成器，不以生成器自报的通过标志作为正确答案。
"""
from collections import Counter
import hashlib
import json
from math import hypot
from pathlib import Path
import unittest
import xml.etree.ElementTree as ET


ROOT = Path(__file__).resolve().parents[1]
R21 = ROOT / 'research/roads-water-r21'
R04_ID = 'geo-road-east-west-middle'
OLD_BAND_ID = 'r11-palace2013-P13-ROAD-CROSS-N'
FROZEN = {
    'research/homepage-plan-r18/plan.json': '1b28a29f0220d7d9e6253d79f39209f4c38cef57c2e697aa3130c0aa307a20b7',
    'research/city-panorama-r20/scene.json': 'dfaad05a12768cfd376000f39011d077fc6ace6ee4a7334a944ed1e9c2064475',
    'research/roads-r62/catalog.json': 'ae2d1733ab8ff67df2c1bd003001323314e43990f9840daced059baf9c69d5cc',
    'research/roads-r6/roads.json': '11640b7ee30a02aa10953ee1156149b75dd7a9b9c9d60eed581449308dff99e6',
}


def load(path):
    return json.loads(Path(path).read_bytes())


def at_pointer(document, pointer):
    for item in pointer.split('/')[1:]:
        item = item.replace('~1', '/').replace('~0', '~')
        document = document[int(item)] if isinstance(document, list) else document[item]
    return document


def nearest_on_path(path, point):
    """从冻结门符独立求源折线上的最近点；结果只是显示界限。"""
    candidates = []
    chainage = 0.0
    for index, (a, b) in enumerate(zip(path, path[1:])):
        dx, dy = b[0] - a[0], b[1] - a[1]
        length = hypot(dx, dy)
        ratio = max(0.0, min(1.0, ((point[0] - a[0]) * dx + (point[1] - a[1]) * dy) / length**2))
        foot = [a[0] + ratio * dx, a[1] + ratio * dy]
        distance = hypot(foot[0] - point[0], foot[1] - point[1])
        candidates.append((distance, index, ratio, foot, chainage + ratio * length))
        chainage += length
    return min(candidates)


def effectively_hidden(node, parents):
    while node is not None:
        if node.get('display') == 'none' or node.get('visibility') == 'hidden':
            return True
        style = node.get('style', '').replace(' ', '')
        if 'display:none' in style or 'visibility:hidden' in style:
            return True
        node = parents.get(node)
    return False


class RoadsWaterR21Acceptance(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.evidence = load(R21 / 'roads-evidence.json')
        cls.scene = load(R21 / 'scene-base.json')
        cls.plan = load(ROOT / 'research/homepage-plan-r18/plan.json')
        cls.old_scene = load(ROOT / 'research/city-panorama-r20/scene.json')
        cls.catalog = load(ROOT / 'research/roads-r62/catalog.json')
        cls.old_roads = load(ROOT / 'research/roads-r6/roads.json')
        cls.features = {feature['id']: feature for feature in cls.plan['features']}
        cls.deltas = {delta['id']: delta for delta in cls.evidence['deltas']}
        cls.suppression = cls.scene['display_suppressions'][0]

    def test_frozen_sources_and_scene_geometry_are_preserved(self):
        for path, expected in FROZEN.items():
            self.assertEqual(hashlib.sha256((ROOT / path).read_bytes()).hexdigest(), expected, path)
        self.assertEqual(self.scene['source_geometry_features'], self.plan['features'])
        self.assertEqual(len(self.scene['source_geometry_features']), 237)
        self.assertEqual(self.scene['surface_meshes'], self.old_scene['surface_meshes'])
        self.assertEqual(len(self.scene['surface_meshes']), 230)
        self.assertEqual(self.scene['unknown_relations'], self.old_scene['unknown_relations'])
        self.assertEqual(self.scene['counts']['new_historical_coordinates'], 0)
        self.assertEqual(self.scene['counts']['new_shoreline_geometries'], 0)
        self.assertEqual(self.deltas['R21-RD01']['source_feature']['geometry'], self.features[R04_ID]['geometry'])
        self.assertFalse(self.features[OLD_BAND_ID]['default_visible'])

    def test_evidence_pointers_hashes_and_source_identifiers_resolve(self):
        for item in self.evidence['source_inputs']:
            self.assertEqual(hashlib.sha256((ROOT / item['path']).read_bytes()).hexdigest(), item['sha256'], item['path'])
        for path, expected in self.scene['source_inputs_sha256'].items():
            self.assertEqual(hashlib.sha256((ROOT / path).read_bytes()).hexdigest(), expected, path)
        sources = self.evidence['sources'] + self.evidence['inherited_sources']
        source_ids = {source['id'] for source in sources}
        self.assertEqual(len(source_ids), len(sources))
        for source in sources:
            self.assertTrue(source['url'].startswith('https://'))
            self.assertTrue(source['locator'])
        for delta in self.evidence['deltas']:
            self.assertFalse(delta['can_add_world_segment'])
            self.assertTrue(set(delta['evidence_ids']) <= source_ids, delta['id'])
            for reference in delta.get('existing_records', []):
                record = at_pointer(load(ROOT / reference['path']), reference['json_pointer'])
                self.assertEqual(record['id'], reference['id'])
        self.assertEqual(self.evidence['summary']['new_geographic_road_polylines'], 0)
        self.assertEqual(sum(source['first_read_in_r21'] for source in sources), 1)

    def test_suppression_is_exactly_between_original_gate_projections(self):
        self.assertEqual(len(self.scene['display_suppressions']), 1)
        cut = self.suppression
        self.assertEqual(cut['record_id'], 'R21-RD01')
        self.assertEqual(cut['feature_id'], R04_ID)
        self.assertEqual(cut['source_path_index'], 1)
        path = self.features[R04_ID]['geometry']['coordinates'][1]
        self.assertEqual(cut['original_path_xy'], path)
        expected = []
        for anchor_id, reported in zip(('geo-qianqiu-gate', 'geo-yunlong-gate'), cut['cuts']):
            point = self.features[anchor_id]['geometry']['coordinates']
            distance, edge, ratio, foot, chainage = nearest_on_path(path, point)
            expected.append((edge, foot))
            self.assertEqual(reported['reference_feature_id'], anchor_id)
            self.assertEqual(reported['reference_xy'], point)
            self.assertEqual(reported['source_edge_index'], edge)
            self.assertAlmostEqual(reported['edge_interpolation_t'], ratio, places=12)
            self.assertAlmostEqual(reported['source_path_chainage_m'], chainage, places=9)
            self.assertAlmostEqual(reported['distance_from_reference_m_in_source_frame'], distance, places=9)
            for actual, wanted in zip(reported['display_cut_xy'], foot):
                self.assertAlmostEqual(actual, wanted, places=9)
            self.assertFalse(reported['is_ancient_road_endpoint'])
        (left_edge, left), (right_edge, right) = expected
        self.assertEqual((left_edge, right_edge), (2, 3))
        self.assertEqual(cut['visible_fragments'][0]['coordinates'], path[:left_edge + 1] + [left])
        self.assertEqual(cut['visible_fragments'][1]['coordinates'], [right] + path[right_edge + 1:])
        self.assertEqual(cut['suppressed_fragment_xy'], [left] + path[left_edge + 1:right_edge + 1] + [right])
        self.assertFalse(cut['source_geometry_modified'])
        self.assertIsNone(cut['replacement_route_geometry'])
        self.assertEqual(cut['hidden_old_palace_band_stays_hidden'], OLD_BAND_ID)

    def test_actual_svg_preserves_old_line_and_hides_only_reviewed_interval(self):
        camera = load(R21 / 'camera.json')
        views = {view['id']: view for view in camera['views']}
        paths = self.features[R04_ID]['geometry']['coordinates']
        wanted_fragments = {item['id']: item['coordinates'] for item in self.suppression['visible_fragments']}
        for filename, comparison in (('city-backbone.svg', False), ('city-source-comparison.svg', True)):
            tree = ET.parse(R21 / filename).getroot()
            parents = {child: parent for parent in tree.iter() for child in parent}
            originals = [node for node in tree.iter() if node.get('data-feature-id') == R04_ID and node.get('data-part') == 'source-geometry']
            fragments = [node for node in tree.iter() if node.get('data-part') == 'source-display-fragment']
            self.assertEqual({int(node.get('data-path-index')) for node in originals}, {0, 1, 2})
            self.assertEqual(len(originals), 3)
            self.assertEqual({node.get('data-display-fragment-id') for node in fragments}, set(wanted_fragments))
            for node in originals:
                index = int(node.get('data-path-index'))
                self.assertEqual(json.loads(node.get('data-world-vertices')), [point + [0] for point in paths[index]])
                self.assertEqual(effectively_hidden(node, parents), index == 1 and not comparison)
            for node in fragments:
                self.assertEqual(node.get('data-feature-id'), R04_ID)
                self.assertEqual(node.get('data-source-path-index'), '1')
                self.assertEqual(json.loads(node.get('data-original-world-vertices')), [point + [0] for point in paths[1]])
                wanted = wanted_fragments[node.get('data-display-fragment-id')]
                self.assertEqual(json.loads(node.get('data-world-vertices')), [point + [0] for point in wanted])
                self.assertEqual(effectively_hidden(node, parents), comparison)
            for node in originals + fragments:
                matrix = views[node.get('data-projection-view')]['world_xyz_to_svg_matrix']
                world = json.loads(node.get('data-world-vertices'))
                actual = [[float(value) for value in pair.split(',')] for pair in node.get('points').split()]
                self.assertEqual(len(actual), len(world))
                for screen, xyz in zip(actual, world):
                    for axis in range(2):
                        expected = sum(matrix[axis][i] * xyz[i] for i in range(3)) + matrix[axis][3]
                        self.assertLessEqual(abs(screen[axis] - expected), 1e-6)
            for node in tree.iter():
                if node.get('data-feature-id') == OLD_BAND_ID and node.get('data-world-vertices') is not None:
                    self.assertTrue(effectively_hidden(node, parents), '旧宫城横带不得补回主图直贯线')

    def test_road_coverage_retains_records_without_inventing_unique_roads(self):
        records = self.catalog['records']
        self.assertEqual(len(records), 84)
        counts = Counter(record['group'] for record in records)
        expected_groups = {'R_O_X': 'legacy', 'T': 'documentary', 'P': 'palace', 'F': 'ward', 'G': 'gate', 'B': 'bridge'}
        for label, group in expected_groups.items():
            self.assertEqual(self.evidence['baseline_audit']['r62']['counts_by_group'][label], counts[group])
        self.assertIsNone(self.evidence['baseline_audit']['r62']['unique_road_count'])
        self.assertFalse(self.evidence['summary']['unique_ancient_road_total_claimed'])
        inner_ids = self.evidence['baseline_audit']['r18']['source_road_geometry_ids']
        self.assertEqual(len(inner_ids), 8)
        self.assertTrue(all(self.features[ident]['geometry']['type'] == 'MultiLineString' for ident in inner_ids))
        old_outer = {record['id']: record['reconstruction_geometry'] for record in self.old_roads['roads'] if record['id'].startswith('O')}
        current = self.deltas['R21-RD02']['source_geometry_items']
        self.assertEqual({item['id'] for item in current}, set(old_outer))
        self.assertEqual(Counter(item['source_geometry']['kind'] for item in current), {'trace': 5, 'endpoint_only': 6})
        self.assertEqual(sum(len(item['source_geometry']['coordinates']) for item in current if item['source_geometry']['kind'] == 'trace'), 7)
        self.assertEqual(sum(len(item['source_geometry']['coordinates']) for item in current if item['source_geometry']['kind'] == 'endpoint_only'), 12)
        for item in current:
            self.assertEqual(item['source_geometry'], old_outer[item['id']])
            self.assertIsNone(item['world_geometry'])
            self.assertFalse(item['can_add_world_segment'])

    def test_relation_plots_keep_semantics_separate_from_map_coordinates(self):
        plots = self.evidence['relation_plots']
        self.assertEqual(len(plots), 3)
        valid_sources = {item['id'] for item in self.evidence['sources'] + self.evidence['inherited_sources']}
        for plot in plots:
            coordinates = plot['coordinate_system']
            self.assertFalse(coordinates['is_geographic'])
            self.assertFalse(coordinates['is_metric_reconstruction'])
            self.assertFalse(coordinates['road_stroke_width_is_reported_width'])
            self.assertTrue(set(plot['source_ids']) <= valid_sources)
            nodes = {node['id']: node for node in plot['nodes']}
            self.assertEqual(len(nodes), len(plot['nodes']))
            self.assertEqual(len({edge['id'] for edge in plot['edges']}), len(plot['edges']))
            for edge in plot['edges']:
                self.assertIn(edge['from'], nodes)
                self.assertIn(edge['to'], nodes)
                self.assertFalse(edge['one_way_traffic'])
            for node in plot['nodes']:
                self.assertTrue(node['legacy_ids'])
                self.assertFalse({'lon', 'lat', 'longitude', 'latitude', 'world_xy', 'geographic_transform'} & node.keys())
        baima = self.deltas['R21-RD03']
        spacing = [metric for metric in baima['reported_metrics'] if metric['value'] in (40, 86)]
        self.assertEqual(len(spacing), 2)
        self.assertTrue(all('间距' in metric['metric_kind'] for metric in spacing))
        self.assertFalse(baima['new_basis_in_r21'])
        bridge = next(plot for plot in plots if plot['id'] == 'R21-PLOT-YONGQIAO')
        self.assertEqual({node['id'] for node in bridge['nodes'] if node['kind'] == '未知接口'}, {'north_landing', 'south_landing'})


if __name__ == '__main__':
    unittest.main()
