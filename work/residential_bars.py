from pathlib import Path
import json,csv,hashlib,collections,io
import shapely as s,pyproj
base=Path('outputs/spb-geodata')
def read(stem):
 return json.loads((base/'layers'/(stem+'.geojson')).read_bytes())
old='residential-sections__spb-center__v1.1.0'
new=old.replace('1.1.0','1.2.0')
doc=read(old)
poi=read('poi-nextgis__spb-center-plus-1km__v1.1.0')['features']
links=list(csv.DictReader((base/'reports/residential-sections-links-v1.0.0.csv').open(encoding='utf-8-sig'),delimiter=';'))
tr=pyproj.Transformer.from_crs(4326,32636,always_xy=True)
def geom(f):return s.transform(s.geometry.shape(f['geometry']),tr.transform,interleaved=False)
boundary=s.union_all([geom(f) for f in read('analysis-boundary__spb-center__v1.0.0')['features']])
tags={'bar','pub','nightclub'}
selected={f['properties']['poi_id']:f['properties']['AMENITY'] for f in poi if f['properties']['AMENITY'] in tags and boundary.covers(geom(f))}
matched=[r for r in links if r['poi_id'] in selected]
assert len(matched)==len(set(r['poi_id'] for r in matched))
print(collections.Counter(selected.values()),collections.Counter(selected[r['poi_id']] for r in matched))
axes=read('residential-continuous__spb-center__v1.3.0')['features']
lengths={(f['properties']['axis_id'],i):line.length for f in axes for i,line in enumerate(s.get_parts(geom(f)),1)}
ref=100*len(matched)/sum(lengths.values())
positions=collections.defaultdict(list)
counts=collections.Counter()
doc['name']=new
props={f['properties']['section_id']:f['properties'] for f in doc['features']}
def key(t):return t['axis_id'],t['part']
for r in matched:
 sid=r['section_id']
 positions[key(props[sid])].append(float(r['position_m']))
 counts[sid]+=1
for sid,t in props.items():
 length=lengths[key(t)]
 count=max(1,int(length/50+.5))
 mid=(int(sid.split('-')[-1])-.5)*length/count
 left,right=max(0,mid-200),min(length,mid+200)
 assert abs(t['window_m']-(right-left))<.001
 assert all(min(abs(x-left),abs(x-right))>.000051 for x in positions[key(t)] if 0<x<length-.00005)
 n=sum(left<=x<=right+.00005*(right==length) for x in positions[key(t)])
 density=100*n/(right-left)
 t.update(bars_count=counts[sid],bars_window=n,bars_100m=round(density,5),bars_index=round(density/ref,5))
 assert counts[sid]<=t['poi_count'] and counts[sid]<=n<=t['poi_window']
assert sum(t['bars_count'] for t in props.values())==len(matched)
print(len(selected),len(matched),ref,len(props),sum(t['bars_window']>0 for t in props.values()))
for t in sorted(props.values(),key=lambda t:-t['bars_index'])[:3]:print(t['name'],t['section_id'],t['bars_window'],t['window_m'],t['bars_index'])
raw=(json.dumps(doc,ensure_ascii=False,separators=(',',':'),allow_nan=False)+'\n').encode()
for x,y in zip(read(old)['features'],json.loads(raw)['features'],strict=True):
 assert x['geometry']==y['geometry'] and x['properties'].items()<=y['properties'].items()
def save(path,data):
 if not path.exists():
  with path.open('xb') as f:f.write(data)
 assert path.read_bytes()==data
save(base/'layers'/(new+'.geojson'),raw)
buf=io.StringIO()
writer=csv.DictWriter(buf,fieldnames=[*links[0],'amenity'],delimiter=';')
writer.writeheader()
writer.writerows(dict(r,amenity=selected[r['poi_id']]) for r in matched)
save(base/'reports/residential-bars-links-v1.2.0.csv',buf.getvalue().encode('utf-8-sig'))
save(base/'current'/(new+'__clean.geojson'),raw)
print(hashlib.sha256(raw).hexdigest())
