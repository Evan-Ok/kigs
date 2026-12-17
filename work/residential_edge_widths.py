from pathlib import Path
import numpy as np,shapely as s,pyproj,json,csv,collections
root=Path(__file__).resolve().parents[1]/'outputs/spb-geodata'
tr=pyproj.Transformer.from_crs(4326,32636,always_xy=True)
def load(stem):
 path=next((root/'layers').glob(stem+'.geojson'))
 data=path.read_bytes()

 fs=[f for f in json.loads(data)['features'] if f['geometry']]
 return [f['properties'] for f in fs],s.transform([s.geometry.shape(f['geometry']) for f in fs],tr.transform,interleaved=False)
a,g=load('residential-continuous*v1.4.2')
t,l=load('residential-sections*v1.3.2')

b,h=load('basemap-buildings*v1.0.0')
_,water=load('basemap-water*v1.0.0')
emb={q['axis_id'] for q in a if q['is_embankment']}
parts={}
for f,geom in zip(a,g):
 for j,part in enumerate(s.get_parts(geom),1):parts[f['axis_id'],j]=part
all_t=t
t=[p for p in t if p['width_status']=='missing']
# Nine regularly spaced interior samples per section
owner=np.repeat(np.arange(len(t)),9)
seq=np.array([parts[f['axis_id'],f['part']] for f in t])[owner]
start=np.array([f['from_m'] for f in t])[owner]
span=np.array([f['to_m']-f['from_m'] for f in t])[owner]
d=start+span*np.tile((np.arange(9)+.5)/9,len(t))
def xy(at):return s.get_coordinates(s.line_interpolate_point(seq,np.maximum(0,at)))
pt=xy(d)
v=xy(d+3)-xy(d-3)
v/=np.linalg.norm(v,axis=1)[:,None]
norm=v[:,::-1]*[1,-1]
points=s.points(pt)
# First building in each direction
build=s.STRtree(s.get_parts(h))
wt=s.STRtree(s.get_parts(water))
def distances(sign,tree):
 rays=s.linestrings(np.stack([pt,pt+sign*norm*80],axis=1))
 i,j=tree.query(rays,predicate='intersects')
 dst=np.full(len(pt),np.inf)
 np.minimum.at(dst,i,s.distance(points[i],s.intersection(rays[i],tree.geometries[j])))
 return dst
bp,bm=distances(1,build),distances(-1,build)
wp,wm=distances(1,wt),distances(-1,wt)
raw=np.where((bp<wp)&(bm<wm)&(bp>.01)&(bm>.01),bp+bm,np.nan)
shore=np.where((wp<bp)&(bm<wm)&(bm>.01),wp+bm,np.where((wm<bm)&(bp<wp)&(bp>.01),wm+bp,np.nan))
def estimate(z):
 x=z[np.isfinite(z)]
 if len(x)<max(4,len(z)*.25):return None
 # Densest interval within 2 m of a sample, prefer the central value on ties
 x=np.sort(x)
 n=np.searchsorted(x,x+2,side='right')-np.searchsorted(x,x-2)
 peak=x[np.lexsort((abs(x-np.median(x)), -n))[0]]
 candidates=x[(n>=n.max()*.7)&(x<peak*.8)]
 center=peak if not len(candidates) else candidates[np.argmax([sum(abs(x-u)<=2) for u in candidates])]
 nearby=x[abs(x-center)<=2]
 return int(np.floor(np.median(nearby)+.5)),round(len(nearby)/len(z),3),round(float(np.median(x)),1)

groups={}
for i,p in enumerate(t):groups.setdefault(p['axis_id'],[]).append(i)
import hashlib,io
_,bound=load('analysis-boundary*v1.0.0')
audit=[]
updated={}
for aid,ix in groups.items():
 z=(shore if aid in emb else raw).reshape(-1,9)[ix].flatten()
 e=estimate(z)
 q=np.isin(owner,ix)
 distance=float(s.distance(points[q],bound[0].boundary).min())
 assert all(t[i]['width_group']==t[ix[0]]['width_group'] for i in ix)
 if e and distance<=80:
  assert aid not in emb
  updated[aid]=dict(street_width_m=e[0],width_status='review' if e[1]<.35 or e[0]>=45 or len(ix)<2 else 'estimated')
 audit.append([aid,t[ix[0]]['name'],round(distance,2),len(ix),len(z),int(np.isfinite(z).sum()),e[1] if e else None,e[2] if e else None,updated.get(aid,{}).get('street_width_m'),updated.get(aid,{}).get('width_status','missing')])
assert set(updated)=={'cont-0110','cont-0276','cont-0277'}
def save(path,data):
 if not path.exists():
  with path.open('xb') as fd:fd.write(data)
 assert path.read_bytes()==data
for name,ver,expected in [('continuous','1.4.2',3),('sections','1.3.2',40)]:
 stem='residential-'+name+'__spb-center__v'+ver
 new=stem[:-1]+'3'
 old=(root/'layers'/(stem+'.geojson')).read_bytes()
 prior=root/'current'/(stem+'__clean.geojson')
 if prior.exists():assert prior.read_bytes()==old
 doc=json.loads(old)
 doc['name']=doc['name'].replace(ver,ver[:-1]+'3')
 changes=0
 for f in doc['features']:
  p=f['properties']
  if p['axis_id'] in updated:
   assert p['street_width_m'] is None and p['embankment_width_m'] is None and p['width_status']=='missing'
   p.update(updated[p['axis_id']]);changes+=1
 assert changes==expected
 data=(json.dumps(doc,ensure_ascii=False,allow_nan=False,separators=(',',':'))+'\n').encode()
 for oldf,f in zip(json.loads(old)['features'],json.loads(data)['features'],strict=True):
  assert oldf['geometry']==f['geometry']
  assert {k for k in f['properties'] if f['properties'][k]!=oldf['properties'][k]}<={'street_width_m','width_status'}
 save(root/'layers'/(new+'.geojson'),data)
 save(root/'current'/(new+'__clean.geojson'),data)
 print(name,hashlib.sha256(data).hexdigest(),collections.Counter(f['properties']['width_status'] for f in doc['features']))
buf=io.StringIO()
writer=csv.writer(buf,delimiter=';')
writer.writerow('axis_id name min_boundary_m sections samples valid support median_m street_width_m width_status'.split())
writer.writerows(audit)
save(root/'reports/residential-width-edge-v1.3.3.csv',buf.getvalue().encode('utf-8-sig'))
print(buf.getvalue())
