import json, hashlib, math
from pathlib import Path
from collections import Counter
root=Path(__file__).resolve().parents[1]
base=root/'outputs/spb-geodata'
source=root/'inputs/our stations (2).geojson'
raw=source.read_bytes(); data=json.loads(raw); features=data['features']
assert data['type']=='FeatureCollection' and len(features)==8
keys=sorted({k for f in features for k in f['properties']})
schema={k:{'types':dict(Counter(type(f['properties'].get(k)).__name__ for f in features)), 'missing':sum(k not in f['properties'] for f in features),'null':sum(f['properties'].get(k) is None for f in features)} for k in keys}
clean=json.loads(raw); mapping=[]; local_id=0
for i,f in enumerate(clean['features']):
    p=f['properties']; geom=f['geometry']
    assert geom['type']=='Point' and len(geom['coordinates'])==2 and all(math.isfinite(v) for v in geom['coordinates'])
    if p.get('OSM_ID') is not None and p.get('OSM_TYPE'):
        marker_id=f"osm-{p['OSM_TYPE']}-{p['OSM_ID']}"
    else:
        local_id+=1; marker_id=f'local-marker-{local_id:04d}'
    name=p.get('NAME') or p.get('NAME_RU') or p.get('NAME_EN')
    assert name and p.get('color')
    mapping.append({'source_feature_index_zero_based':i,'source_fid':p.get('fid'),'source_osm_type':p.get('OSM_TYPE'),'source_osm_id':p.get('OSM_ID'),'marker_id':marker_id,'name':name,'label_source':'NAME' if p.get('NAME') else 'NAME_RU' if p.get('NAME_RU') else 'NAME_EN'})
    f['properties']={'marker_id':marker_id,'name':name,'color':p['color']}
assert len({f['properties']['marker_id'] for f in clean['features']})==len(features)
clean['name']='station-markers__spb-center__v1.0.0'
archive=base/'originals/ingest-0003'/source.name
archive.parent.mkdir(parents=True,exist_ok=True)
with archive.open('xb') as f: f.write(raw)
digest=hashlib.sha256(raw).hexdigest()
assert hashlib.sha256(archive.read_bytes()).hexdigest()==digest
payload=(json.dumps(clean,ensure_ascii=False,indent=2,allow_nan=False)+'\n').encode('utf-8')
version=base/'layers/station-markers__spb-center__v1.0.0.geojson'
current=base/'current/station-markers__spb-center.geojson'
for path in [version,current]:
    with path.open('xb') as f: f.write(payload)
verified=json.loads(current.read_bytes())
assert verified['crs']==data['crs'] and len(verified['features'])==len(features)
assert all(a['geometry']==b['geometry'] for a,b in zip(features,verified['features']))
assert current.read_bytes()==version.read_bytes()
positions=[f['geometry']['coordinates'] for f in features]
report={'ingest':'0003','date':'2026-12-01','purpose':'visualization only; do not use for spatial analysis or buffer generation','original_name':source.name,'original_bytes':len(raw),'original_sha256':digest,'archive_path':archive.relative_to(base).as_posix(),'version_path':version.relative_to(base).as_posix(),'current_path':current.relative_to(base).as_posix(),'clean_sha256':hashlib.sha256(payload).hexdigest(),'feature_count':len(features),'geometry_types':dict(Counter(f['geometry']['type'] for f in features)),'declared_crs':data.get('crs'),'geometry_and_crs_unchanged':True,'bbox':[min(p[0] for p in positions),min(p[1] for p in positions),max(p[0] for p in positions),max(p[1] for p in positions)],'original_schema':schema,'clean_fields':['marker_id','name','color'],'mapping':mapping,'repeated_labels':{k:v for k,v in Counter(m['name'] for m in mapping).items() if v>1},'duplicate_coordinates':len(positions)-len(set(map(tuple,positions))),'notes':['User described Nevsky duplicate; received file instead has two Gostiny dvor points and one Ploshchad Alexandra Nevskogo-1. All points retained.','Native projected CRS retained. Do not treat coordinates as longitude/latitude or load into a web map without appropriate transformation.','No independent verification of station locations or CRS.','Reuse marker_id and source mapping on updates, particularly local-marker-0001; do not assign local IDs anew by row order.']}
with (base/'reports/ingest-0003.json').open('x',encoding='utf-8') as f: json.dump(report,f,ensure_ascii=False,indent=2); f.write('\n')
print(json.dumps({k:v for k,v in report.items() if k not in ['original_schema','mapping','notes']},ensure_ascii=True,indent=2))
print('schema',json.dumps(schema,ensure_ascii=True))
