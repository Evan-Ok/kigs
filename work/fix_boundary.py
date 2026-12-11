import json, hashlib, math
from pathlib import Path
root=Path(__file__).resolve().parents[1]
base=root/'outputs/spb-geodata'
source=base/'originals/ingest-0001/boundary (2).geojson'
raw=source.read_bytes()
assert hashlib.sha256(raw).hexdigest()=='c66bd753a44583d101c59971a9a569cf2612bf745c2a6498b81a0a9ffdcd2f39'
data=json.loads(raw)
old=data['features'][0]['geometry']['coordinates'][0][0]
assert len(data['features'])==1 and len(data['features'][0]['geometry']['coordinates'])==1
assert len(data['features'][0]['geometry']['coordinates'][0])==1
r=[]
for p in old:
    if not r or p!=r[-1]: r.append(p)
assert r[0]==r[-1] and r[1]==r[-2]
fixed=r[1:-1]
assert len(fixed)==185 and fixed[0]==fixed[-1]
assert not any(a==b for a,b in zip(fixed,fixed[1:]))
assert len(set(map(tuple,fixed[:-1])))==len(fixed)-1

def cross(a,b,c): return (b[0]-a[0])*(c[1]-a[1])-(b[1]-a[1])*(c[0]-a[0])
def on(a,b,p): return abs(cross(a,b,p))<1e-14 and all(min(a[k],b[k])-1e-12<=p[k]<=max(a[k],b[k])+1e-12 for k in (0,1))
issues=[]
segments=list(zip(fixed,fixed[1:]))
for i,(a,b) in enumerate(segments):
    for j in range(i+1,len(segments)):
        c,d=segments[j]
        adjacent=j==i+1 or (i==0 and j==len(segments)-1)
        xs=cross(a,b,c),cross(a,b,d),cross(c,d,a),cross(c,d,b)
        kind=None
        if xs[0]*xs[1]<0 and xs[2]*xs[3]<0: kind='crossing'
        elif all(abs(x)<1e-14 for x in xs):
            axis=max((0,1),key=lambda k:abs(b[k]-a[k]))
            overlap=min(max(a[axis],b[axis]),max(c[axis],d[axis]))-max(min(a[axis],b[axis]),min(c[axis],d[axis]))
            if overlap>1e-12: kind='overlap'
            elif not adjacent and any((on(a,b,c),on(a,b,d),on(c,d,a),on(c,d,b))): kind='touch'
        elif not adjacent and any((on(a,b,c),on(a,b,d),on(c,d,a),on(c,d,b))): kind='touch'
        if kind: issues.append([i,j,kind])
assert not issues, issues
def area(r): return math.fsum(a[0]*b[1]-b[0]*a[1] for a,b in zip(r,r[1:]))/2
area_difference=area(fixed)-area(old)
assert abs(area_difference)<1e-12
data['features'][0]['geometry']['coordinates'][0][0]=fixed
data['name']='analysis-boundary__spb-center__v1.0.0'
version=base/'layers/analysis-boundary__spb-center__v1.0.0.geojson'
current=base/'current/analysis-boundary__spb-center.geojson'
payload=(json.dumps(data,ensure_ascii=False,indent=2,allow_nan=False)+'\n').encode('utf-8')
for path in (version,current):
    with path.open('xb') as f: f.write(payload)
assert version.read_bytes()==current.read_bytes()
check=json.loads(version.read_bytes())
assert check['features'][0]['properties']=={} and check['features'][0]['geometry']['type']=='MultiPolygon'
report={'date':'2026-12-01','version':'1.0.0','source':source.relative_to(base).as_posix(),'source_sha256':hashlib.sha256(raw).hexdigest(),'version_path':version.relative_to(base).as_posix(),'current_path':current.relative_to(base).as_posix(),'clean_sha256':hashlib.sha256(payload).hexdigest(),'original_positions':len(old),'clean_positions':len(fixed),'removed_adjacent_duplicates':2,'removed_zero_area_spur':True,'remaining_coordinate_values_unchanged':True,'properties_unchanged':True,'crs_unchanged':True,'planar_signed_area_difference_degrees_squared':area_difference,'segment_issues_after_fix':issues,'full_GEОS_validation':False,'method':'Pairwise segment intersections with floating-point tolerances, no full OGC topology validation; signed planar area used only to compare change, not as geographic area.'}
with (base/'reports/boundary-v1.0.0.json').open('x',encoding='utf-8') as f: json.dump(report,f,ensure_ascii=False,indent=2); f.write('\n')
print(json.dumps(report,ensure_ascii=True,indent=2))
