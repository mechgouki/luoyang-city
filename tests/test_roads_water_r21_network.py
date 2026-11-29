"""Independent R21 water acceptance against legacy sources and actual SVG ink.

Do not import the generator.  Source ledgers establish the expected identities,
relation kinds and periods; XML geometry establishes what is actually drawn.
In particular, a claimed gap in metadata does not satisfy the crossing tests.
"""
from collections import Counter
import hashlib
import itertools
import json
from math import hypot
from pathlib import Path
import unittest
import xml.etree.ElementTree as ET


ROOT = Path(__file__).resolve().parents[1]
R21 = ROOT / 'research/roads-water-r21'
NS = '{http://www.w3.org/2000/svg}'
LEGACY = {
    'P467': 'research/prosperity-v4/water-467/readings.json',
    'P468': 'research/prosperity-v4/water-468/readings.json',
}
FROZEN = {
    LEGACY['P467']: 'bf51dad84680792dafbaacb14bea0a0715fa31a5cf13842fd0096f762132a789',
    LEGACY['P468']: '6703af3308fff4e266c3e50c6fcd2d8f8e357c08ceb678f0e327d37dbd18467d',
    'research/homepage-plan-r18/plan.json': '1b28a29f0220d7d9e6253d79f39209f4c38cef57c2e697aa3130c0aa307a20b7',
}
EXPECTED_PATHS = {
    'R21-WPATH01', 'R21-WPATH02', 'R21-WPATH03', 'R21-WPATH04A',
    'R21-WPATH04B', 'R21-WPATH05', 'R21-WPATH06', 'R21-WPATH07W',
    'R21-WPATH07E', 'R21-WPATH09MAIN', 'R21-WPATH09LEFT', 'R21-WPATH09RIGHT',
}
SUPPLEMENT_IDS = {
    'R21-W35-JINYONG-GREEN-POOL', 'R21-W36-HUALIN-FANGHU',
    'R21-W37-GU-LEFT-POOL', 'R21-W38-PALACE-EAST-DRAIN',
    'R21-W39-LUOYANG-POOL-SITE',
}
# Historical non-identities identified by the water review, not generator output.
NON_JOINS = {
    'R21-NONJOIN-DONGYANG': ('R21-WPATH04B', 'R21-WPATH03', (1120.0, 650.0)),
    'R21-NONJOIN-QINGYANG': ('R21-WPATH05', 'R21-WPATH03', (1120.0, 800.0)),
    'R21-NONJOIN-COPPER-WEST': ('R21-WPATH05', 'R21-WPATH07W', (725.0, 800.0)),
    'R21-NONJOIN-COPPER-EAST': ('R21-WPATH05', 'R21-WPATH07E', (775.0, 800.0)),
}


def load(path):
    return json.loads(Path(path).read_bytes())


def at_pointer(document, pointer):
    for part in pointer.split('/')[1:]:
        part = part.replace('~1', '/').replace('~0', '~')
        document = document[int(part)] if isinstance(document, list) else document[part]
    return document


def svg_points(element):
    return [tuple(map(float, pair.split(','))) for pair in element.get('points', '').split()]


def hidden(element, parents):
    while element is not None:
        if element.get('display') == 'none' or element.get('visibility') == 'hidden':
            return True
        style = element.get('style', '').replace(' ', '')
        if 'display:none' in style or 'visibility:hidden' in style:
            return True
        element = parents.get(element)
    return False


def point_on_segment(point, a, b, tolerance=1e-5):
    dx, dy = b[0] - a[0], b[1] - a[1]
    length = hypot(dx, dy)
    if length < tolerance:
        return hypot(point[0] - a[0], point[1] - a[1]) < tolerance
    perpendicular = abs((point[0] - a[0]) * dy - (point[1] - a[1]) * dx) / length
    along = ((point[0] - a[0]) * dx + (point[1] - a[1]) * dy) / length
    return perpendicular <= tolerance and -tolerance <= along <= length + tolerance


def on_any_segment(point, polylines):
    return any(point_on_segment(point, a, b) for line in polylines
               for a, b in zip(line, line[1:]))


def total_length(polylines):
    return sum(hypot(b[0] - a[0], b[1] - a[1]) for line in polylines
               for a, b in zip(line, line[1:]))


def segment_intersection(a, b, c, d):
    rx, ry = b[0] - a[0], b[1] - a[1]
    sx, sy = d[0] - c[0], d[1] - c[1]
    determinant = rx * sy - ry * sx
    if abs(determinant) < 1e-10:
        return None
    t = ((c[0] - a[0]) * sy - (c[1] - a[1]) * sx) / determinant
    u = ((c[0] - a[0]) * ry - (c[1] - a[1]) * rx) / determinant
    if -1e-9 <= t <= 1 + 1e-9 and -1e-9 <= u <= 1 + 1e-9:
        return (round(a[0] + t * rx, 6), round(a[1] + t * ry, 6))
    return None


class RoadsWaterR21NetworkAcceptance(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.water = load(R21 / 'water-evidence.json')
        cls.layout = load(R21 / 'network-water-layout.json')
        cls.deltas = {item['id']: item for item in cls.water['map_deltas']}
        cls.edges = {item['id']: item for item in cls.layout['edges']}
        cls.nodes = {item['id']: item for item in cls.layout['nodes']}
        cls.coverage = {item['id']: item for item in cls.water['relation_coverage_index']}
        cls.legacy = {}
        for namespace, path in LEGACY.items():
            for plate in load(ROOT / path)['plates']:
                for segment in plate['segments']:
                    cls.legacy[namespace + ':' + segment['id']] = segment

    def actual_svg(self):
        self.assertTrue((R21 / 'network.svg').is_file(), 'Build the actual R21 network SVG before acceptance.')
        root = ET.parse(R21 / 'network.svg').getroot()
        parents = {child: parent for parent in root.iter() for child in parent}
        groups = {node.get('data-path-id'): node for node in root.iter()
                  if node.tag == NS + 'g' and node.get('data-path-id')}
        return root, parents, groups

    def visible_flow(self, group, parents):
        return [node for node in group.iter()
                if node.tag == NS + 'polyline'
                and node.get('data-role') == 'water-flow-fragment'
                and not hidden(node, parents)]

    def test_frozen_100_relations_are_each_covered_once_with_original_kind_and_period(self):
        for path, expected in FROZEN.items():
            self.assertEqual(hashlib.sha256((ROOT / path).read_bytes()).hexdigest(), expected, path)
        self.assertEqual(len(self.legacy), 100)
        self.assertEqual(len(self.water['relation_coverage_index']), 100)
        self.assertEqual(set(self.coverage), set(self.legacy))
        assigned = [ident for delta in self.deltas.values() for ident in delta['legacy_relation_ids']]
        self.assertEqual(Counter(assigned), Counter({ident: 1 for ident in self.legacy}))
        self.assertEqual(Counter(record['relationship_type'] for record in self.coverage.values()),
                         {'flow': 48, 'adjacency': 22, 'connection': 10, 'hypothesis': 9,
                          'containment': 7, 'proposal': 2, 'stratigraphy': 2})
        for ident, record in self.coverage.items():
            original = self.legacy[ident]
            self.assertEqual(record['relationship_type'], original['relationship_type'], ident)
            self.assertEqual(record['period_class'], original['period_class'], ident)
            self.assertEqual(record['quote_inherited'], original['quote'], ident)
            self.assertIn(ident, self.deltas[record['map_delta_id']]['legacy_relation_ids'])
            source = record['source_ref']
            self.assertEqual(at_pointer(load(ROOT / source['path']), source['pointer']), original)
            self.assertEqual(hashlib.sha256((ROOT / source['path']).read_bytes()).hexdigest(), source['sha256'])

    def test_34_legacy_objects_and_five_supplements_are_identity_records_not_39_located_waters(self):
        originals = load(ROOT / 'research/prosperity-v4/hydro-roads-anchor-p46.json')['water_features']
        original_names = {item['id']: item['name'] for item in originals}
        records = self.water['legacy_water_registry']
        self.assertEqual(len(records), 34)
        self.assertEqual({item['legacy_id']: item['name'] for item in records}, original_names)
        self.assertEqual([item['legacy_id'] for item in records if item['modern_reference']], ['W02'])
        supplements = self.water['supplemental_water_records']
        self.assertEqual(len(supplements), 5)
        self.assertEqual({item['id'] for item in supplements}, SUPPLEMENT_IDS)
        self.assertFalse(SUPPLEMENT_IDS & set(original_names))
        for item in supplements:
            self.assertIsNone(item['legacy_water_id'])
            self.assertIsNone(item['geometry'])
            self.assertTrue(item['source_ids'])
            self.assertTrue(item['locator'])
            self.assertTrue(item.get('quote') or item.get('paraphrase'))
        pool_site = next(item for item in supplements if item['id'] == 'R21-W39-LUOYANG-POOL-SITE')
        self.assertFalse(pool_site['active_water_layer'])
        self.assertIsNone(pool_site['flow_direction'])
        self.assertFalse(self.water['all_waterways_completely_located'])
        self.assertEqual(self.water['new_historical_coordinates'], 0)
        self.assertEqual(self.water['new_registered_516_528_bank_geometries'], 0)

    def test_current_pool_correction_is_applied_without_changing_frozen_quotes(self):
        i09 = self.coverage['P467:I09']
        self.assertTrue({'W20', 'W21'} <= set(i09['legacy_water_ids_original']))
        self.assertFalse({'W20', 'W21'} & set(i09['legacy_water_ids_effective']))
        self.assertFalse({'W20', 'W21'} & set(self.deltas['R21-WD08']['legacy_water_ids']))
        for ident in ('P467:I09', 'P467:I10', 'P467:I11'):
            self.assertIn('若旱魃', self.coverage[ident]['current_quote'])
        self.assertEqual(self.coverage['P467:I10']['relationship_type'], 'connection')
        self.assertEqual(self.coverage['P467:I11']['relationship_type'], 'connection')
        for ident in ('P468:H01', 'P468:H04'):
            self.assertEqual(self.coverage[ident]['map_delta_id'], 'R21-WD14')

    def test_12_main_paths_use_only_explicit_textual_flow_not_other_kinds_or_periods(self):
        self.assertEqual(len(self.layout['edges']), 12)
        self.assertEqual(set(self.edges), EXPECTED_PATHS)
        source_ids = {item['id'] for item in self.water['sources']}
        for ident, edge in self.edges.items():
            self.assertEqual(edge['type'], 'flow', ident)
            self.assertTrue(edge['arrow'], ident)
            self.assertEqual(edge['direction'], 'start_to_end', ident)
            self.assertEqual(edge['coordinate_space'], 'layout_only', ident)
            self.assertTrue(edge['no_historic_width'], ident)
            self.assertTrue(edge['relation_ids'], ident)
            self.assertTrue(edge['source_refs'], ident)
            for sid in edge['relation_ids']:
                self.assertEqual(self.legacy[sid]['relationship_type'], 'flow', (ident, sid))
                self.assertEqual(self.legacy[sid]['period_class'], 'text_context', (ident, sid))
            for source in edge['source_refs']:
                if 'source_id' in source:
                    self.assertIn(source['source_id'], source_ids)
                if 'path' in source:
                    self.assertTrue((ROOT / source['path']).is_file())
            self.assertEqual(edge['from'], edge['node_ids'][0])
            self.assertEqual(edge['to'], edge['node_ids'][-1])
        displayed_relations = {sid for edge in self.edges.values() for sid in edge['relation_ids']}
        for sid, relation in self.legacy.items():
            if relation['period_class'] in {'older_event', 'proposal', 'interpretation', 'broad_survey'}:
                self.assertNotIn(sid, displayed_relations, sid)
            if relation['relationship_type'] != 'flow':
                self.assertNotIn(sid, displayed_relations, sid)

    def test_actual_svg_has_12_sourced_paths_one_final_arrow_each_and_no_road_arrows(self):
        root, parents, groups = self.actual_svg()
        self.assertEqual(set(groups), EXPECTED_PATHS)
        self.assertEqual(root.get('data-coordinate-space'), 'layout_only')
        self.assertEqual(root.get('data-geographic-registration'), 'false')
        actual_flow_nodes = set()
        for ident, group in groups.items():
            edge = self.edges[ident]
            self.assertEqual(json.loads(group.get('data-original-points')), edge['points'], ident)
            self.assertEqual(json.loads(group.get('data-node-ids')), edge['node_ids'], ident)
            self.assertEqual(json.loads(group.get('data-evidence-ids')), edge['relation_ids'], ident)
            self.assertEqual(group.get('data-coordinate-space'), 'layout_only', ident)
            visible = self.visible_flow(group, parents)
            self.assertTrue(visible, ident)
            actual_flow_nodes.update(visible)
            self.assertEqual(sum(bool(node.get('marker-end')) for node in visible), 1, ident)
            arrow = next(node for node in visible if node.get('marker-end'))
            self.assertEqual(arrow.get('marker-end'), 'url(#water-arrow)', ident)
            self.assertEqual(svg_points(arrow)[-1], tuple(edge['points'][-1]), ident)
            originals = [node for node in group.iter() if node.get('data-role') == 'original-layout-path']
            self.assertTrue(originals, ident)
            self.assertTrue(all(hidden(node, parents) for node in originals), ident)
        for node in root.iter():
            if (node.get('marker-end') or node.get('marker-start') or node.get('marker-mid')) and not hidden(node, parents):
                self.assertIn(node, actual_flow_nodes, 'A road, hypothesis or unrelated shape received a flow arrow.')

    def test_four_nonshared_crossings_are_derived_from_geometry_and_marked_in_actual_svg(self):
        observed = set()
        for left, right in itertools.combinations(self.edges.values(), 2):
            shared = {(self.nodes[n]['x'], self.nodes[n]['y'])
                      for n in set(left['node_ids']) & set(right['node_ids'])}
            for a, b in zip(left['points'], left['points'][1:]):
                for c, d in zip(right['points'], right['points'][1:]):
                    point = segment_intersection(a, b, c, d)
                    if point is not None and point not in shared:
                        observed.add((frozenset((left['id'], right['id'])), point))
        expected = {(frozenset((left, right)), point) for left, right, point in NON_JOINS.values()}
        self.assertEqual(observed, expected)
        declared = {item['id']: item for item in self.layout['draw_rules']['non_junction_crossings']}
        self.assertEqual(set(declared), set(NON_JOINS))
        root, parents, _ = self.actual_svg()
        markers = {node.get('data-non-junction-id'): node for node in root.iter()
                   if node.get('data-non-junction-id')}
        self.assertEqual(set(markers), set(NON_JOINS))
        for ident, (horizontal, vertical, point) in NON_JOINS.items():
            self.assertFalse(declared[ident]['junction'])
            self.assertEqual(declared[ident]['interrupt_path'], horizontal)
            self.assertEqual(set(declared[ident]['path_ids']), {horizontal, vertical})
            self.assertEqual(tuple(declared[ident]['point']), point)
            self.assertEqual(declared[ident]['gap_display_units'], 18)
            self.assertEqual(tuple(json.loads(markers[ident].get('data-point'))), point)
            self.assertEqual(markers[ident].get('data-interrupt-path'), horizontal)
            self.assertFalse(any(child.tag == NS + 'circle' and not hidden(child, parents)
                                 for child in markers[ident].iter()), ident)
            for node in root.iter():
                if node.tag == NS + 'circle' and not hidden(node, parents):
                    center = (float(node.get('cx', 'nan')), float(node.get('cy', 'nan')))
                    self.assertGreater(hypot(center[0] - point[0], center[1] - point[1]),
                                       float(node.get('r', 0)) + 0.5,
                                       'Actual visible circle reintroduced a junction at ' + ident)

    def test_actual_visible_ink_has_four_gaps_not_just_crossing_metadata(self):
        _, parents, groups = self.actual_svg()
        fragments = {ident: [svg_points(node) for node in self.visible_flow(group, parents)]
                     for ident, group in groups.items()}
        self.assertEqual(set(fragments), EXPECTED_PATHS)
        removed_lengths = Counter()
        for ident, (horizontal, vertical, point) in NON_JOINS.items():
            cx, cy = point
            left, right = (cx - 9, cy), (cx + 9, cy)
            endpoints = [point for line in fragments[horizontal] for point in (line[0], line[-1])]
            self.assertIn(left, endpoints, ident + ': missing left gap boundary')
            self.assertIn(right, endpoints, ident + ': missing right gap boundary')
            for sample in ((cx - 8.5, cy), (cx, cy), (cx + 8.5, cy)):
                self.assertFalse(on_any_segment(sample, fragments[horizontal]),
                                 ident + ': horizontal water ink still crosses the protected gap')
            self.assertTrue(on_any_segment(point, fragments[vertical]), ident + ': crossing destroyed the other water reach')
            removed_lengths[horizontal] += 18
        for ident, edge in self.edges.items():
            self.assertAlmostEqual(total_length(fragments[ident]),
                                   total_length([edge['points']]) - removed_lengths[ident], places=3,
                                   msg=ident + ': a gap was omitted or a sourced reach was accidentally lost')
            for fragment in fragments[ident]:
                for point in fragment:
                    self.assertTrue(on_any_segment(point, [edge['points']]),
                                    ident + ': rendering moved a route point away from its own diagram')

    def test_RJ06_has_two_visible_branches_from_one_node_with_separate_unknown_ends(self):
        junctions = {item['id']: item for item in self.layout['explicit_junctions']}
        self.assertEqual(junctions['RJ06']['at'], 'palace-front')
        self.assertEqual(junctions['RJ06']['to_delta'], 'R21-WD07')
        self.assertEqual(set(junctions['RJ06']['evidence_ids']), {'P467:I07', 'P467:I08'})
        start = self.nodes['palace-front']
        xy = (start['x'], start['y'])
        root, parents, groups = self.actual_svg()
        ends = []
        for ident in ('R21-WPATH07W', 'R21-WPATH07E'):
            edge = self.edges[ident]
            self.assertEqual(edge['from'], 'palace-front')
            self.assertEqual(edge['node_ids'][0], 'palace-front')
            self.assertEqual(tuple(edge['points'][0]), xy)
            visible = self.visible_flow(groups[ident], parents)
            self.assertIn(xy, [svg_points(node)[0] for node in visible], ident)
            self.assertEqual(self.nodes[edge['to']]['kind'], 'open_terminal')
            ends.append(edge['to'])
        self.assertEqual(set(ends), {'copper-west-end', 'copper-east-end'})
        markers = [node for node in root.iter() if node.get('data-node-id') == 'palace-front']
        drawn_circles = [node for marker in markers for node in marker.iter()
                         if node.tag == NS + 'circle' and not hidden(node, parents)]
        self.assertTrue(drawn_circles, 'The declared branch exists in JSON but not in the actual SVG.')
        self.assertTrue(any((float(node.get('cx')), float(node.get('cy'))) == xy
                            and node.get('fill') not in ('none', '#fffef9', 'white', '#ffffff')
                            for node in drawn_circles))

    def test_public_ledger_and_network_keep_semantics_separate_from_ground_coordinates(self):
        report = load(R21 / 'network.json')
        catalog = load(R21 / 'catalog.json')
        self.assertEqual(report['coordinate_space'], 'layout_only')
        self.assertFalse(report['geographic_registration'])
        self.assertIsNone(report['transform_to_r18'])
        self.assertIsNone(self.layout['transform_to_r18'])
        self.assertFalse(self.layout['register_to_r18'])
        self.assertEqual(report['water_paths'], self.layout['edges'])
        self.assertEqual(report['explicit_junctions'], self.layout['explicit_junctions'])
        self.assertEqual(report['non_junction_crossings'], self.layout['draw_rules']['non_junction_crossings'])
        self.assertEqual(catalog['counts']['water_records'], 34)
        self.assertEqual(catalog['counts']['water_relations'], 100)
        self.assertEqual(catalog['counts']['supplemental_water_records'], 5)
        self.assertEqual(catalog['coverage']['water_relations'], self.water['relation_coverage_index'])
        self.assertEqual(catalog['coverage']['supplemental_water_records'], self.water['supplemental_water_records'])
        for name, expected in report['source_inputs_sha256'].items():
            self.assertEqual(hashlib.sha256((R21 / name).read_bytes()).hexdigest(), expected, name)
        for node in self.layout['nodes']:
            self.assertEqual(node['coordinate_space'], 'layout_only')
            self.assertFalse(node['historical_location'])
            self.assertFalse({'longitude', 'latitude', 'lon', 'lat', 'world_xy', 'ground_crs'} & node.keys())
        plan = load(ROOT / 'research/homepage-plan-r18/plan.json')
        old_edges = {feature['id']: feature['geometry'] for feature in plan['features']
                     if 'YN11-DITCH-E-' in feature['id']}
        retained = self.deltas['R21-WD15']['display_route']['features']
        self.assertEqual(len(retained), 2)
        self.assertEqual({feature['feature_id']: feature['geometry'] for feature in retained}, old_edges)
        self.assertTrue(all(feature['flow_direction'] is None and not feature['is_new_geometry']
                            for feature in retained))


if __name__ == '__main__':
    unittest.main()
