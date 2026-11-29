"""Independently validate R17's evidence bindings and frozen source identities."""
import argparse
import csv
import hashlib
import json
from pathlib import Path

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


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--evidence-only', action='store_true', help='Check evidence before scene publication exists')
    args = parser.parse_args()
    result = validate_evidence()
    print(json.dumps(result, ensure_ascii=False, indent=2))


if __name__ == '__main__':
    main()
