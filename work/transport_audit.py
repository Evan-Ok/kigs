from pathlib import Path
import json, hashlib,collections,shapely as s,pyproj,numpy as np
from collections import Counter,defaultdict
base=Path('outputs/spb-geodata')
rep=base/'reports'
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
from osgeo import ogr
import csv
ogr.UseExceptions()
ogr.UseExceptions()
tr=pyproj.Transformer.from_crs(4326,32636,always_xy=True)
def project(g):return s.transform(g,tr.transform,interleaved=False)
files={n:next((base/'originals'/f'ingest-{n:04d}').iterdir()) for n in range(18,28)}
P={};G={};meta={}
for n,p in files.items():
 info=meta[n]=dict(file=p.name,sha256=sha(p),bytes=p.stat().st_size)
 if n==22:
  ds=ogr.Open(str(p));ly=ds.GetLayer(0)
  gg=[s.force_2d(s.from_wkb(bytes(f.GetGeometryRef().ExportToWkb()))) for f in ly]
  info['crs']='unknown'
 else:
  d=json.loads(p.read_bytes());ff=d['features']
  info['crs']=d['crs']['properties']['name']
  P[n]=[f['properties'] for f in ff]
  gg=[s.geometry.shape(f['geometry']) if f['geometry'] else None for f in ff]
  if info['crs'].endswith('CRS84'):gg=project(gg)
  fields=list(dict.fromkeys(k for r in P[n] for k in r))
  info['fields']={k:sum(r.get(k)!=None for r in P[n]) for k in fields}
 G[n]=np.array(gg)
 info.update(rows=len(gg),types=dict(Counter(g.geom_type if g is not None else 'null' for g in gg)),bounds=s.total_bounds(gg).round(2).tolist(),invalid=int(sum(~s.is_valid(gg)&~s.is_missing(gg))),empty=int(sum(s.is_empty(gg))),unique_nonempty=len(set(s.normalize([g for g in gg if g is not None and not g.is_empty]))))

def csvout(n,rows):
 with (rep/('transport-'+n+'.csv')).open('w',encoding='utf-8-sig',newline='') as f:
  w=csv.DictWriter(f,fieldnames=list(rows[0]),delimiter=';',lineterminator='\n');w.writeheader();w.writerows(rows)
def values(n,k):return set(r[k] for r in P[n])
stops={};events=defaultdict(list)
for r,g in zip(P[21],G[21]):
 key=r['stop_id']
 if key in stops:assert stops[key].equals(g)
 stops[key]=g;events[key].append(r)
assert len(stops)==len(set(stops.values()))
bufrows=[];matches=defaultdict(set)
for j,(r,h) in enumerate(zip(P[19],G[19])):
 inside={k for k,g in stops.items() if h.covers(g)}
 for k in inside:matches[k].add(j)
 assigned={k for k,ev in events.items() if any((e['NAME'],e['fid'])==(r['NAME'],r['fid']) for e in ev)}
 bufrows.append(dict(station=r['NAME'],fid=r['fid'],area_m2=round(h.area,1),assigned=len(assigned),inside=len(inside),routes_inside=len({e['route_id'] for k in inside for e in events[k]}),extra=','.join(sorted(inside-assigned)),outside=','.join(sorted(assigned-inside))))
csvout('buffers',bufrows)
csvout('stops',[dict(stop_id=k,stop_name=ev[0]['stop_name'],rows=len(ev),trips=len({r['trip_id'] for r in ev}),routes=','.join(sorted({str(r['route_id']) for r in ev})),assigned='|'.join(sorted({r['NAME'] for r in ev})),inside='|'.join(P[19][j]['NAME']+'#'+str(P[19][j]['fid']) for j in sorted(matches[k]))) for k,ev in sorted(events.items())])
by=defaultdict(list)
for r,g in zip(P[18],G[18]):by[r['NAME'],r['route_id']].append((r,g))
pairs={(r['NAME'],str(r['route_id'])) for r in P[21]}
maxrows=[]
for r,g in zip(P[25],G[25]):
 n=r['NAME'];a=[(t,x) for (sta,k),ev in by.items() if sta==n for t,x in ev if x is not None]
 mx=max(t['max_dist_km'] for t,x in a)
 maxrows.append(dict(station=n,route_id=r['route_id'],route_name=r['route_name'],reported_km=r['max_dist_km'],max_in_22=mx,geometry_km=round(g.length/1000,3),matches=any(t['route_id']==r['route_id'] and t['max_dist_km']==mx==r['max_dist_km'] and x.equals(g) for t,x in a)))
csvout('maxima',maxrows)
osm={n:{r['id']:g for r,g in zip(P[n],G[n])} for n in (20,26,27)}
dxf=s.get_parts(G[23])
def norm(gg):return set(s.normalize(s.set_precision(gg,.001)))
lineinfo={n:round(sum(s.length(G[n]))/1000,5) for n in [20,22,23,24,26,27]}
stats=dict(km=lineinfo,stop_ids=len(stops),trips=len(values(21,'trip_id')),routes=len(values(21,'route_id')),services=len(values(21,'service_id')),trip_stop_seq=len({(r['trip_id'],r['stop_id'],r['stop_sequence']) for r in P[21]}),buffer_hits=dict(Counter(len(matches[k]) for k in stops)),pairs=len(pairs),pairs_22=len(by),same_pairs=set(by)==pairs,one_valid_per_pair=sum(len(ev)==2 and sum(x is not None for t,x in ev)==1 for ev in by.values()),missing_both=sum(x is None and r['max_dist_km'] is None for r,x in zip(P[18],G[18])),max_verified=sum(r['matches'] for r in maxrows),trolley_in_bus=len(osm[20].keys()&osm[27].keys()),same_lines=sum(g.equals(osm[20][i]) for i,g in osm[27].items() if i in osm[20]),dxf_parts=len(dxf),same_dxf_mm=len(norm(dxf)&norm(G[22])),segment_ref=len(values(24,'Depthmap_Ref')),isolated=[r['Depthmap_Ref'] for r in P[24] if r['Connectivity']==0],length_errors=sum(abs(r['Segment_Length']-g.length)>.01 for r,g in zip(P[24],G[24])),short_segments=int(sum(s.length(G[24])<1)))
stats['tram_frequency']=dict(Counter(str(r['frequency']) for r in P[26]))
stats['invalid_integration']={k:sum(r[k]<0 for r in P[24]) for k in P[24][0] if k.startswith('T64_Integration') and 'Wgt' not in k}
(rep/'transport-inventory.json').write_text(json.dumps(dict(files=meta,checks=stats),ensure_ascii=False,indent=2),encoding='utf8')
print(stats['tram_frequency'])
tree=s.STRtree(G[23])
a,b=tree.query(s.line_interpolate_point(G[24],.5,normalized=True),predicate='dwithin',distance=.01)
assert sorted(a)==list(range(len(G[24])))
idx=b[np.argsort(a)]
assert all(g.difference(G[23][k].buffer(.01)).length<.001 for g,k in zip(G[24],idx))
fields={'choice':'T64_Choice','integration':'T64_Integration','connectivity':'Connectivity'}
for r in [400,800,2000,5000]:
 for k in ['choice','integration']:fields[f'{k}_{r}']=fields[k]+f'_R{r}_metric'
metrics=np.array([[r[k] for k in fields.values()] for r in P[24]],float)
metrics[metrics<0]=np.nan
names=np.array([P[23][k]['NAME'] or '' for k in idx])
def readgeo(p):return json.loads(p.read_bytes())['features']
def report(n,features):
 (rep/('transport-'+n+'.geojson')).write_text(json.dumps(dict(type='FeatureCollection',name=n,features=features),ensure_ascii=False,allow_nan=False),encoding='utf8')
def feat(g,props):return dict(type='Feature',geometry=g,properties=props)
def props(a):return {k:round(float(v),5) if np.isfinite(v) else None for k,v in zip(fields,a)}

segrows=[dict(ref=P[24][t]['Depthmap_Ref'],name=names[t],osm_id=P[23][k]['OSM_ID'],length_m=round(G[24][t].length,3),**props(metrics[t])) for t,k in enumerate(idx)]
csvout('segment-keys',segrows)
inv=pyproj.Transformer.from_crs(32636,4326,always_xy=True)
report('segments',[feat(s.geometry.mapping(g),p) for g,p in zip(s.transform(G[24],inv.transform,interleaved=False),segrows)])
def weighted(v,w):
 good=np.isfinite(v)
 return np.divide(np.nansum(v*w[:,None],axis=0),np.sum(good*w[:,None],axis=0),out=np.full(len(fields),np.nan),where=np.sum(good*w[:,None],axis=0)>0)
def byname(nn,values,weight):
 result=[]
 for n in sorted(set(nn)):
  if not n:continue
  mask=nn==n;w=weight[mask]
  if not w.sum():continue
  result.append(dict(name=n,matched_m=round(w.sum(),2),**props(weighted(values[mask],w))))
 return result
raw=byname(names,metrics,s.length(G[24]))
csvout('network-by-name',raw)
current=base/'current'
axes=readgeo(base/'layers/residential-continuous__spb-center__v1.2.1.geojson')
axnames=np.array([f['properties']['name'] for f in axes])
water=project([s.geometry.shape(f['geometry']) for f in readgeo(base/'layers/basemap-water__spb__v1.0.0.geojson')])
wt=s.STRtree(s.get_parts(water))
# Cross-sections at midpoints of equal intervals up to 4 m.
points=[];vectors=[];owners=[];weights=[]
for u,f in enumerate(axes):
 for g in s.get_parts(project(s.geometry.shape(f['geometry']))):
  N=int(np.ceil(g.length/4));w=g.length/N
  x=(np.arange(N)+.5)*w
  def pos(x):return s.get_coordinates(s.line_interpolate_point(g,x.clip(0,g.length)))
  points.extend(pos(x));vectors.extend(pos(x+3)-pos(x-3));owners.extend([u]*N);weights.extend([w]*N)
points=np.array(points);v=np.array(vectors);owners=np.array(owners);weights=np.array(weights)
v/=np.linalg.norm(v,axis=1)[:,None]
norm=v[:,::-1]*[1,-1]
rays=s.linestrings(np.stack([points-20*norm,points+20*norm],axis=1))
t,j=s.STRtree(G[24]).query(rays,predicate='intersects')
along=np.diff(s.get_coordinates(G[24]).reshape(-1,2,2),axis=1)[:,0]
along/=np.linalg.norm(along,axis=1)[:,None]
ok=(axnames[owners[t]]==names[j])&(abs(np.sum(v[t]*along[j],axis=1))>=np.cos(np.pi/6))
t,j=t[ok],j[ok]
xy=s.get_coordinates(s.intersection(rays[t],G[24][j]))
cross=s.linestrings(np.stack([points[t],xy],axis=1))
ok=np.ones(len(t),bool)
ok[wt.query(cross,predicate='intersects')[0]]=False
t,j=t[ok],j[ok]
# Each cross-section has one vote, average across parallel carriageways.
sums=np.zeros((len(points),len(fields)));counts=np.zeros_like(sums)
np.add.at(sums,t,np.nan_to_num(metrics[j]));np.add.at(counts,t,np.isfinite(metrics[j]))
scores=np.divide(sums,counts,out=np.full_like(sums,np.nan),where=counts>0)
linked=counts[:,0]>0
def summarize(use):
 w=weights[use];mask=linked[use];v=scores[use]
 return dict(length_m=round(w.sum(),2),matched_m=round(w[mask].sum(),2),coverage=round(w[mask].sum()/w.sum(),4),integration_coverage=round(w[np.isfinite(v[:,1])].sum()/w.sum(),4),**props(weighted(v,w)))
axisrows=[dict(axis_id=f['properties']['axis_id'],name=axnames[u],is_embankment=f['properties']['is_embankment'],**summarize(owners==u)) for u,f in enumerate(axes)]
report('residential-axes',[feat(f['geometry'],p) for f,p in zip(axes,axisrows)])
csvout('residential-axes',axisrows)
agg=[dict(name=n,**summarize(axnames[owners]==n)) for n in sorted(set(axnames))]
csvout('residential-by-name',agg)
print('tot',summarize(np.ones(len(points),bool)),len(agg),sum(row['coverage']>=.8 for row in axisrows),sum(not row['coverage'] for row in axisrows))
for label,rows in [('network',raw),('res',agg)]:
 eligible=[r for r in rows if r['matched_m']>=500 and min(r.get('coverage',1),r.get('integration_coverage',1))>=.8]
 print(label,len(eligible))
 for k in ['choice','integration','choice_800','integration_800']:
  order=sorted(eligible,key=lambda r:r[k] or 0,reverse=True)
  print(k,[(r['name'],round(r[k])) for r in order[:4]],next((i+1 for i,r in enumerate(order) if r['name']=='Невский проспект'),None))
print([r for r in agg if r['name']=='Невский проспект'])
mask=s.covers(G[19][next(i for i,r in enumerate(P[19]) if r['NAME']=='Театральная')],s.points(points))
areas=[dict(area=n,**summarize(m)) for n,m in [('Все оси',np.ones(len(points),bool)),('Буфер Театральной',mask),('1–10-я Советские',np.isin(axnames[owners],[f'{i}-я Советская улица' for i in range(1,11)]))]]
csvout('areas',areas)
print('areas',[(r['length_m'],r['choice'],r['integration'],r['choice_800'],r['integration_800']) for r in areas])
pool=[r.copy() for r in agg if r['matched_m']>=500 and min(r['coverage'],r['integration_coverage'])>=.8]
for k in ['choice','integration','choice_800','integration_800']:
 for rank,row in enumerate(sorted(pool,key=lambda r:r[k],reverse=True),1):row[k+'_rank']=rank
csvout('ranking',sorted(pool,key=lambda r:r['choice_rank']))
contrib=defaultdict(float)
for q,k in zip(t,j):contrib[owners[q],k]+=weights[q]/counts[q,0]
csvout('axis-segment-links',[dict(axis_id=axisrows[u]['axis_id'],ref=P[24][k]['Depthmap_Ref'],choice_weight_m=round(w,5)) for (u,k),w in sorted(contrib.items())])
assert abs(sum(contrib.values())-weights[linked].sum())<.01
# Conditional counts only. Combining service IDs would require a service calendar.
timetable=defaultdict(set)
for r in P[21]:
 timetable[r['stop_id'],r['route_id'],r['service_id'],r['direction_id']].add((r['trip_id'],r['stop_sequence']))
csvout('service-events',[dict(stop_id=k[0],route_id=k[1],service_id=k[2],direction_id=k[3],distinct_trip_sequence=len(v)) for k,v in sorted(timetable.items())])
