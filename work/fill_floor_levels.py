import os
_dll=os.add_dll_directory('C:/Program Files/QGIS 3.44.14/bin')
os.environ['PROJ_DATA']='C:/Program Files/QGIS 3.44.14/share/proj'
import json, hashlib, csv, math, statistics, random
from decimal import Decimal, ROUND_HALF_UP
from pathlib import Path
from collections import defaultdict, Counter
from shapely import STRtree, make_valid
from shapely.geometry import shape, Point
from shapely.ops import transform
from pyproj import Transformer

root=Path(__file__).resolve().parents[1]; base=root/'outputs/spb-geodata'
source=base/'layers/buildings-enriched__spb-center__v3.0.0.geojson'
current=base/'current/buildings-enriched__spb-center.geojson'
digest=lambda p: hashlib.sha256(p.read_bytes()).hexdigest()
assert digest(source)==digest(current)=='a31c3ab9937fc7bc400636c57022a8620729ebf028ab5d4ef6339dfd80e2e5ef'
protected={p:digest(p) for p in base.glob('layers/*.geojson')}
data=json.loads(source.read_bytes()); fs=data['features']
nearest_int=lambda v: int(Decimal(str(v)).quantize(Decimal('1'),rounding=ROUND_HALF_UP))
projection=Transformer.from_crs(4326,32636,always_xy=True).transform
info=[]; groups=defaultdict(list)
for i,f in enumerate(fs):
    p=f['properties']; g=transform(projection,shape(f['geometry']))
    if not g.is_valid: g=make_valid(g)
    point=g.representative_point() if not g.is_empty else transform(projection,shape(f['geometry'])).centroid
    assert not point.is_empty
    value=p['building:levels']
    value=nearest_int(value) if isinstance(value,(int,float)) and not isinstance(value,bool) and math.isfinite(value) and value>0 else None
    info.append({'index':i,'id':p['building_id'],'living':p['is_living'],'type':p['building'],'area':g.area,'point':point,'levels':value})
    if value is not None: groups[p['is_living']].append(i)
trees={k:STRtree([info[i]['point'] for i in indices]) for k,indices in groups.items()}

def neighbors(i,excluded=frozenset()):
    target=info[i]; pool=groups[target['living']]; tree=trees[target['living']]; records=[]
    for radius in (150,300,600,1200,2400,8000):
        candidate_indices=[pool[int(j)] for j in tree.query(target['point'].buffer(radius)) if pool[int(j)]!=i and pool[int(j)] not in excluded]
        candidates=[(target['point'].distance(info[j]['point']),j) for j in candidate_indices]
        candidates=[(d,j) for d,j in candidates if d<=radius]
        similar=[(d,j) for d,j in candidates if target['area']<=.01 or .25<=info[j]['area']/target['area']<=4]
        tag=target['type']
        exact=[(d,j) for d,j in similar if tag not in (None,'yes') and info[j]['type']==tag and d<=600]
        if len(exact)>=3: records=exact; basis='same_residency_area_and_type'; break
        if len(similar)>=5: records=similar; basis='same_residency_and_similar_area'; break
        if radius==8000:
            records=similar if len(similar)>=3 else candidates; basis='same_residency_area_fallback' if len(similar)>=3 else 'same_residency_nearest_fallback'
    records=sorted(records)[:7]
    assert len(records)>=1
    return records,basis

def estimate(records,method):
    if method=='nearest': return info[records[0][1]]['levels']
    if method=='median': return nearest_int(statistics.median(info[j]['levels'] for d,j in records))
    values=sorted((info[j]['levels'],1/(d+20)**2) for d,j in records)
    half=sum(w for v,w in values)/2; cumulative=0
    for v,w in values:
        cumulative+=w
        if cumulative>=half: return v
    raise AssertionError('No weighted median')

# Mask observed values together; none of them can be used as validation donors.
rng=random.Random(20261201); validation_ids=[]
for group in groups.values(): validation_ids+=rng.sample(group,min(100,len(group)))
excluded=frozenset(validation_ids); errors={k:defaultdict(list) for k in groups}
for i in validation_ids:
    ns,basis=neighbors(i,excluded)
    for method in ('weighted_median','median','nearest'):
        errors[info[i]['living']][method].append(abs(estimate(ns,method)-info[i]['levels']))
chosen={k:min(('weighted_median','median','nearest'),key=lambda method:statistics.mean(v[method])) for k,v in errors.items()}
validation={str(k):{m:{'n':len(e),'mean_absolute_error_floors':statistics.mean(e),'median_absolute_error_floors':statistics.median(e),'within_one_floor_fraction':sum(v<=1 for v in e)/len(e)} for m,e in v.items()} for k,v in errors.items()}

output=[]; audit=[]
for i,f in enumerate(fs):
    p=dict(f['properties']); before=p['building:levels']; missing=info[i]['levels'] is None
    if missing:
        ns,basis=neighbors(i); method=chosen[info[i]['living']]; after=estimate(ns,method)
        p['building:levels']=after; p['needs_review']=True
        audit.append({'building_id':p['building_id'],'is_living':p['is_living'],'before':before,'after':after,'action':'imputed_from_neighbors','method':method,'selection':basis,'neighbors_count':len(ns),'nearest_distance_m':ns[0][0],'furthest_distance_m':ns[-1][0],'neighbor_levels_min':min(info[j]['levels'] for d,j in ns),'neighbor_levels_max':max(info[j]['levels'] for d,j in ns),'neighbor_ids':' | '.join(info[j]['id'] for d,j in ns),'neighbor_levels':' | '.join(str(info[j]['levels']) for d,j in ns),'neighbor_distances_m':' | '.join(f'{d:.2f}' for d,j in ns)})
    else:
        after=info[i]['levels']; p['building:levels']=after
        if before!=after:
            audit.append({'building_id':p['building_id'],'is_living':p['is_living'],'before':before,'after':after,'action':'rounded_half_up','method':'nearest_integer','selection':None,'neighbors_count':None,'nearest_distance_m':None,'furthest_distance_m':None,'neighbor_levels_min':None,'neighbor_levels_max':None,'neighbor_ids':None,'neighbor_levels':None,'neighbor_distances_m':None})
    output.append({'type':'Feature','properties':p,'geometry':f['geometry']})

assert len(output)==len(fs)==6297
assert all(isinstance(f['properties']['building:levels'],int) and f['properties']['building:levels']>=1 for f in output)
for before,after in zip(fs,output):
    assert before['geometry']==after['geometry']
    for k,v in before['properties'].items():
        if k not in ('building:levels','needs_review'): assert after['properties'][k]==v
    v=before['properties']['building:levels']
    if isinstance(v,(int,float)) and v>0 and v==int(v): assert after['properties']['building:levels']==v
    if before['properties']['needs_review']: assert after['properties']['needs_review']
assert all(info[j]['levels'] is not None for i in range(len(info)) if info[i]['levels'] is None for d,j in neighbors(i)[0])
data['name']='buildings-enriched__spb-center__v3.0.1'; data['features']=output
data['merge_metadata']['floor_imputation']={'source_version':'3.0.0','report':'reports/buildings-enriched-floors-v3.0.1.json','audit':'reports/buildings-enriched-floor-changes-v3.0.1.csv','method':'nearest local similar-area buildings of same residential class; method selected by masked validation; imputed values are estimates, flagged needs_review=true'}
payload=('{'+'\n"type":"FeatureCollection",\n"name":'+json.dumps(data['name'])+',\n"crs":'+json.dumps(data['crs'])+',\n"merge_metadata":'+json.dumps(data['merge_metadata'],ensure_ascii=False,separators=(',',':'))+',\n"features":[\n'+',\n'.join(json.dumps(f,ensure_ascii=False,separators=(',',':'),allow_nan=False) for f in output)+'\n]\n}\n').encode('utf-8')
version=base/'layers/buildings-enriched__spb-center__v3.0.1.geojson'
with version.open('xb') as f: f.write(payload)
check=json.loads(version.read_bytes()); assert len(check['features'])==6297
current.write_bytes(payload); assert digest(current)==digest(version)
for p,h in protected.items(): assert digest(p)==h
imputed=[r for r in audit if r['action']=='imputed_from_neighbors']; rounded=[r for r in audit if r['action']=='rounded_half_up']
report={'date':'2026-12-01','version':'3.0.1','source_version':'3.0.0','sha256':digest(version),'file_bytes':len(payload),'feature_count':6297,'field_count':15,'imputed_count':len(imputed),'imputed_residential_count':sum(r['is_living'] for r in imputed),'rounded_count':len(rounded),'rounded_changes':rounded,'floor_range_after':[min(f['properties']['building:levels'] for f in output),max(f['properties']['building:levels'] for f in output)],'all_floors_positive_integers':True,'exact_geometries_and_other_values_unchanged':True,'source_versions_unchanged':True,'new_donor_estimates_not_reused':True,'chosen_methods_by_residency':{str(k):v for k,v in chosen.items()},'validation':validation,'imputation_selection_counts':dict(Counter(r['selection'] for r in imputed)),'imputation_nearest_distance_m':{'median':statistics.median(r['nearest_distance_m'] for r in imputed),'max':max(r['nearest_distance_m'] for r in imputed)},'imputation_furthest_distance_m':{'median':statistics.median(r['furthest_distance_m'] for r in imputed),'max':max(r['furthest_distance_m'] for r in imputed)},'method':'Seven nearest available same-residency buildings, prefer similar footprint area (0.25-4x) and exact informative building type when >=3 within 600m; expand radius for sparse neighbors. Positive source levels fixed before filling. Weighted median weights 1/(distance+20m)^2; candidate methods compared by 100 masked known records per residential class. Choose minimum mean absolute error per class. Not external ground truth. Fractional source values rounded half up. Missing and zero values imputed.','limitations':['Neighbor-based levels are estimates, not verified storey counts. Validation uses existing source levels, whose correctness is not independently established.','No new data columns added: imputed features marked needs_review, full per-feature provenance is in separate CSV.','needs_review has other meanings too: use the audit CSV for the exact imputed subset.']}
with (base/'reports/buildings-enriched-floors-v3.0.1.json').open('x',encoding='utf-8') as f: json.dump(report,f,ensure_ascii=False,indent=2); f.write('\n')
with (base/'reports/buildings-enriched-floor-changes-v3.0.1.csv').open('x',encoding='utf-8-sig',newline='') as f:
    writer=csv.DictWriter(f,fieldnames=list(audit[0])); writer.writeheader(); writer.writerows(audit)
print(json.dumps(report,ensure_ascii=True,indent=2))
