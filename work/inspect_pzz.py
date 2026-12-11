import os,json,hashlib,collections
from pathlib import Path
dll=os.add_dll_directory('C:/Program Files/QGIS 3.44.14/bin')
from shapely.geometry import shape
from shapely.ops import transform,unary_union
from shapely import make_valid
from shapely.validation import explain_validity
from pyproj import Transformer
root=Path.cwd(); base=root/'outputs/spb-geodata'
for path in (root/'inputs').iterdir():
 print('INPUT',path.name,path.stat().st_size)
p=root/'inputs/PZZ.geojson'; data=json.loads(p.read_text(encoding='utf-8-sig'))
features=data['features']; geoms=[shape(f['geometry']) for f in features]
fields=sorted(set().union(*(f['properties'] for f in features)))
print('META',json.dumps({k:v for k,v in data.items() if k!='features'},ensure_ascii=False))
print('COUNT',len(features),'FIELDS',fields,'GEOMETRY',collections.Counter(g.geom_type for g in geoms))
for field in fields:
 vals=[f['properties'].get(field) for f in features]
 print('FIELD',field,collections.Counter(map(str,vals)))
bad=[{'index':i+1,'reason':explain_validity(g)} for i,g in enumerate(geoms) if not g.is_valid]
print('INVALID',json.dumps(bad,ensure_ascii=False))
print('DUPLICATE_EXACT_GEOMETRIES',len(geoms)-len(set(g.wkb for g in geoms)))
print('BOUNDS',unary_union([make_valid(g) for g in geoms]).bounds)
tx=Transformer.from_crs('OGC:CRS84','EPSG:32636',always_xy=True).transform
bdata=json.loads((base/'current/analysis-boundary__spb-center__v1.0.0__clean.geojson').read_text(encoding='utf-8'))
boundary=unary_union([transform(tx,make_valid(shape(f['geometry']))) for f in bdata['features']])
metric=[transform(tx,make_valid(g)) for g in geoms]
union=unary_union(metric)
stats={'features':len(features),'fields':fields,'invalid':bad,'crs':data.get('crs'),'source_sha256':hashlib.sha256(p.read_bytes()).hexdigest(),'coverage_percent':100*boundary.intersection(union).area/boundary.area,'outside_boundary_m2':union.difference(boundary).area,'sum_overlap_m2':sum(g.area for g in metric)-union.area,'zone_counts':dict(collections.Counter(f['properties'].get('zone') for f in features))}
print('STATS',json.dumps(stats,ensure_ascii=False))
(root/'work/pzz-inventory.json').write_text(json.dumps(stats,ensure_ascii=False,indent=2),encoding='utf-8')
