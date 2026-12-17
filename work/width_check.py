from pathlib import Path
import numpy as np,shapely as s,pyproj,json,csv,collections
root=Path(__file__).resolve().parents[1]/'outputs/spb-geodata'
tr=pyproj.Transformer.from_crs(4326,32636,always_xy=True)
def load(stem):
 path=next((root/'layers').glob(stem+'.geojson'))
 data=path.read_bytes()
 assert next((root/'current').rglob(path.stem+'__clean.geojson')).read_bytes()==data
 fs=[f for f in json.loads(data)['features'] if f['geometry']]
 return [f['properties'] for f in fs],s.transform([s.geometry.shape(f['geometry']) for f in fs],tr.transform,interleaved=False)
a,g=load('residential-continuous*v1.3.0')
t,l=load('residential-sections*v1.2.0')
o,r=load('streets-without-embankments*v1.0.0')
b,h=load('buildings-enriched*v3.2.0')
_,water=load('basemap-water*v1.0.0')
print(len(a),len(t),set().union(*(p.keys() for p in a+t)))
assert not any('width' in k for p in a+t for k in p)
assert all(f['axis_id'] in {q['axis_id'] for q in a} for f in t)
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
def side(sign):
 rays=s.linestrings(np.stack([pt,pt+sign*norm*70],axis=1))
 i,j=build.query(rays,predicate='intersects')
 dst=np.full(len(pt),np.inf)
 np.minimum.at(dst,i,s.distance(points[i],s.intersection(rays[i],build.geometries[j])))
 rays=s.linestrings(np.stack([pt,pt+sign*norm*np.minimum(dst,70)[:,None]],axis=1))
 dst[wt.query(rays,predicate='intersects')[0]]=np.inf
 dst[dst<.01]=np.inf
 return dst
width=side(1)+side(-1)
_,other=load('basemap-buildings*v1.0.0')
build=s.STRtree(s.get_parts(s.make_valid(other)))
alt=side(1)+side(-1)
# Closest parallel same-name original geometry
i,j=s.STRtree(r).query(points,predicate='dwithin',distance=20)
x=s.line_locate_point(r[j],points[i])
u=s.get_coordinates(s.line_interpolate_point(r[j],x+3))-s.get_coordinates(s.line_interpolate_point(r[j],np.maximum(0,x-3)))
ok=(np.array([t[owner[k]]['name']==o[m]['name'] and t[owner[k]]['axis_id'] not in emb for k,m in zip(i,j)])) & (abs((u*v[i]).sum(1))>=.8660254*np.maximum(np.linalg.norm(u,axis=1),1e-6))
i,j=i[ok],j[ok]
dist=s.distance(points[i],r[j])
matched=np.full(len(pt),-1)
for k in np.lexsort((j,dist))[::-1]:matched[i[k]]=j[k]
groups=collections.defaultdict(list)
for k,sec in enumerate(owner):groups[t[sec]['axis_id']].append(k)
def med(arr):return round(float(np.median(arr)),2)
def summarize(f,ix):
 ix=np.array(ix)
 valid=ix[np.isfinite(width[ix])]
 row=dict(id=f.get('section_id',f['axis_id']),axis_id=f['axis_id'],name=f['name'],samples=len(ix),two_sides=len(valid))
 if f['axis_id'] in emb:return dict(row,status='embankment')
 altix=ix[np.isfinite(alt[ix])]
 if len(altix)*2>=len(ix):row['basemap_m']=med(alt[altix])
 if len(valid)*2<len(ix):return dict(row,status='few_sections')
 row.update(facade_m=med(width[valid]),iqr_m=round(float(np.ptp(np.percentile(width[valid],[25,75]))),2))
 for field,prefix in [('width_m','w'),('street_width_m','sw')]:
  pairs=[k for k in valid if matched[k]>=0 and o[matched[k]][field]!=None]
  row[prefix+'_n']=len(pairs)
  if len(pairs)*2<len(ix):continue
  old=np.array([o[matched[k]][field] for k in pairs])
  row[prefix+'_old_m']=med(old)
  row[prefix+'_diff_m']=med(width[pairs]-old)
  row[prefix+'_abs_m']=med(abs(width[pairs]-old))
  row[prefix+'_ids']=','.join(map(str,sorted(set(o[matched[k]]['segment_id'] for k in pairs))))
 row['status']='no_match' if 'sw_abs_m' not in row else 'review' if row['sw_abs_m']>3 else 'within_3m'
 return row
for name,rows in [('sections',[summarize(f,range(9*k,9*k+9)) for k,f in enumerate(t)]),('continuous',[summarize(f,groups[f['axis_id']]) for f in a])]:
 print(name,collections.Counter(x['status'] for x in rows))
 for pfx in ['w','sw']:
  vals=[x[pfx+'_abs_m'] for x in rows if pfx+'_abs_m' in x]
  print(pfx,len(vals),med(vals),sum(z>3 for z in vals))
 print([(z['id'],z['name'],z['facade_m'],z['sw_old_m'],z['iqr_m']) for z in sorted([x for x in rows if x['status']=='review' and x['iqr_m']<3],key=lambda q:-q['sw_abs_m'])[:5]])
 print('check',sum('basemap_m' in z and 'facade_m' in z for z in rows),sum('basemap_m' in z and 'facade_m' in z and abs(z['basemap_m']-z['facade_m'])<=1 for z in rows))
 print([(z['id'],z['name'],z['facade_m'],z['sw_old_m'],z['basemap_m'],z['w_old_m']) for z in rows if z['status']=='review' and 'basemap_m' in z and abs(z['basemap_m']-z['facade_m'])<1 and z['iqr_m']<2 and 5<z['sw_abs_m']<15][:5])
 path=root/'reports'/('width-check-'+name+'-2026-12-17.csv')
 with path.open('w',encoding='utf-8-sig',newline='') as stream:
  out=csv.DictWriter(stream,fieldnames=list(dict.fromkeys(k for x in rows for k in x)),delimiter=';')
  out.writeheader();out.writerows(rows)
for kind,ver in [('sections','1.2.0'),('continuous','1.3.0')]:
 name='width-check-'+kind+'-2026-12-17'
 src=next((root/'layers').glob('residential-'+kind+'*v'+ver+'.geojson'))
 doc=json.loads(src.read_bytes())
 doc['name']=name
 rows=list(csv.DictReader(open(root.as_posix()+'/reports/'+name+'.csv',encoding='utf-8-sig'),delimiter=';'))
 for f,row in zip(doc['features'],rows,strict=True):
  assert row['id']==f['properties'].get('section_id',f['properties']['axis_id'])
  f['properties']={k:(None if not v else float(v) if k.endswith('_m') else int(v) if k in ['samples','two_sides','w_n','sw_n'] else v) for k,v in row.items()}
 dst=Path(root.as_posix()+'/reports/'+name+'.geojson')
 dst.write_text(json.dumps(doc,ensure_ascii=False,allow_nan=False),encoding='utf8')
 print(len(json.loads(dst.read_bytes())['features']))
