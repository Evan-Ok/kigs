import json, hashlib
from pathlib import Path
from collections import Counter
root=Path(__file__).resolve().parents[1]; base=root/'outputs/spb-geodata'
source=root/'inputs/building_all.geojson'; raw=source.read_bytes(); data=json.loads(raw); fs=data['features']
profile=json.loads((root/'work/buildings_profile.json').read_text(encoding='utf-8'))
drop={'@id','abandoned:building','access','addr:housenumber2','addr:city','addr:country','type'}
keys=sorted({k for f in fs for k in f['properties']})
schema={k:{'types':dict(Counter(type(f['properties'].get(k)).__name__ for f in fs)),'non_null':sum(f['properties'].get(k) is not None for f in fs),'null':sum(f['properties'].get(k) is None for f in fs),'missing':sum(k not in f['properties'] for f in fs),'action':'archive_only' if k in drop else 'rename_source_id' if k=='id' else 'keep_pending_trust_decision' if k not in ['is_living','building:levels'] else 'keep_provisionally_trusted'} for k in keys}
clean=json.loads(raw); mapping=[]
for i,f in enumerate(clean['features']):
    before=f['properties']; building_id=f'bldg-{i+1:06d}'
    f['properties']={'building_id':building_id,**{('source_id' if k=='id' else k):v for k,v in before.items() if k not in drop}}
    mapping.append({'building_id':building_id,'source_feature_index_zero_based':i,'source_id':before.get('id')})
clean['name']='buildings__spb-center__v1.0.0'
archive=base/'originals/ingest-0004'/source.name; archive.parent.mkdir(parents=True,exist_ok=True)
with archive.open('xb') as f: f.write(raw)
digest=hashlib.sha256(raw).hexdigest(); assert hashlib.sha256(archive.read_bytes()).hexdigest()==digest
payload=('{'+'\n"type":"FeatureCollection",\n"name":'+json.dumps(clean['name'])+',\n"crs":'+json.dumps(clean['crs'])+',\n"features":[\n'+',\n'.join(json.dumps(f,ensure_ascii=False,separators=(',',':'),allow_nan=False) for f in clean['features'])+'\n]\n}\n').encode('utf-8')
version=base/'layers/buildings__spb-center__v1.0.0.geojson'; current=base/'current/buildings__spb-center.geojson'
for path in (version,current):
    with path.open('xb') as f: f.write(payload)
check=json.loads(current.read_bytes()); assert check['crs']==data['crs'] and len(check['features'])==len(fs)
assert len({f['properties']['building_id'] for f in check['features']})==len(fs)
for a,b in zip(fs,check['features']):
    assert a['geometry']==b['geometry']
    assert all(b['properties']['source_id' if k=='id' else k]==v for k,v in a['properties'].items() if k not in drop)
assert version.read_bytes()==current.read_bytes()
report={'ingest':'0004','date':'2026-12-01','original_name':source.name,'original_bytes':len(raw),'original_sha256':digest,'archive_path':archive.relative_to(base).as_posix(),'version_path':version.relative_to(base).as_posix(),'current_path':current.relative_to(base).as_posix(),'clean_sha256':hashlib.sha256(payload).hexdigest(),'feature_count':len(fs),'geometry_types':dict(Counter(f['geometry']['type'] for f in fs)),'declared_crs':data.get('crs'),'source_schema':schema,'removed_fields':sorted(drop),'clean_fields':list(check['features'][0]['properties']),'geometry_unchanged':True,'retained_values_unchanged':True,'age_or_population_fields_found':False,'trust':{'is_living':'provisionally trusted by user','building:levels':'provisionally trusted by user','remaining_substantive_fields':'awaiting user assessment'},'profile':profile,'id_mapping':mapping,'limitations':['Vertex inclusion is not full clipping verification; four features have positions outside boundary under this test.','No complete topology validation; 22 adjacent repeated positions retained.','building_id assigned once on first intake; preserve mapping on updates, never regenerate based only on row order.','source_id is incomplete and non-unique; never treat it as a unique row key.','No age or population calculations performed.']}
with (base/'reports/ingest-0004.json').open('x',encoding='utf-8') as f: json.dump(report,f,ensure_ascii=False,indent=2); f.write('\n')
print(json.dumps({k:v for k,v in report.items() if k not in ['source_schema','profile','id_mapping','limitations']},ensure_ascii=True,indent=2))
