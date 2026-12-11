import json, hashlib, shutil, math
from pathlib import Path
from collections import Counter

root = Path(__file__).resolve().parents[1]
base = root/'outputs/spb-geodata'
source = root/'inputs/our_zones_population (2).geojson'
raw = source.read_bytes()
digest = hashlib.sha256(raw).hexdigest()
data = json.loads(raw)
features = data['features']
keep = ['station_id', 'name', 'color', 'entrances', 'area_km2']
assert data['type']=='FeatureCollection' and len(features)==7
ids=[f['properties']['station_id'] for f in features]
assert len(set(ids))==len(ids) and all(isinstance(v,int) for v in ids)
keys=sorted({k for f in features for k in f['properties']})
schema={k:{'types':dict(Counter(type(f['properties'].get(k)).__name__ for f in features)), 'missing':sum(k not in f['properties'] for f in features), 'null':sum(f['properties'].get(k) is None for f in features), 'unique_values':len({json.dumps(f['properties'].get(k),ensure_ascii=False,sort_keys=True) for f in features}), 'action':'keep' if k in keep else 'archive_only'} for k in keys}
positions=[]
ring_checks=[]
for f in features:
    geom=f['geometry']
    assert geom['type']=='MultiPolygon'
    for pi, poly in enumerate(geom['coordinates']):
        for ri, ring in enumerate(poly):
            positions.extend(ring)
            ring_checks.append({'station_id':f['properties']['station_id'],'polygon':pi,'ring':ri,'positions':len(ring),'closed':ring[0]==ring[-1], 'minimum_positions':len(ring)>=4,'finite_2d':all(len(p)==2 and all(isinstance(v,(int,float)) and math.isfinite(v) for v in p) for p in ring),'adjacent_duplicate_count':sum(a==b for a,b in zip(ring,ring[1:]))})
assert all(c['closed'] and c['minimum_positions'] and c['finite_2d'] for c in ring_checks)
archive=base/'originals/ingest-0002'/source.name
assert not archive.exists(), 'Refusing to overwrite archive'
archive.parent.mkdir(parents=True,exist_ok=True)
with archive.open('xb') as out: out.write(raw)
assert hashlib.sha256(archive.read_bytes()).hexdigest()==digest
clean=json.loads(raw)
clean['name']='station-buffers__spb-center__v1.0.0'
for f in clean['features']:
    f['properties']={k:f['properties'][k] for k in keep}
dest=base/'layers/station-buffers__spb-center__v1.0.0.geojson'
with dest.open('x',encoding='utf-8',newline='\n') as out:
    # One feature per line keeps coordinate arrays compact and changes local to each station.
    out.write('{\n"type": "FeatureCollection",\n"name": '+json.dumps(clean['name'])+',\n"crs": '+json.dumps(clean['crs'])+',\n"features": [\n')
    out.write(',\n'.join(json.dumps(f,ensure_ascii=False,separators=(',',':'),allow_nan=False) for f in clean['features']))
    out.write('\n]\n}\n')
verified=json.loads(dest.read_bytes())
assert len(verified['features'])==len(features)
assert verified['crs']==data['crs']
for before,after in zip(features,verified['features']):
    assert before['geometry']==after['geometry']
    assert set(after['properties'])==set(keep)
    assert all(after['properties'][k]==before['properties'][k] for k in keep)
    assert {k:v for k,v in before.items() if k!='properties'}=={k:v for k,v in after.items() if k!='properties'}
report={'ingest':'0002','date':'2026-12-01','original_name':source.name,'original_bytes':len(raw),'original_sha256':digest,'archive_path':archive.relative_to(base).as_posix(),'clean_path':dest.relative_to(base).as_posix(),'clean_sha256':hashlib.sha256(dest.read_bytes()).hexdigest(),'feature_count':len(features),'geometry_types':dict(Counter(f['geometry']['type'] for f in features)),'polygon_count':sum(len(f['geometry']['coordinates']) for f in features),'declared_crs':data.get('crs'),'bbox':[min(p[0] for p in positions),min(p[1] for p in positions),max(p[0] for p in positions),max(p[1] for p in positions)],'attribute_schema':schema,'kept_fields':keep,'removed_fields':[k for k in keys if k not in keep],'stations':[f['properties'] for f in verified['features']],'ring_checks':ring_checks,'geometry_unchanged':True,'retained_values_unchanged':True,'limitations':['No full topology validation, inter-zone overlap/coverage analysis, buffer radius verification or independent CRS verification performed.','area_km2 retained as supplied, not recalculated.','Archived population values are obsolete and must not be used; population recalculation is pending.']}
report_path=base/'reports/ingest-0002.json'
with report_path.open('x',encoding='utf-8') as out: json.dump(report,out,ensure_ascii=False,indent=2); out.write('\n')
print(json.dumps({k:v for k,v in report.items() if k not in ['attribute_schema','ring_checks','stations']},ensure_ascii=True,indent=2))
print('ring_summary',json.dumps({'rings':len(ring_checks),'adjacent_duplicates':sum(c['adjacent_duplicate_count'] for c in ring_checks)}))
