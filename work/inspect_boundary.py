import json, hashlib, math
from pathlib import Path
from collections import Counter

root = Path(__file__).resolve().parents[1]
src = root / 'inputs' / 'boundary (2).geojson'
raw = src.read_bytes()
data = json.loads(raw)
features = data['features']
rings = []
for fi, f in enumerate(features):
    assert f['type'] == 'Feature'
    g = f['geometry']
    assert g['type'] == 'MultiPolygon'
    for pi, p in enumerate(g['coordinates']):
        for ri, r in enumerate(p):
            rings.append((fi, pi, ri, r))

def cross(a, b, c):
    return (b[0]-a[0])*(c[1]-a[1])-(b[1]-a[1])*(c[0]-a[0])

def on(a,b,p):
    return abs(cross(a,b,p)) < 1e-14 and all(min(a[k],b[k])-1e-12 <= p[k] <= max(a[k],b[k])+1e-12 for k in (0,1))

checks=[]
for fi, pi, ri, r in rings:
    segs=[(i,a,b) for i,(a,b) in enumerate(zip(r,r[1:])) if a != b]
    issues=[]
    for si,(i,a,b) in enumerate(segs):
        for sj in range(si+1,len(segs)):
            j,c,d=segs[sj]
            adjacent = sj==si+1 or (si==0 and sj==len(segs)-1)
            x1,x2,x3,x4=cross(a,b,c),cross(a,b,d),cross(c,d,a),cross(c,d,b)
            kind=None
            if x1*x2 < 0 and x3*x4 < 0:
                kind='proper_crossing'
            elif all(abs(x)<1e-14 for x in (x1,x2,x3,x4)):
                axis=max((0,1),key=lambda k:abs(b[k]-a[k]))
                overlap=min(max(a[axis],b[axis]),max(c[axis],d[axis]))-max(min(a[axis],b[axis]),min(c[axis],d[axis]))
                if overlap > 1e-12: kind='collinear_overlap'
                elif not adjacent and any((on(a,b,c),on(a,b,d),on(c,d,a),on(c,d,b))): kind='nonadjacent_touch'
            elif not adjacent and any((on(a,b,c),on(a,b,d),on(c,d,a),on(c,d,b))):
                kind='nonadjacent_touch'
            if kind: issues.append({'type':kind,'segment_indices_zero_based':[i,j],'segments':[[a,b],[c,d]]})
    signed_area=sum(a[0]*b[1]-b[0]*a[1] for a,b in zip(r,r[1:]))/2
    checks.append({'feature':fi,'polygon':pi,'ring':ri,'coordinate_count_including_closure':len(r),'unique_positions':len(set(map(tuple,r))), 'closed':r[0]==r[-1], 'finite_2d':all(len(p)==2 and all(isinstance(v,(int,float)) and math.isfinite(v) for v in p) for p in r), 'consecutive_duplicates_at_zero_based_indices':[i for i in range(1,len(r)) if r[i]==r[i-1]], 'orientation_lonlat':'counterclockwise' if signed_area>0 else 'clockwise', 'segment_issues':issues})
positions=[p for *_,r in rings for p in r]
report={'source':str(src.relative_to(root)), 'bytes':len(raw),'sha256':hashlib.sha256(raw).hexdigest(),'collection_name':data.get('name'),'declared_crs':data.get('crs'),'features':len(features),'geometry_types':dict(Counter(f['geometry']['type'] for f in features)),'polygon_count':sum(len(f['geometry']['coordinates']) for f in features),'rings':checks,'bbox':[min(p[0] for p in positions),min(p[1] for p in positions),max(p[0] for p in positions),max(p[1] for p in positions)],'properties':[f['properties'] for f in features],'feature_ids':[f.get('id') for f in features], 'method':'Python standard library; pairwise 2D segment intersection checks in longitude/latitude with floating point tolerances. Not a complete OGC topology validation; no geodesic area computed.'}
out=root/'outputs'/'spb-geodata'/'reports'/'ingest-0001.json'
out.parent.mkdir(parents=True,exist_ok=True)
out.write_text(json.dumps(report,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
print(json.dumps(report,ensure_ascii=False,indent=2))
