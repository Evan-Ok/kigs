"""Direct residential frontage and exposure, version 1.5.0. Python QGIS 3.44."""
from pathlib import Path
import collections, csv, io, json, hashlib, sys
import numpy as np
import shapely as s
import pyproj

base = Path(__file__).resolve().parents[1] / 'outputs/spb-geodata'
src = 'residential-sections__spb-center__v1.4.0'
dst = 'residential-sections__spb-center__v1.5.0'
tr = pyproj.Transformer.from_crs(4326,32636,always_xy=True)

def read(stem):
    return json.loads((base/'layers'/(stem+'.geojson')).read_bytes())

def geom(fs):
    return s.transform([s.geometry.shape(f['geometry']) for f in fs],tr.transform,interleaved=False)

doc = read(src)
ps = [f['properties'] for f in doc['features']]
roads = geom(doc['features'])
n = len(roads)
assert n==len({p['section_id'] for p in ps})==2007
axes = read('residential-continuous__spb-center__v1.4.3')['features']
land = {f['properties']['axis_id']: f['properties']['is_embankment'] for f in axes}
axis_ids = np.array([p['axis_id'] for p in ps])
bank = np.array([land[i] for i in axis_ids],bool)
boundary = s.union_all(geom(read('analysis-boundary__spb-center__v1.0.0')['features']))
s.prepare(boundary)
water = s.STRtree(s.get_parts(geom(read('basemap-water__spb__v1.0.0')['features'])))
all_b = read('buildings-enriched__spb-center__v3.2.0')['features']
budget = {f['properties']['building_id']: f['properties']['population_estimate']
          for f in all_b if f['properties']['is_living'] is True}
assert len(all_b)==6297 and len(budget)==3044 and sum(budget.values())==184130
skip = {'roof','bridge','gazebo'}
b = [f for f in all_b if f['properties']['building'] not in skip]
footprints = s.make_valid(geom(b))
keys = [f['properties']['building_id'] for f in b]
status = [f['properties']['is_living'] for f in b]
assert set(status)=={True,False}
# Additional contours are obstacles with unknown use and population.
external = read('basemap-buildings__spb__v1.0.0')['features']
ext = geom(external)
candidates = np.where(~s.covers(boundary,s.point_on_surface(ext)) &
                      s.intersects(boundary.buffer(100),ext))[0]
extra = s.make_valid(ext[candidates])
dup = s.STRtree(footprints).query(s.point_on_surface(extra),predicate='within')[0]
keep = np.array([external[k]['properties']['BUILDING'] not in skip for k in candidates])
keep[dup] = False
keys += ['basemap-row-'+str(i+1) for i in candidates[keep]]
status = np.array(status+[-1]*sum(keep),int)
build = s.STRtree(np.r_[footprints,extra[keep]])
assert len(build.geometries)==len(keys)==len(status)
# The archive supplies street competitors even outside the residential selection.
rs = json.loads((base/'originals/ingest-0013/highway.geojson').read_bytes())['features']
rs = [f for f in rs if f['geometry'] and f['properties']['HIGHWAY'] not in
      ('track','cycleway','raceway','motorway','motorway_link') and
      not f['properties']['BRIDGE'] and not f['properties']['TUNNEL']]
full,ix = s.get_parts(geom(rs),return_index=True)
take = s.intersects(boundary.buffer(65),full)&(s.length(full)>.1)
full, ix = full[take],ix[take]
fullnames = np.array([rs[i]['properties']['NAME'] or ('way-'+str(rs[i]['properties']['OSM_ID'])) for i in ix])
rn = np.array([p['name'] for p in ps])
names = np.r_[rn,fullnames]
net = np.r_[roads,full]
lengths = s.length(net)
cells = np.ceil(lengths/2).astype(int)
step = lengths/cells
owner = np.repeat(np.arange(len(net)),cells)
at = (np.arange(len(owner))-np.repeat(np.cumsum(cells)-cells,cells)+.5)*step[owner]
def pos(lines,d):
    return s.get_coordinates(s.line_interpolate_point(lines,np.maximum(d,0)))
def direction(lines,d):
    v=pos(lines,d+2)-pos(lines,d-2)
    return v/np.maximum(np.linalg.norm(v,axis=1)[:,None],1.e-10)
xy = pos(net[owner],at)
u = direction(net[owner],at)
points = s.points(xy)
work = owner<n
# Mask full-network samples already represented by a residential axis.
first_ext = int(work.sum())
i,j = s.STRtree(roads).query(points[first_ext:],predicate='dwithin',distance=25)
i+=first_ext
same = names[owner[i]]==rn[j]
i,j = i[same],j[same]
loc = s.line_locate_point(roads[j],points[i])
vec = direction(roads[j],loc)
off = xy[i]-pos(roads[j],loc)
match = (abs((vec*u[i]).sum(1))>=np.cos(np.pi/6)) & (abs((off*vec).sum(1))<=1)
inc = np.ones(len(owner),bool)
inc[i[match]]=False
owner,at,xy,u,points,work = [x[inc] for x in (owner,at,xy,u,points,work)]
left = np.column_stack((-u[:,1],u[:,0]))
street = s.STRtree(net)
print('working and remaining km',lengths[:n].sum()/1000,step[owner[~work]].sum()/1000,flush=True)

def nearest(tree,rays):
    i,j = tree.query(rays,predicate='intersects')
    d = s.distance(points[i],s.intersection(rays[i],tree.geometries[j]))
    order = np.lexsort((j,d,i))
    take = order[np.r_[True,np.diff(i[order])!=0]]
    hit = np.full(len(points),-1)
    distance = np.full(len(points),np.inf)
    hit[i[take]]=j[take]
    distance[i[take]]=d[take]
    return hit,distance

def rays(sign,limit):
    return s.linestrings(np.stack([xy,xy+sign*left*limit],axis=1))

water_dist = np.stack([nearest(water,rays(sign,120))[1] for sign in [1,-1]])
coast = np.sign(np.minimum(water_dist[1],121)-np.minimum(water_dist[0],121))
votes = np.bincount(owner[work],weights=coast[work],minlength=n)
water_side = np.sign(votes)
for k in np.flatnonzero(bank & (water_side==0)):
    water_side[k] = np.sign(sum(votes[i] for i,p in enumerate(ps)
                                if p['width_group']==ps[k]['width_group']))
assert not np.any(bank & (water_side==0))
observations=[]
for side,sign in enumerate([1,-1]):
    ray = rays(sign,40.)
    hit,d = nearest(build,ray)
    i,j = street.query(ray,predicate='intersects')
    # Ignore same-name carriageways on merged working axes. On the other
    # network only the nearest carriageway receives a given side.
    other = ((names[owner[i]]!=names[j]) |
             ((~work[i]) & (j>=n) & (j!=owner[i])))
    i,j = i[other],j[other]
    block = np.full(len(points),np.inf)
    np.minimum.at(block,i,s.distance(points[i],s.intersection(ray[i],net[j])))
    ok = (hit>=0)&(d>.1)&(d<block)&(d<water_dist[side])
    ok[work] &= ~bank[owner[work]] | (water_side[owner[work]]==-sign)
    for k in np.flatnonzero(ok):
        observations.append((int(owner[k]),side,int(hit[k]),float(at[k])))
print('observations',len(observations),flush=True)
# Denominator: projected frontage on ALL streets. Keep minor contacts separate
# rather than reallocating their shares to the retained network.
def allocations(observations):
    total = collections.Counter()
    by_street = collections.Counter()
    for i,_,j,_ in observations:
        if status[j]==1:
            total[j]+=step[i]
            by_street[j,names[i]]+=step[i]
    return total,by_street
total,by_street = allocations(observations)
pops = np.array([budget.get(k,0) for k in keys])
# Allocate fractional people. Windows integrate these weights, never additional people.
balance = collections.defaultdict(lambda:np.zeros(3))
contacts = collections.Counter()
per_cell = np.zeros((int(cells[:n].sum()),6))
starts = np.r_[0,np.cumsum(cells[:n])]
for i,side,j,d in observations:
    w=step[i]
    pop=0.
    short=False
    if status[j]==1:
        short=by_street[j,names[i]]<6
        pop=pops[j]*w/total[j]
        balance[keys[j]][2 if short else int(i>=n)]+=pop
    # Surface, both on-model and outside, can be independently audited by building.
    if i<n or status[j]==1:
        contacts[i,side,j]+=1
    if i>=n: continue
    cell=per_cell[starts[i]+int(d/w)]
    if status[j]<0:
        cell[2]+=w
    else:
        cell[0]+=w
        if status[j]==1:
            cell[1]+=w
            if short:
                cell[4]+=w
            else:
                cell[3]+=pop
                cell[5]+=w
F=np.add.reduceat(per_cell,starts[:-1],axis=0)
assert np.all(F[:,0]+F[:,2]<=lengths[:n]*(2-bank.astype(int))+1e-6)
assert np.all(F[:,1]<=F[:,0]+1e-6) and np.allclose(F[:,4]+F[:,5],F[:,1])
all_rows=[]
seen={keys[j] for j in total}
for bid,n_people in budget.items():
    selected,other,weak=balance[bid]
    unseen=n_people if bid not in seen else 0
    assert abs(n_people-selected-other-weak-unseen)<1.e-6
    all_rows.append((bid,n_people,selected,other,weak,unseen))
totals=np.array([r[1:] for r in all_rows]).sum(axis=0)
assert abs(F[:,3].sum()-totals[1])<1.e-6
assert abs(totals[0]-totals[1:].sum())<1.e-6
# Continuous moving windows on each part using the actual boundaries of sample cells.
parts=collections.defaultdict(list)
windows=np.zeros_like(F)
win_len=np.zeros(n)
for i,p in enumerate(ps):
    parts[p['axis_id'],p['part']].append(i)
for part,inds in parts.items():
    inds.sort(key=lambda i:ps[i]['from_m'])
    edges=np.r_[0.,np.cumsum(lengths[inds])]
    assert np.allclose(edges[:-1],[ps[i]['from_m'] for i in inds],atol=.001,rtol=0)
    mid=(edges[:-1]+edges[1:])/2
    lo,hi=np.maximum(0,mid-200),np.minimum(edges[-1],mid+200)
    assert np.allclose(hi-lo,[ps[i]['window_m'] for i in inds],atol=.001,rtol=0)
    pos=np.r_[0.,np.cumsum(np.repeat(step[inds],cells[inds]))]
    mass=np.concatenate([per_cell[starts[i]:starts[i+1]] for i in inds]).cumsum(0)
    assert np.allclose(mass[-1],F[inds].sum(axis=0))
    for k in range(F.shape[1]):
        cum=np.r_[0.,mass[:,k]]
        windows[inds,k]=np.interp(hi,pos,cum)-np.interp(lo,pos,cum)
    assert np.all(hi>lo)
    win_len[inds]=hi-lo
windows[abs(windows)<1.e-8]=0.
# Road length is the denominator of a linear density. Unknown frontage is not nonresidential.
def density(row,size):
    known,res,unknown,people,weak,accepted=row
    if known<=0 or (weak>0 and accepted==0):return None
    return people*100/size
def rnd(x,digits=4):
    return None if x is None else round(float(x),digits)
ref=F[:,3].sum()*100/lengths[:n].sum()
for i,p in enumerate(ps):
    known,res,unknown,people,weak,accepted=F[i]
    raw=density(F[i],lengths[i])
    smoothed=density(windows[i],win_len[i])
    p.update(front_known_m=rnd(known),front_unknown_m=rnd(unknown),res_front_m=rnd(res),
             res_front_pct=rnd(res*100/known if known else None,2),
             res_edge_pct=rnd(res*100/(lengths[i]*(1 if bank[i] else 2)) if known and not unknown else None,2),
             win_unknown_m=rnd(windows[i,2]),res_win_pct=rnd(windows[i,1]*100/windows[i,0] if windows[i,0] else None,2),
             pop_est=rnd(people if raw is not None else None,6),
             pop_100m=rnd(raw),pop_win_100m=rnd(smoothed),
             pop_index=rnd(smoothed/ref if smoothed is not None else None,5))
for k in ['pop_est','pop_100m','pop_win_100m','pop_index','res_front_pct','res_edge_pct','res_win_pct']:
    x=np.array([p[k] for p in ps],float)
    print(k,'missing',np.isnan(x).sum(),'p',np.nanpercentile(x,[0,10,50,90,100]))
    assert np.nanmin(x)>=0 and (not k.endswith('_pct') or np.nanmax(x)<=100)
print('totals',totals,'frontage',F.sum(axis=0),'reference',ref)
print('mixed',sum(sel>0 and other>0 for _,_,sel,other,weak,unseen in all_rows))
print('houses',len(total),sum(1 for selected,_,_ in balance.values() if selected>0))
print('top',[(ps[i]['name'],ps[i]['section_id'],ps[i]['pop_win_100m'],ps[i]['res_front_pct']) for i in np.argsort(np.nan_to_num([p['pop_win_100m'] or 0 for p in ps]))[-5:]])
# Complete reconciliation for all original houses and their road contacts.
def csv_data(fields,rows):
    buf=io.StringIO()
    out=csv.writer(buf,delimiter=';')
    out.writerow(fields.split())
    out.writerows(rows)
    return buf.getvalue().encode('utf-8-sig')

def contact_rows():
    for (i,side,j),hits in sorted(contacts.items()):
        span=hits*step[i]
        value=None
        if status[j]==1:
            value=pops[j]*span/total[j]
            target='short' if by_street[j,names[i]]<6 else ('selected' if i<n else 'other')
        else:
            target='unknown' if status[j]<0 else 'non_residential'
        yield (ps[i]['section_id'] if i<n else '', names[i],side_name[side],
               None if i<n else rs[ix[i-n]]['properties']['OSM_ID'],keys[j],target,hits,
               rnd(span,6),rnd(value,8))
side_name=('left','right')
contact_data=csv_data('section_id road side other_osm_id building_key allocation hits projected_m population_share',contact_rows())
balances=csv_data('building_id population_estimate selected other_streets short_contact no_contact',
                  ((bid,people,rnd(r,8),rnd(o,8),rnd(weak,8),rnd(unseen,8)) for bid,people,r,o,weak,unseen in all_rows))
check=collections.Counter()
for row in csv.DictReader(io.StringIO(contact_data.decode('utf-8-sig')),delimiter=';'):
    if row['allocation']=='selected':
        check[row['section_id']]+=float(row['population_share'])
for p in ps:
    assert abs(check[p['section_id']]-(p['pop_est'] or 0))<.00001
assert abs(sum(p['pop_est'] or 0 for p in ps)-totals[1])<.001
assert abs(sum(p['res_front_m'] for p in ps)-np.sum(F[:,1]))<.01
# Test how much frontage-length screening changes the allocated total.
sensitivity={str(c):rnd(sum(pops[j]*step[i]/total[j] for i,_,j,_ in observations
                          if i<n and status[j]==1 and by_street[j,names[i]]>=c),3)
             for c in [0,4,6,8]}
doc['name']=dst
raw=(json.dumps(doc,ensure_ascii=False,allow_nan=False,separators=(',',':'))+'\n').encode()
for before,after in zip(read(src)['features'],json.loads(raw)['features'],strict=True):
    assert before['geometry']==after['geometry']
    assert before['properties'].items()<=after['properties'].items()
previous_fields=set(read(src)['features'][0]['properties'])
summary=dict(sha256=hashlib.sha256(raw).hexdigest(),sections=n,model_length_m=rnd(lengths[:n].sum()),
             baseline_per_100m=rnd(ref,7),population=dict(zip(
             ['building_total','selected','other_streets','short_contact','no_contact'],totals.round(6).tolist())),
             buildings_positive_selected=sum(int(r>0) for _,_,r,_,_,_ in all_rows),
             buildings_positive_mixed=sum(int(r>0 and o>0) for _,_,r,o,_,_ in all_rows),
             overstatement_if_all_selected=rnd(sum(m-r for _,m,r,_,_,_ in all_rows if r>0)),
             short_threshold_sensitivity_m=sensitivity,
             known_m=rnd(F[:,0].sum()),residential_m=rnd(F[:,1].sum()),unknown_m=rnd(F[:,2].sum()),
             residential_pct=rnd(100*F[:,1].sum()/F[:,0].sum()),
             partial_sections=int(sum(F[:,2]>0)),partial_windows=int(sum(windows[:,2]>0)),
             missing={k:sum(p[k] is None for p in ps) for k in ps[0] if k not in previous_fields})
print(json.dumps(summary,ensure_ascii=False))
if '--write' in sys.argv:
    def save(path,data):
        if not path.exists():
            with path.open('xb') as fd:fd.write(data)
        assert path.read_bytes()==data
    old=base/'current'/(src+'__clean.geojson')
    if old.exists():assert old.read_bytes()==(base/'layers'/(src+'.geojson')).read_bytes()
    save(base/'layers'/(dst+'.geojson'),raw)
    save(base/'reports/residential-front-links-v1.5.0.csv',contact_data)
    save(base/'reports/residential-population-balance-v1.5.0.csv',balances)
    save(base/'reports/residential-population-v1.5.0.json',(json.dumps(summary,indent=2)+'\n').encode())
    save(base/'current'/(dst+'__clean.geojson'),raw)
