import os,json,collections,hashlib
from pathlib import Path
dll=os.add_dll_directory('C:/Program Files/QGIS 3.44.14/bin')
from shapely.geometry import shape
from shapely import make_valid
from shapely.ops import transform,unary_union
from shapely.validation import explain_validity
from pyproj import CRS,Transformer
root=Path.cwd(); base=root/'outputs/spb-geodata'; src=root/'inputs/Общие дворы.geojson'
data=json.loads(src.read_text(encoding='utf-8-sig')); ff=data['features']
fields=sorted(set().union(*(f['properties'] for f in ff)))
meta={k:v for k,v in data.items() if k!='features'}
print('META',json.dumps(meta,ensure_ascii=False),'COUNT',len(ff))
profile={}
for k in fields:
 vals=[f['properties'].get(k) for f in ff]; counts=collections.Counter(json.dumps(v,ensure_ascii=False,sort_keys=True) for v in vals)
 profile[k]={'non_null':sum(v is not None for v in vals),'unique':len(counts),'types':dict(collections.Counter(type(v).__name__ for v in vals)),'examples':counts.most_common(8)}
print('FIELDS',json.dumps(profile,ensure_ascii=False))
geoms=[shape(f['geometry']) for f in ff]
invalid=[{'source_feature_index_1based':i+1,'reason':explain_validity(g)} for i,g in enumerate(geoms) if not g.is_valid]
crsname=data.get('crs',{}).get('properties',{}).get('name','OGC:CRS84')
tx=Transformer.from_crs(crsname,'EPSG:32636',always_xy=True).transform
metric=[transform(tx,make_valid(g)) for g in geoms]; union=unary_union(metric)
bdata=json.loads((base/'current/analysis-boundary__spb-center__v1.0.0__clean.geojson').read_text(encoding='utf-8'))
btx=Transformer.from_crs(bdata.get('crs',{}).get('properties',{}).get('name','OGC:CRS84'),'EPSG:32636',always_xy=True).transform
boundary=unary_union([transform(btx,make_valid(shape(f['geometry']))) for f in bdata['features']])
stats={'source_name':src.name,'source_sha256':hashlib.sha256(src.read_bytes()).hexdigest(),'feature_count':len(ff),'metadata':meta,'fields':profile,'geometry_types':dict(collections.Counter(g.geom_type for g in geoms)),'bounds':unary_union([make_valid(g) for g in geoms]).bounds,'invalid':invalid,'empty_count':sum(g.is_empty for g in geoms),'exact_duplicate_geometries':len(geoms)-len(set(g.wkb for g in geoms)),'coverage_percent':100*boundary.intersection(union).area/boundary.area,'outside_boundary_m2':union.difference(boundary).area,'sum_overlap_m2':sum(g.area for g in metric)-union.area,'total_union_m2':union.area}
(root/'work/blocks-inventory.json').write_text(json.dumps(stats,ensure_ascii=False,indent=2),encoding='utf-8')
print('STATS',json.dumps({k:v for k,v in stats.items() if k not in ['fields','metadata']},ensure_ascii=False))
