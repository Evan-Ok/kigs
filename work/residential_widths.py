from pathlib import Path
import numpy as np,shapely as s,pyproj,json,csv,collections
root=Path(__file__).resolve().parents[1]/'outputs/spb-geodata'
tr=pyproj.Transformer.from_crs(4326,32636,always_xy=True)
def load(stem):
 path=next((root/'layers').glob(stem+'.geojson'))
 data=path.read_bytes()

 fs=[f for f in json.loads(data)['features'] if f['geometry']]
 return [f['properties'] for f in fs],s.transform([s.geometry.shape(f['geometry']) for f in fs],tr.transform,interleaved=False)
a,g=load('residential-continuous*v1.3.0')
t,l=load('residential-sections*v1.2.0')

b,h=load('buildings-enriched*v3.2.0')
_,water=load('basemap-water*v1.0.0')
emb={q['axis_id'] for q in a if q['is_embankment']}
parts={}
for f,geom in zip(a,g):
 for j,part in enumerate(s.get_parts(geom),1):parts[f['axis_id'],j]=part
# Nine regularly spaced interior samples per section
owner=np.repeat(np.arange(len(l)),9)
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
build=s.STRtree(s.get_parts(s.make_valid(h)))
wt=s.STRtree(s.get_parts(water))
roads=json.loads((root/'originals/ingest-0013/highway.geojson').read_bytes())['features']
bridges=[f for f in roads if f['properties']['BRIDGE'] not in (None,'no') and f['geometry']]
bg=s.transform([s.geometry.shape(f['geometry']) for f in bridges],tr.transform,interleaved=False)
bt=s.STRtree(bg)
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
def cuts(line):
 hits=collections.defaultdict(list)
 for k in bt.query(line,predicate='dwithin',distance=32):
  name=bridges[k]['properties']['NAME'] or ''
  if 'мост' not in name.lower():continue
  for q in s.get_parts(bg[k]):
   ends=[s.Point(q.coords[i]) for i in [0,-1]]
   e=min(ends,key=line.distance)
   if line.distance(e)>32:continue
   at=line.project(e)
   tangent=np.array(line.interpolate(min(line.length,at+10)).coords[0])-np.array(line.interpolate(max(0,at-10)).coords[0])
   direction=np.diff(np.array([x.coords[0] for x in ends]),axis=0)[0]
   if abs(tangent@direction)>.82*np.linalg.norm(tangent)*np.linalg.norm(direction):continue
   hits[name].append(at)
 return sorted((float(np.median(v)),k) for k,v in hits.items())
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
groups=[]
for (aid,j),line in parts.items():
 idx=[k for k,f in enumerate(t) if (f['axis_id'],f['part'])==(aid,j)]
 labels={0:''}
 if aid in emb:
  for at,name in cuts(line):
   k=round(at/line.length*len(idx))
   if min(k-max(labels),len(idx)-k)*line.length/len(idx)>=120:labels[k]=name
 for num,(start,stop) in enumerate(zip(labels,[*list(labels)[1:],len(idx)]),1):
  ix=idx[start:stop]
  samples=(shore if aid in emb else raw).reshape(-1,9)[ix].flatten()
  groups.append((aid,j,num,ix,samples,labels[start]))

# Keep multipart ordinary streets together. Combine neighbouring similar waterfront stretches.
merged=[]
for aid,j,num,ix,z,cut in groups:
 if merged and merged[-1][0]==aid:
  prev=merged[-1]
  u,v=estimate(prev[4]),estimate(z)
  if aid not in emb or (u and v and abs(u[0]-v[0])<=2):
   prev[3].extend(ix)
   prev[4]=np.r_[prev[4],z]
   continue
 merged.append([aid,j,num,ix,z,cut])
groups=merged

import io,hashlib
stats=collections.defaultdict(list)
records=[]
for aid,j,num,ix,z,cut in groups:
 e=estimate(z)
 value=e[0] if e else None
 status='missing' if not e else 'review' if e[1]<.35 or value>=45 or len(ix)<2 else 'estimated'
 group=f'{aid}-w{len(stats[aid])+1:02}'
 length=sum(t[k]['length_m'] for k in ix)
 stats[aid].append((length,value,status))
 for k in ix:
  t[k].update(width_group=group,street_width_m=None if aid in emb else value,embankment_width_m=value if aid in emb else None,width_status=status)
 records.append([group,aid,t[ix[0]]['name'],cut,t[ix[0]]['section_id'],t[ix[-1]]['section_id'],round(length,2),len(z),int(np.isfinite(z).sum()),e[1] if e else None,e[2] if e else None,value,status])
for f in a:
 aid=f['axis_id']
 data=stats[aid]
 pairs=sorted((val,length) for length,val,status in data if val is not None)
 val=None
 if pairs:
  val=pairs[np.searchsorted(np.cumsum([x[1] for x in pairs]),sum(x[1] for x in pairs)/2)][0]
 status='missing' if val is None else 'review' if any(q[2]!='estimated' for q in data) else 'estimated'
 f.update(street_width_m=None if aid in emb else val,embankment_width_m=val if aid in emb else None,width_status=status,width_groups=len(data))
def save(p,raw):
 if not p.exists():
  with p.open('xb') as fd:fd.write(raw)
 assert p.read_bytes()==raw
for theme,prev,ver,rows in [('continuous','1.3.0','1.4.0',a),('sections','1.2.0','1.3.0',t)]:
 stem='residential-'+theme+'__spb-center__v'
 path=root/'layers'/(stem+prev+'.geojson')
 raw=path.read_bytes()
 prior=root/'current'/(path.stem+'__clean.geojson')
 if prior.exists():assert prior.read_bytes()==raw
 doc=json.loads(raw)
 doc['name']=doc['name'].replace(prev,ver)
 for f,row in zip(doc['features'],rows,strict=True):
  assert f['properties'].items()<=row.items()
  assert (row['street_width_m'] is not None)+(row['embankment_width_m'] is not None)==int(row['width_status']!='missing')
  f['properties']=row
 data=(json.dumps(doc,ensure_ascii=False,allow_nan=False,separators=(',',':'))+'\n').encode()
 for old,new in zip(json.loads(raw)['features'],json.loads(data)['features'],strict=True):
  assert old['geometry']==new['geometry']
 save(root/'layers'/(stem+ver+'.geojson'),data)
 save(root/'current'/(stem+ver+'__clean.geojson'),data)
 print(theme,doc['name'],len(rows),hashlib.sha256(data).hexdigest(),collections.Counter(u['width_status'] for u in rows))
 print([(k,sum(u[k]!=None for u in rows)) for k in ('street_width_m','embankment_width_m')])
buf=io.StringIO()
writer=csv.writer(buf,delimiter=';')
writer.writerow('width_group axis_id name start_bridge first_section last_section length_m samples valid support median_m width_m width_status'.split())
writer.writerows(records)
save(root/'reports/residential-width-groups-v1.3.0.csv',buf.getvalue().encode('utf-8-sig'))
print(len(records),collections.Counter(z[-1] for z in records))
