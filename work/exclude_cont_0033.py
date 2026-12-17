from pathlib import Path
import json,csv,hashlib,zipfile,pyproj,shapely as s,numpy as np
root=Path('outputs/spb-geodata')
aid='cont-0033'
def names(theme,v):
 stem=f'residential-{theme}__spb-center__v{v}'
 return root/'layers'/(stem+'.geojson'),root/'current'/(stem+'__clean.geojson')
def load(theme,v):
 b,c=names(theme,v)
 assert b.read_bytes()==c.read_bytes()
 return json.loads(c.read_bytes())
a=load('continuous','1.4.0')
t=load('sections','1.3.0')
def target(f):return f['properties']['axis_id']==aid
old=[f for f in a['features'] if target(f)]
secs=[f for f in t['features'] if target(f)]
assert len(old)==1 and len(secs)==4 and all(f['properties']['embankment_width_m']==38 for f in secs)
def rows(n):
 return list(csv.DictReader((root/'reports'/n).open(encoding='utf-8-sig'),delimiter=';'))
poi=rows('residential-sections-links-v1.0.0.csv')
bars=rows('residential-bars-links-v1.2.0.csv')
night=rows('residential-night-links-v1.1.0.csv')
def drop(r):return r['section_id'].startswith(aid+'-')
tr=pyproj.Transformer.from_crs(4326,32636,always_xy=True)
def geom(f):return s.transform(s.geometry.shape(f['geometry']),tr.transform,interleaved=False)
a['features']=[f for f in a['features'] if not target(f)]
t['features']=[f for f in t['features'] if not target(f)]
lines=[geom(f) for f in a['features']]
length=sum(g.length for g in lines)
for theme,k,rr in [('poi-nextgis','poi_id',poi),('opening-hours','full_id',night)]:
 pts=json.loads(next((root/'layers').glob(theme+'*v1.1.0.geojson')).read_bytes())['features']
 ids={r[k] for r in rr if drop(r)}
 for f in pts:
  if f['properties'][k] in ids:
   dist=min(s.distance(geom(f),lines))
   print(theme,dist)
   assert dist>30
poi,bars,night=([r for r in x if not drop(r)] for x in (poi,bars,night))
hours=sum(int(r['night_minutes'] or 0) for r in night)/60
print(length,len(poi),len(bars),len(night),hours,100*len(poi)/length,100*len(bars)/length,100*hours/length)
parts={(f['properties']['axis_id'],j):line.length for f,g in zip(a['features'],lines) for j,line in enumerate(s.get_parts(g),1)}
byid={f['properties']['section_id']:f['properties'] for f in t['features']}
for sid,p in byid.items():
 key=p['axis_id'],p['part']
 L=parts[key]
 mid=(int(sid.split('-')[-1])-.5)*L/max(1,int(L/50+.5))
 lo=max(0,mid-200);hi=min(L,mid+200)
 w=hi-lo
 assert abs(p['window_m']-w)<.001
 p['poi_index']=round(p['poi_window']*length/w/len(poi),5)
 p['bars_index']=round(p['bars_window']*length/w/len(bars),5)
 if p['night_h']!=None:
  mins=round(p['night_h']*60)
  p['night_index']=round(mins/60*length/w/hours,5)
assert sum(p['poi_count'] for p in byid.values())==len(poi)
assert sum(p['bars_count'] for p in byid.values())==len(bars)
def save(path,data):
 if not path.exists():
  with path.open('xb') as fd:fd.write(data)
 assert path.read_bytes()==data
for theme,v,nextv,doc in [('continuous','1.4.0','1.4.1',a),('sections','1.3.0','1.3.1',t)]:
 doc['name']=doc['name'].replace(v,nextv)
 raw=(json.dumps(doc,ensure_ascii=False,allow_nan=False,separators=(',',':'))+'\n').encode()
 previous=[f for f in load(theme,v)['features'] if not target(f)]
 for x,y in zip(previous,json.loads(raw)['features'],strict=True):
  assert x['geometry']==y['geometry']
  assert {k for k in x['properties'] if x['properties'][k]!=y['properties'][k]}<={'poi_index','night_index','bars_index'}
 for path in names(theme,nextv):save(path,raw)
 print(theme,len(previous),hashlib.sha256(raw).hexdigest())
