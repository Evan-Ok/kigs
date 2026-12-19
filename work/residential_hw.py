"""Section H/W, v1.4.0. Run in Python QGIS. Use --write to publish immutable files."""
from pathlib import Path
import collections, csv, hashlib, io, json, sys
import numpy as np
import pyproj
import shapely as s

base = Path(__file__).resolve().parents[1] / 'outputs/spb-geodata'
src = 'residential-sections__spb-center__v1.3.3'
dst = 'residential-sections__spb-center__v1.4.0'
floor_m = 3.5
tr = pyproj.Transformer.from_crs(4326, 32636, always_xy=True)

def read(stem):
    return json.loads((base/'layers'/(stem+'.geojson')).read_bytes())

def geometries(features):
    return s.transform([s.geometry.shape(f['geometry']) for f in features],
                       tr.transform, interleaved=False)

doc = read(src)
sections = doc['features']
ps = [f['properties'] for f in sections]
seg = geometries(sections)
assert len(ps) == len({p['section_id'] for p in ps}) == 2007
axes = read('residential-continuous__spb-center__v1.4.3')['features']
land = {f['properties']['axis_id']: f['properties']['is_embankment'] for f in axes}
bank = np.array([land[p['axis_id']] for p in ps],bool)
width = np.array([p['embankment_width_m' if is_bank else 'street_width_m']
                  for p,is_bank in zip(ps,bank)],float)
assert np.all((width>0) | np.isnan(width))
length = s.length(seg)
assert np.max(np.abs(length - [p['length_m'] for p in ps])) < .002
# Equal-length intervals. Midpoints avoid double sampling at shared endpoints.
count = np.ceil(length/2).astype(int)
idx = np.repeat(np.arange(len(ps)),count)
step = length/count
dist = (np.arange(len(idx))-np.repeat(np.cumsum(count)-count,count)+.5)*step[idx]
def coords(at):
    return s.get_coordinates(s.line_interpolate_point(seg[idx],np.clip(at,0,length[idx])))
xy = coords(dist)
v = coords(dist+2)-coords(dist-2)
v /= np.linalg.norm(v,axis=1)[:,None]
left = np.column_stack((-v[:,1],v[:,0]))
assert np.isfinite(left).all()
pt = s.points(xy)
boundary = s.union_all(geometries(read('analysis-boundary__spb-center__v1.0.0')['features']))
water = s.STRtree(s.get_parts(geometries(read('basemap-water__spb__v1.0.0')['features'])))
b = read('buildings-enriched__spb-center__v3.2.0')['features']
assert len(b)==6297
imputed = {r['building_id'] for r in csv.DictReader(
    (base/'reports/buildings-enriched-floor-changes-v3.0.1.csv').open(encoding='utf-8-sig'))
    if r['action']=='imputed_from_neighbors'}
assert len(imputed)==187
skip = {'roof','bridge','gazebo'}
b = [f for f in b if f['properties']['building'] not in skip]
footprints = s.make_valid(geometries(b))
keys = [f['properties']['building_id'] for f in b]
levels = [f['properties']['building:levels'] for f in b]
origin = ['imputed' if k in imputed else 'enriched' for k in keys]
# Supplement only outside the analysis area. Do not duplicate footprints from enriched.
ext = json.loads(next((base/'originals/ingest-0013').glob('buildings_with_data*.geojson')).read_bytes())['features']
external = geometries(ext)
s.prepare(boundary)
candidates = np.where(~s.covers(boundary,s.point_on_surface(external)) &
                      s.intersects(boundary.buffer(100),external))[0]
extra = s.make_valid(external[candidates])
dup = s.STRtree(footprints).query(s.point_on_surface(extra), predicate='within')[0]
keep = np.ones(len(extra),bool)
keep[dup] = False
for i,k in enumerate(candidates):
    q = ext[k]['properties']
    if not keep[i] or q['BUILDING'] in skip:
        keep[i]=False
        continue
    lev = q['levels_real']
    levels.append(lev if lev is not None and lev>0 else np.nan)
    keys.append('ingest-0013-fid-'+str(q['fid']))
    origin.append('outside')
levels = np.array(levels,float)
assert np.nanmin(levels)>0
build = s.STRtree(np.r_[footprints,extra[keep]])
assert len(build.geometries)==len(keys)==len(set(keys))

def first(tree,rays):
    i,j = tree.query(rays,predicate='intersects')
    d = s.distance(pt[i],s.intersection(rays[i],tree.geometries[j]))
    order = np.lexsort((j,d,i))
    take = order[np.r_[True,np.diff(i[order])!=0]]
    hit = np.full(len(pt),-1)
    distance = np.full(len(pt),np.inf)
    hit[i[take]]=j[take]
    distance[i[take]]=d[take]
    return hit,distance

def rays(sign,limit):
    return s.linestrings(np.stack([xy,xy+sign*left*np.broadcast_to(limit,(len(pt),))[:,None]],axis=1))

# On a quay select the land side by the nearer water on the two normals.
water_dist = np.stack([first(water,rays(sign,120))[1] for sign in [1,-1]])
coast = np.sign(np.minimum(water_dist[1],121)-np.minimum(water_dist[0],121))
votes = np.bincount(idx,weights=coast)
water_side = np.sign(votes)
# For an ambiguous section use the prevailing direction within its width group.
for k in np.flatnonzero(bank & (water_side==0)):
    water_side[k] = np.sign(sum(votes[i] for i,p in enumerate(ps)
                                if p['width_group']==ps[k]['width_group']))
limit = np.minimum(60.,np.nan_to_num(width+5,nan=30.))
street_tree = s.STRtree(geometries(axes))
axis_ids = np.array([f['properties']['axis_id'] for f in axes])
sample_axis = np.array([p['axis_id'] for p in ps])[idx]
sides = []
links = []
for side,sign in enumerate([1,-1]):
    ray = rays(sign,limit[idx])
    hit,d = first(build,ray)
    # Stop at an intervening street axis.
    ii,jj = street_tree.query(ray,predicate='intersects')
    other = axis_ids[jj]!=sample_axis[ii]
    ii,jj = ii[other],jj[other]
    block = np.full(len(pt),np.inf)
    np.minimum.at(block,ii,s.distance(pt[ii],s.intersection(ray[ii],street_tree.geometries[jj])))
    ok = (d<block)&(hit>=0)&(d>.01)&(d<water_dist[side])
    ok &= ~bank[idx] | (water_side[idx]==-sign)
    # A missing height on the first outline is not replaced by a building behind it.
    good = ok & np.isfinite(levels[hit])
    n = np.bincount(idx[good],minlength=len(ps))
    sums = np.bincount(idx[good],weights=levels[hit[good]]*floor_m,minlength=len(ps))
    means = np.divide(sums,n,out=np.full(len(ps),np.nan),where=n>0)
    sides.append(means)
    for (row,j),amount in sorted(collections.Counter(zip(idx[ok],hit[ok])).items()):
        links.append([ps[row]['section_id'],('left','right')[side],keys[j],origin[j],
                      float(levels[j]) if np.isfinite(levels[j]) else None,
                      amount,count[row],round(amount*step[row],4)])

sides=np.array(sides)
nsides=np.isfinite(sides).sum(axis=0)
assert np.all(nsides[bank]<=1)
height=np.divide(np.nansum(sides,axis=0),nsides,out=np.full(len(ps),np.nan),where=nsides>0)
ratio=height/width
def rounded(x,n=3):
    return round(float(x),n) if np.isfinite(x) else None

for k,p in enumerate(ps):
    p.update(h_left_m=rounded(sides[0,k]),h_right_m=rounded(sides[1,k]),
             h_mean_m=rounded(height[k]),hw_ratio=rounded(ratio[k],5))
    assert (p['hw_ratio'] is None)==(nsides[k]==0 or np.isnan(width[k]))
    if nsides[k]==1:
        assert p['h_mean_m']==(p['h_left_m'] or p['h_right_m'])
    if nsides[k]==2:
        assert abs(p['h_mean_m']-(p['h_left_m']+p['h_right_m'])/2)<=.00101

# Independently reproduce outputs from the facade links, including one-sided cases.
audit = collections.defaultdict(list)
for r in links:
    if r[4] is not None:
        audit[r[0],r[1]].extend([r[4]*floor_m]*r[5])
for k,p in enumerate(ps):
    hs=[]
    for key in ('left','right'):
        vals=audit[p['section_id'],key]
        actual=p['h_'+key+'_m']
        if not vals:
            assert actual is None
        else:
            assert len(vals)<=count[k]
            hs.append(sum(vals)/len(vals))
            assert abs(actual-hs[-1])<=.000501
    if hs and np.isfinite(width[k]):
        assert abs(p['hw_ratio']-sum(hs)/len(hs)/width[k])<=.00000501
    else:
        assert p['hw_ratio'] is None
ok=np.isfinite(ratio)
summary=dict(total=len(ps),floor_m=floor_m,valid=int(ok.sum()),
             both=int(sum(ok & (nsides==2))),one=int(sum(ok & (nsides==1))),
             no_width=int(np.isnan(width).sum()),no_height_only=int(sum((nsides==0)&np.isfinite(width))),
             external_sections=len({r[0] for r in links if r[3]=='outside' and r[4]}),
             imputed_sections=len({r[0] for r in links if r[3]=='imputed' and r[4]}),
             median=rounded(np.nanmedian(ratio),5),
             missing=[p['section_id'] for p in ps if p['hw_ratio'] is None])
assert summary['valid']+len(summary['missing'])==len(ps)
doc['name']=dst
raw=(json.dumps(doc,ensure_ascii=False,allow_nan=False,separators=(',',':'))+'\n').encode()
for before,after in zip(read(src)['features'],json.loads(raw)['features'],strict=True):
    assert before['geometry']==after['geometry']
    assert before['properties'].items()<=after['properties'].items()
summary['sha256']=hashlib.sha256(raw).hexdigest()
print(summary)
if '--write' in sys.argv:
    def save(path,data):
        if not path.exists():
            with path.open('xb') as fd:
                fd.write(data)
        assert path.read_bytes()==data
    old=base/'current'/(src+'__clean.geojson')
    if old.exists():
        assert old.read_bytes()==(base/'layers'/(src+'.geojson')).read_bytes()
    buf=io.StringIO()
    out=csv.writer(buf,delimiter=';')
    out.writerow(['section_id','side','building_key','level_source','levels','hits','samples','front_m'])
    out.writerows(links)
    save(base/'layers'/(dst+'.geojson'),raw)
    save(base/'reports/residential-hw-links-v1.4.0.csv',buf.getvalue().encode('utf-8-sig'))
    save(base/'reports/residential-hw-v1.4.0.json',(json.dumps(summary,indent=2)+'\n').encode())
    save(base/'current'/(dst+'__clean.geojson'),raw)
