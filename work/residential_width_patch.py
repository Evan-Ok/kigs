"""Reproduce the two width patches in QGIS Python. No writes unless --stage DIR is given."""
import argparse
import collections
import csv
import hashlib
import io
import json
from pathlib import Path
import sys

import numpy as np
import shapely as sh

parser = argparse.ArgumentParser(description=__doc__, allow_abbrev=False)
parser.add_argument('--root', type=Path, default=Path(__file__).resolve().parents[1])
parser.add_argument('--stage', type=Path, help='Separate output directory, never current or layers')
args = parser.parse_args()
base = args.root / 'outputs/spb-geodata'
src = base / 'layers'
# The historical module builds the reference spatial indices on import. Its --write
# option is intentionally absent from this command. Never change its inputs.
sys.path.insert(0, str(args.root / 'work'))
import residential_hw as ref

def layer(stem):
    return json.loads((src / (stem + '.geojson')).read_bytes())

def props(doc):
    return [f['properties'] for f in doc['features']]

outputs = {}
a0 = 'residential-continuous__spb-center__v1.4.3'
s0 = 'residential-sections__spb-center__v1.5.0'
a1 = a0[:-1] + '4'
s1 = s0[:-1] + '1'
axes, sections = layer(a0), layer(s0)
a = {r['axis_id']:r for r in props(axes)}
p = {r['section_id']:r for r in props(sections)}
morph = layer('street-morphology__spb-center__v1.0.0')
groups = {r['width_group']:r for r in props(morph)}
assert (len(a),len(p),len(groups)) == (221,2007,233)
assert list(p) == [r['section_id'] for r in ref.ps]
assert all(x['geometry']==y['geometry'] for x,y in zip(sections['features'],ref.sections,strict=True))
changed = {}
for r in p.values():
    g = groups[r['width_group']]
    parent = a[r['axis_id']]
    assert g['name']==r['name']==parent['name'] and g['axis_id']==parent['axis_id']
    assert bool(g['is_embankment']) == parent['is_embankment']
    field = 'embankment_width_m' if parent['is_embankment'] else 'street_width_m'
    if r['width_status']=='missing':
        assert r[field] is None and r['hw_ratio'] is None
        assert parent['width_groups']==1 and g['width_status']=='review' and g['width_source']!='sections'
        if parent['width_status']=='missing':
            assert parent[field] is None
            parent.update({field:g['width_m'],'width_status':'review'})
        assert parent[field]==g['width_m']
        r.update({field:g['width_m'],'width_status':'review'})
        changed[r['section_id']]=g
    assert r[field]==g['width_m'] and r[field]>0
assert len(changed)==17 and len({g['axis_id'] for g in changed.values()})==5
assert all((r['street_width_m'] is None) != (r['embankment_width_m'] is None)
           for r in [*a.values(),*p.values()])

# Recheck visibility with just the 17 new search distances, using the original
# axis normals, first building, water mask and intervening street rule.
keys = list(p)
ids = np.flatnonzero([keys[k] in changed for k in ref.idx])
width = np.array([changed[keys[k]]['width_m'] for k in ref.idx[ids]])
counts = [collections.Counter(),collections.Counter()]
for side,sign in enumerate([1,-1]):
    rays=sh.linestrings(np.stack([ref.xy[ids],ref.xy[ids]+sign*ref.left[ids]*np.minimum(60.,width+5)[:,None]],axis=1))
    blocker=np.full(len(ids),np.inf)
    i,j=ref.street_tree.query(rays,predicate='intersects')
    use=ref.axis_ids[j]!=ref.sample_axis[ids[i]]
    i,j=i[use],j[use]
    np.minimum.at(blocker,i,sh.distance(ref.pt[ids[i]],sh.intersection(rays[i],ref.street_tree.geometries[j])))
    i,j=ref.build.query(rays,predicate='intersects')
    d=sh.distance(ref.pt[ids[i]],sh.intersection(rays[i],ref.build.geometries[j]))
    order=np.lexsort((j,d,i))
    take=order[np.r_[True,np.diff(i[order])!=0]]
    for t in take:
        sample,building=ids[i[t]],j[t]
        k=ref.idx[sample]
        if (d[t]>.01 and d[t]<blocker[i[t]] and d[t]<ref.water_dist[side,sample]
            and (not ref.bank[k] or ref.water_side[k]==-sign)):
            counts[side][k,building]+=1

old_links = base/'reports/residential-hw-links-v1.4.0.csv'
with old_links.open(encoding='utf-8-sig',newline='') as h:
    head,*previous=csv.reader(h,delimiter=';')
unchanged=[r for r in previous if r[0] not in changed]
hits=collections.defaultdict(list)
fresh=[]
for side in (0,1):
    for (k,j),n in sorted(counts[side].items()):
        z=ref.levels[j]
        if np.isfinite(z):
            hits[keys[k],side].extend([z*ref.floor_m]*n)
        fresh.append([keys[k],('left','right')[side],ref.keys[j],ref.origin[j],
                      float(z) if np.isfinite(z) else None,n,ref.count[k],round(n*ref.step[k],4)])
audit=[['section_id','axis_id','width_group','name','width_source','width_m','width_status',
        'old_h_mean_m','new_h_mean_m','hw_ratio']]
for key,g in changed.items():
    r=p[key]
    old=r['h_mean_m']
    sides=[]
    for i,side in enumerate(['left','right']):
        z=hits[key,i]
        r['h_'+side+'_m']=round(float(np.mean(z)),3) if z else None
        if z:sides.append(float(np.mean(z)))
    h=sum(sides)/len(sides)
    r.update(h_mean_m=round(h,3),hw_ratio=round(h/g['width_m'],5))
    audit.append([key,r['axis_id'],r['width_group'],r['name'],g['width_source'],g['width_m'],
                  r['width_status'],old,r['h_mean_m'],r['hw_ratio']])

def table(rows):
    out=io.StringIO()
    csv.writer(out,delimiter=';').writerows(rows)
    return out.getvalue().encode('utf-8-sig')

outputs['reports/residential-width-update-v1.5.1.csv']=table(audit)
outputs['reports/residential-hw-links-v1.5.1.csv']=table([head,*sorted(unchanged+fresh,key=lambda x:(x[1],x[0],x[2]))])
for old,new,doc,expected in [(a0,a1,axes,5),(s0,s1,sections,17)]:
    doc['name']=doc['name'].replace(old.split('__v')[1],new.split('__v')[1])
    path='layers/'+new+'.geojson'
    outputs[path]=(json.dumps(doc,ensure_ascii=False,allow_nan=False,separators=(',',':'))+'\n').encode()
    differences=collections.Counter()
    for before,after in zip(layer(old)['features'],json.loads(outputs[path])['features'],strict=True):
        assert before['geometry']==after['geometry']
        x,y=before['properties'],after['properties']
        assert list(x)==list(y)
        delta={k for k in x if x[k]!=y[k]}
        if delta:
            assert x['width_status']=='missing' and y['width_status']=='review'
            assert delta <= {'street_width_m','embankment_width_m','width_status','h_right_m','h_mean_m','hw_ratio'}
            differences.update(delta)
    assert differences['width_status']==expected
    print(new,differences)
assert sum(r['hw_ratio'] is not None for r in p.values())==2001
assert {r[0] for r in audit[1:] if r[7]!=r[8]}=={'cont-0007-01-002','cont-0007-01-003'}
for name,data in outputs.items():
    print(name,hashlib.sha256(data).hexdigest())
    if args.stage:
        assert not args.stage.resolve().is_relative_to(base.resolve())
        target=args.stage/name
        target.parent.mkdir(parents=True,exist_ok=True)
        if not target.exists():
            with target.open('xb') as f:f.write(data)
        assert target.read_bytes()==data
    elif (base/name).exists():
        assert (base/name).read_bytes()==data
