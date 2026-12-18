#!/usr/bin/env python3
"""Verify the actual HTTPS commit and every public asset. No deployment mocks."""
import argparse,concurrent.futures,csv,hashlib,io,json,os,re,time,zipfile
import xml.etree.ElementTree as ET
from pathlib import Path
from urllib.parse import urlparse
from live_http import LiveFetcher
p=argparse.ArgumentParser();p.add_argument('--base-url',required=True);p.add_argument('--commit',default=os.environ.get('GITHUB_SHA'));p.add_argument('--output',default='artifacts/live-http.json');args=p.parse_args()
base=args.base_url.rstrip('/')+'/'
if urlparse(base).scheme!='https':raise SystemExit('HTTPS required for live verification')
fetcher=LiveFetcher(base)
get=fetcher.get
info=None
for attempt in range(12):
 try:
  info=json.loads(get('build-info.json'))
  if args.commit and info['source_commit']!=args.commit:raise ValueError('Deployment/CDN serves another commit')
  if info.get('supplement_version')!='v2.5-r07' or info.get('network_version')!='v2.7' or info.get('chronology_version')!='v2.9':raise ValueError('Missing required earlier milestone')
  if info.get('dual_version')!='B1+B2':raise ValueError('Missing dual-map release')
  break
 except Exception:
  if attempt==11:raise
  time.sleep(10)
results=[];excluded=['.nojekyll'];verified_bytes={}
def check(item):
 path,digest=item;body=get(path);actual=hashlib.sha256(body).hexdigest()
 if actual!=digest:raise ValueError(f'{path}: SHA-256 mismatch')
 verified_bytes[path]=body
 return {'path':path,'bytes':len(body),'sha256':actual,'status':'passed'}
try:
 required_b7_assets={
  'dual-luonan.html','luonan-b7.js','source-continuity.html','source-continuity/continuity.js',
  'dual/luonan-b7.json','dual/luonan-b7-preservation.json','source-continuity/metadata.json',
  'assets/master-dual-b7-luonan.svg','dual/maps/L10.svg','dual/maps/L10-archive.svg',
  'dual/maps/LN7-institutions.svg','dual/maps/LN7-markets.svg','dual/maps/LN7-layers.svg',
  'dual/maps/LN7-evidence-groups.svg','dual/maps/LN7-evidence-river.svg',
  'source-continuity/edition-summary.svg','source-continuity/continuity-summary.svg',
  'dual/luonan-b7-map.png','dual/luonan-b7-preview.png',
  'downloads/dual-luonan-b7-atlas.pdf','downloads/dual-luonan-b7-evidence.csv',
  'downloads/dual-luonan-b7-package.zip','downloads/luoyang-source-continuity-b7.zip',
 }
 assert required_b7_assets.issubset(info['files_sha256']), f'Missing B7 assets: {sorted(required_b7_assets-set(info["files_sha256"]))}'
 required_b8_assets={
  'dual-city-review.html','city-review-b8.js','assets/master-dual-b8-review.svg',
  'city-review/ledger.json','city-review/cases.json','city-review/metadata.json',
  'city-review/errata.json','city-review/preservation.json','city-review/overview.png',
  'source-access/metadata.json','source-access/access-summary.svg','source-access/upstream-summary.svg',
  'downloads/luoyang-city-review-b8-atlas.pdf','downloads/luoyang-city-review-b8-ledger.csv',
  'downloads/luoyang-city-review-b8-package.zip','dual-b2-before-b8.html','downloads/dual-map-report-before-b8.html',
 }
 assert required_b8_assets.issubset(info['files_sha256']), f'Missing B8 assets: {sorted(required_b8_assets-set(info["files_sha256"]))}'
 required_homepage_assets={'homepage/metadata.json','homepage/preservation.json'}
 assert required_homepage_assets.issubset(info['files_sha256']), 'Missing homepage metadata or preservation record'
 public_files=[(path,digest) for path,digest in info['files_sha256'].items() if path not in excluded]
 with concurrent.futures.ThreadPoolExecutor(max_workers=6) as pool:results=list(pool.map(check,public_files))
 # Reuse only the actual HTTPS bodies whose hashes were verified just above.
 # build-info.json stays uncached so deployment identity checks remain fresh.
 get=lambda path: verified_bytes[path] if path in verified_bytes else fetcher.get(path)
 # Rebuild historical inputs only after checking every actual public asset via HTTPS.
 from compact_pages import restore as restore_pages
 info,get,cleanup_report=restore_pages(info,get)
 from explore_r44 import verify as verify44, restore as restore44
 explore_report=verify44(info,get)
 info,get=restore44(info,get)
 from qinglan_r431 import verify as verify431, restore as restore431
 qinglan_report=verify431(info,get)
 info,get=restore431(info,get)
 from temples_r41 import verify as verify41, restore as restore41
 temples41_report=verify41(info,get)
 info,get=restore41(info,get)
 from river_r40 import verify as verify40, restore as restore40
 river40_report=verify40(info,get)
 info,get=restore40(info,get)
 from luo_home import verify as verify_luo, restore as restore_luo
 luo_report=verify_luo(info,get)
 info,get=restore_luo(info,get)
 from crossings_r39 import verify as verify39, restore as restore39
 crossings39_report=verify39(info,get)
 info,get=restore39(info,get)
 from roads_water_r21 import verify as verify_roads_water_r21, restore_city_panorama_r20_context
 from roads_water_r22 import verify as verify_r22, restore as restore_r21
 from roads_water_r23 import verify as verify_r23, restore as restore_r22
 from roads_water_r24 import verify as verify_r24
 from roads_water_r25 import verify as verify_r25
 from roads_water_r26 import verify as verify_r26
 from plan_r33 import verify as verify_plan_r33, restore as restore_r32
 from plan_r338 import verify as verify_districts, restore as restore_inner
 from plan_r339 import verify as verify_plate, restore as restore_districts
 from bird_r34 import verify as verify_bird, restore as restore_sheet
 from study_r35 import verify as verify_study, restore as restore_study
 from quarters_r353 import verify as verify_quarters, restore as restore_quarters
 from seasons_r354 import verify as verify_seasons, restore as restore_seasons
 from light_r356 import verify as verify_light, restore as restore_light
 from axis_r36 import verify as verify_axis, restore as restore_axis
 from places_r363 import verify as verify_places, restore as restore_places
 from gates_r364 import verify as verify_gates, restore as restore_gates
 from panorama_r37 import verify as verify_panorama37, restore as restore_panorama37
 from route_r38 import verify as verify38, restore as restore38
 route38_report=verify38(info,get)
 info,get=restore38(info,get)
 panorama37_report=verify_panorama37(info,get)
 info,get=restore_panorama37(info,get)
 gates_report=verify_gates(info,get)
 info,get=restore_gates(info,get)
 places_report=verify_places(info,get)
 info,get=restore_places(info,get)
 axis_report=verify_axis(info,get)
 info,get=restore_axis(info,get)
 light_report=verify_light(info,get)
 info,get=restore_light(info,get)
 seasons_report=verify_seasons(info,get)
 info,get=restore_seasons(info,get)
 quarters_report=verify_quarters(info,get)
 info,get=restore_quarters(info,get)
 study_report=verify_study(info,get)
 info,get=restore_study(info,get)
 bird_report=verify_bird(info,get)
 info,get=restore_sheet(info,get)
 formal_report=verify_plate(info,get)
 info,get=restore_districts(info,get)
 district_plan_report=verify_districts(info,get)
 info,get=restore_inner(info,get)
 inner_plan_report=verify_plan_r33(info,get)
 info,get=restore_r32(info,get)
 from landscape_r32 import verify as verify_landscape, restore as restore_r31
 landscape_report=verify_landscape(info,get)
 info,get=restore_r31(info,get)
 from outer_r31 import verify as verify_outer, restore as restore_r30
 outer_report=verify_outer(info,get)
 info,get=restore_r30(info,get)
 from high_view_r30 import verify as verify_high_view, restore as restore_r29
 high_view_report=verify_high_view(info,get)
 info,get=restore_r29(info,get)
 from core_r29 import verify as verify_core_r29
 core_audit_report=verify_core_r29(info,get)
 from homepage_r28 import KEY as layout_key, restore as restore_layout
 current_layout=info[layout_key]
 info,get=restore_layout(info,get)
 from homepage_r27 import verify as verify_r27
 current_r27_report=verify_r27(info,get) if "homepage_r27" in info else None
 current_r26_report=verify_r26(info,get) if "roads_water_r26" in info else None
 current_r25_report=verify_r25(info,get) if "roads_water_r25" in info else None
 current_r24_report=verify_r24(info,get)
 current_r23_report=verify_r23(info,get)
 info,get=restore_r22(info,get)
 current_r22_report=verify_r22(info,get)
 info,get=restore_r21(info,get)
 current_roads_water_r21_report=verify_roads_water_r21(info,get)
 info,get=restore_city_panorama_r20_context(info,get)
 from city_panorama_r20 import verify as verify_city_panorama_r20, restore_city_massing_r19_context
 current_city_panorama_r20_report=verify_city_panorama_r20(info,get)
 info,get=restore_city_massing_r19_context(info,get)
 from city_massing_r19 import verify as verify_city_massing_r19, restore_homepage_plan_r18_context
 current_city_massing_r19_report=verify_city_massing_r19(info,get)
 info,get=restore_homepage_plan_r18_context(info,get)
 from homepage_plan_r18 import verify as verify_homepage_plan_r18, restore_core_r17_context
 current_homepage_plan_r18_report=verify_homepage_plan_r18(info,get)
 info,get=restore_core_r17_context(info,get)
 from core_r17 import verify as verify_core_r17, restore_v16_context
 current_core_r17_report=verify_core_r17(info,get)
 info,get=restore_v16_context(info,get)
 from homepage_yongning_v15 import verify as verify_homepage_v15, restore_v14_context
 current_homepage_report=verify_homepage_v15(info,get)
 info,get=restore_v14_context(info,get)
 assert info['counts']['sheets']==37 and info['counts']['entities']==339
 assert len(json.loads(get('data/research-v25.json'))['evidence'])==18
 assert len(json.loads(get('data/milestone-v26.json'))['atoms'])==69
 net=json.loads(get('data/network-v27.json'))
 assert len(net['passages'])==20 and len(net['events'])==10 and len(net['scenarios'])==48 and len(net['event_audit'])==339
 chrono=json.loads(get('data/chronology-v29.json'))
 assert len(chrono['dossiers'])==12 and len(chrono['records'])==25 and len(chrono['coverage'])==339
 assert sum(d['anchor'] is not None for d in chrono['dossiers'])==11
 release=json.loads(get('release.json'))
 assert release['source_commit']==info['source_commit'] and release['release']=='v3.0-dual.b2' and info['portal_version']=='v3.0-dual.b2'
 terrain=json.loads(get('terrain/v3.0/metadata.json'))
 assert info.get('terrain_version')=='v3.0-alpha.1' and terrain['synthetic'] is False
 assert terrain['analysis_grid']==[1695,1860] and terrain['ancient_registered_nodes']==0
 dual=json.loads(get('dual/data.json'));preserved=json.loads(get('dual/preservation.json'))
 assert dual['source_commit']==info['source_commit'] and dual['new_ancient_coordinates']==0
 assert len(dual['b1']['decisions'])==14 and len(dual['b2']['evidence'])==16 and len(dual['regions'])==4
 assert dual['audits']['b1']['groups_changed']==7 and dual['audits']['b2']['groups_changed']==15
 assert preserved['protected_unchanged'] is True and all(e['geographic_coordinates'] is None for e in dual['b2']['evidence'])
 north=json.loads(get('dual/north-b4.json'));frame=json.loads(get('historical-frame/metadata.json'))
 assert 'dual-north-b4' in release['extensions'] and 'dual-west-b3' in release['extensions']
 assert north['source_commit']==info['source_commit']==info['north_b4']['source_commit']
 assert len(north['evidence'])==16 and north['region']['id']=='L06'
 assert north['ancient_absolute_positions_added']==0 and all(e['geographic_coordinates'] is None for e in north['evidence'])
 assert json.loads(get('dual/north-b4-preservation.json'))['protected_unchanged'] is True
 assert frame['ancient_geographic_positions_added']==0 and frame['ground_accuracy_assessed'] is False
 assert len(frame['sheets'])==2 and sum(len(s['points']) for s in frame['sheets'])==26
 assert all(s['calibration']['fit']['count']==8 and s['calibration']['internal_holdout_check']['count']==5 and s['geographic_crs'] is None for s in frame['sheets'])
 west_roads=json.loads(get('dual/west-roads-b5.json'));datum=json.loads(get('historical-datum/metadata.json'))
 assert 'dual-west-roads-b5' in release['extensions'] and 'historical-datum-b5' in release['extensions']
 assert west_roads['source_commit']==info['source_commit']==info['west_roads_b5']['source_commit']==datum['source_commit']
 assert len(west_roads['evidence'])==24 and west_roads['region']['id']=='L07'
 assert west_roads['ancient_absolute_positions_added']==0 and all(e['geographic_coordinates'] is None for e in west_roads['evidence'])
 assert west_roads['drawing_audit']['type_groups_changed']==11 and west_roads['drawing_audit']['anchors_moved'] is False
 assert set(west_roads['drawing_audit']['nonspatial_sidecars_preserved'])=={'w_yongming','w_wangdianyu'}
 assert json.loads(get('dual/west-roads-b5-preservation.json'))['protected_unchanged'] is True
 assert datum['original_horizontal_datum'] is None and datum['original_geographic_crs'] is None
 assert datum['project_registration_to_wgs84'] is False and datum['ground_accuracy_assessed'] is False
 assert datum['ancient_geographic_positions_added']==0 and len(datum['approved_ground_control_points'])==0
 assert len(datum['sheets'])==2 and all(s['digitized_product']['assignment_role']=='post_publication_digitization_working_definition' for s in datum['sheets'])
 southeast=json.loads(get('dual/southeast-b6.json'));ground=json.loads(get('ground-review/metadata.json'))
 assert {'dual-southeast-b6','ground-review-b6'}.issubset(release['extensions'])
 assert southeast['source_commit']==info['source_commit']==info['southeast_b6']['source_commit']==ground['source_commit']
 assert len(southeast['evidence'])==34 and southeast['source_family_count']==1 and len(southeast['sources'])==4
 assert [r['id'] for r in southeast['regions']]==['L08','L09']
 assert [r['bbox'] for r in southeast['regions']]==[[6500,4110,1710,2870],[7700,4050,4200,2700]]
 assert southeast['ancient_absolute_positions_added']==0 and all(e['geographic_coordinates'] is None for e in southeast['evidence'])
 assert southeast['drawing_audit']['type_groups_changed']==20 and southeast['drawing_audit']['anchors_moved'] is False
 assert southeast['drawing_audit']['original_target_count']==179 and info['southeast_b6']['atlas_pages']==8
 assert set(southeast['drawing_audit']['nonspatial_sidecars_preserved'])=={'ic_hutong','ic_yuanhui','ic_yishou','ic_guangming','v2_guijue'}
 assert json.loads(get('dual/southeast-b6-preservation.json'))['protected_unchanged'] is True
 records={e['id']:e for e in southeast['evidence']}
 assert records['EO15']['identity_assumption_required_for_dating'] is True
 assert records['EO07']['east_of_zhengshi_established'] is False and records['EO14']['baoming_at_ward_northwest_corner_established'] is False
 assert ground['original_horizontal_datum'] is None and ground['original_geographic_crs'] is None
 assert ground['project_registration_to_wgs84'] is False and ground['ground_accuracy_assessed'] is False
 assert ground['ancient_geographic_positions_added']==0 and ground['ancient_channels_added']==0 and ground['modern_dsm_modified'] is False
 assert ground['approved_ground_control_points']==[] and len(ground['candidates'])==2 and len(ground['source_assets'])==4
 assert all(c['approved_as_ground_control'] is False and c['coordinates'] is None and c['anchor_pixel'] is None for c in ground['candidates'])
 assert all(r['exact_l500_source_impression_verified'] is False for r in ground['lineage_records'])
 assert [r['observed_printed_year'] for r in ground['lineage_records'] if r['id'] in ['l531-k','l531-l']]==[1946,1946]
 luonan=json.loads(get('dual/luonan-b7.json'));continuity=json.loads(get('source-continuity/metadata.json'))
 assert {'dual-luonan-b7','source-continuity-b7'}.issubset(release['extensions'])
 assert luonan['source_commit']==info['source_commit']==info['luonan_b7']['source_commit']==continuity['source_commit']==info['source_continuity_b7']['source_commit']
 assert len(luonan['evidence'])==info['luonan_b7']['records']==25
 assert {e['id'] for e in luonan['evidence']}=={f'LG{i:02}' for i in range(1,12)}|{f'LR{i:02}' for i in range(1,15)}
 assert luonan['source_family_count']==1 and {s['id'] for s in luonan['sources']}=={'Z3','F3','Z2','F2'}
 assert all(s['family']=='L' for s in luonan['sources'])
 assert luonan['region']['id']=='L10' and luonan['region']['source_region']=='R11' and luonan['region']['bbox']==[4100,8720,4350,2230]
 assert luonan['ancient_absolute_positions_added']==0 and all(e['geographic_coordinates'] is None and e['source_region']=='R11' for e in luonan['evidence'])
 audit=luonan['drawing_audit']
 assert audit['reading_groups_changed']==info['luonan_b7']['reading_groups_changed']==7
 assert audit['anchors_moved'] is False and audit['original_target_count']==179
 assert audit['bridge_drawing_anchor']==[6100,9000] and audit['bridge_interactive_marker_present'] is False
 assert audit['new_individual_site_glyphs']==audit['new_interactive_targets']==audit['new_ancient_coordinates']==0
 assert info['luonan_b7']['new_individual_site_glyphs']==info['luonan_b7']['new_interactive_targets']==info['luonan_b7']['new_ancient_coordinates']==0
 assert info['luonan_b7']['atlas_pages']==8 and info['luonan_b7']['previous_release_preserved']=='B1+B2+B3+B4+B5+B6'
 assert set(audit['nonspatial_sidecars_preserved'])=={'house_xiaozhengde','v3_guizheng','v3_puti','market_fish','house_xiaobaoyin','market_sitong','fang_whiteelephant','fang_lion','v3_yong_huabiao'}
 assert json.loads(get('dual/luonan-b7-preservation.json'))['protected_unchanged'] is True
 records={e['id']:e for e in luonan['evidence']}
 assert records['LR01']['bridge_construction_year_ce'] is None and records['LR02']['event']['bridge_construction_dated'] is False
 assert records['LR03']['height_converted_to_map_scale'] is False and records['LR03']['annotation_only'] is True
 assert records['LR04']['direction_reference_only'] is True and records['LR04']['altar_footprint'] is None
 assert records['LR05']['procession_crosses_yong_established'] is False
 assert records['LR06']['move_precedes_main_516_528'] is True and records['LR06']['occupancy_continues_into_main_period_established'] is False
 assert records['LR06']['converted_to_guizheng_temple_established'] is False
 assert records['LR07']['ward_id']=='li_guizheng' and records['LR07']['inherit_position_from_paragraph_heading'] is False
 assert records['LR08']['market_moves_with_person'] is False
 assert records['LR10']['fish_sitong_identity_established'] is False and records['LR10']['merge_authorized'] is False
 assert records['LR10']['adjacent_to_bridge_established'] is False and records['LR10']['market_sitong_roadside'] is None
 assert records['LR11']['main_temporal_state']=='undated' and records['LR11']['temple_foundation_year_ce'] is None
 assert records['LR12']['internal_order'] is None and records['LR13']['arrival_is_ward_foundation'] is False
 assert records['LR14']['lion_alive_in_main_period_allowed'] is False and records['LR14']['actual_return_home_established'] is False
 assert continuity['review_counts']=={
  'catalog_records_reviewed':3,'period_matched_catalog_candidates':1,'earlier_impressions':2,
  'upstream_chinese_map_mentions':2,'historical_scans_added':0,'exact_l500_source_matches':0,
  'exact_l531_source_matches':0,'approved_ground_control_points':0,
 }
 assert info['source_continuity_b7']['review_counts']==continuity['review_counts']
 assert info['source_continuity_b7']['metadata']=='source-continuity/metadata.json'
 assert info['source_continuity_b7']['metadata_sha256']==info['files_sha256']['source-continuity/metadata.json']
 assert continuity['original_horizontal_datum'] is None and continuity['original_geographic_crs'] is None
 assert continuity['project_registration_to_wgs84'] is False and continuity['ground_accuracy_assessed'] is False
 assert continuity['coordinate_assignment_performed'] is False and continuity['modern_dsm_modified'] is False
 assert continuity['new_historical_image_obtained'] is False
 assert continuity['ancient_geographic_positions_added']==continuity['ancient_channels_added']==continuity['approved_control_points']==0
 assert continuity['approved_ground_control_points']==[] and continuity['source_assets']==[] and continuity['named_records']==3
 assert len(continuity['records'])==3 and {r['id'] for r in continuity['records']}=={'zhengzhou-1942','yanshi-1934','sishui-1935'}
 assert {r['id']:r['status'] for r in continuity['records']}=={'zhengzhou-1942':'period-match','yanshi-1934':'earlier','sishui-1935':'earlier'}
 assert all(r['catalog_only'] is True and r['original_scan_seen_in_this_batch'] is False and r['coordinates'] is None and r['approved_as_ground_control'] is False for r in continuity['records'])
 assert all(r['actual_l500_source_match'] is False and r['actual_l531_source_match'] is False and r['original_horizontal_datum'] is None and r['original_geographic_crs'] is None for r in continuity['records'])
 # B8 checks the real published associations and correction layer without promoting them to historical certainty.
 ledger=json.loads(get('city-review/ledger.json'));cases=json.loads(get('city-review/cases.json'))
 city=json.loads(get('city-review/metadata.json'));access=json.loads(get('source-access/metadata.json'))
 errata=json.loads(get('city-review/errata.json'));city_preserved=json.loads(get('city-review/preservation.json'))
 assert {'city-review-b8','source-access-b8'}.issubset(release['extensions'])
 assert all(d['source_commit']==info['source_commit'] for d in [ledger,cases,city,access,errata,info['city_review_b8'],info['source_access_b8']])
 assert all(d['baseline_commit']=='e959da7c16db7cb814bb7460c03e5c7d860be1fa' for d in [ledger,cases,city,access,errata])
 expected_counts={'entities':339,'targets':179,'regions':11,'targeted_entities':237,
  'individual_entities':136,'group_entities':101,'no_interactive_target_entities':102,
  'groups':42,'shared_or_group_targets':43,'shared_non_group_targets':1,
  'explicit_focus_entities':125,'direct_evidence_records':183,'direct_evidence_entities':209,
  'direct_evidence_refs':506,'no_direct_evidence_refs_entities':130,
  'new_ancient_coordinates':0,'new_interactive_targets':0,'new_historical_verifications':0}
 assert city['counts']==ledger['counts'] and all(ledger['counts'][k]==v for k,v in expected_counts.items())
 assert info['city_review_b8']['entities']==339 and info['city_review_b8']['targets']==179
 assert city['atlas_pages']==info['city_review_b8']['atlas_pages']==8
 assert city['new_ancient_coordinates']==city['new_interactive_targets']==0
 assert city['historical_full_entity_revalidation_claimed'] is False
 baseline_entities=json.loads(get('data/entities.json'));markers=json.loads(get('data/markers.json'))
 baseline_regions=json.loads(get('data/regions.json'))
 rows={e['id']:e for e in ledger['entities']}
 assert len(rows)==len(ledger['entities'])==339 and set(rows)=={e['id'] for e in baseline_entities}
 assert len(markers)==179 and len(baseline_regions)==len(ledger['regions'])==11
 targets={}
 for original in baseline_entities:
  row=rows[original['id']]
  assert all(row[k]==original[k] for k in ['id','map_id','name','type']), original['id']
  assert row['legacy_temporal_state']==original.get('temporal_state')
  assert row['geographic_coordinates'] is None and row['historical_verification_added'] is False
  assert row['drawing_status']['geographic_coordinates'] is None
  assert row['explicit_focus_regions']==[r['code'] for r in baseline_regions if row['id'] in r['focus_ids']]
  expected_indexes=[i for i,m in enumerate(markers) if row['id'] in m['ids']]
  assert [t['source_index'] for t in row['targets']]==expected_indexes, row['id']
  expected_state='no_interactive_target' if not expected_indexes else 'group_member' if any(markers[i]['kind']=='group' or len(markers[i]['ids'])>1 for i in expected_indexes) else 'individual'
  assert row['marker_state']==expected_state, row['id']
  for t in row['targets']:
   m=markers[t['source_index']]
   assert t['id']==f'target-{t["source_index"]+1:03}' and t['member_ids']==m['ids']
   assert [t['kind'],t['x'],t['y'],t['member_count']]==[m['kind'],m['x'],m['y'],len(m['ids'])]
   assert t['coordinate_frame']=='documentary_canvas_not_geographic'
   assert t['id'] not in targets or targets[t['id']]==t
   targets[t['id']]=t
  assert all(row['id'] in ref['entity_ids'] and ref['relation']=='explicit_reference' for ref in row['direct_evidence_refs'])
 assert len(targets)==179 and sum(len(row['direct_evidence_refs']) for row in rows.values())==506
 associated_evidence={r['key'] for row in rows.values() for r in row['direct_evidence_refs']}
 unassociated_network={f'v2.7:{r["id"]}' for r in net['passages'] if not r['map_ids']}
 assert unassociated_network=={'v2.7:N18','v2.7:N20'}
 assert associated_evidence.isdisjoint(unassociated_network) and len(associated_evidence)==181
 assert len(associated_evidence|unassociated_network)==ledger['counts']['direct_evidence_records']==183
 assert 'city_jinyang' not in rows and any(r['resolution']=='known_external_reference' for r in rows['ic_sanji_jinyang']['constraint_references'])
 assert rows['bridge_yong']['targets']==[] and rows['bridge_yong']['crop_regions']==[]
 assert rows['bridge_yong']['explicit_focus_regions']==['R10','R11']
 assert rows['ic_donggong_reserved']['targets']==rows['ic_taicang_jin']['targets']
 assert rows['ic_donggong_reserved']['targets'][0]['kind']=='area'
 assert rows['v2_baoming']['legacy_temporal_state']=='attested_by_528'
 assert 'conditional-identity' in rows['v2_baoming']['drawing_status']['current_temporal_displays']
 assert rows['v2_baoming']['current_review']['temporal_label']=='前期身份有条件'
 assert rows['house_xiaobaoyin']['display_name']=='萧宝夤归正里旧宅〔后迁永安里〕'
 assert city['display_override_entities']==sum(bool(e['current_review']) for e in rows.values())==2
 assert all(e['current_review'].get('changes_catalog') is False for e in rows.values() if e['current_review'])
 assert [r['id'] for r in cases['records']]==[f'CB{i:02}' for i in range(1,15)]
 assert city['case_count']==info['city_review_b8']['case_count']==len(cases['records'])==14
 assert cases['source_family_count']==1 and len(cases['sources'])==10
 assert all(r['geographic_coordinates'] is None and set(r['entities'])<=set(rows) for r in cases['records'])
 assert all(row['case_ids']==[c['id'] for c in cases['records'] if row['id'] in c['entities']] for row in rows.values())
 assert city['case_linked_entities']==info['city_review_b8']['case_linked_entities']==sum(bool(e['case_ids']) for e in rows.values())==80
 correction=next(r for r in cases['records'] if r['id']=='CB14')['errata']
 assert errata['original_research_data_preserved'] is True and errata['records']==[dict(correction,case_id='CB14')]
 assert city['quotation_corrections']==info['city_review_b8']['quotation_corrections']==1
 assert correction['legacy_quote']==next(e for e in dual['b2']['evidence'] if e['id']=='G15')['quote']=='大旱則穀水注之，霖雨則陽穀泄之。'
 assert correction['corrected_source_quote']=='若旱魃為害，穀水注之不竭；離畢滂潤，陽穀泄之不盈。'
 assert correction['correction_scope']=='quotation_layer' and correction['original_data_preserved'] is True
 assert correction['legacy_originals_are_overwritten'] is False
 assert correction['commentary_variant']['quote']=='穀當作渠。' and correction['commentary_variant']['changes_body_quote_silently'] is False
 assert city_preserved['protected_unchanged'] is True
 assert city['protected_files']==info['city_review_b8']['protected_files']==city_preserved['protected_files']==len(city_preserved['sha256'])
 assert all(info['files_sha256'][path]==digest for path,digest in city_preserved['sha256'].items())
 updates=city_preserved['intentional_html_updates']
 assert updates==city['intentional_html_updates'] and {u['path']:u['archive_path'] for u in updates}=={
  'dual-b2.html':'dual-b2-before-b8.html','downloads/dual-map-report.html':'downloads/dual-map-report-before-b8.html'}
 for update in updates:
  assert update['case_id']=='CB14' and update['before_sha256']==info['files_sha256'][update['archive_path']]
  assert update['after_sha256']==info['files_sha256'][update['path']]
  after=get(update['path']);before=get(update['archive_path'])
  assert after.count(b'id="b8-quotation-correction"')==1 and b'case=CB14' in after
  assert b'id="b8-quotation-correction"' not in before
  restored,count=re.subn(rb'<section id="b8-quotation-correction"[^>]*>.*?</section>',b'',after,count=1,flags=re.DOTALL)
  assert count==1 and restored==before, update['path']
 drawing=city['drawing_audit'];assert drawing==city_preserved['drawing_audit']
 assert drawing['review_targets']==179 and drawing['all_original_world_children_preserved'] is True
 assert drawing['anchors_moved'] is False and drawing['marker_catalog_unchanged'] is True
 assert drawing['new_ancient_coordinates']==drawing['new_interactive_targets']==0
 assert drawing['source_master']==city['original_master_retained']=='assets/master-dual-b7-luonan.svg'
 assert drawing['source_sha256']==info['files_sha256'][drawing['source_master']]
 assert drawing['overlay_role']=='review_association_not_historical_confidence'
 ns='{http://www.w3.org/2000/svg}'
 previous=ET.fromstring(get(drawing['source_master']));current=ET.fromstring(get('assets/master-dual-b8-review.svg'))
 previous_world=next(g for g in previous if g.tag==ns+'g' and g.get('transform'))
 current_world=next(g for g in current if g.tag==ns+'g' and g.get('transform'))
 assert len(previous_world)==drawing['original_world_children'] and len(current_world)==len(previous_world)+1
 assert [ET.tostring(g) for g in previous_world]==[ET.tostring(g) for g in list(current_world)[:-1]]
 overlay=list(current_world)[-1];assert overlay.get('id')=='city-audit-overlay-b8'
 rings=[g for g in overlay if g.get('class')=='city-review-target']
 assert len(rings)==179 and {g.get('data-target-id') for g in rings}==set(targets)
 for g in rings:
  t=targets[g.get('data-target-id')];circle=next(c for c in g if c.tag==ns+'circle')
  assert g.get('data-entity-ids').split()==t['member_ids'] and g.get('data-footprint')=='false'
  assert [float(circle.get('cx')),float(circle.get('cy'))]==[t['x'],t['y']]
  assert g.get('data-shared')==str(t['kind']=='group' or t['member_count']>1).lower()
 outputs=city['outputs']
 assert isinstance(outputs,list) and outputs and len(outputs)==len(set(outputs))
 assert all(isinstance(path,str) and path and not path.startswith('/') and '..' not in path.split('/') and ':' not in path for path in outputs)
 assert set(outputs)<=set(info['files_sha256']) and required_b8_assets-{'city-review/metadata.json'}<=set(outputs)
 assert access['review_counts']==city['source_access_counts']==info['source_access_b8']['review_counts']=={
  'target_maps_access_reviewed':3,'target_historical_scans_obtained':0,
  'bounded_university_catalog_records_screened':35,'rejected_name_or_number_matches':3,
  'upstream_target_series_records':2,'documented_join_index_targets':1,'join_index_images_obtained':0,
  'comparative_series_records_kept_separate':2,'named_structure_exclusions_added':1,
  'actual_ams_source_matches':0,'approved_ground_control_points':0}
 assert access['original_horizontal_datum'] is None and access['original_geographic_crs'] is None
 assert all(access[k] is False for k in ['project_registration_to_wgs84','ground_accuracy_assessed','modern_dsm_modified','coordinate_assignment_performed','new_historical_image_obtained'])
 assert access['approved_ground_control_points']==[] and access['source_assets']==[]
 assert access['ancient_geographic_positions_added']==access['ancient_channels_added']==access['approved_control_points']==0
 assert info['source_access_b8']['metadata']=='source-access/metadata.json'
 assert info['source_access_b8']['approved_control_points']==0 and info['source_access_b8']['project_registration_to_wgs84'] is False and info['source_access_b8']['original_horizontal_datum'] is None
 assert len(access['access_records'])==3 and {r['id'] for r in access['access_records']}=={'zhengzhou-1942','yanshi-1934','sishui-1935'}
 assert all(r['historical_image_obtained'] is False and r['historical_image_inspected'] is False and r['actual_ams_source_match'] is False for r in access['access_records'])
 assert all(r['public_image_url'] is None and r['raw_scan_crop_xyxy'] is None and r['copy_request_status']=='service_route_identified_not_applied' for r in access['access_records'])
 assert len(access['upstream_records'])==2 and len(access['rejected_matches'])==3 and len(access['comparison_records'])==2
 assert all(r['historical_sheet_number'] is None and r['actual_parent_sheet_match'] is False and r['index_sheet_obtained'] is False and r['catalog_record_number_is_historical_sheet_number'] is False for r in access['upstream_records'])
 assert len(access['structure_reviews'])==1 and access['structure_reviews'][0]['id']=='huanghe-railway-pier-11'
 assert all(r['approved_as_ground_control'] is False and r['coordinates'] is None and r['anchor_pixel'] is None and r['physical_point_in_ams_identified'] is False and r['current_component_identity_verified'] is False for r in access['structure_reviews'])
 assert access['plates']==['source-access/access-summary.svg','source-access/upstream-summary.svg']
 assert all(access['plate_sha256'][Path(path).name]==info['files_sha256'][path] for path in access['plates'])
 homepage=json.loads(get('homepage/metadata.json'))
 home_preserved=json.loads(get('homepage/preservation.json'))
 assert homepage['version']==release['homepage_version']==info['homepage']['version']=='homepage-v1'
 assert homepage['source_commit']==home_preserved['source_commit']==info['source_commit']
 assert homepage['research_milestone']=='B8' and homepage['research_release_unchanged']==release['release']
 assert homepage['new_historical_claims']==homepage['new_ancient_coordinates']==0
 assert homepage['research_data_changed'] is False and homepage['source_geometry_changed'] is False
 assert len(homepage['questions'])==info['homepage']['question_count']==3
 assert home_preserved['protected_unchanged'] is True
 assert home_preserved['protected_files']==info['homepage']['protected_files']==len(home_preserved['sha256'])
 assert all(info['files_sha256'][path]==digest for path,digest in home_preserved['sha256'].items())
 assert homepage['hero']['generated_image'] is True and homepage['hero']['measured_reconstruction'] is False
 assert {homepage['hero']['asset'],homepage['hero']['small_asset']}<=set(info['files_sha256'])
 # H1 is an immutable research-era visual snapshot, even after H2
 # promotes a different, user-approved artwork for the current homepage.
 assert homepage['hero']['revision']==info['homepage']['hero_revision']=='panorama-interim-v8'
 assert homepage['hero']['status']==info['homepage']['hero_status']=='interim'
 assert homepage['hero']['visual_review']=='further_revision_requested' and homepage['hero']['publication_authorized'] is True
 assert homepage['hero']['source_sha256']=='29427da12c869874f8ccd43749dd44f6a851cde8eddb643f31008088b2eeaa39'
 assert info['files_sha256'][homepage['hero']['asset']]==homepage['hero']['asset_sha256']=='c887056d075fa92c251422aece642df5def7af5b8ff087f3ff31f47ea6fdf4ee'
 assert info['files_sha256'][homepage['hero']['small_asset']]==homepage['hero']['small_asset_sha256']=='4b5c1b5251bfe49854d3a3a1cf70bb622d9b37efae5d772358f01c4f47673235'
 archived_home=json.loads(get('homepage/history/panorama-interim-v8.json'))
 assert homepage==archived_home
 # The H2 approval remains independently verifiable alongside
 # the historical H1 manifest and the current homepage illustration.
 visual_approval=json.loads(get('homepage/approval-v9.json'))
 approved=visual_approval['hero']
 approval_preserved=json.loads(get('homepage/approval-preservation-v9.json'))
 assert visual_approval['version']==info['homepage_approved_v9']['version']=='homepage-approved-v9'
 assert visual_approval['source_commit']==info['source_commit']==info['homepage_approved_v9']['source_commit']
 assert approved['revision']==info['homepage_approved_v9']['hero_revision']=='panorama-approved-v9'
 assert approved['status']==info['homepage_approved_v9']['hero_status']==release['homepage_hero_status']=='approved'
 assert approved['visual_review']=='approved_for_homepage' and approved['publication_authorized'] is True
 assert approved['approval_scope']=='homepage_visual_only' and approved['historical_ground_truth_upgraded'] is False
 assert approved['source_sha256']=='2a59bf83886d77f7c9226ec7f5d99c94ea6c63c6e207c2e560ee82f80ed93891'
 assert info['files_sha256'][approved['asset']]==approved['asset_sha256']=='6465657667ba740d3fc99cde2495a864d3a8a446e2086c25984c0c547eed5825'
 assert info['files_sha256'][approved['small_asset']]==approved['small_asset_sha256']=='98459529d0a2d8210aaf2728b0c1673ca38b46df2f7b761c9064f1c21fe053b6'
 assert visual_approval['changes_city_layout'] is False and visual_approval['changes_research_data'] is False
 assert visual_approval['adds_ancient_geographic_control_points']==0
 assert approval_preserved['protected_unchanged'] is True and approval_preserved['protected_files']==len(approval_preserved['sha256'])
 assert all(info['files_sha256'][path]==value for path,value in approval_preserved['sha256'].items())
 for previous_page,previous_sha in visual_approval['previous_html_sha256'].items():
  archived='homepage/history/'+previous_page.replace('.html','-before-v9.html')
  assert hashlib.sha256(get(archived)).hexdigest()==previous_sha
 home_html=get('index.html').decode('utf-8')
 assert all(f'id="{ident}"' in home_html for ident in ['home-hero','home-start','home-questions','home-research'])
 assert home_html.index('id="home-hero"') < home_html.index('id="home-questions"') < home_html.index('id="map-viewport"') < home_html.index('id="home-research"')
 assert '研究性复原示意' in home_html
 from homepage_artwork_v10 import verify as verify_homepage_artwork
 verify_homepage_artwork(info,release,get)
 # Prosperity P1 adds a source-coordinate layer without promoting the literary canvas to ground truth.
 prosperity=json.loads(get('prosperity/data.json'))
 prosperity_geo=json.loads(get('prosperity/geographic-evidence.json'))
 prosperity_text=json.loads(get('prosperity/text-review.json'))
 prosperity_preserved=json.loads(get('prosperity/preservation.json'))
 assert prosperity['version']==info['prosperity']['version']==release['prosperity_version']=='prosperity-v1'
 assert prosperity['source_commit']==prosperity_preserved['source_commit']==info['source_commit']
 assert {e['id'] for e in prosperity['entities']}==set(rows) and len(prosperity['entities'])==339
 assert len(prosperity_text['records'])==183 and len(prosperity_text['constraint_references'])==236
 assert len(prosperity_geo['features'])==info['prosperity']['source_geometries']==30
 assert prosperity['source_features']==prosperity_geo['features']
 assert len(prosperity['map_decisions'])==11 and 'TXT08' in {d['id'] for d in prosperity['map_decisions']}
 terrain_constraints=json.loads(get('prosperity/terrain-constraints.json'))
 assert prosperity['terrain_constraints']==terrain_constraints['records'] and len(terrain_constraints['records'])==5
 assert all(r['coordinates'] is None and r['creates_ancient_surface'] is False for r in terrain_constraints['records'])
 dimensions=json.loads(get('prosperity/building-dimensions.json'))
 assert len(dimensions['massing_items'])==8 and all(r['historical_height_m'] is None for r in dimensions['massing_items'])
 assert prosperity['projection']['source_crs']==prosperity_geo['calibration']['crs']=='EPSG:4610'
 assert all(info['prosperity'][key] is False for key in ['wgs84_registration_completed','ancient_ground_surface_reconstructed','full_city_reconstruction_completed'])
 assert prosperity['projection']['datum_conversion_performed'] is False
 assert prosperity['panorama_projection']['heights_reconstructed'] is False
 assert prosperity['projection']['projection_pipeline']==prosperity['panorama_projection']['projection_pipeline']
 refs={ref['id']:ref for entity in prosperity['entities'] for ref in entity['evidence_refs']}
 assert '堂東有扶桑海' in refs['B2:G13']['quote'] and '柰林西有都堂' in refs['B2:G13']['quote']
 assert '城之西北門也' not in refs['B4:NG15']['quote'] and '现代校注' in refs['B4:NG15']['reading']
 assert 'B0077/3' in refs['v2.7:N14']['url']
 assert all(entity.get('temporal_label') for entity in prosperity['entities'])
 assert prosperity_preserved['protected_unchanged'] is True
 assert all(info['files_sha256'][path]==digest for path,digest in prosperity_preserved['protected_files'].items())
 assert 'id="prosperity-entry"' in home_html and './prosperity.html' in home_html
 assert info['prosperity']['atlas_pages']==6
 assert get('downloads/prosperity-v1-atlas.pdf').startswith(b'%PDF-')
 assert get('downloads/prosperity-v1-package.zip').startswith(b'PK')
 core=json.loads(get('prosperity-core/data.json'))
 core_models=json.loads(get('prosperity-core/models.json'))
 core_basis=json.loads(get('prosperity-core/core-scale-basis.json'))
 core_relations=json.loads(get('prosperity-core/core-relations.json'))
 core_preserved=json.loads(get('prosperity-core/preservation.json'))
 assert core['version']==info['prosperity_core']['version']==release['prosperity_core_version']=='prosperity-core-v2'
 assert all(x['source_commit']==info['source_commit'] for x in [core,core_models,core_preserved,info['prosperity_core']])
 assert len(core['items'])==len(core_models['models'])==info['prosperity_core']['metric_templates']==3
 assert {m['id'] for m in core_models['models']}=={'core-changhe','core-taiji','core-yongning-tower'}
 assert all(m['historical_height_m'] is None and m['roof_model'] is None and m['orientation_verified'] is False for m in core_models['models'])
 assert core_basis['courtyard_diagnostic']['fit_adopted_for_city_overlay'] is False
 assert core['research_limits']['court_template_placed_in_city'] is False
 assert all(info['prosperity_core'][key] is False for key in ['historical_heights_reconstructed','roofs_reconstructed','ancient_ground_surface_reconstructed','court_template_placed_in_city'])
 assert len(core_relations['scenes'])==info['prosperity_core']['local_relation_scenes']==3
 assert sum(len(s['nodes']) for s in core_relations['scenes'])==info['prosperity_core']['local_components']==27
 assert sum(len(s['relations']) for s in core_relations['scenes'])==info['prosperity_core']['local_relations']==30
 assert core_preserved['protected_unchanged'] is True
 assert all(info['files_sha256'][path]==digest for path,digest in core_preserved['protected_files'].items())
 assert 'id="core-scale-home-link"' in home_html and './prosperity-core.html' in home_html
 assert 'id="core-scale-entry"' in get('prosperity.html').decode('utf-8')
 assert info['prosperity_core']['atlas_pages']==7
 assert get('downloads/prosperity-core-v2-atlas.pdf').startswith(b'%PDF-')
 assert get('downloads/prosperity-core-v2-package.zip').startswith(b'PK')
 # P3 adds a traceable local gate plan, without changing earlier geometry or
 # promoting the one-point display connection to a verified registration.
 gate=json.loads(get('prosperity-gate/data.json'))
 gate_source=json.loads(get('prosperity-gate/gate-plan.json'))
 gate_models=json.loads(get('prosperity-gate/models.json'))
 gate_preserved=json.loads(get('prosperity-gate/preservation.json'))
 gate_info=info['prosperity_gate']
 assert gate['version']==gate_info['version']==release['prosperity_gate_version']=='prosperity-gate-v3'
 assert 'prosperity-gate-v3' in release['extensions']
 assert all(item['source_commit']==info['source_commit'] for item in [gate,gate_models,gate_preserved,gate_info])
 assert len(gate['components'])==gate_info['components'] and gate_info['components']>3
 assert gate_info['source_raster_sha256']=='8f3b722fc60cdf29ec04553022185d3c5b073ba7454be9430c97197a8da24cc7'
 assert gate_info['new_ancient_absolute_coordinates']==0
 assert all(gate_info[key] is False for key in ['registration_verified','historical_heights_reconstructed','roofs_reconstructed','ancient_ground_surface_reconstructed'])
 assert gate['source_raster']['sha256']==gate_source['source_raster']['sha256']==gate_info['source_raster_sha256']
 assert hashlib.sha256(get(gate['source_raster']['url'].removeprefix('./'))).hexdigest()==gate_info['source_raster_sha256']
 assert gate_source['calibration']['scale_bar']['length_m']==20 and gate_source['calibration']['geographic_crs'] is None
 assert gate_source['calibration']['ground_control_points_count']==0 and gate_source['calibration']['north_arrow']['external_reference_verified'] is False
 assert gate_source['diagnostics']['dimension_check']['table_used_for_scale_calibration'] is False
 assert gate_source['city_link']==gate_models['city_link']==gate['city_link']
 assert gate['city_link']['anchor_coordinates']==[112.6221536,34.72559] and gate['city_link']['anchor_crs']=='EPSG:4610'
 gate_previous=next(item for item in core_models['models'] if item['id']=='core-changhe')
 assert gate['city_link']['anchor_coordinates']==gate_previous['anchor_source_coordinates']
 assert gate['city_link']['working_axis_angle_deg']==gate_previous['orientation_angle_deg']
 assert gate['city_link']['p2_reference_dimensions_m']==gate_previous['dimensions_m']
 assert all(abs(a-b)<0.000001 for a,b in zip(gate['city_link']['anchor_local_m'],gate_previous['center_xy_m']))
 assert gate['city_link']['common_control_points_count']==0 and gate['city_link']['registration_verified'] is False
 assert gate['city_link']['city_overlay_allowed'] is False and gate['research_limits']['city_footprint_placed'] is False
 assert all(gate['city_link'][key] is None for key in ['translation_m','rotation_deg','city_geometry','global_accuracy_m','historical_height_m','historical_ground_elevation_m','roof_model'])
 assert set(gate['maps'])=={'local','city','diagnostics'}
 assert {item['id'] for item in gate['components']}=={item['id'] for item in gate_source['components']}=={item['id'] for item in gate_models['components']}
 assert sum(item['kind']=='passage' for item in gate['components'])==3
 assert sum(item['kind']=='que_base' and item['geometry_type']=='LineString' for item in gate['components'])==2
 assert gate_preserved['protected_unchanged'] is True
 assert len(gate_preserved['protected_files'])==gate_info['protected_files']
 assert all(info['files_sha256'][path]==digest for path,digest in gate_preserved['protected_files'].items())
 expected_updates={
  'index.html':('index-before-gate.html','gate-detail-home-entry'),
  'v3.0-dual.html':('v3.0-dual-before-gate.html','gate-detail-home-entry'),
  'prosperity.html':('prosperity-before-gate.html','gate-detail-entry'),
  'prosperity-core.html':('prosperity-core-before-gate.html','gate-detail-core-entry'),
 }
 updates=gate_preserved['intentional_html_updates']
 assert len(updates)==len(expected_updates) and {item['path'] for item in updates}==set(expected_updates)
 for item in updates:
  assert (item['archive_path'],item['entry_id'])==expected_updates[item['path']]
  archived=get(item['archive_path'])
  # H2 changes only the hero illustration and stores pre-approval HTML unchanged.
  # Replay P3's byte-exact append/remove proof against that archived H1 view.
  prior_page=('homepage/history/'+item['path'].replace('.html','-before-v9.html')) if item['path'] in ('index.html','v3.0-dual.html') else item['path']
  current=get(prior_page)
  assert hashlib.sha256(archived).hexdigest()==item['before_sha256']==info['files_sha256'][item['archive_path']]
  assert hashlib.sha256(current).hexdigest()==item['after_sha256']==info['files_sha256'][prior_page]
  pattern=rb'<p\b[^>]*\bid="'+re.escape(item['entry_id'].encode())+rb'"[^>]*>.*?</p>'
  restored,count=re.subn(pattern,b'',current,flags=re.DOTALL)
  assert count==1 and restored==archived, f'P3 changed more than its declared entry: {item["path"]}'
  if item['path']=='prosperity.html':
   assert item['before_sha256']==core_preserved['p1_entry_after_sha256']
 assert gate_info['atlas_pages']==3
 assert get('downloads/prosperity-gate-v3-atlas.pdf').startswith(b'%PDF-')
 assert get('downloads/prosperity-gate-v3-package.zip').startswith(b'PK')
 # P4.5.2: eight old source-road paths only, text contexts nongeographic.
 road_study=json.loads(get('prosperity-road-functions/data.json'))
 assert road_study['version']==info['prosperity_road_functions']['version']==release['prosperity_road_functions_version']=='prosperity-road-functions-p452'
 assert road_study['source_map_overlay']['source_map_sha256']==info['prosperity_road_functions']['source_map_sha256']==info['files_sha256']['prosperity/source-layout.svg']
 assert len(road_study['road_source_details'])==info['prosperity_road_functions']['road_feature_count']==8
 assert len(road_study['contexts'])==info['prosperity_road_functions']['documentary_context_count']==5
 assert len(road_study['nongeographic_function_groups'])==info['prosperity_road_functions']['function_groups']==5
 assert road_study['source_map_overlay']['new_historical_coordinates_added']==0
 assert road_study['source_map_overlay']['new_street_connections_added']==0
 assert road_study['source_map_overlay']['source_map_geometry_mutated'] is False
 assert road_study['data_lineage']['modern_river_used_as_ancient_river'] is False
 assert all(not x['route_measured'] for x in road_study['contexts'])
 assert all(not x['new_building_footprint'] for x in road_study['nongeographic_function_groups'])
 assert 'id="p452-next"' in get('prosperity-city-distribution.html').decode('utf-8')
 assert get('downloads/prosperity-road-functions-p452-atlas.pdf').startswith(b'%PDF-')
 assert get('downloads/prosperity-road-functions-p452-package.zip').startswith(b'PK')
 # P4.5.3: 3 source-graded text clusters, 17 qualitative edges; no new GIS, roads or roof dimensions.
 cluster_data=json.loads(get('prosperity-street-clusters/data.json'))
 assert cluster_data['version']==info['prosperity_street_clusters']['version']==release['prosperity_street_clusters_version']=='prosperity-street-clusters-p453'
 assert len(cluster_data['clusters'])==info['prosperity_street_clusters']['cluster_count']==3
 assert sum(e['grade']=='A' for c in cluster_data['clusters'] for e in c['edges'])==16
 assert sum(e['grade']=='C' for c in cluster_data['clusters'] for e in c['edges'])==1
 assert cluster_data['audit']['new_ancient_wgs84_points']==0
 assert cluster_data['audit']['existing_source_geometry_modified'] is False
 assert cluster_data['audit']['ancient_river_channel_constructed'] is False
 assert cluster_data['audit']['homepage_visual_changed'] is False
 assert all(not e['geographic_line_allowed'] for c in cluster_data['clusters'] for e in c['edges'])
 assert hashlib.sha256(get('prosperity-street-clusters/source-index-unchanged.svg')).hexdigest()==info['files_sha256']['prosperity-city-distribution/grounded-distribution.svg']
 assert 'id="p453-next"' in get('prosperity-road-functions.html').decode('utf-8')
 assert get('downloads/prosperity-street-clusters-p453-atlas.pdf').startswith(b'%PDF-')
 assert get('downloads/prosperity-street-clusters-p453-package.zip').startswith(b'PK')
 # P4.6 prioritizes historic waterways and the full main-street provenance.
 hydro=json.loads(get('prosperity-hydro-roads/data.json'))
 assert hydro['version']==info['prosperity_hydro_roads']['version']==release['prosperity_hydro_roads_version']=='prosperity-hydro-roads-anchor-p46'
 assert len(hydro['water_features'])==info['prosperity_hydro_roads']['water_feature_records']==34
 assert len(hydro['main_road_records'])==info['prosperity_hydro_roads']['road_source_records']==21
 assert hydro['coordinates_added']==info['prosperity_hydro_roads']['independent_ancient_common_controls_added']==0
 assert hydro['verified_new_ancient_common_ground_controls']==0
 assert hydro['historic_waterbody_polygons_added']==0
 assert hydro['historic_full_road_polylines_added']==0
 assert hydro['approved_artistic_panorama_changed'] is False
 assert len([x for x in hydro['water_features'] if x['position_tier']=='registered_modern_basemap_line'])==1
 assert len([x for x in hydro['main_road_records'] if x['position_tier']=='preserved_source_map_geometry'])==8
 assert len([x for x in hydro['main_road_records'] if x['id'].startswith('O')])==11
 assert hashlib.sha256(get('prosperity-hydro-roads/unaltered-source-layout.svg')).hexdigest()==info['files_sha256']['prosperity/source-layout.svg']
 assert 'id="p46-first"' in get('prosperity-street-clusters.html').decode('utf-8')
 assert get('downloads/prosperity-hydro-roads-p46-atlas.pdf').startswith(b'%PDF-')
 assert get('downloads/prosperity-hydro-roads-p46-package.zip').startswith(b'PK')
 source_readings=info['prosperity_anchors_p461']
 assert source_readings['version']==release['prosperity_anchors_p461_version']=='prosperity-anchors-p461'
 assert source_readings['source_commit']=='266d28afc3d290d592170aaffe3e6b61747640a0'
 source_manifest=json.loads(get(source_readings['manifest']))
 assert source_manifest['source_commit']==source_readings['source_commit']
 assert all(info['files_sha256'][path]==digest for path,digest in source_manifest['files_sha256'].items())
 assert {source_readings['page'],source_readings['bundle'],source_readings['manifest']} <= set(info['files_sha256'])
 assert info['files_sha256'][source_readings['bundle']]=='e84193d952d8a025bac2c580d8728f801f9e4b88528bfbe98f1c8480ac273f82'
 assert info['files_sha256'][source_readings['atlas']]=='99150d18d93011aeb7e1e5d38d78ac70a6e79e00e27ae65217cf4de03ccb1c38'
 network_study=info['prosperity_network_p462']
 assert network_study['version']==release['prosperity_network_p462_version']=='prosperity-network-p462'
 assert network_study['source_commit']=='576b6a6dbb3fe6d688f712a36f48a6a752e53d5f'
 network_manifest=json.loads(get(network_study['manifest']))
 assert network_manifest['source_commit']==network_study['source_commit']
 assert all(info['files_sha256'][path]==digest for path,digest in network_manifest['files_sha256'].items())
 assert {network_study[key] for key in ('page','bundle','atlas','manifest')} <= set(info['files_sha256'])
 assert get(source_readings['page']).count(b'id="p462-entry"')==1

 corridors=info['prosperity_corridors_p463']
 assert corridors['source_commit']=='92282909fcb4c06ff2369e84ab07da2fa016d4a0'
 assert corridors['version']==release['prosperity_corridors_p463_version']
 assert get(network_study['page']).count(b'id="p463-entry"')==1
 assert info['files_sha256'][network_study['bundle']]=='1f11c20b3b6417eb1818771dc58b4493c3e93d34ad40cfd8f86ae9147116f1eb'
 assert info['files_sha256'][network_study['atlas']]=='38ab79ab411a30f640783a1a304be5b84584f0f6519b05adabebce66146b6035'
 cm=json.loads(get(corridors['manifest']))
 assert cm['source_commit']==corridors['source_commit'] and all(info['files_sha256'][k]==v for k,v in cm['files_sha256'].items())
 assert {corridors[k] for k in ('page','bundle','atlas','manifest')} <= set(info['files_sha256'])

 field=info['prosperity_field_p464']
 assert field['source_commit']=='e31d9220f4c896819b256aca5d432734285a3635' and field['version'] in release['extensions']
 assert get(corridors['page']).count(b'id="p464-entry"')==1
 assert info['files_sha256'][corridors['bundle']]=='7230498ebddc8966b39d7295d8ab9861293e1a7acd558b25ba5dd4669ca97f94'
 assert {'gate.svg','hongchi.svg'}==set(field['plates'])
 assert json.loads(get(field['readings']))['ward']['gate_to_central_cross_m'] is None

 gates=info['prosperity_gates_p465']
 assert gates['source_commit']=='5daa6ea32079a77dd4cec5ae5c8d6e54121aabd7' and gates['version'] in release['extensions']
 assert info['files_sha256'][field['atlas']]=='fc0478c8e09522a6bb694d44e8c5bf39c7bc183a23eeb0c301ec87637d2f1bb3'
 assert get(field['page']).count(b'id="p465-entry"')==1
 assert set(gates['plates'])=={'field.svg','north.svg','moat.svg'}
 assert all(value is None for value in json.loads(get(gates['readings']))['open_endpoints'].values())

 south=info['prosperity_south_p466']
 assert south['source_commit']=='a5d9fa3ee0a1eccce7cbd2e53cebcb57e9983632' and south['version'] in release['extensions']
 assert info['files_sha256'][south['atlas']]=='90e8011316936430cd06a2cf5660d8c749936c89f758ca9058d2d40b29990589'
 assert get(gates['page']).count(b'id="p466-entry"')==1
 assert info['files_sha256'][gates['atlas']]=='6efc01a020e5be1497cd612b75d6710c7507a62b79045a39e8bf7fa82e0a8353'
 assert set(south['plates'])=={'roads.svg','ditch.svg','waters.svg'}
 sd=json.loads(get(south['readings']))
 assert sd['plan']['symbol_spacing_px']==39 and sd['excavation']['biyong']['flow_516_528'] is None
 assert sd['diversion']['section_read'] is False and sd['texts']['bank_landings']==[None,None]

 water=info['prosperity_water_p467']
 assert water['source_commit']=='e6d0aaec76b5d25ed347f377ce19d7361b47f9a2' and water['version']==release['prosperity_water_p467_version']
 assert info['files_sha256'][water['atlas']]=='68c994d5a558ee222134afd98cf15e095b6b4dce4c75d999e68c9789d4d0d404'
 assert water['version'] in release['extensions'] and water['layout_coordinates_only'] is True
 assert water['geographic_coordinates_added']==0 and water['atlas_pages']==5
 assert get(south['page']).count(b'id="p467-entry"')==1
 assert get(field['page']).count(b'id="p467-water-correction"')==1
 wd=json.loads(get(water['readings']))
 assert len(wd['plates'])==water['atlas_pages'] and wd['geographic_coordinates'] is None
 assert wd['new_metric_measurements']==0 and wd['new_516_528_bank_geometry'] is None
 assert len(wd['legacy_water_coverage'])==34
 assert sum(len(plate['segments']) for plate in wd['plates'])==water['segments']
 assert {water['page'],water['atlas'],*water['data_files']} <= set(info['files_sha256'])
 for plate in wd['plates']:
  tree=ET.fromstring(get('water-467/'+plate['id']+'.svg'))
  for group in tree.iter('{http://www.w3.org/2000/svg}g'):
   if group.get('class')=='water-segment':
    route=next(el for el in group if el.get('class')=='segment-route')
    assert ('marker-end' in route.attrib)==(group.get('data-relationship')=='flow')

 remainder=info['prosperity_water_p468']
 assert remainder['source_commit']==info['source_commit'] and remainder['version']==release['prosperity_water_p468_version']
 assert remainder['version'] in release['extensions'] and remainder['layout_coordinates_only'] is True
 assert remainder['geographic_coordinates_added']==0 and remainder['new_metric_measurements']==0
 assert get(water['page']).count(b'id="p468-entry"')==1
 rd=json.loads(get(remainder['readings']))
 assert len(rd['plates'])==remainder['atlas_pages']==5
 assert rd['geographic_coordinates'] is None and rd['new_516_528_bank_geometry'] is None
 assert len(rd['legacy_water_coverage'])==remainder['legacy_objects_reviewed']==17
 assert remainder['previously_unmapped_objects_reviewed']==12 and remainder['previously_grouped_objects_revisited']==5
 assert get(water['page']).count(b'id="p468-pool-correction"')==1
 assert rd['corrections'][0]['withdrawn_legacy_ids']==['W20','W21']
 assert len(rd['reported_measurements'])==remainder['reported_value_rows']
 assert all(item['new_measurement_by_project'] is False for item in rd['reported_measurements'])
 assert sum(len(plate['segments']) for plate in rd['plates'])==remainder['segments']
 assert {remainder['page'],remainder['atlas'],*remainder['data_files']} <= set(info['files_sha256'])
 for plate in rd['plates']:
  tree=ET.fromstring(get('water-468/'+plate['id']+'.svg'))
  for group in tree.iter('{http://www.w3.org/2000/svg}g'):
   if group.get('class')=='water-segment':
    route=next(el for el in group if el.get('class')=='segment-route')
    assert ('marker-end' in route.attrib)==(group.get('data-relationship')=='flow')

 backbone=info['prosperity_backbone_p469']
 assert backbone['source_commit']==info['source_commit'] and backbone['version']==release['prosperity_backbone_p469_version']
 assert backbone['version'] in release['extensions'] and backbone['atlas_pages']==2
 assert backbone['geographic_coordinates_added']==0 and backbone['new_metric_measurements']==0
 assert get(remainder['page']).count(b'id="p469-entry"')==1
 bd=json.loads(get(backbone['readings']))
 assert bd['counts']=={'source_features_06a':30,'source_road_features':8,'qian_outer_endpoint_pairs':6,'water_records':34,'current_relations':100,'relationship_plates':10,'place_context_links':9}
 assert bd['new_geographic_coordinates']==0 and bd['new_metric_measurements']==0 and bd['new_516_528_bank_geometry'] is None
 bf={frame['id']:frame for frame in bd['frames']}
 assert bf['frame-06a']['features']==prosperity_geo['features']
 assert bf['frame-06a']['source_crs']==prosperity_geo['crs'] and bf['frame-06a']['crs']=='EPSG:4610'
 assert bf['frame-06a']['modern_river_default_visible'] is False
 assert bf['frame-qian2018-zhu2024']['geographic_transform'] is None
 assert bf['frame-relations']['geographic_transform'] is None
 assert bf['frame-qian2018-zhu2024']['south_reading']==sd['plan']
 br={relation['ref']:relation for relation in bd['current_relations']}
 assert len(br)==100 and all(relation['geographic_coordinates'] is None for relation in br.values())
 assert all(not {'points','label_position','x','y'} & set(relation) for relation in br.values())
 assert br['P467/inner/I09']['legacy_water_ids']==['W17','W18','W19','W34']
 assert '若旱魃為害' in br['P467/inner/I09']['quote'] and '離畢滂潤' in br['P467/inner/I09']['quote']
 bw={record['id']:record for record in bd['current_water_ledger']}
 assert len(bw)==34 and bw['W02']['modern_only'] and not bw['W02']['current_refs']
 assert bw['W20']['current_refs']==['P468/palace-pools-audit/H01']
 assert bw['W21']['current_refs']==['P468/palace-pools-audit/H03','P468/palace-pools-audit/H04']
 assert all('P467/inner/I09' not in bw[wid]['current_refs'] for wid in ['W20','W21'])
 assert bw['W14']['current_refs']==[] and bw['W14']['context_plate_refs']==['P468/palace-water']
 assert bd['unknowns']['yongqiao_bank_landings']==[None,None]
 assert all(value is None for key,value in bd['unknowns'].items() if key!='yongqiao_bank_landings')
 assert all(link['semantics']=='context_link_only' and set(link['evidence_refs'])<=set(br) for link in bd['water_evidence_navigation'])
 assert {backbone['page'],backbone['atlas'],*backbone['data_files']}<=set(info['files_sha256'])

 # P4.7 reuses one existing source frame; relationship scenes never create map geometry.
 common=info['prosperity_city_common_p470']
 assert common['source_commit']==info['source_commit']
 assert common['version']==release['prosperity_city_common_p470_version']=='prosperity-city-common-p470'
 assert common['version'] in release['extensions']
 assert common['page']=='prosperity-city-common.html' and common['folder']=='common-470'
 assert common['readings']=='common-470/readings.json' and common['manifest']=='common-470/bundle-manifest.json'
 assert common['bundle']=='downloads/common-470.zip' and common['plates']==['city-common.svg']
 assert common['new_historical_coordinates']==common['new_metric_measurements']==common['new_historical_relationships']==common['new_geographic_footprints']==0
 assert common['new_geographic_transform'] is None
 cd=json.loads(get(common['readings']))
 expected_common_counts={'source_features':30,'features':25,'site_remains':24,'modern_features':1,
  'prior_backbone_features':22,'added_existing_features':3,'building_cards':4,'roads':8,
  'gate_points':10,'wall_groups':4,'partial_enclosure_parts':7,'water_records':34,
  'water_relations':100,'water_context_links':9,'urban_scenes':3,'urban_relations':17,
  'new_geographic_coordinates':0,'new_metric_measurements':0,'new_historical_edges':0,'new_geographic_footprints':0}
 assert cd['version']=='P4.7' and cd['counts']==common['counts']==expected_common_counts
 cf={feature['id']:feature for feature in cd['features']}
 original_features={feature['id']:feature for feature in prosperity_geo['features']}
 assert len(cf)==len(cd['features'])==25
 assert all(feature==original_features[identifier] for identifier,feature in cf.items())
 assert cd['source_frame']['crs']=='EPSG:4610' and cd['source_frame']['new_geographic_transform'] is None
 assert cd['source_frame']['shared_source_not_new_registration'] is True
 assert set(cd['source_frame']['added_existing_feature_ids'])=={'geo-taiji-hall-reference','geo-yongning-pagoda-reference','geo-yongning-temple-walls'}
 assert set(cf)==set(cd['source_frame']['prior_backbone_display_feature_ids'])|set(cd['source_frame']['added_existing_feature_ids'])
 assert len(cd['source_frame']['prior_backbone_display_feature_ids'])==22
 assert cd['modern_reference_default_visible'] is False and cd['modern_feature_id']=='geo-modern-luo-river'
 assert cf[cd['modern_feature_id']]['layer']=='modern_geographic_reference'
 original_distribution=json.loads(get('prosperity-city-distribution/data.json'))
 original_places={place['id']:place for place in original_distribution['anchored_buildings']}
 cp={place['id']:place for place in cd['places']}
 assert set(cp)=={'C01','C02','C03','C04'}
 assert all({key:value for key,value in place.items() if key!='reading_navigation'}==original_places[identifier] for identifier,place in cp.items())
 assert cp['C03']['entity_id'] is None and cp['C03']['reading_navigation']['scene_binding_feature_id'] is None
 assert cp['C03']['reading_navigation']['scene_bindings']==cp['C03']['reading_navigation']['urban_cluster_ids']==[]
 assert cp['C04']['reading_navigation']['selection_feature_ids']==['geo-yongning-pagoda-reference','geo-yongning-temple-walls']
 assert cp['C04']['reading_navigation']['scene_binding_feature_id']=='geo-yongning-temple-walls'
 assert cp['C04']['reading_navigation']['scene_bindings']==[item for item in cluster_data['spatial_index_references'] if item['feature_id']=='geo-yongning-temple-walls']
 assert cd['enclosure_context']==original_distribution['enclosure_context']
 assert len(cf['geo-yongning-temple-walls']['source_pdf_geometry']['coordinates'])==7
 assert cd['enclosure_context'][0]['closed_polygon_allowed'] is False
 assert cd['roads']==json.loads(get('network-462/roads.json'))['routes']
 assert cd['gates']==json.loads(get('network-462/network.json'))['gates']
 assert cd['jianchun_plan_audit']==json.loads(get('backbone-469/jianchun-plan-audit.json'))
 assert cd['jianchun_plan_audit']['read_status']['geographic_transform'] is None
 assert cd['jianchun_plan_audit']['read_status']['accepted_control_pairs']==[]
 for field in ('water_evidence_navigation','current_water_ledger','current_relations','corrected_current_I09','target_period','phase_rule'):
  assert cd[field]==bd[field],field
 assert cd['water_correction']==bd['correction'] and cd['water_relation_plates']==bd['relation_plates']
 cu=cd['urban']
 assert cu['clusters']==cluster_data['clusters'] and cu['scene_bindings']==cluster_data['spatial_index_references']
 assert cu['functions']==road_study['nongeographic_function_groups']
 assert cu['evidence_grades']==cluster_data['evidence_grades'] and cu['forbidden_inferences']==cluster_data['forbidden_inferences']
 assert cu['counts']==common['urban_counts']=={'scene_count':3,'object_count':20,'relation_count':17,
  'direct_relation_count':16,'interpretive_relation_count':1,'event_count':2,'function_group_count':5,
  'function_object_count':15,'reference_object_count':5,'source_binding_count':3,'source_record_count':12}
 assert cu['new_historical_coordinates']==cu['new_historical_relationships']==0
 assert all(node['feature_id'] is None for scene in cu['clusters'] if scene['id']=='K03' for node in scene['nodes'])
 assert all(edge['geographic_line_allowed'] is False for scene in cu['clusters'] for edge in scene['edges'])
 plan=json.loads(get('common-470/reuse-plan.json'))
 assert plan['expected_counts']==expected_common_counts and plan['modern_reference_default_visible'] is False
 assert len(plan['required_input_sha256'])==6 and len(plan['required_urban_input_sha256'])==5
 assert cd['source_inputs_sha256']==common['source_inputs_sha256']=={
  **plan['required_input_sha256'],**plan['required_urban_input_sha256'],
  'research/prosperity-v4/common-470/reuse-plan.json':hashlib.sha256(get('common-470/reuse-plan.json')).hexdigest()}
 manifest=json.loads(get(common['manifest']))
 assert manifest['version']==common['version'] and manifest['source_commit']==info['source_commit']
 assert manifest['source_inputs_sha256']==cd['source_inputs_sha256']
 assert all(info['files_sha256'][path]==digest for path,digest in manifest['files_sha256'].items())
 assert set(common['download_files'])=={'common-470/city-common.svg','common-470/readings.json',
  'common-470/places.csv','common-470/reuse-plan.json','common-470/bundle-manifest.json','downloads/common-470.zip'}
 assert {common['page'],*common['download_files']}<=set(info['files_sha256'])
 common_svg=ET.fromstring(get('common-470/city-common.svg'))
 assert common_svg.get('id')=='city-common-map'
 assert {node.get('data-feature-id') for node in common_svg.iter() if node.get('data-feature-id')}==set(cf)
 csv_rows=list(csv.DictReader(io.StringIO(get('common-470/places.csv').decode('utf-8-sig'))))
 assert len(csv_rows)==4 and {row['card_id'] for row in csv_rows}==set(cp)
 for row in csv_rows:
  place=cp[row['card_id']]
  assert row['feature_id']==place['feature_id'] and row['entity_id']==(place['entity_id'] or '')
  assert row['scene_binding_feature_id']==(place['reading_navigation']['scene_binding_feature_id'] or '')
  assert float(row['east_west_m'])==place['reported_footprint_m']['east_west']
  assert float(row['north_south_m'])==place['reported_footprint_m']['north_south']
 with zipfile.ZipFile(io.BytesIO(get(common['bundle']))) as archive:
  assert len(archive.namelist())==8
  assert set(archive.namelist())==set(manifest['files_sha256'])|{common['manifest'],'index.html'}
  assert archive.read(common['manifest'])==get(common['manifest'])
  for path,digest in manifest['files_sha256'].items():
   assert hashlib.sha256(archive.read(path)).hexdigest()==digest and archive.read(path)==get(path),path
 preservation=common['preservation']
 assert preservation==manifest['preservation'] and preservation['previous_page']==backbone['page']
 previous_html=get(preservation['previous_page'])
 entry=preservation['entry_html'].encode('utf-8')
 assert preservation['entry_id']=='p470-entry' and previous_html.count(b'id="p470-entry"')==previous_html.count(entry)==1
 assert hashlib.sha256(previous_html.replace(entry,b'')).hexdigest()==preservation['previous_page_sha256']
 assert all(info['files_sha256'][path]==digest for path,digest in preservation['protected_files_sha256'].items())

 # P4.7.1 keeps B4's raw records and P1's corrected display layer distinct.
 north_view=info['prosperity_city_north_p471']
 assert north_view['source_commit']==info['source_commit']
 assert north_view['version']==release['prosperity_city_north_p471_version']=='prosperity-city-north-p471'
 assert north_view['version'] in release['extensions']
 assert north_view['page']=='prosperity-city-north.html' and north_view['folder']=='north-471'
 assert north_view['readings']=='north-471/readings.json' and north_view['manifest']=='north-471/bundle-manifest.json'
 assert north_view['bundle']=='downloads/north-471.zip'
 assert set(north_view['plates'])=={'city-overview.svg','north-detail.svg'}
 assert north_view['new_historical_coordinates']==north_view['new_metric_measurements']==north_view['new_historical_relationships']==north_view['new_geographic_footprints']==0
 assert north_view['new_geographic_transform'] is None
 nd=json.loads(get(north_view['readings']))
 expected_north_counts={'source_features':30,'features':27,'site_remains':26,'modern_features':1,
  'prior_common_features':25,'added_existing_features':2,'north_entries':3,'evidence_records':16,
  'evidence_groups':3,'entities':16,'bound_entities':3,'unbound_entities':13,'source_binding_features':4,
  'constraints':21,'water_relations':5,'roads':3,'jinyong_wall_parts':5,'jinyong_wall_vertices':13,
  'corrected_quotations':1,'modern_annotations':2,'new_geographic_coordinates':0,
  'new_metric_measurements':0,'new_historical_relationships':0,'new_geographic_footprints':0}
 assert nd['version']=='P4.7.1' and nd['counts']==north_view['counts']==expected_north_counts
 assert nd['common']==cd
 nf={feature['id']:feature for feature in nd['features']}
 assert len(nf)==len(nd['features'])==27
 assert set(nf)==set(cf)|{'geo-jinyong-bing-wall','geo-jinyong-bing-reference'}
 assert all(feature==original_features[identifier] for identifier,feature in nf.items())
 assert nd['source_frame']['crs']=='EPSG:4610' and nd['source_frame']['new_geographic_transform'] is None
 assert nd['new_geographic_transform'] is None and nd['modern_reference_default_visible'] is False
 jinyong_wall=nf['geo-jinyong-bing-wall']['source_pdf_geometry']
 assert jinyong_wall['type']=='MultiLineString' and len(jinyong_wall['coordinates'])==5
 assert sum(len(part) for part in jinyong_wall['coordinates'])==13
 assert all(part[0]!=part[-1] for part in jinyong_wall['coordinates'])
 assert nf['geo-jinyong-bing-reference']['source_pdf_geometry']=={'type':'Point','coordinates':[285.45,259.35]}
 assert nf['geo-jinyong-bing-reference']['approximation']['status']=='representative_point_within_mapped_remains'
 assert nf['geo-jinyong-bing-reference']['approximation']['is_field_verified_gcp'] is False
 assert nd['original_evidence']==north['evidence']
 ne={row['id']:row for row in nd['evidence']}
 assert len(ne)==len(nd['evidence'])==16
 original_north={row['id']:row for row in north['evidence']}
 north_reviews={row['key']:row for row in prosperity_text['records'] if row['batch']=='B4'}
 assert nd['text_review_records']==north_reviews
 assert nd['source_records']=={row['id']:row for row in north['sources']}
 for identifier,row in ne.items():
  assert {key:value for key,value in row.items() if key!='reading_overlay'}==original_north[identifier],identifier
  overlay=row['reading_overlay'];review=north_reviews['B4:'+identifier]
  assert overlay['review_key']==review['key'] and row['geographic_coordinates'] is None
  assert overlay['new_historical_discovery'] is False
  if identifier=='NG15':
   manual=review['manual_context_review']
   assert overlay['quote']==manual['corrected_quote']=='瑤光寺北有承明門，有金墉城，即魏氏所築。'
   assert overlay['quote']!=row['quote'] and overlay['correction_applied'] is True
   assert overlay['legacy_quote_display_allowed_as_body'] is False
   notes=[{**note,'author':manual['editorial_note']['author']} for note in manual['source_contexts'] if note['layer']=='现代夹注']
   assert overlay['annotations']==notes and len(notes)==2
   assert all(note['quote'] not in overlay['quote'] for note in notes)
  else:
   assert overlay['quote']==row['quote'] and overlay['annotations']==[] and overlay['correction_applied'] is False
 expected_groups={'G01':['NG01','NG02','NG03','NG04','NG07','NG08','NG09'],
  'G02':['NG13','NG14','NG15','NG16'],'G03':['NG05','NG06','NG10','NG11','NG12']}
 assert {row['id']:row['evidence_ids'] for row in nd['evidence_groups']}==expected_groups
 assert sum(len(row['constraints']) for row in nd['evidence'])==21
 assert nd['constraint_basis_counts']=={'direct':14,'editorial_supplement':1,'qualitative_text':1,
  'paragraph_context':2,'direct_section_context':1,'explicit_direction_ambiguous_referent':1,'narrative_context':1}
 original_entities={row['id']:row for row in baseline_entities}
 bindings=nd['entity_bindings']
 assert len(bindings)==16 and {row['entity_id'] for row in bindings}=={key for row in north['evidence'] for key in row['entities']}
 assert {row['entity_id'] for row in bindings if row['feature_ids']}=={'ic_jinyong','gate_daxia','gate_guangmo'}
 assert sum(len(row['feature_ids']) for row in bindings)==4
 assert sum(not row['feature_ids'] for row in bindings)==13
 for binding in bindings:
  assert binding['name']==original_entities[binding['entity_id']]['name']
  assert binding['temporal_state']==original_entities[binding['entity_id']].get('temporal_state')
  assert binding['geographic_coordinates'] is None
  if not binding['feature_ids']:assert binding['entry_id'] is None and binding['binding_scope'] is None
  else:assert all(nf[key]['entity_id']==binding['entity_id'] for key in binding['feature_ids'])
 assert nd['road_role_bindings']==[] and nd['water_navigation_semantics']=='context_link_only'
 assert {row['ref'] for row in nd['water_relations']}=={'P467/outer/O02','P467/outer/O03','P467/outer/O04','P467/outer/O05','P467/inner/I01'}
 assert all(row==br[row['ref']] and row['geographic_coordinates'] is None and row['annual_flow_516_528_confirmed'] is False for row in nd['water_relations'])
 original_roads={row['code']:row for row in json.loads(get('network-462/roads.json'))['routes']}
 assert {row['code'] for row in nd['roads']}=={'Lz-2','Lz-4','Lh-4'}
 assert all(row==original_roads[row['code']] for row in nd['roads'])
 north_plan=json.loads(get('north-471/reuse-plan.json'))
 assert north_plan['expected_counts']==expected_north_counts and nd['display_frames']==north_plan['display_frames']
 assert nd['display_frames']['north']['native_bounds']==[270,230,390,280]
 assert all(frame['native_units']=='PDF point' and frame['semantics']=='display_crop_only' for frame in nd['display_frames'].values())
 assert len(nd['source_inputs_sha256'])==15
 assert nd['source_inputs_sha256']==north_view['source_inputs_sha256']=={
  **north_plan['required_input_sha256'],
  'research/prosperity-v4/north-471/reuse-plan.json':hashlib.sha256(get('north-471/reuse-plan.json')).hexdigest()}
 assert all(nd['source_inputs_sha256'][path]==digest for path,digest in cd['source_inputs_sha256'].items())
 north_downloads={'north-471/city-overview.svg','north-471/north-detail.svg','north-471/readings.json',
  'north-471/evidence.csv','north-471/reuse-plan.json','north-471/bundle-manifest.json','downloads/north-471.zip'}
 north_assets=(north_downloads-{'north-471/bundle-manifest.json','downloads/north-471.zip'})|{'north-471/study.css','north-471/north-ui.js'}
 assert set(north_view['download_files'])==north_downloads
 assert {north_view['page'],*north_downloads,*north_assets}<=set(info['files_sha256'])
 for filename,identifier,native in [('city-overview.svg','north-overview-map','north-overview-native'),('north-detail.svg','north-detail-map','north-detail-native')]:
  drawing=ET.fromstring(get('north-471/'+filename))
  assert drawing.get('id')==identifier
  marks=[node for node in drawing.iter() if node.get('data-feature-id')]
  assert len(marks)==27 and {node.get('data-feature-id') for node in marks}==set(nf)
  assert len([node for node in drawing.iter() if node.get('id')==native])==1
  geometry=[node for node in drawing.iter() if node.get('data-source-feature-id')]
  assert {node.get('data-source-feature-id') for node in geometry}==set(nf)
  for key,feature in nf.items():
   nodes=[node for node in geometry if node.get('data-source-feature-id')==key]
   source=feature['source_pdf_geometry']
   if source['type']=='Point':
    assert len(nodes)==1 and nodes[0].tag=='{http://www.w3.org/2000/svg}circle'
    assert [float(nodes[0].get('cx')),float(nodes[0].get('cy'))]==source['coordinates']
   else:
    parts=[source['coordinates']] if source['type']=='LineString' else source['coordinates']
    assert len(nodes)==len(parts) and len({node.get('data-part') for node in nodes})==len(parts)
    assert [node.get('data-part') for node in nodes]==[str(number) for number in range(1,len(parts)+1)]
    for node,part in zip(nodes,parts):
     assert node.tag=='{http://www.w3.org/2000/svg}path' and node.get('data-part') is not None
     path=node.get('d','');assert set(re.findall('[A-DF-Za-df-z]',path))<={'M','L'}
     pairs=re.findall(r'([-+]?(?:\d*\.\d+|\d+\.?\d*)(?:[eE][-+]?\d+)?)[,\s]+([-+]?(?:\d*\.\d+|\d+\.?\d*)(?:[eE][-+]?\d+)?)',path)
     assert [[float(x),float(y)] for x,y in pairs]==part,(filename,key)
 north_csv=list(csv.DictReader(io.StringIO(get('north-471/evidence.csv').decode('utf-8-sig'))))
 assert len(north_csv)==16 and {row['evidence_id'] for row in north_csv}==set(ne)
 for row in north_csv:
  original=ne[row['evidence_id']]
  assert row['display_quote']==original['reading_overlay']['quote'] and row['legacy_quote']==original['quote']
  assert json.loads(row['annotations'])==original['reading_overlay']['annotations']
  assert row['limit']==original['limit'] and row['temporal_note']==(original['temporal_note'] or '')
  assert row['geographic_coordinates']==''
 north_manifest=json.loads(get(north_view['manifest']))
 assert north_manifest['version']==north_view['version'] and north_manifest['source_commit']==info['source_commit']
 assert north_manifest['source_inputs_sha256']==nd['source_inputs_sha256']
 assert set(north_manifest['files_sha256'])==north_assets
 assert all(info['files_sha256'][path]==digest for path,digest in north_manifest['files_sha256'].items())
 with zipfile.ZipFile(io.BytesIO(get(north_view['bundle']))) as archive:
  assert len(archive.namelist())==9 and set(archive.namelist())==north_assets|{north_view['manifest'],'index.html'}
  assert archive.read(north_view['manifest'])==get(north_view['manifest'])
  for path,digest in north_manifest['files_sha256'].items():
   assert hashlib.sha256(archive.read(path)).hexdigest()==digest and archive.read(path)==get(path),path
 north_preservation=north_view['preservation']
 assert north_preservation==north_manifest['preservation'] and north_preservation['previous_page']==common['page']
 previous_html=get(north_preservation['previous_page']);entry=north_preservation['entry_html'].encode('utf-8')
 assert north_preservation['entry_id']=='p471-entry' and previous_html.count(b'id="p471-entry"')==previous_html.count(entry)==1
 assert hashlib.sha256(previous_html.replace(entry,b'')).hexdigest()==north_preservation['previous_page_sha256']
 protected=north_preservation['protected_files_sha256']
 assert set(common['download_files'])|{'common-470/study.css','common-470/common-ui.js'}<=set(protected)
 assert set(common['preservation']['protected_files_sha256'])<=set(protected) and backbone['page'] in protected
 assert all(info['files_sha256'][path]==digest for path,digest in protected.items())

 report={'base_url':base,'commit':info['source_commit'],'status':'passed','checked_files':len(results),'homepage_yongning_v15':current_homepage_report,'build_control_not_published':excluded,'network_counts':net['metrics'],'chronology_counts':chrono['metrics'],'terrain_counts':info['terrain_counts'],'dual_counts':info['dual_counts'],'north_b4':info['north_b4'],'historical_grid_points':26,'files':results,'checked_at':time.strftime('%Y-%m-%dT%H:%M:%SZ',time.gmtime())}
 report['http_retries']=fetcher.retries
 report['west_roads_b5']=info['west_roads_b5'];report['historical_datum_b5']=info['historical_datum_b5']
 report['southeast_b6']=info['southeast_b6'];report['ground_review_b6']=ground['review_counts']
 report['luonan_b7']=info['luonan_b7'];report['source_continuity_b7']=continuity['review_counts']
 report['city_review_b8']=info['city_review_b8'];report['city_audit_counts']=ledger['counts'];report['source_access_b8']=access['review_counts']
 report['homepage']=info['homepage']
 report['prosperity']=info['prosperity']
 report['prosperity_core']=info['prosperity_core']
 report['prosperity_gate']=gate_info
 report['prosperity_road_functions']=info['prosperity_road_functions']
 report['prosperity_street_clusters']=info['prosperity_street_clusters']
 report['prosperity_hydro_roads']=info['prosperity_hydro_roads']
 report['prosperity_anchors_p461']=source_readings
 report['prosperity_network_p462']=network_study
 report['prosperity_south_p466']=south
 report['prosperity_water_p467']=water
 report['prosperity_water_p468']=remainder
 report['prosperity_backbone_p469']=backbone
 report['prosperity_city_common_p470']=common
 report['prosperity_city_north_p471']=north_view
 from verify_city_west_p472 import verify as verify_city_west
 report['prosperity_city_west_p472']=verify_city_west(info,get)
 from verify_city_atlas_r4 import verify as verify_atlas
 report['prosperity_city_atlas_r4']=verify_atlas(info,get)
 from verify_city_panorama_r5 import verify as verify_panorama
 report['prosperity_city_panorama_r5']=verify_panorama(info,get)
 from verify_road_atlas_r6 import verify as verify_roads
 report['road_locations']=verify_roads(info,get)
 from verify_all_road_atlas_r62 import verify as verify_all_roads
 report['all_road_locations']=verify_all_roads(info,get)
 from city_nodes_r7_verify import verify as verify_city_nodes
 report['city_nodes_r7']=verify_city_nodes(info,get)
 from panorama_v13_verify import verify as verify_candidate_panorama
 report['panorama_review_v13']=verify_candidate_panorama(info,get)
 from city_spatial_r9_verify import verify as verify_spatial_r9
 report['city_spatial_r9']=verify_spatial_r9(info,get)
 from panorama_v13_r2_verify import verify as verify_revised_panorama
 report['panorama_review_v13_r2']=verify_revised_panorama(info,get)
 from city_layout_r10_verify import verify as verify_city_layout_r10
 report['city_layout_r10']=verify_city_layout_r10(info,get)
 from city_plan_r11_verify import verify as verify_city_plan_r11
 report['city_plan_r11']=verify_city_plan_r11(info,get)
 from panorama_v14_verify import verify as verify_panorama_v14
 report['panorama_review_v14']=verify_panorama_v14(info,get)
 report['core_r17']=current_core_r17_report
 report['homepage_plan_r18']=current_homepage_plan_r18_report
 report['city_massing_r19']=current_city_massing_r19_report
 report['city_panorama_r20']=current_city_panorama_r20_report
 report['roads_water_r21']=current_roads_water_r21_report
 report['core_spatial_r29']=core_audit_report
 report['high_view_r30']=high_view_report
 report['outer_r31']=outer_report
 report['landscape_r32']=landscape_report
 report['river_r40']=river40_report
 report['explore_r44']=explore_report
 report['qinglan_r431']=qinglan_report
 report['temples_r41']=temples41_report
 report['luo_home']=luo_report
 report['crossings_r39']=crossings39_report
 report['route_r38']=route38_report
 report['pages_cleanup']=cleanup_report
 report['panorama_r37']=panorama37_report
 report['gates_r364']=gates_report
 report['places_r363']=places_report
 report['axis_r36']=axis_report
 report['light_r356']=light_report
 report['seasons_r354']=seasons_report
 report['quarters_r353']=quarters_report
 report['study_r35']=study_report
 report['bird_r34']=bird_report
 report['plan_r339']=formal_report
 report['plan_r338']=district_plan_report
 report['plan_r33']=inner_plan_report
 report['homepage_r28']=current_layout
 if current_r27_report: report['homepage_r27']=current_r27_report
 if current_r26_report: report['roads_water_r26']=current_r26_report
 if current_r25_report: report['roads_water_r25']=current_r25_report
 report['roads_water_r24']=current_r24_report
 report['roads_water_r23']=current_r23_report
 report['roads_water_r22']=current_r22_report
 report['prosperity_gates_p465']=gates
 report['prosperity_field_p464']=field
 report['prosperity_corridors_p463']=corridors
 print(f'LIVE PASS: {len(results)} public assets verified, including B1-B8, H1 and prosperity P1-P3; HTTP retries: {len(fetcher.retries)}')
except Exception as e:
 report={'base_url':base,'status':'failed','error':str(e),'files':results,'http_retries':fetcher.retries};raise
finally:
 target=Path(args.output);target.parent.mkdir(parents=True,exist_ok=True);target.write_text(json.dumps(report,ensure_ascii=False,indent=2))
