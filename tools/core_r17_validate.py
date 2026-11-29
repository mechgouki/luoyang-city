"""Independently validate R17's evidence bindings and frozen source identities."""
import argparse
import csv
import hashlib
import json
import math
from pathlib import Path
import xml.etree.ElementTree as ET

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / 'research/core-r17'


def read(path):
    return json.loads(Path(path).read_text(encoding='utf-8'))


def digest(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def resolve_pointer(value, pointer):
    assert pointer == '' or pointer.startswith('/'), pointer
    if not pointer:
        return value
    for component in pointer[1:].split('/'):
        key = component.replace('~1', '/').replace('~0', '~')
        value = value[int(key)] if isinstance(value, list) else value[key]
    return value


def records(value):
    if isinstance(value, dict):
        if {'path', 'pointer', 'sha256'} <= value.keys():
            yield value
        for item in value.values():
            yield from records(item)
    elif isinstance(value, list):
        for item in value:
            yield from records(item)


def validate_evidence(root=ROOT):
    folder = root / 'research/core-r17'
    evidence = read(folder / 'evidence-contract.json')
    materials = read(folder / 'materials.json')
    sources = read(folder / 'sources.json')
    objects = {obj['id']: obj for obj in evidence['objects']}
    mats = {mat['id']: mat for mat in materials['materials']}
    refs = {ref['id']: ref for ref in sources['sources']}
    assert len(objects) == len(evidence['objects']) == 15
    assert len(mats) == len(materials['materials'])
    assert len(refs) == len(sources['sources'])
    assert evidence['target_window_ce'] == [516, 528]
    baseline = evidence['baseline']
    assert baseline['verified_shared_field_controls'] == baseline['new_ancient_coordinates'] == 0
    assert baseline['new_ancient_bank_geometries'] == 0
    assert baseline['ground_and_projection_files_modified'] is False
    for name, expected in evidence['source_inputs_sha256'].items():
        assert digest(root / name) == expected, ('Frozen evidence input changed', name)
    pointer_count = 0
    for record in records([evidence, sources]):
        path = root / record['path']
        assert digest(path) == record['sha256'], record['path']
        resolve_pointer(read(path), record['pointer'])
        pointer_count += 1
    original = {feature['id']: feature for feature in read(root / 'research/panorama-r12/projection.json')['features']}
    used = set()
    for obj in objects.values():
        ids = obj['r11_geometry_ids']
        assert len(ids) == len(set(ids)) and set(ids) <= original.keys(), obj['id']
        used.update(ids)
        assert set(obj['source_ids']) <= refs.keys(), obj['id']
        assert set(obj['material_ids']) <= mats.keys(), obj['id']
        assert obj['source_grade_is_not_material_colour'] is True
        plan, mass = obj['render_contract']['plan'], obj['render_contract']['massing']
        assert plan['geometry_ids'] == ids
        assert plan['complete_missing_footprint'] is False
        assert plan['independent_xy_stretch_allowed'] is False
        assert mass['historical_height_m'] is None
        assert mass['roof_shape_historically_verified'] is False
        assert mass['structural_feasibility_established'] is False
        if not ids:
            assert plan['mode'] == 'relation_only' and mass['mode'] == 'relation_panel_only'
    for mat in mats.values():
        assert set(mat['object_ids']) <= objects.keys(), mat['id']
        assert set(mat['source_ids']) <= refs.keys(), mat['id']
        assert mat['display']['meaning'] == 'screen_display_parameter_not_measured_historic_colour'
        assert mat['limits'], mat['id']
    with (folder / 'materials.csv').open(encoding='utf-8-sig', newline='') as stream:
        rows = list(csv.DictReader(stream))
    key = 'id' if 'id' in rows[0] else 'material_id'
    assert {row[key] for row in rows} == set(mats)
    assert len(rows) == len(mats)
    assert objects['r17-yongning-tower']['render_contract']['massing']['fixed_storeys'] == 9
    assert objects['r17-yongning-gate-s']['render_contract']['massing']['fixed_storeys'] == 3
    assert objects['r17-yongning-gates-ew']['render_contract']['massing']['fixed_storeys'] == 2
    assert objects['r17-yongning-gate-n']['r11_geometry_ids'] == []
    assert objects['r17-taiji-east']['r11_geometry_ids'] == objects['r17-taiji-west']['r11_geometry_ids'] == []
    assert objects['r17-gate3']['render_contract']['massing']['mode'] == 'partial_ground_only'
    assert objects['r17-gate2']['render_contract']['massing']['mode'] == 'transparent_scale_volume_no_roof'
    assert set(mats['mat-westwall-white']['geometry_ids']) == {
        'r11-yongning-YN11-WALL-W-N', 'r11-yongning-YN11-WALL-W-S'}
    assert mats['mat-lime-floor-local']['object_ids'] == ['r17-yongning-tower']
    return {'status': 'passed', 'objects': len(objects), 'materials': len(mats), 'sources': len(refs),
            'resolved_source_pointers': pointer_count, 'frozen_input_files': len(evidence['source_inputs_sha256']),
            'referenced_source_geometries': len(used), 'historical_precision_upgraded': False}


def svg_tag(element):
    return element.tag.rsplit('}', 1)[-1]


def svg_points(element):
    if 'points' in element.attrib:
        return [tuple(map(float, point.split(','))) for point in element.attrib['points'].split()]
    if svg_tag(element) == 'circle':
        return [(float(element.attrib['cx']), float(element.attrib['cy']))]
    if svg_tag(element) == 'line':
        return [(float(element.attrib['x1']), float(element.attrib['y1'])),
                (float(element.attrib['x2']), float(element.attrib['y2']))]
    return []


def close_points(actual, expected, context, tolerance=0.003):
    assert len(actual) == len(expected), ('Vertex count differs', context)
    assert all(math.dist(a, b) <= tolerance for a, b in zip(actual, expected)), (
        'Rendered geometry differs from source/camera', context)


def projected(points, camera):
    matrix = camera['raw_matrix_xy_zdisplay_to_uv']
    scale, shift = camera['uniform_display_scale'], camera['translation_px']
    return [tuple(scale * (row[0] * point[0] + row[1] * point[1]) + shift[axis]
                  for axis, row in enumerate(matrix)) for point in points]


def validate_scene(root=ROOT):
    """Check saved geometry and actual SVG vertices independently of the renderer."""
    folder = root / 'research/core-r17'
    scene, camera, display, evidence, materials = [read(folder / name) for name in (
        'scene.json', 'camera.json', 'display-parameters.json', 'evidence-contract.json', 'materials.json')]
    original = {f['id']: f for f in read(root / 'research/panorama-r12/projection.json')['features']}
    contracts = {o['id']: o for o in evidence['objects']}
    objects = {o['id']: o for o in scene['objects']}
    features = {f['id']: f for f in scene['source_geometry_features']}
    mats = {m['id']: m for m in materials['materials']}
    used = {i for o in contracts.values() for i in o['r11_geometry_ids']}
    assert set(objects) == set(contracts) and len(objects) == len(scene['objects']) == 15
    assert set(features) == used and len(features) == len(scene['source_geometry_features']) == 34
    for path, expected in scene['source_inputs_sha256'].items():
        assert digest(root / path) == expected, ('Scene input changed', path)
    assert display['source_inputs_sha256'] == scene['source_inputs_sha256']
    for ident, feature in features.items():
        for key in ('geometry', 'geometry_role', 'placement_status'):
            assert feature[key] == original[ident][key], ('Frozen geometry/role changed', ident, key)
        assert feature['field_registration_verified'] is False
    for ident, obj in objects.items():
        assert set(obj['r11_geometry_ids']) == set(contracts[ident]['r11_geometry_ids']), ident
        assert obj['historical_height_m'] is None and obj['field_registration_verified'] is False
        for geom_id, role in obj['source_roles'].items():
            assert role == features[geom_id]['geometry_role']
    models = display['models']
    assert len(models) == 7
    assert sorted(models, key=lambda x: x['geometry_id']) == sorted(
        [part for obj in objects.values() for part in obj['model_parts']], key=lambda x: x['geometry_id'])
    models_by_id = {model['geometry_id']: model for model in models}
    for model in models:
        obj, source = objects[model['object_id']], features[model['geometry_id']]
        assert model['geometry_id'] in obj['r11_geometry_ids']
        assert source['geometry']['type'] == 'Polygon', 'Point/line was extruded into a building'
        assert model['ground_source_geometry_unchanged'] == source['geometry']
        assert model['source_geometry_role'] == source['geometry_role']
        assert model['source_placement_status'] == source['placement_status']
        assert model['historical_height_m'] is None
        assert model['z_unit'] == 'display_unit_not_metre'
        assert model['upper_geometry_status'] == 'conditional_display_not_archaeologically_recovered'
        assert 0 < model['body_inside_base_ratio'] <= 1 and 0 <= model['linear_taper_per_storey'] < 0.1
        for part, material_id in model['material_bindings'].items():
            if part == 'scope' or material_id is None:
                continue
            assert material_id in contracts[obj['id']]['material_ids'], (obj['id'], material_id)
            material = mats[material_id]
            assert obj['id'] in material['object_ids'], ('Material outside supported object', obj['id'], material_id)
            if material.get('geometry_ids'):
                assert model['geometry_id'] in material['geometry_ids']
    fixed = {'r11-yongning-YN11-TOWER-PLINTH': 9, 'r11-yongning-YN11-GATE-S': 3,
             'r11-yongning-YN11-GATE-W': 2, 'r11-changhe-gate-main-base': 3}
    for ident, count in fixed.items():
        assert models_by_id[ident]['storeys'] == count, ('Wrong number of storeys', ident)
    gate2 = models_by_id['r11-gate2-scale']
    assert gate2['kind'] == 'scale_box' and gate2['roof_rise_display_units'] == 0
    assert gate2['material_bindings']['roof'] is None
    for ident in ('r17-gate3', 'r17-taiji-east', 'r17-taiji-west', 'r17-yongning-gate-n',
                  'r17-imperial-road', 'r17-changhe-que-pair', 'r17-palace-walls'):
        assert objects[ident]['model_parts'] == [], ('Unlocated or partial object completed', ident)
    assert 'r11-yongning-YN11-GATE-E-MARK' not in models_by_id
    assert 'geo-taiji-hall-reference' not in models_by_id
    wall_object = objects['r17-yongning-walls']
    assert wall_object['render_mode'] == 'conditional_wall_planes'
    walls = wall_object['conditional_wall_planes']
    assert len(walls) == 7
    for wall in walls:
        assert features[wall['geometry_id']]['geometry_role'] == 'published_wall_centerline'
        assert wall['assigned_thickness_m'] is None and wall['historical_height_m'] is None
        assert wall['source_line_not_closed'] is True
    for binding in wall_object['material_bindings']:
        material = mats[binding['material_id']]
        assert wall_object['id'] in material['object_ids']
        assert set(binding['source_geometry_ids']) <= set(wall_object['r11_geometry_ids'])
        if material.get('geometry_ids'):
            assert set(binding['source_geometry_ids']) <= set(material['geometry_ids'])
    assert display['palette_is_measured_historic_colour'] is False
    assert display['material_confidence_encoded_in_object_colour'] is False
    for ident, colour in display['palette_display_parameters'].items():
        assert colour == mats[ident]['display']['base_color_hex']
    assert display['road_surface_width_m'] is None
    assert display['court_ground']['white_court_paving_inferred'] is False
    assert display['court_ground']['new_paving_polygon'] is False
    for key in ('northern_gate_footprint_created', 'eastern_gate_footprint_created',
                'taiji_east_west_hall_footprints_created', 'third_gate_complete_footprint_created'):
        assert display[key] is False
    assert camera['r12_frozen_h_modified'] is False and camera['historical_camera_recovered'] is False
    assert camera['z_unit'] == 'display_unit_not_metre'
    assert camera['views']['massing'] == camera['views']['tinted']
    for view in camera['views'].values():
        assert view['per_object_transforms'] is False
        assert view['uniform_display_scale'] > 0
    for name in ('temple-detail', 'palace-detail'):
        assert camera['views'][name]['raw_matrix_xy_zdisplay_to_uv'] == camera['views']['massing']['raw_matrix_xy_zdisplay_to_uv']
    assert display['tower_finial']['textual_iron_chain_count'] == display['tower_finial']['drawn_chain_paths'] == 4
    assert display['tower_finial']['drawn_disks'] == 11
    assert display['tower_finial']['disk_count_status'] == 'textual_variant_choice_not_unique_confirmed_count'
    groups_by_view, checked_points = {}, 0
    for name, output in scene['outputs'].items():
        for kind in ('svg', 'png'):
            assert digest(root / output[kind]) == output[kind + '_sha256'], (name, kind, 'Output changed')
        svg = ET.parse(root / output['svg']).getroot()
        assert svg.attrib['viewBox'] == '0 0 1800 1320'
        all_ids = [e.attrib['id'] for e in svg.iter() if 'id' in e.attrib]
        assert len(all_ids) == len(set(all_ids)), 'Duplicate SVG IDs'
        groups = [e for e in svg.iter() if 'data-geometry-id' in e.attrib]
        groups_by_view[name] = groups
        assert {g.attrib['data-geometry-id'] for g in groups} == used
        ground = {g.attrib['data-geometry-id']: g for g in groups
                  if not g.attrib['id'].endswith(('-upper', '-surface'))}
        for ident, group in ground.items():
            assert all('transform' not in e.attrib for e in group.iter()), 'Independent object transform'
            assert ident in objects[group.attrib['data-object-id']]['r11_geometry_ids']
            feature = features[ident]
            geom = feature['geometry']
            coordinates = geom['coordinates']
            parts = coordinates if geom['type'] in ('MultiLineString', 'Polygon') else (
                [coordinates] if geom['type'] == 'LineString' else [[coordinates]])
            rendered = [e for e in group if 'data-source-role' in e.attrib]
            assert len(rendered) == len(parts), ('Missing source segment', name, ident)
            for element, source_points in zip(rendered, parts):
                assert element.attrib['data-source-role'] == feature['geometry_role']
                expected_tag = {'Point': 'circle', 'LineString': 'polyline',
                                'MultiLineString': 'polyline', 'Polygon': 'polygon'}[geom['type']]
                assert svg_tag(element) == expected_tag, ('Source geometry role promoted', ident)
                expected = [tuple(point) for point in projected(source_points, camera['views'][name])]
                close_points(svg_points(element), expected, (name, ident))
                checked_points += len(expected)
                if geom['type'] in ('LineString', 'MultiLineString'):
                    assert element.attrib['fill'] == 'none'
        upper = {g.attrib['data-geometry-id']: g for g in groups if g.attrib['id'].endswith('-upper')}
        if name == 'plan':
            assert not upper
            continue
        assert set(upper) == set(models_by_id)
        for ident, group in upper.items():
            storeys = [int(e.attrib['data-storey']) for e in group.iter() if 'data-storey' in e.attrib]
            expected = [] if ident == 'r11-gate2-scale' else list(range(1, models_by_id[ident]['storeys'] + 1))
            assert storeys == expected, ('Rendered storey count changed', name, ident)
        tower = upper['r11-yongning-YN11-TOWER-PLINTH']
        assert [int(e.attrib['data-chain-index']) for e in tower.iter() if 'data-chain-index' in e.attrib] == [1, 2, 3, 4]
        assert [int(e.attrib['data-finial-disc']) for e in tower.iter() if 'data-finial-disc' in e.attrib] == list(range(1, 12))
    base_groups = groups_by_view['massing']
    detail_vertices = 0
    for name in ('tinted', 'temple-detail', 'palace-detail'):
        other_groups = groups_by_view[name]
        assert len(base_groups) == len(other_groups)
        base_cam, other_cam = camera['views']['massing'], camera['views'][name]
        ratio = other_cam['uniform_display_scale'] / base_cam['uniform_display_scale']
        shift = [other_cam['translation_px'][i] - ratio * base_cam['translation_px'][i] for i in range(2)]
        for base, other in zip(base_groups, other_groups):
            assert base.attrib['data-geometry-id'] == other.attrib['data-geometry-id']
            base_shapes = [e for e in base.iter() if svg_points(e)]
            other_shapes = [e for e in other.iter() if svg_points(e)]
            assert len(base_shapes) == len(other_shapes)
            for a, b in zip(base_shapes, other_shapes):
                assert svg_tag(a) == svg_tag(b)
                expected = [tuple(p[i] * ratio + shift[i] for i in range(2)) for p in svg_points(a)]
                close_points(svg_points(b), expected, (name, base.attrib['data-geometry-id']), tolerance=0.005)
                detail_vertices += len(expected)
    return {'status': 'passed', 'source_geometries': len(features), 'objects': len(objects),
            'conditional_models': len(models), 'conditional_wall_segments': len(walls), 'views': len(groups_by_view),
            'ground_vertices_checked': checked_points, 'shared_camera_vertices_checked': detail_vertices,
            'tower_storeys': 9, 'south_gate_storeys': 3, 'west_gate_storeys': 2,
            'new_verified_coordinates': 0, 'new_verified_heights': 0,
            'material_scope_checked': True, 'partial_geometry_completed': False}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--evidence-only', action='store_true', help='Check evidence before scene publication exists')
    args = parser.parse_args()
    result = validate_evidence()
    if not args.evidence_only:
        result = {'evidence': result, 'scene': validate_scene()}
    print(json.dumps(result, ensure_ascii=False, indent=2))


if __name__ == '__main__':
    main()
