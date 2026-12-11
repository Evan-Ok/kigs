import json,hashlib,collections
from pathlib import Path
base=Path.cwd()/'outputs/spb-geodata'
paths=[base/'current/courtyard-areas__spb-center__v2.0.0__clean.geojson',base/'layers/courtyard-areas__spb-center__v2.0.0.geojson']
data=[]
for p in paths:
 d=json.loads(p.read_text(encoding='utf-8-sig')); data.append(d)
 print(p.parent.name,'sha256',hashlib.sha256(p.read_bytes()).hexdigest(),'root_keys',list(d),'features',len(d['features']),'crs',d.get('crs'),'fields',dict(collections.Counter(k for f in d['features'] for k in f['properties'])))
 print('LIVING',collections.Counter(str(f['properties'].get('is_liiving')) for f in d['features']))
current,old=data
byid=lambda d:{f['properties']['courtyard_id']:f for f in d['features']}
c,o=byid(current),byid(old)
changes=[]
for k in c.keys()&o.keys():
 a,b=o[k],c[k]
 changes.append({'id':k,'geometry':a['geometry']!=b['geometry'],'fields':{key:{'old':a['properties'].get(key),'new':b['properties'].get(key)} for key in a['properties'].keys()|b['properties'].keys() if a['properties'].get(key)!=b['properties'].get(key)}})
changes=[r for r in changes if r['geometry'] or r['fields']]
print('DIFF',json.dumps({'added':list(c.keys()-o.keys()),'removed':list(o.keys()-c.keys()),'changed':len(changes),'geometry_changed':sum(r['geometry'] for r in changes),'field_changes':dict(collections.Counter(k for r in changes for k in r['fields'])),'examples':changes[:6]},ensure_ascii=False))
(Path.cwd()/'work/courtyard-user-edits.json').write_text(json.dumps({'added_ids':list(c.keys()-o.keys()),'removed_ids':list(o.keys()-c.keys()),'changes':changes},ensure_ascii=False,indent=2),encoding='utf-8')
