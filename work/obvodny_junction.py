import collections
from pathlib import Path
import numpy as np, shapely as s, pyproj,json,csv,hashlib
from shapely.ops import substring
base=Path('outputs/spb-geodata')
tr=pyproj.Transformer.from_crs(4326,32636,always_xy=True)
def load(name):
 p=base/'layers'/(name+'.geojson')

 rows=json.loads(p.read_bytes())['features']
 return [f['properties'] for f in rows],s.transform([s.geometry.shape(f['geometry']) for f in rows],tr.transform,interleaved=False)
import io
def fetch(key):
 return json.loads((base/'layers'/(key+'.geojson')).read_bytes())
ac='residential-continuous__spb-center__v1.4.1'
sc='residential-sections__spb-center__v1.3.1'
A=fetch(ac)
T=fetch(sc)
a,g=load(ac)
aid='cont-0121'
idx={p['axis_id']:i for i,p in enumerate(a)}
k=idx[aid]
line=g[k]
quay=g[idx['cont-0022']]
u,v=np.array(line.coords)[1:3]
hit=s.LineString([u,u+(u-v)]).intersection(quay)
assert hit.geom_type=='Point' and hit.distance(s.Point(u))<10
g[k]=s.LineString([hit.coords[0],*line.coords[1:]])
shift=line.length-g[k].length
assert 32<shift<34 and g[k].distance(quay)<1e-6
def inverse(pt):return tr.transform(*pt,direction='INVERSE')
A['features'][k]['geometry']['coordinates']=[inverse(hit.coords[0])]+A['features'][k]['geometry']['coordinates'][1:]
a[k].update(geom_len_m=round(g[k].length,2),link_m=round(g[k].length-a[k]['source_m'],2))
print('shorter',shift)
_,b=load('analysis-boundary__spb-center__v1.0.0')
boundary=s.union_all(b)
lines,owners=s.get_parts(g,return_index=True)
# Count establishments once, independently of opening hours.
exclude=set('busking_spot ferry_terminal motorcycle_parking parcel_locker parking parking_entrance post_locker recycling waste_disposal bandstand dog_park fitness_station marina pitch playground attraction viewpoint'.split())
def eligible(t):
 return any(v.split('=')[-1] not in exclude and not v.startswith('SPORT=') for v in t['selection_basis'].split('; '))
p,h=load('poi-nextgis__spb-center-plus-1km__v1.1.0')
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

poi_n=len(idx)
poi=[(j,d,p[i]['poi_id'],p[i]['AMENITY'] in {'pub','nightclub','bar'},r) for i,j,d,r in zip(ii,jj,along,dd)]
import re,io
# Same weekly grammar as derive_opening_flags.py
days=['Mo','Tu','We','Th','Fr','Sa','Su'];time_re=re.compile(r'^(?:(Mo|Tu|We|Th|Fr|Sa|Su)(?:-(Mo|Tu|We|Th|Fr|Sa|Su))?(?:,(Mo|Tu|We|Th|Fr|Sa|Su))?\s+)?((?:\d{1,2}:\d{2}-\d{1,2}:\d{2})(?:,\s*\d{1,2}:\d{2}-\d{1,2}:\d{2})*)$')
def parse(s):
 if not isinstance(s,str) or not s.strip():return None,'missing'
 if s.strip()=='24/7':return [[(0,1440)] for _ in range(7)],'24/7'
 week=[[] for _ in range(7)];covered=[False]*7
 for rule in s.split(';'):
  m=time_re.fullmatch(rule.strip())
  if not m:return None,'complex'
  start,end,extra,times=m.groups()
  if start:
   selected=list(range(days.index(start),days.index(end)+1)) if end and days.index(end)>=days.index(start) else ([i%7 for i in range(days.index(start),days.index(end)+8)] if end else [days.index(start)])
   if extra:selected.append(days.index(extra))
  else:selected=list(range(7))
  for item in times.split(','):
   a,b=item.strip().split('-')
   def minutes(x):
    h,mi=map(int,x.split(':'));assert 0<=h<=24 and 0<=mi<60 and (h<24 or mi==0);return h*60+mi
   try:a,b=minutes(a),minutes(b)
   except (ValueError,AssertionError):return None,'complex'
   if a==b:return None,'complex'
   for day in selected:
    covered[day]=True
    if b>a:week[day].append((a,b))
    else:week[day].append((a,1440));week[(day+1)%7].append((0,b))
 if not all(covered):pass
 return week,'parsed'

def night_minutes(text):
 week,status=parse(text)
 if week is None:return None
 total=0
 for intervals in week:
  end=0
  for start,stop in sorted(intervals):
   total+=max(0,min(stop,360)-max(start,end))
   end=max(end,stop)
 return total
for text,want in [('24/7',2520),('Fr 18:00-00:30',30),('Su 22:00-02:00; Mo 01:00-04:00',240),('Mo-Su 20:00-06:00',2520),('Mo 06:00-24:00',0),(None,None),('PH off',None)]:
 assert night_minutes(text)==want
p,h=load('opening-hours__spb__v1.1.0')
minutes=[night_minutes(t['opening_hours']) for t in p]
for t,m in zip(p,minutes):
 assert (None if m is None else m>0)==t['open_night']
 assert m is None or 0<=m<=2520
_,b=load('analysis-boundary__spb-center__v1.0.0')
boundary=s.union_all(b)
lines,owners=s.get_parts(g,return_index=True)

ex=set('atm bicycle_parking toilets vending_machine recycling payment_terminal charging_station parking_entrance parcel_locker photo_booth parking compressed_air bicycle_rental post_box bench waste_basket waste_disposal drinking_water telephone clock post_locker fountain shelter motorcycle_parking playground viewpoint'.split())
def eligible(t):return any(t[z] and t[z] not in ex for z in ('amenity','office','shop','leisure','tourism'))
idx=np.flatnonzero(s.covers(boundary,h)&np.array([eligible(t) for t in p]))
# Match to one nearest part within 30 m, breaking ties by source order.
(i,j),dist=s.STRtree(lines).query_nearest(h[idx],max_distance=30,return_distance=True)
order=np.lexsort((j,dist,i))
take=order[np.r_[True,np.diff(i[order])!=0]]
ii,jj,dd=idx[i[take]],j[take],dist[take]
along=s.line_locate_point(lines[jj],h[ii])
assert len(ii)==len(set(ii)) and max(dd)<=30
total=s.length(lines).sum()

values=np.array([minutes[i] for i in ii],float)
hours=np.nansum(values)/60
ref=hours*100/total

night=[(j,d,p[i]['full_id'],minutes[i],r) for i,j,d,r in zip(ii,jj,along,dd)]
water=load('basemap-water__spb__v1.0.0')[1]
wt=s.STRtree(s.get_parts(water))
seg=json.loads((base/'reports/transport-segments.geojson').read_bytes())['features']
G={24:s.transform([s.geometry.shape(f['geometry']) for f in seg],tr.transform,interleaved=False)}
names=np.array([f['properties']['name'] for f in seg])
metrics=np.array([[f['properties'][key] for key in ('choice','choice_800')] for f in seg],float)
points=[];vectors=[]
for geom in [g[k]]:
 N=int(np.ceil(geom.length/4))
 x=(np.arange(N)+.5)*geom.length/N
 def pos(x):return s.get_coordinates(s.line_interpolate_point(geom,x.clip(0,geom.length)))
 points.extend(pos(x));vectors.extend(pos(x+3)-pos(x-3))
points=np.array(points);v=np.array(vectors);owners=np.array(owners)
v/=np.linalg.norm(v,axis=1)[:,None]
norm=v[:,::-1]*[1,-1]
rays=s.linestrings(np.stack([points-20*norm,points+20*norm],axis=1))
t,j=s.STRtree(G[24]).query(rays,predicate='intersects')
along=np.diff(s.get_coordinates(G[24]).reshape(-1,2,2),axis=1)[:,0]
along/=np.linalg.norm(along,axis=1)[:,None]
ok=(a[k]['name']==names[j])&(abs(np.sum(v[t]*along[j],axis=1))>=np.cos(np.pi/6))
t,j=t[ok],j[ok]
xy=s.get_coordinates(s.intersection(rays[t],G[24][j]))
cross=s.linestrings(np.stack([points[t],xy],axis=1))
ok=np.ones(len(t),bool)
ok[wt.query(cross,predicate='intersects')[0]]=False
t,j=t[ok],j[ok]
# Each cross-section has one vote, average across parallel carriageways.
sums=np.zeros((len(points),2));counts=np.zeros_like(sums)
np.add.at(sums,t,np.nan_to_num(metrics[j]));np.add.at(counts,t,np.isfinite(metrics[j]))
scores=np.divide(sums,counts,out=np.full_like(sums,np.nan),where=counts>0)
linked=counts[:,0]>0

a[k].update(zip(['choice','choice_800'],np.nanmean(scores,axis=0).round(5)))
print(a[k])
A['features'][k]['properties']=a[k]

def save(path,data):
 if not path.exists():
  with path.open('xb') as fd:fd.write(data)
 assert path.read_bytes()==data
new=[]
groups=collections.defaultdict(list)
import bisect
for f in T['features']:
 p=f['properties']
 if p['axis_id']==aid:
  if p['section_id'].endswith('-001'):continue
  if p['section_id'].endswith('-002'):
   f['geometry']['coordinates']=[inverse(hit.coords[0]),inverse(line.coords[1])]+f['geometry']['coordinates'][1:]
  p.update(choice=a[k]['choice'],choice_800=a[k]['choice_800'])
 groups[p['axis_id'],p['part']].append(p)
 new.append(f)
T['features']=new
bars=sum(x[3] for x in poi)
print(total,len(poi),poi_n,bars,hours,len(night))
parts=collections.Counter()
links=[]
for j,(ln,o) in enumerate(zip(lines,owners)):
 axis=a[o]['axis_id']
 parts[axis]+=1
 rows=groups[axis,parts[axis]]
 edges=np.linspace(0,ln.length,len(rows)+1)
 if axis==aid:
  edges[1:]=np.linspace(0,line.length,11)[2:]-shift
 po=[x for x in poi if x[0]==j]
 ni=[x for x in night if x[0]==j]
 for _,d,key,val,dist in po+ni:
  sid=rows[min(len(rows)-1,bisect.bisect_right(edges,d)-1)]['section_id']
  links.append([sid,key,round(d,5),round(dist,5),val])
 for num,(p,lo,hi) in enumerate(zip(rows,edges,edges[1:])):
  if axis==aid:p.update(from_m=round(lo,3),to_m=round(hi,3),length_m=round(hi-lo,3))
  mid=(lo+hi)/2
  left=max(0,mid-200);right=min(ln.length,mid+200)
  w=right-left
  inside=[x for x in po if left<=x[1]<=right]
  core=[x for x in po if lo<=x[1] and (x[1]<hi or num==len(rows)-1)]
  z=[x[3] for x in ni if left<=x[1]<=right]
  valid=[v for v in z if v is not None]
  hsum=sum(valid)/60
  n=len(inside);bn=sum(x[3] for x in inside)
  p.update(window_m=round(w,3),poi_count=len(core),poi_window=n,poi_100m=round(n*100/w,5),poi_index=round(n*total/w/len(poi),5),center_pct=round(100*n/poi_n,6),
    bars_count=sum(x[3] for x in core),bars_window=bn,bars_100m=round(100*bn/w,5),bars_index=round(bn*total/w/bars,5),
    hours_total=len(z),hours_known=len(valid),night_h=round(hsum,5) if valid else None,night_h_100m=round(hsum*100/w,5) if valid else None,night_index=round(hsum*total/w/hours,5) if valid else None)
assert sum(f['properties']['poi_count'] for f in new)==len(poi)
assert sum(f['properties']['bars_count'] for f in new)==bars
print('no hours',sum(f['properties']['night_h']==None for f in new))
for doc,stem,out in [(A,ac,ac[:-1]+'2'),(T,sc,sc[:-1]+'2')]:
 doc['name']=doc['name'].replace(stem[-5:],out[-5:])
 previous={f['properties'].get('section_id',f['properties']['axis_id']):f for f in fetch(stem)['features']}
 for f in doc['features']:
  p=f['properties']
  assert p['axis_id']!='cont-0033'
  if p['axis_id']!=aid:assert f['geometry']==previous[p.get('section_id',p['axis_id'])]['geometry']
 geoms=s.transform([s.geometry.shape(f['geometry']) for f in doc['features']],tr.transform,interleaved=False)
 print(out,len(geoms),s.length(geoms).sum())
 assert s.is_valid(geoms).all() and abs(s.length(geoms).sum()-total)<.001
 raw=(json.dumps(doc,ensure_ascii=False,allow_nan=False,separators=(',',':'))+'\n').encode()
 save(base/'layers'/(out+'.geojson'),raw)
 save(base/'current'/(out+'__clean.geojson'),raw)
buf=io.StringIO()
writer=csv.writer(buf,delimiter=';')
writer.writerow(['section_id','poi_id_or_full_id','position_m','distance_m','is_bar_or_night_minutes'])
writer.writerows(links)
save(base/'reports/residential-links-v1.3.2.csv',buf.getvalue().encode('utf-8-sig'))
