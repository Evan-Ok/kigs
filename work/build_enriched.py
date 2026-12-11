from merge_buildings import *
import re, shutil

REFERENCE_YEAR=2026
NAME='buildings-enriched__spb-center'
VERSION='1.0.0'
ANALYSIS=json.loads((ROOT/'work/merge_match_analysis.json').read_text(encoding='utf-8'))
old,current,rows,og,ag,aw,repairs=load()
assert sha(OSM_PATH)==ANALYSIS['input_sha256']['osm'] and sha(AGE_PATH)==ANALYSIS['input_sha256']['ages']
protected_paths=sorted(set(BASE.glob('current/*.geojson'))|set(BASE.glob('layers/*.geojson'))|{OSM_PATH,AGE_PATH})
protected={str(p.relative_to(ROOT)):sha(p) for p in protected_paths}
archive=BASE/'originals/ingest-0005/buildingAges.gpkg'
assert not archive.exists(), 'Refusing to overwrite archive'
archive.parent.mkdir(parents=True,exist_ok=True)
with archive.open('xb') as f: f.write(AGE_PATH.read_bytes())
assert sha(archive)==sha(AGE_PATH)

pairs=ANALYSIS['accepted_pairs']
by_o={p['osm_index']:p for p in pairs}; by_a={p['age_index']:p for p in pairs}
assert len(by_o)==len(by_a)==len(pairs)
osm_fields=list(old[0]['properties']); age_fields=[k for k in rows[0] if k!='geom']
base_fields=list(current[0]['properties'])
age_best=defaultdict(list)
for candidates in ANALYSIS['candidates_by_osm'].values():
    for p in candidates: age_best[p['age_index']].append(p)
for candidates in age_best.values(): candidates.sort(key=lambda p:p['iou'],reverse=True)
split_by_age={g['age_index']:g for g in ANALYSIS['split_group_candidates']}
split_osm={p['osm_index'] for g in split_by_age.values() for p in g['members']}
counts=Counter(); output=[]; lineage=[]; conflicts=[]

def nonempty(x): return x if isinstance(x,str) and x.strip() else None
def positive_int(x):
    if isinstance(x,(int,float)) and not isinstance(x,bool) and math.isfinite(x) and x>0 and x==int(x): return int(x)
    return None

def build(oi,aj,pair):
    original=old[oi]['properties'] if oi is not None else None
    age=rows[aj] if aj is not None else None
    props=dict(current[oi]['properties']) if oi is not None else {k:None for k in base_fields}
    props['building_id']=current[oi]['properties']['building_id'] if oi is not None else f"ages-{age['fid']}"
    props['record_role']='base_osm' if oi is not None else 'ages_unmatched_review'
    props['record_origin']='osm+ages' if original is not None and age is not None else 'osm' if original is not None else 'ages'
    props['match_confidence']=pair['confidence'] if pair else 'unmatched'
    props['match_method']=pair['method'] if pair else None
    props['match_iou']=pair['iou'] if pair else None
    props['match_osm_coverage']=pair['osm_coverage'] if pair else None
    props['match_ages_coverage']=pair['age_coverage'] if pair else None
    props['ages_fid']=age['fid'] if age else None
    review=[]
    if oi is None:
        review.append('unresolved_geometry_match_do_not_count_as_extra_building')
        counts['ages_review_records']+=1
    elif oi not in by_o and ANALYSIS['candidates_by_osm'].get(str(oi)):
        review.append('unresolved_ages_candidates')
    if (oi is not None and oi in split_osm) or (aj is not None and aj in split_by_age):
        review.append('possible_one_ages_to_multiple_osm_parts')
    if pair and pair['confidence']=='medium': review.append('medium_confidence_match')

    # Positive apartment-building evidence can correct false; null never means non-residential.
    living=original.get('is_living') if original else None
    apt=age.get('isApartmentBuilding') if age else None
    props['isApartmentBuilding']=int(apt) if apt is not None and apt==int(apt) else apt
    props['is_living_conflict']=living is False and apt==1
    if apt==1:
        props['is_living']=True
        props['is_living_source']='osm_confirmed_by_ages' if living is True else 'ages_positive_apartment_evidence'
        if living is False:
            counts['is_living_corrected_false_to_true']+=1; review.append('residential_sources_disagree')
    else:
        props['is_living']=living
        props['is_living_source']='osm' if living is not None else None

    of=positive_int(original.get('building:levels')) if original else None
    af=positive_int(age.get('r_floors')) if age else None
    props['levels_conflict']=bool(of is not None and af is not None and of!=af)
    if of is not None:
        props['building:levels']=of
        props['levels_source']='osm' if af!=of else 'osm_confirmed_by_ages'
    elif af is not None:
        props['building:levels']=af; props['levels_source']='ages'
        if original: counts['osm_levels_gaps_filled']+=1
    else:
        props['building:levels']=None; props['levels_source']=None
    if props['levels_conflict']:
        counts['levels_conflicts']+=1; review.append('floor_counts_disagree_osm_value_retained')
    if original and original.get('building:levels')==0:
        review.append('original_osm_zero_floors_preserved_in_raw_fields')

    props['livingQuarters']=age.get('livingQuarters') if age else None
    props['livingQuarters_source']='ages' if props['livingQuarters'] is not None else None
    # This field counts reported residential premises, not inhabitants; no population inference.
    year=positive_int(age.get('r_year_int')) if age else None
    year_text=nonempty(age.get('r_years_str')) if age else None
    numeric_source='ages.r_year_int' if year is not None else None
    if year is None and year_text and re.fullmatch(r'\s*(1\d{3}|20\d{2})\s*',year_text):
        year=int(year_text); numeric_source='ages.r_years_str_single_year'
        counts['years_filled_from_single_year_text']+=1
    if year is not None and not 1000<=year<=REFERENCE_YEAR:
        review.append('year_outside_expected_range'); year=None; numeric_source=None
    props['construction_year']=year
    props['construction_year_source']=numeric_source
    props['construction_year_text']=year_text
    if year_text and re.fullmatch(r'\s*\d{4}\s*',year_text):
        year_status='single_year_text' if year==int(year_text) else 'year_sources_disagree'
        if year_status=='year_sources_disagree': review.append('year_sources_disagree')
    elif year_text:
        year_status='multiple_dates_or_text_requires_interpretation'; review.append('multiple_dates_or_year_text')
    elif year is not None: year_status='numeric_year_only'
    else: year_status='missing'
    props['construction_year_status']=year_status
    props['age_reference_year']=REFERENCE_YEAR
    props['age_years_estimate']=REFERENCE_YEAR-year if year is not None else None
    props['age_estimate_basis']='reference_year_minus_source_numeric_year_unverified' if year is not None else None
    props['name']=nonempty(age.get('r_name')) if age else None
    props['full_address']=nonempty(age.get('r_adress')) if age else None
    props['architect']=nonempty(age.get('r_architect')) if age else None
    props['architectural_style']=nonempty(age.get('r_style')) if age else None
    props['history_source_url']=(nonempty(age.get('r_cw_url')) or nonempty(age.get('r_url'))) if age else None
    # Keep every original scalar attribute, including conflicting and empty values.
    for k in osm_fields: props['osm__'+k]=original[k] if original else None
    for k in age_fields: props['ages__'+k]=age[k] if age else None
    geometry=old[oi]['geometry'] if oi is not None else mapping(aw[aj])
    gg=shape(geometry)
    if gg.geom_type=='Polygon': geometry=mapping(MultiPolygon([gg])); gg=shape(geometry)
    props['geometry_valid']=bool(gg.is_valid)
    props['geometry_issue']=None if gg.is_valid else is_valid_reason(gg)
    if not gg.is_valid: review.append('invalid_geometry_preserved')
    props['needs_review']=bool(review)
    props['review_reasons']=';'.join(review) if review else None
    if props['is_living_conflict'] or props['levels_conflict']:
        conflicts.append({'building_id':props['building_id'],'ages_fid':props['ages_fid'],'is_living_osm':living,'isApartmentBuilding_ages':apt,'is_living_final':props['is_living'],'levels_osm':of,'levels_ages':af,'levels_final':props['building:levels'],'match_confidence':props['match_confidence']})
    lineage.append({'building_id':props['building_id'],'record_role':props['record_role'],'osm_index':oi,'ages_index':aj,'ages_fid':props['ages_fid'],'match_confidence':props['match_confidence'],'match_iou':props['match_iou']})
    return {'type':'Feature','properties':props,'geometry':geometry}

for i in range(len(old)):
    p=by_o.get(i); output.append(build(i,p['age_index'] if p else None,p))
for j in range(len(rows)):
    if j not in by_a: output.append(build(None,j,None))

# Meaningful completeness checks: every source record and every raw value must survive exactly once.
assert len(output)==len(old)+len(rows)-len(pairs)
assert len({f['properties']['building_id'] for f in output})==len(output)
assert sorted(l['osm_index'] for l in lineage if l['osm_index'] is not None)==list(range(len(old)))
assert sorted(l['ages_index'] for l in lineage if l['ages_index'] is not None)==list(range(len(rows)))
assert len({tuple(f['properties'].keys()) for f in output})==1, 'Schema must be consistent'
to_age=Transformer.from_crs(4326,3857,always_xy=True).transform
roundtrip_max=0
for f,l in zip(output,lineage):
    p=f['properties']; i,j=l['osm_index'],l['ages_index']
    if i is not None:
        assert f['geometry']==old[i]['geometry']
        assert all(p['osm__'+k]==v for k,v in old[i]['properties'].items())
        for key in base_fields:
            if key not in ('is_living','building:levels'): assert p[key]==current[i]['properties'][key]
        if old[i]['properties']['is_living'] is True: assert p['is_living'] is True
        if positive_int(old[i]['properties']['building:levels']) is not None:
            assert p['building:levels']==old[i]['properties']['building:levels']
    if j is not None:
        assert all(p['ages__'+k]==rows[j][k] for k in age_fields)
    if i is None:
        projected=transform(to_age,shape(f['geometry']))
        blob=rows[j]['geom']; offset=8+{0:0,1:32,2:48,3:48,4:64}[(blob[3]>>1)&7]
        native=force_2d(from_wkb(blob[offset:]))
        # Coordinate-preserving round trip (rather than topology-dependent equality).
        from shapely import get_coordinates
        a=get_coordinates(projected); b=get_coordinates(native)
        assert a.shape==b.shape
        err=float(((a-b)**2).sum(axis=1).max()**.5) if len(a) else 0
        roundtrip_max=max(roundtrip_max,err); assert err<.001

def known_count(features,key): return sum(f['properties'].get(key) is not None for f in features)
completeness={}
for key,osm_key,age_key in [('is_living','is_living',None),('building:levels','building:levels','r_floors'),('construction_year',None,'r_year_int'),('livingQuarters',None,'livingQuarters'),('construction_year_text',None,'r_years_str')]:
    if key=='building:levels':
        oc=sum(positive_int(f['properties'].get(osm_key)) is not None for f in old)
        ac=sum(positive_int(r.get(age_key)) is not None for r in rows)
    else:
        oc=sum(f['properties'].get(osm_key) is not None for f in old) if osm_key else 0
        ac=sum((nonempty(r.get(age_key)) is not None if key=='construction_year_text' else r.get(age_key) is not None) for r in rows) if age_key else 0
    nc=sum((nonempty(f['properties'].get(key)) is not None if key=='construction_year_text' else f['properties'].get(key) is not None) for f in output)
    completeness[key]={'osm_known':oc,'ages_known':ac,'merged_known':nc}
    assert nc>=max(oc,ac), (key,oc,ac,nc)
assert math.isclose(sum(r['livingQuarters'] or 0 for r in rows),sum(f['properties']['livingQuarters'] or 0 for f in output),abs_tol=1e-9)

payload=('{'+'\n"type":"FeatureCollection",\n"name":'+json.dumps(NAME+'__v'+VERSION)+',\n"crs":{"type":"name","properties":{"name":"urn:ogc:def:crs:OGC:1.3:CRS84"}},\n"features":[\n'+',\n'.join(json.dumps(f,ensure_ascii=False,separators=(',',':'),allow_nan=False) for f in output)+'\n]\n}\n').encode('utf-8')
version=BASE/f'layers/{NAME}__v{VERSION}.geojson'; current_path=BASE/f'current/{NAME}.geojson'
for dest in (version,current_path):
    with dest.open('xb') as f: f.write(payload)
for dest in (version,current_path):
    reread=json.loads(dest.read_bytes()); assert len(reread['features'])==len(output)
    assert reread==json.loads(payload)
assert sha(version)==sha(current_path)
for p,digest in protected.items(): assert sha(ROOT/p)==digest, 'Protected input changed: '+p

report={'date':'2026-12-01','version':VERSION,'reference_year':REFERENCE_YEAR,'current_path':current_path.relative_to(BASE).as_posix(),'version_path':version.relative_to(BASE).as_posix(),'sha256':sha(version),'file_bytes':len(payload),'input_hashes':ANALYSIS['input_sha256'],'protected_existing_file_hashes':protected,'all_existing_files_unchanged':True,'age_original_left_in_inputs':True,'age_archive_path':archive.relative_to(BASE).as_posix(),'counts':{'output_records':len(output),'osm_original_records_preserved':len(old),'ages_original_records_preserved_once':len(rows),'one_to_one_matches':len(pairs),'match_confidence':dict(Counter(p['confidence'] for p in pairs)),'ages_unmatched_review_records':len(rows)-len(pairs),'source_record_total_accounted_for':len(old)+len(rows),'invalid_output_geometries_retained':sum(not f['properties']['geometry_valid'] for f in output),'year_text_interpretation':dict(Counter(f['properties']['construction_year_status'] for f in output)),'osm_records_with_year':sum(f['properties']['record_role']=='base_osm' and f['properties']['construction_year'] is not None for f in output),**counts},'completeness':completeness,'canonical_livingQuarters_total_equals_source':True,'maximum_age_geometry_roundtrip_error_metres':roundtrip_max,'geometry_matching_repairs':repairs,'split_group_candidates':ANALYSIS['split_group_candidates'],'acceptance_rules':{'high':'mutual best IoU>=0.75, both coverages>=0.8, both second-choice IoU margins>=0.15','medium_a':'mutual best IoU>=0.65, both coverages>=0.75, both margins>=0.15, centroid distance<=5m, Hausdorff distance<=7m','medium_b':'mutual best IoU>=0.55, both coverages>=0.65, both margins>=0.2, centroid distance<=5m, Hausdorff distance<=3m','metric_crs':'EPSG:32636','addresses_used_for_matching':False},'lineage':lineage,'conflicts':conflicts,'limitations':['One-to-many and ambiguous matches are not forced; unsafely matched Ages records are included separately as ages_unmatched_review.','Entire output is not a deduplicated building census; do not sum overlapping base and review records.','Count completeness is compared in absolute known values; percentages may differ because record universe expanded.','Age is a 2026 minus source numerical year estimate; multiple dates and rebuild dates require interpretation.','livingQuarters means unverified reported residential premises, not inhabitants.','Conflicting positive floor counts retain OSM values; all original values are preserved in prefixed fields.','Original OSM geometry unchanged; invalid geometries retained and flagged. Matching repairs were performed in memory only.','Source field prefixes preserve every input attribute; no external source verification performed.']}
with (BASE/'reports/buildings-enriched-v1.0.0.json').open('x',encoding='utf-8') as f: json.dump(report,f,ensure_ascii=False,indent=2); f.write('\n')
with (BASE/'reports/buildings-enriched-matches.csv').open('x',encoding='utf-8-sig',newline='') as f:
    fields=['building_id','record_role','osm_index','ages_index','ages_fid','match_confidence','match_iou']; w=csv.DictWriter(f,fieldnames=fields); w.writeheader(); w.writerows(lineage)
with (BASE/'reports/buildings-enriched-conflicts.csv').open('x',encoding='utf-8-sig',newline='') as f:
    fields=['building_id','ages_fid','is_living_osm','isApartmentBuilding_ages','is_living_final','levels_osm','levels_ages','levels_final','match_confidence']; w=csv.DictWriter(f,fieldnames=fields); w.writeheader(); w.writerows(conflicts)
with (BASE/'reports/buildings-enriched-review-candidates.csv').open('x',encoding='utf-8-sig',newline='') as f:
    fields=['osm_building_id','ages_fid','iou','osm_coverage','age_coverage','centroid_distance_m']; w=csv.DictWriter(f,fieldnames=fields); w.writeheader()
    for oi,ps in ANALYSIS['candidates_by_osm'].items():
        for p in ps:
            if int(oi) in by_o and p['age_index']==by_o[int(oi)]['age_index']: continue
            w.writerow({'osm_building_id':current[int(oi)]['properties']['building_id'],'ages_fid':rows[p['age_index']]['fid'],**{k:p[k] for k in fields if k in p}})
print(json.dumps({k:v for k,v in report.items() if k in ['sha256','file_bytes','counts','completeness','maximum_age_geometry_roundtrip_error_metres','all_existing_files_unchanged']},ensure_ascii=True,indent=2),flush=True)
