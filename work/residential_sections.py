from pathlib import Path
import numpy as np, shapely as s, pyproj,json,csv,hashlib
from shapely.ops import substring
base=Path('outputs/spb-geodata')
tr=pyproj.Transformer.from_crs(4326,32636,always_xy=True)
def load(name):
 p=base/'layers'/(name+'.geojson')
 assert p.read_bytes()==(base/'current'/(name+'__clean.geojson')).read_bytes()
 rows=json.loads(p.read_bytes())['features']
 return [f['properties'] for f in rows],s.transform([s.geometry.shape(f['geometry']) for f in rows],tr.transform,interleaved=False)
a,g=load('residential-continuous__spb-center__v1.3.0')
p,h=load('poi-nextgis__spb-center-plus-1km__v1.1.0')
_,b=load('analysis-boundary__spb-center__v1.0.0')
boundary=s.union_all(b)
lines,owners=s.get_parts(g,return_index=True)
# Count establishments once, independently of opening hours.
exclude=set('busking_spot ferry_terminal motorcycle_parking parcel_locker parking parking_entrance post_locker recycling waste_disposal bandstand dog_park fitness_station marina pitch playground attraction viewpoint'.split())
def eligible(t):
 return any(v.split('=')[-1] not in exclude and not v.startswith('SPORT=') for v in t['selection_basis'].split('; '))
idx=np.flatnonzero(s.covers(boundary,h)&np.array([eligible(t) for t in p]))
assert len(set(p[i]['poi_id'] for i in idx))==len(idx)
# Match to one nearest part within 30 m, breaking ties by source order.
(i,j),dist=s.STRtree(lines).query_nearest(h[idx],max_distance=30,return_distance=True)
order=np.lexsort((j,dist,i))
take=order[np.r_[True,np.diff(i[order])!=0]]
ii,jj,dd=idx[i[take]],j[take],dist[take]
along=s.line_locate_point(lines[jj],h[ii])
assert len(ii)==len(set(ii)) and max(dd)<=30
total=s.length(lines).sum()
mean=len(ii)*100/total
features=[];links=[];parts={}
for n,(line,owner) in enumerate(zip(lines,owners)):
 axis=a[owner]
 aid=axis['axis_id']
 part=parts[aid]=parts.get(aid,0)+1
 size=line.length
 count=max(1,int(np.floor(size/50+.5)))
 edges=np.linspace(0,size,count+1)
 mask=np.flatnonzero(jj==n)
 pos=along[mask]
 bins=np.minimum(count-1,np.searchsorted(edges,pos,side='right')-1)
 cuts=[line.coords[0],*(line.interpolate(x).coords[0] for x in edges[1:-1]),line.coords[-1]]
 for k,(lo,hi) in enumerate(zip(edges,edges[1:])):
  sid=f'{aid}-{part:02}-{k+1:03}'
  mid=(lo+hi)/2
  left=max(0,mid-200);right=min(size,mid+200)
  core=mask[bins==k]
  for t in core:links.append([sid,p[ii[t]]['poi_id'],round(dd[t],4),round(along[t],4)])
  num=int(np.count_nonzero((pos>=left)&(pos<=right)))
  density=100*num/(right-left)
  pr=dict(section_id=sid,axis_id=aid,name=axis['name'],part=part,from_m=round(lo,3),to_m=round(hi,3),
    length_m=round(hi-lo,3),window_m=round(right-left,3),poi_count=len(core),poi_window=num,
    poi_100m=round(density,5),poi_index=round(density/mean,5),center_pct=round(100*num/len(idx),6),
    choice=axis['choice'],choice_800=axis['choice_800'])
  sub=substring(line,lo,hi)
  xy=list(sub.coords);xy[0]=cuts[k];xy[-1]=cuts[k+1]
  geom=s.transform(s.LineString(xy),lambda x,y:tr.transform(x,y,direction='INVERSE'),interleaved=False)
  features.append(dict(type='Feature',geometry=s.geometry.mapping(geom),properties=pr))
assert len(links)==len(ii)==len({t[1] for t in links}) and len(parts)==222
stem='residential-sections__spb-center__v1.0.0'
out=base/'layers'/(stem+'.geojson')
raw=(json.dumps(dict(type='FeatureCollection',name=stem,features=features),ensure_ascii=False,allow_nan=False,separators=(',',':'))+'\n').encode()
check=json.loads(raw)['features']
gg=s.transform([s.geometry.shape(f['geometry']) for f in check],tr.transform,interleaved=False)
assert s.is_valid(gg).all() and (s.length(gg)>0).all() and abs(s.length(gg).sum()-total)<.001
assert len(check)==len({f['properties']['section_id'] for f in check})
assert sum(f['properties']['poi_count'] for f in check)==len(ii)
print(len(idx),len(ii),len(features),mean,total,sum(f['properties']['window_m']<400 for f in check),len(i)-len(take))
print(max((f['properties']['poi_window'],f['properties']['name']) for f in check if f['properties']['window_m']==400))
def save(path,data):
 if not path.exists():
  with path.open('xb') as fd:fd.write(data)
 assert path.read_bytes()==data
save(out,raw)
import io
buf=io.StringIO()
writer=csv.writer(buf,delimiter=';')
writer.writerow(['section_id','poi_id','distance_m','position_m'])
writer.writerows(links)
save(base/'reports/residential-sections-links-v1.0.0.csv',buf.getvalue().encode('utf-8-sig'))
save(base/'current'/(stem+'__clean.geojson'),raw)
print(hashlib.sha256(raw).hexdigest())
