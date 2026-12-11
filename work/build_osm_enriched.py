from merge_buildings import *
import re

NAME='buildings-enriched__spb-center'; VERSION='1.0.0'; REFERENCE_YEAR=2026
analysis=json.loads((ROOT/'work/merge_match_analysis.json').read_text(encoding='utf-8'))
old,current,rows,og,ag,aw,repairs=load()
assert sha(OSM_PATH)==analysis['input_sha256']['osm'] and sha(AGE_PATH)==analysis['input_sha256']['ages']
protected_paths=sorted(set(BASE.glob('current/*.geojson'))|set(BASE.glob('layers/*.geojson'))|{OSM_PATH,AGE_PATH})
protected={str(p.relative_to(ROOT)):sha(p) for p in protected_paths}
archive=BASE/'originals/ingest-0005/buildingAges.gpkg'
assert sha(archive)==sha(AGE_PATH)
accepted={p['osm_index']:p for p in analysis['accepted_pairs']}
osm_fields=list(old[0]['properties']); age_fields=[k for k in rows[0] if k!='geom']
def positive(x):
    return float(x) if isinstance(x,(int,float)) and not isinstance(x,bool) and math.isfinite(x) and x>0 else None
def text(x): return x.strip() if isinstance(x,str) and x.strip() else None
def year_of(r):
    y=positive(r.get('r_year_int'))
    if y is not None and y==int(y) and 1000<=y<=REFERENCE_YEAR: return int(y)
    t=text(r.get('r_years_str'))
    return int(t) if t and re.fullmatch(r'(1\d{3}|20\d{2})',t) and int(t)<=REFERENCE_YEAR else None
def join_text(vals):
    result=list(dict.fromkeys(v for v in (text(x) for x in vals) if v))
    return ' | '.join(result) if result else None

# Partition each OSM footprint into disjoint donor-covered pieces. A source footprint
# with the strongest accepted association / IoU takes precedence in overlapping areas.
links=defaultdict(list); by_age=defaultdict(list); overlap_candidates=0
for i,g in enumerate(og):
    ps=analysis['candidates_by_osm'].get(str(i),[])
    candidates=[]
    for p in ps:
        is_anchor=i in accepted and p['age_index']==accepted[i]['age_index']
        if not is_anchor and not ((p['osm_coverage']>=.25 or p['age_coverage']>=.60) and p['intersection_m2']>=max(1.0,.01*g.area)):
            continue
        candidates.append((not is_anchor,-p['iou'],p['age_index'],p))
    remaining=g; covered_area=0
    for _,_,j,p in sorted(candidates):
        if remaining.is_empty: break
        part=remaining.intersection(ag[j]); area=part.area
        if area<max(.01,g.area*.0001): continue
        raw_intersection=p['intersection_m2']; suppressed=max(0,raw_intersection-area)
        link={**p,'effective_area_m2':area,'suppressed_overlap_m2':suppressed,'anchor':i in accepted and j==accepted[i]['age_index']}
        links[i].append(link); by_age[j].append(link)
        remaining=remaining.difference(ag[j]); covered_area+=area
        if suppressed>max(1.0,raw_intersection*.05): overlap_candidates+=1
    assert covered_area<=g.area+max(.01,g.area*1e-8)

# Allocate additive premises counts without counting one Ages source more than once.
for j,items in by_age.items():
    total=sum(p['effective_area_m2'] for p in items)
    # When >=80% of source area is accounted for, normalize small footprint differences.
    # Otherwise keep the uncovered fraction unallocated, rather than invent its location.
    denominator=total if total>=.8*ag[j].area else ag[j].area
    for p in items: p['quarters_allocation_fraction']=p['effective_area_m2']/denominator
    assert sum(p['quarters_allocation_fraction'] for p in items)<=1.00000001

features=[]; conflicts=[]; stats=Counter(); lineage=[]; source_audit=[]
for i,f in enumerate(old):
    props=dict(current[i]['properties']); lks=links.get(i,[]); area=og[i].area
    donors=[rows[p['age_index']] for p in lks]; weights=[p['effective_area_m2'] for p in lks]
    coverage=sum(weights)/area if area else 0
    props['record_origin']='osm+ages' if lks else 'osm'
    props['ages_record_count']=len(lks)
    props['ages_fids']=','.join(str(r['fid']) for r in donors) if donors else None
    props['ages_coverage']=round(min(1.0,coverage),6)
    direct=len(lks)==1 and lks[0]['anchor']
    confidence=accepted[i]['confidence'] if direct else 'medium' if coverage>=.8 else 'low' if lks else 'none'
    props['match_confidence']=confidence
    props['match_method']='mutual_best_contours' if direct else 'disjoint_area_overlay' if lks else None
    props['match_iou']=lks[0]['iou'] if direct else None
    review=[]
    if confidence in ('low','medium'): review.append(confidence+'_geometry_association')
    if 0<coverage<.8: review.append('partial_source_coverage')
    if len(lks)>1: stats['osm_with_multiple_ages']+=1
    if any(len(by_age[p['age_index']])>1 for p in lks): review.append('source_shared_between_osm_parts')
    if any(p['suppressed_overlap_m2']>max(1.0,p['intersection_m2']*.05) for p in lks): review.append('overlapping_ages_donors_partitioned')

    apt_area=sum(w for r,w in zip(donors,weights) if r.get('isApartmentBuilding')==1)
    apt_share=apt_area/area if area else 0
    props['apartment_evidence_coverage']=round(min(1.0,apt_share),6)
    apartment_evidence=apt_share>=.25 or (direct and donors[0].get('isApartmentBuilding')==1)
    props['isApartmentBuilding']=1 if apartment_evidence else None
    original_living=f['properties']['is_living']
    props['is_living_conflict']=bool(apartment_evidence and original_living is False)
    if apartment_evidence:
        props['is_living']=True
        props['is_living_source']='osm_confirmed_by_ages' if original_living else 'ages_positive_apartment_evidence'
        if not original_living:
            stats['is_living_false_to_true']+=1; review.append('residential_sources_disagree')
    else: props['is_living_source']='osm'

    fl=[(positive(r.get('r_floors')),w) for r,w in zip(donors,weights) if positive(r.get('r_floors')) is not None]
    fl_area=sum(w for v,w in fl)
    weighted_fl=sum(v*w for v,w in fl)/fl_area if fl_area else None
    props['levels_ages_weighted']=round(weighted_fl,3) if weighted_fl is not None else None
    props['levels_ages_min']=min((v for v,w in fl),default=None)
    props['levels_ages_max']=max((v for v,w in fl),default=None)
    props['levels_ages_coverage']=round(min(1.0,fl_area/area),6) if area else 0
    original_floor=positive(f['properties'].get('building:levels'))
    props['levels_conflict']=bool(original_floor is not None and weighted_fl is not None and abs(original_floor-weighted_fl)>.5)
    if original_floor is not None:
        props['building:levels']=int(original_floor) if original_floor==int(original_floor) else original_floor
        props['levels_source']='osm'
    elif weighted_fl is not None:
        props['building:levels']=round(weighted_fl,3); props['levels_source']='ages_area_weighted'
        stats['osm_floor_gaps_filled']+=1
    else:
        # Preserve the existing known source value (including the single 0) as requested.
        props['building:levels']=f['properties'].get('building:levels'); props['levels_source']='osm_zero_unusable' if props['building:levels']==0 else None
    if props['levels_conflict']:
        stats['floor_conflicts']+=1; review.append('floor_counts_disagree_osm_value_retained')

    yr=[(year_of(r),w) for r,w in zip(donors,weights) if year_of(r) is not None]
    yr_area=sum(w for y,w in yr)
    weighted_year=sum(y*w for y,w in yr)/yr_area if yr_area else None
    props['construction_year_estimate']=round(weighted_year,2) if weighted_year is not None else None
    props['construction_year_min']=min((y for y,w in yr),default=None)
    props['construction_year_max']=max((y for y,w in yr),default=None)
    props['construction_year_text']=join_text(r.get('r_years_str') for r in donors)
    props['year_coverage']=round(min(1.0,yr_area/area),6) if area else 0
    props['construction_year_method']='single_source_year' if len(yr)==1 else 'intersection_area_weighted_estimate' if yr else None
    props['age_reference_year']=REFERENCE_YEAR
    props['age_years_estimate']=round(REFERENCE_YEAR-weighted_year,2) if weighted_year is not None else None
    if len({y for y,w in yr})>1: review.append('different_component_years_weighted'); stats['weighted_multiple_different_years']+=1
    if any(text(r.get('r_years_str')) and not re.fullmatch(r'\d{4}',text(r['r_years_str'])) for r in donors):
        review.append('source_year_ranges_or_multiple_dates'); stats['records_with_complex_year_text']+=1
    if yr and yr_area/max(area,.0001)<.8: review.append('year_known_for_partial_footprint')

    q_items=[(r,p) for r,p in zip(donors,lks) if r.get('livingQuarters') is not None]
    props['livingQuarters']=round(sum(r['livingQuarters']*p['quarters_allocation_fraction'] for r,p in q_items),6) if q_items else None
    props['livingQuarters_method']=('reported_one_to_one' if direct and abs(lks[0]['quarters_allocation_fraction']-1)<1e-9 else 'area_allocated_sum_estimate') if q_items else None
    props['livingQuarters_coverage']=round(min(1.0,sum(p['effective_area_m2'] for r,p in q_items)/area),6) if area else 0
    if q_items and props['livingQuarters_method']!='reported_one_to_one': review.append('premises_count_area_allocation_estimate')
    props['name']=join_text(r.get('r_name') for r in donors)
    props['full_address']=join_text(r.get('r_adress') for r in donors)
    props['architect']=join_text(r.get('r_architect') for r in donors)
    props['architectural_style']=join_text(r.get('r_style') for r in donors)
    props['history_source_urls']=join_text((r.get('r_cw_url') or r.get('r_url')) for r in donors)
    # Original OSM values remain available even where effective attributes changed.
    for key in osm_fields: props['osm__'+key]=f['properties'][key]
    raw_records=[]
    for p in lks:
        j=p['age_index']; r=rows[j]
        raw_records.append({'fid':r['fid'],'effective_intersection_m2':p['effective_area_m2'],'quarters_allocation_fraction':p['quarters_allocation_fraction'],'attributes':{k:r[k] for k in age_fields}})
        lineage.append({'building_id':props['building_id'],'ages_fid':r['fid'],'effective_intersection_m2':p['effective_area_m2'],'raw_intersection_m2':p['intersection_m2'],'osm_coverage':p['osm_coverage'],'age_coverage':p['age_coverage'],'iou':p['iou'],'quarters_allocation_fraction':p['quarters_allocation_fraction'],'anchor':p['anchor']})
    props['ages_records_json']=json.dumps(raw_records,ensure_ascii=False,separators=(',',':'),allow_nan=False) if raw_records else None
    # Each source field also has a searchable display column; full numeric originals are in JSON.
    for key in age_fields:
        vals=list(dict.fromkeys(r[key] for r in donors if r[key] is not None and r[key]!=''))
        props['ages__'+key]=' | '.join(str(v) for v in vals) if vals else None
    original_geo=f['geometry']; gg=shape(original_geo)
    props['geometry_valid']=bool(gg.is_valid)
    props['geometry_issue']=None if gg.is_valid else is_valid_reason(gg)
    if not gg.is_valid: review.append('original_osm_geometry_invalid_preserved')
    props['needs_review']=bool(review)
    props['review_reasons']=';'.join(dict.fromkeys(review)) if review else None
    if props['levels_conflict'] or props['is_living_conflict']:
        conflicts.append({'building_id':props['building_id'],'ages_fids':props['ages_fids'],'is_living_osm':original_living,'is_living_final':props['is_living'],'is_living_conflict':props['is_living_conflict'],'levels_osm':f['properties']['building:levels'],'levels_ages_weighted':props['levels_ages_weighted'],'levels_final':props['building:levels'],'levels_conflict':props['levels_conflict']})
    features.append({'type':'Feature','properties':props,'geometry':original_geo})

for j,r in enumerate(rows):
    assigned=by_age.get(j,[])
    frac=sum(p['quarters_allocation_fraction'] for p in assigned)
    source_audit.append({'ages_fid':r['fid'],'used_in_osm_count':len(assigned),'used_osm_ids':[current[p['osm_index']]['properties']['building_id'] for p in assigned],'assigned_premises_fraction':frac,'unallocated_livingQuarters':r['livingQuarters']*(1-frac) if r['livingQuarters'] is not None else None,'attributes':{k:r[k] for k in age_fields}})

# Validate the user's central invariant and preservation of all original information.
assert len(features)==len(old)==6297
assert len({f['properties']['building_id'] for f in features})==len(features)
assert len({tuple(f['properties']) for f in features})==1
for i,(before,after) in enumerate(zip(old,features)):
    assert before['geometry']==after['geometry'], 'OSM geometry changed'
    assert all(after['properties']['osm__'+k]==v for k,v in before['properties'].items())
    assert after['properties']['is_living'] is not None
    for k in current[i]['properties']:
        if k not in ('is_living','building:levels'): assert after['properties'][k]==current[i]['properties'][k]
    if positive(before['properties']['building:levels']) is not None:
        assert after['properties']['building:levels']==before['properties']['building:levels']
    if before['properties']['is_living'] is True: assert after['properties']['is_living'] is True
    if before['properties']['building:levels'] is not None: assert after['properties']['building:levels'] is not None
    if after['properties']['ages_records_json']:
        for rec in json.loads(after['properties']['ages_records_json']):
            donor=next(r for r in rows if r['fid']==rec['fid'])
            assert all(rec['attributes'][k]==donor[k] for k in age_fields)
assert len(source_audit)==len(rows)==5827 and len({r['ages_fid'] for r in source_audit})==len(rows)
original_quarters=sum(r['livingQuarters'] or 0 for r in rows)
allocated_quarters=sum(f['properties']['livingQuarters'] or 0 for f in features)
unallocated_quarters=sum(r['unallocated_livingQuarters'] or 0 for r in source_audit)
assert math.isclose(allocated_quarters+unallocated_quarters,original_quarters,abs_tol=.01)
assert allocated_quarters<=original_quarters+.01
for p,digest in protected.items(): assert sha(ROOT/p)==digest

merge_metadata={'method_version':VERSION,'source_record_counts':{'osm':len(old),'ages':len(rows)},'unmatched_ages_records':[r for r in source_audit if r['used_in_osm_count']==0],'note':'Unmatched Ages attributes are retained here without adding any geometry; all matched source records are in each feature ages_records_json. No forced attribute transfer for these records.'}
payload=('{'+'\n"type":"FeatureCollection",\n"name":'+json.dumps(NAME+'__v'+VERSION)+',\n"crs":{"type":"name","properties":{"name":"urn:ogc:def:crs:OGC:1.3:CRS84"}},\n"merge_metadata":'+json.dumps(merge_metadata,ensure_ascii=False,separators=(',',':'),allow_nan=False)+',\n"features":[\n'+',\n'.join(json.dumps(f,ensure_ascii=False,separators=(',',':'),allow_nan=False) for f in features)+'\n]\n}\n').encode('utf-8')
version=BASE/f'layers/{NAME}__v{VERSION}.geojson'; current_path=BASE/f'current/{NAME}.geojson'
for dest in (version,current_path):
    with dest.open('xb') as f: f.write(payload)
assert sha(version)==sha(current_path)
readback=json.loads(current_path.read_bytes())
assert all(a['geometry']==b['geometry'] for a,b in zip(old,readback['features'])) and len(readback['features'])==len(old)
for p,digest in protected.items(): assert sha(ROOT/p)==digest
counts={'osm_geometries_unchanged':len(old),'ages_source_records':len(rows),'ages_source_records_with_effective_links':len(by_age),'ages_source_records_without_effective_links':len(rows)-len(by_age),'osm_with_ages':sum(bool(links.get(i)) for i in range(len(old))),'osm_without_ages':sum(not links.get(i) for i in range(len(old))),'osm_with_year':sum(f['properties']['construction_year_estimate'] is not None for f in features),'osm_with_livingQuarters':sum(f['properties']['livingQuarters'] is not None for f in features),'is_living_known':sum(f['properties']['is_living'] is not None for f in features),'positive_floors_before':sum(positive(f['properties']['building:levels']) is not None for f in old),'positive_floors_after':sum(positive(f['properties']['building:levels']) is not None for f in features),'invalid_osm_geometries_retained':sum(not f['properties']['geometry_valid'] for f in features),'match_confidence':dict(Counter(f['properties']['match_confidence'] for f in features)),**stats}
report={'date':'2026-12-01','version':VERSION,'sha256':sha(version),'file_bytes':len(payload),'current_path':current_path.relative_to(BASE).as_posix(),'version_path':version.relative_to(BASE).as_posix(),'reference_year':REFERENCE_YEAR,'input_hashes':analysis['input_sha256'],'protected_existing_file_hashes':protected,'all_existing_files_unchanged':True,'exact_original_osm_geometry_and_order_preserved':True,'age_original_left_in_inputs':True,'counts':counts,'premises_count_balance':{'source_total':original_quarters,'allocated_to_osm_estimate':allocated_quarters,'unallocated_in_source_audit':unallocated_quarters,'no_double_count_check_passed':True},'source_field_counts':{'osm':len(osm_fields),'ages':len(age_fields),'merged':len(features[0]['properties'])},'field_names':list(features[0]['properties']),'geometry_repairs_for_matching_only':repairs,'methods':{'metric_crs':'EPSG:32636','output_crs':'OGC:CRS84','primary_geometry':'exact original OSM geometry, no additions, clipping or repair','address_matching_used':False,'candidate_gate':'accepted 1:1 anchor OR (OSM coverage>=0.25 OR Ages coverage>=0.60) AND intersection>=max(1m2,1% OSM area)','overlapping_donors':'partition each OSM polygon, anchor first then descending IoU; already-covered source area not counted again','year':'intersection-area weighted source numerical year; raw date text and component min/max retained; no date fabricated for missing donors','floors':'keep positive OSM floors; fill gaps with intersection-area weighted positive Ages floors; preserve all disagreements','residential':'keep original; correct false to true with positive apartment evidence covering >=25% footprint or accepted single donor; null never means non-residential','livingQuarters':'additive source counts allocated among OSM by disjoint intersection area; normalize at >=80% source coverage, otherwise retain uncovered fraction in audit; never population'},'limitations':['Different source universes: source-row count and final non-null counts cannot be required equal after many-to-many aggregation. All source records retained in audit, not all can be reliably located in OSM.','Source dates, addresses and apartments counts are unverified. Weighted construction year/age is an estimate, not necessarily original construction date.','Medium/low overlay associations require review, especially partial year coverage and complex recorded dates.','Historical styles/architects and full raw attributes are retained; unsupported historical attributes not treated as verified.','11 invalid OSM shapes are retained exactly and flagged; repaired geometries used only in memory to calculate intersections.','Original sources and existing datasets unchanged; Ages source remains in inputs to honor instruction not to alter old files.']}
with (BASE/'reports/buildings-enriched-v1.0.0.json').open('x',encoding='utf-8') as f: json.dump(report,f,ensure_ascii=False,indent=2); f.write('\n')
with (BASE/'reports/buildings-enriched-ages-source-audit.json').open('x',encoding='utf-8') as f: json.dump(source_audit,f,ensure_ascii=False,indent=2); f.write('\n')
for filename,items,fields in [
    ('buildings-enriched-matches.csv',lineage,['building_id','ages_fid','effective_intersection_m2','raw_intersection_m2','osm_coverage','age_coverage','iou','quarters_allocation_fraction','anchor']),
    ('buildings-enriched-conflicts.csv',conflicts,['building_id','ages_fids','is_living_osm','is_living_final','is_living_conflict','levels_osm','levels_ages_weighted','levels_final','levels_conflict'])]:
    with (BASE/'reports'/filename).open('x',encoding='utf-8-sig',newline='') as f:
        w=csv.DictWriter(f,fieldnames=fields); w.writeheader(); w.writerows(items)
with (BASE/'reports/buildings-enriched-unmatched-ages.csv').open('x',encoding='utf-8-sig',newline='') as f:
    fields=['fid','r_year_int','r_years_str','r_adress','r_name','livingQuarters','r_floors','isApartmentBuilding']
    w=csv.DictWriter(f,fieldnames=fields,extrasaction='ignore'); w.writeheader(); w.writerows(r['attributes'] for r in source_audit if r['used_in_osm_count']==0)
print(json.dumps({'counts':counts,'balance':report['premises_count_balance'],'sha256':report['sha256'],'bytes':len(payload)},indent=2),flush=True)
