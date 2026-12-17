from pathlib import Path
import numpy as np, shapely as s, pyproj,json,csv,hashlib
from shapely.ops import substring
base=Path('outputs/spb-geodata')
tr=pyproj.Transformer.from_crs(4326,32636,always_xy=True)
def load(name):
 p=base/'layers'/(name+'.geojson')

 rows=json.loads(p.read_bytes())['features']
 return [f['properties'] for f in rows],s.transform([s.geometry.shape(f['geometry']) for f in rows],tr.transform,interleaved=False)
a,g=load('residential-continuous__spb-center__v1.3.0')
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
stem='residential-sections__spb-center__v1.0.0'
new=stem.replace('1.0.0','1.1.0')
version=base/'layers'/(stem+'.geojson')
doc=json.loads(version.read_bytes())
doc['name']=new
byid={f['properties']['section_id']:f['properties'] for f in doc['features']}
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
  for t in core:links.append([sid,p[ii[t]]['full_id'],minutes[ii[t]],round(dd[t],4),round(along[t],4)])

  z=values[mask[(pos>=left)&(pos<=right)]]
  known=int(np.isfinite(z).sum())
  night=np.nansum(z)/60
  density=night*100/(right-left)
  pr=byid.pop(sid)
  assert abs(pr['window_m']-(right-left))<.001
  pr.update(hours_total=len(z),hours_known=known,night_h=round(night,5) if known else None,
            night_h_100m=round(density,5) if known else None,night_index=round(density/ref,5) if known else None)
assert not byid and len(links)==len(set(t[1] for t in links))==len(ii)
assert sum(t[2] or 0 for t in links)==round(hours*60)
raw=(json.dumps(doc,ensure_ascii=False,allow_nan=False,separators=(',',':'))+'\n').encode()
for old,f in zip(json.loads(version.read_bytes())['features'],json.loads(raw)['features'],strict=True):
 assert f['geometry']==old['geometry'] and old['properties'].items()<=f['properties'].items()
def save(path,data):
 if not path.exists():
  with path.open('xb') as fd:fd.write(data)
 assert path.read_bytes()==data

save(base/'layers'/(new+'.geojson'),raw)
buf=io.StringIO()
writer=csv.writer(buf,delimiter=';')
writer.writerow(['section_id','full_id','night_minutes','distance_m','position_m'])
writer.writerows(links)
save(base/'reports/residential-night-links-v1.1.0.csv',buf.getvalue().encode('utf-8-sig'))
save(base/'current'/(new+'__clean.geojson'),raw)
print(total,hours,ref,len(ii),np.isfinite(values).sum(),sum(values>0),hashlib.sha256(raw).hexdigest())
print(sum(f['properties']['night_index']==None for f in doc['features']))
for sid in ['cont-0285-01-005','cont-0190-01-010']:
 print(next(f['properties'] for f in doc['features'] if f['properties']['section_id']==sid))
