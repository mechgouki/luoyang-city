"""Build every published stage in its preserved order from one shared command list.

The default includes baseline PDF preparation. CI uses --prepare-only before its
baseline tests and --site-only afterwards; its validation gates stay separate.
Builds require Python 3.11, matching the runtime of the preserved public assets.
"""
import argparse
import os
from pathlib import Path
import re
import subprocess
import sys

ROOT = Path(__file__).resolve().parents[1]
PREPARE = [
    ('Check current summaries', [('python', 'tools/current_state.py', '--check')]),
    ('Assemble unchanged baseline PDF', [('python', 'tools/assemble_pdf.py')]),
]
SITE = [
    ('Preserved research, terrain and B1—B8', [
        ('python', 'tools/build_site.py'),
        ('python', 'tools/research_v25.py'),
        ('python', 'tools/milestone_v26.py'),
        ('python', 'tools/link_model_points_v26.py'),
        ('python', 'tools/network_v27.py'),
        ('python', 'tools/portal_v28.py'),
        ('python', 'tools/chronology_v29.py'),
        ('python', 'tools/terrain_v30.py'),
        ('python', 'tools/dual_release.py'),
        ('python', 'tools/west_b3.py'),
        ('python', 'tools/historical_frame_b4.py'),
        ('python', 'tools/north_b4.py'),
        ('python', 'tools/historical_datum_b5.py'),
        ('python', 'tools/west_roads_b5.py'),
        ('python', 'tools/ground_review_b6.py'),
        ('python', 'tools/southeast_b6.py'),
        ('python', 'tools/source_continuity_b7.py'),
        ('python', 'tools/luonan_b7.py'),
        ('python', 'tools/city_review_b8.py'),
        ('python', 'tools/homepage_v1.py'),
    ]),
    ('Prosperity documentary maps and source-geographic layout', [
        ('python', 'tools/prosperity_v1.py'),
        ('python', 'tools/prosperity_core_v2.py'),
        ('python', 'tools/prosperity_gate_v3.py'),
        ('python', 'tools/prosperity_axis_v4.py'),
        ('python', 'tools/prosperity_axis_sources_p41.py'),
        ('python', 'tools/prosperity_taiji_courts_p42.py'),
        ('python', 'tools/prosperity_palace_boundaries_p43.py'),
        ('python', 'tools/prosperity_architecture_p44.py'),
    ]),
    ('Preserved approved homepage and P4 city studies', [
        ('python', 'tools/homepage_approved_v9.py'),
        ('python', 'tools/prosperity_city_distribution_p451.py'),
        ('python', 'tools/prosperity_road_functions_p452.py'),
        ('python', 'tools/prosperity_street_clusters_p453.py'),
        ('python', 'tools/prosperity_hydro_roads_p46.py'),
    ]),
    ('R4 city atlas', [
        ('node', '--check', 'research/prosperity-r4/atlas.js'),
        ('python', 'tools/prosperity_city_atlas_r4.py'),
    ]),
    ('R5 panorama and approved current homepage', [
        ('node', '--check', 'research/prosperity-r5/panorama.js'),
        ('python', 'tools/prosperity_city_panorama_r5.py'),
    ]),
    ('R6.1 source road atlas', [('python', 'tools/road_location_atlas.py')]),
    ('R6.2 complete road evidence atlas', [
        ('node', '--check', 'research/roads-r62/atlas.js'),
        ('python', 'tools/all_road_atlas_r62.py'),
    ]),
    ('R7 city nodes, joined evidence and approved homepage guide', [
        ('node', '--check', 'research/city-nodes-r7/atlas.js'),
        ('python', 'tools/city_nodes_r7.py'),
    ]),
    ('R8.1 evidence-led panorama candidate review', [
        ('node', '--check', 'web/panorama-v13.js'),
        ('python', 'tools/panorama_v13.py'),
    ]),
    ('R9.1 city spatial overview and auditable map decisions', [
        ('node', '--check', 'web/city-spatial-r9.js'),
        ('python', 'tools/city_spatial_r9.py'),
    ]),
    ('R9.1 V13 revised candidate and spatial evidence guide', [
        ('node', '--check', 'web/panorama-v13-r2.js'),
        ('python', 'tools/panorama_v13_r2.py'),
    ]),
    ('R10.1 whole-city plan and eleven regional layouts', [
        ('node', '--check', 'web/city-layout-r10.js'),
        ('python', 'tools/city_layout_r10.py'),
    ]),
    ('R11.1 shared-coordinate city reconstruction plan', [
        ('node', '--check', 'web/city-plan-r11.js'),
        ('python', 'tools/city_plan_r11.py'),
    ]),
    ('R12.1 common-plane-guided V14 panorama candidate', [
        ('node', '--check', 'web/panorama-v14.js'),
        ('python', 'tools/panorama_v14.py'),
    ]),
    ('Unchanged V6 Yongning study with V16 spatially revised homepage', [
        ('python', 'tools/homepage_yongning_v15.py'),
    ]),
    ('R17 auditable core scene, material evidence and reversible website entry', [
        ('node', '--check', 'web/core-r17.js'),
        ('python', 'tools/core_r17_validate.py'),
        ('python', 'tools/core_r17.py'),
    ]),
    ('R18 shared city plan and homepage presentation', [
        ('node', '--check', 'web/homepage-plan-r18.js'),
        ('python', 'tools/homepage_plan_r18.py'),
    ]),
    ('R19 materialless city massing and core comparison from the shared layout', [
        ('node', '--check', 'web/city-massing-r19.js'),
        ('python', 'tools/city_massing_r19.py'),
    ]),
    ('R20 pale-colour city panorama with preserved geometry and scoped materials', [
        ('node', '--check', 'web/city-panorama-r20.js'),
        ('python', 'tools/city_panorama_r20.py'),
    ]),
    ('R21 source road and water lines with open interfaces in the preserved camera', [
        ('node', '--check', 'web/roads-water-r21.js'),
        ('python', 'tools/roads_water_r21.py'),
    ]),
    ('R22 segment evidence atlas, shared plan and aerial, and artwork reading window', [
        ('node', '--check', 'web/roads-water-r22.js'),
        ('python', 'tools/roads_water_r22.py'),
    ]),
    ('R23 road and water inventory and local source-map audit', [('python', 'tools/roads_water_r23.py')]),
    ('R24 whole-city road and water atlas', [('node', '--check', 'web/roads-water-r24.js'), ('python', 'tools/roads_water_r24.py')]),
    ('R25 road and water source plates', [('python', 'tools/roads_water_r25.py')]),
    ('R26 complete road and water catalogue and junctions', [('python', 'tools/roads_water_r26.py')]),
    ('R27 Shengshi homepage painting', [('python', 'tools/homepage_r27.py')]),
    ('R28 single homepage panorama', [('python', 'tools/homepage_r28.py')]),
    ('R29 palace frontage and temple spatial audit', [('python', 'tools/core_r29.py')]),
    ('R30 high panorama and southern approach', [('python', 'tools/high_view_r30.py')]),
    ('R31 outer districts and eastern water', [
        ('node', '--check', 'research/outer-r31/atlas.js'),
        ('python', 'tools/outer_r31.py'),
        ('python', '-m', 'unittest', 'discover', '-s', 'tests', '-p', 'test_outer_r31.py'),
    ]),
    ('R32.0–2 landscape review', [
        ('node', '--check', 'research/landscape-r32/review.js'),
        ('python', 'tools/landscape_r32.py'),
        ('python', '-m', 'unittest', 'discover', '-s', 'tests', '-p', 'test_landscape_r32.py'),
    ]),
    ('R33.0–3 city base, gate checks, central axis and inner districts', [
        ('node', '--check', 'research/plan-r33/reader.js'),
        ('python', 'tools/plan_r33.py'),
        ('python', '-m', 'unittest', 'discover', '-s', 'tests', '-p', 'test_plan_r33.py'),
    ]),
    ('R33.4–8 districts, regional comparisons and unified plan checks', [
        ('node', '--check', 'research/plan-r338/reader.js'),
        ('python', 'tools/plan_r338.py'),
        ('python', '-m', 'unittest', 'discover', '-s', 'tests', '-p', 'test_plan_r338.py'),
    ]),
    ('R33.9 A1 city plan, catalogue, vectors and editable GIS', [
        ('node', '--check', 'research/plan-r339/reader.js'),
        ('python', 'tools/plan_r339.py'),
        ('python', '-m', 'unittest', 'discover', '-s', 'tests', '-p', 'test_plan_r339.py'),
    ]),
    ('R34 two-dimensional city panorama and the registered detail plates', [
        ('node', '--check', 'research/bird-r34/reader.js'),
        ('python', 'tools/bird_r34.py'),
        ('python', '-m', 'unittest', 'discover', '-s', 'tests', '-p', 'test_bird_r34.py'),
    ]),
    ('R35.1 camera registration and R35.2 Northern Wei building typology', [
        ('node', '--check', 'research/study-r35/site/reader.js'),
        ('python', 'tools/study_r35.py'),
        ('python', 'research/study-r35/qa/audit35.py'),
        ('python', '-m', 'unittest', 'discover', '-s', 'tests', '-p', 'test_study_r35.py'),
    ]),
    ('R35.3 six Northern Wei Luoyang aerial studies and offline edition', [
        ('node', '--check', 'research/quarters-r353/reader.js'),
        ('python', 'tools/quarters_r353.py'),
        ('python', '-m', 'unittest', 'discover', '-s', 'tests', '-p', 'test_quarters_r353*.py'),
    ]),
    ('R35.4 early autumn vegetation, weather evidence and urban life', [
        ('node', '--check', 'research/seasons-r354/reader.js'),
        ('python', 'tools/seasons_r354.py'),
        ('python', '-m', 'unittest', 'discover', '-s', 'tests', '-p', 'test_seasons_r354*.py'),
    ]),
    ('R35.5 light and materials, R35.6 full-city autumn panorama', [
        ('node', '--check', 'research/light-r356/reader.js'),
        ('python', 'tools/light_r356.py'),
        ('python', '-m', 'unittest', 'discover', '-s', 'tests', '-p', 'test_light_r356*.py'),
    ]),
    ('R36.1 city audit and R36.2 palace axis painting', [
        ('node', '--check', 'research/axis-r36/viewer.js'),
        ('python', 'tools/axis_r36.py'),
        ('python', '-m', 'unittest', 'discover', '-s', 'tests', '-p', 'test_axis_r36*.py'),
    ]),
    ('R36.3 ten same-frame neighbourhood and landscape studies', [
        ('node', '--check', 'research/places-r363/record.js'),
        ('node', '--check', 'research/places-r363/city.js'),
        ('node', '--check', 'research/places-r363/viewer.js'),
        ('python', 'tools/places_r363.py'),
        ('python', '-m', 'unittest', 'discover', '-s', 'tests', '-p', 'test_places_r363*.py'),
    ]),
    ('R36.4 gate and crossing evidence, index to all sixteen observations', [
        ('node', '--check', 'research/gates-r364/diagram.js'),
        ('node', '--check', 'research/gates-r364/reader.js'),
        ('python', 'tools/gates_r364.py'),
        ('python', '-m', 'unittest', 'discover', '-s', 'tests', '-p', 'test_gates_r364*.py'),
    ]),
    ('R37 full-resolution panorama, axis, evidence and comparison', [
        ('node', '--check', 'research/panorama-r37/atlas.js'),
        ('node', '--check', 'research/panorama-r37/scenes.js'),
        ('node', '--check', 'research/panorama-r37/frame.js'),
        ('node', '--check', 'research/panorama-r37/strips.js'),
        ('python', 'tools/panorama_r37.py'),
        ('python', '-m', 'unittest', 'discover', '-s', 'tests', '-p', 'test_panorama_r37*.py'),
    ]),
    ('R38 imperial route, paired reviews and city painting', [
        ('node', '--check', 'research/route-r38/reader.js'),
        ('python', 'tools/route_r38.py'),
        ('node', '--check', '_site/route-r38/guide.js'),
        ('python', '-m', 'unittest', 'discover', '-s', 'tests', '-p', 'test_route_r38*.py'),
    ]),
]


def source_environment(source_commit=None):
    """Give local builds the same full-SHA provenance used by CI's preservation contracts."""
    commit = source_commit or os.environ.get('GITHUB_SHA')
    if not commit:
        try:
            commit = subprocess.run(['git', 'rev-parse', '--verify', 'HEAD'], cwd=ROOT,
                                    check=True, capture_output=True, text=True).stdout.strip()
        except (OSError, subprocess.CalledProcessError) as error:
            raise ValueError('Cannot resolve the source commit. Supply --source-commit with the full 40-character Git SHA.') from error
    if not re.fullmatch(r'[0-9a-fA-F]{40}', commit):
        raise ValueError('GITHUB_SHA / --source-commit must be a full 40-character Git SHA.')
    return dict(os.environ, GITHUB_SHA=commit)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    mode = parser.add_mutually_exclusive_group()
    mode.add_argument('--prepare-only', action='store_true', help='Prepare baseline PDF and check current summaries')
    mode.add_argument('--site-only', action='store_true', help='Build the site after the preparation and preflight gates')
    parser.add_argument('--list', action='store_true', help='Print the ordered commands without running them')
    parser.add_argument('--source-commit', help='Full source Git SHA; defaults to CI GITHUB_SHA or the local Git HEAD')
    args = parser.parse_args()
    if not args.list and sys.version_info[:2] != (3, 11):
        parser.error('Full builds require Python 3.11, matching Pages CI and protected SVG byte output. '
                     'Run python3.11 tools/build_all.py in a Python 3.11 environment. '
                     '--list is available on other Python versions.')
    try:
        environment = None if args.list else source_environment(args.source_commit)
    except ValueError as error:
        parser.error(str(error))
    stages = PREPARE if args.prepare_only else SITE if args.site_only else PREPARE + SITE
    for title, commands in stages:
        print(title, flush=True)
        for command in commands:
            print('  ' + ' '.join(command), flush=True)
            if not args.list:
                invocation = [sys.executable, *command[1:]] if command[0] == 'python' else list(command)
                subprocess.run(invocation, cwd=ROOT, env=environment, check=True)
    return 0


if __name__ == '__main__':
    try:
        raise SystemExit(main())
    except subprocess.CalledProcessError as error:
        raise SystemExit(error.returncode)
