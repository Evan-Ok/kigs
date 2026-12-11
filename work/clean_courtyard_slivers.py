import os,json,hashlib,csv
from pathlib import Path
dll=os.add_dll_directory('C:/Program Files/QGIS 3.44.14/bin')
from shapely import make_valid
from shapely.geometry import shape,mapping,MultiPolygon
from shapely.ops import transform,unary_union
from pyproj import Transformer
root=Path.cwd(); base=root/'outputs/spb-geodata'
old=base/'current/courtyard-areas__spb-center__v1.0.0__clean.geojson'
saved=base/'layers/courtyard-areas__spb-center__v1.0.0.geojson'
new=base/'current/courtyard-areas__spb-center__v1.1.0__clean.geojson'
layer=base/'layers/courtyard-areas__spb-center__v1.1.0.geojson'
sha=lambda p: hashlib.sha256(p.read_bytes()).hexdigest()
assert sha(old)==sha(saved)
assert not new.exists() and not layer.exists()
protected=list((base/'layers').glob('*.geojson'))+list((base/'originals').rglob('*.*'))+list((base/'current').glob('*.geojson'))
hashes={str(p.relative_to(base)):sha(p) for p in protected}
source=json.loads(saved.read_text(encoding='utf-8'))
tx=Transformer.from_crs('OGC:CRS84','EPSG:32636',always_xy=True).transform
back=Transformer.from_crs('EPSG:32636','OGC:CRS84',always_xy=True).transform
def polys(g):
 if g.geom_type=='Polygon': return [g] if not g.is_empty and g.area>0 else []
 if hasattr(g,'geoms'): return [p for child in g.geoms for p in polys(child)]
 return []
def metricarea(g): return transform(tx,g).area
out=[]; removed_features=[]; rows=[]; vanished=[]
for f in source['features']:
 block_id=f['properties']['block_id']; original=shape(f['geometry']); metric=transform(tx,original)
 # Disk opening removes narrow strips/tails. Clip to source to avoid adding land.
 opened=make_valid(metric).buffer(-0.5,quad_segs=8).buffer(0.5,quad_segs=8)
 retained=unary_union([p for p in polys(make_valid(opened)) if p.area>=10.0])
 geo=make_valid(transform(back,retained)).intersection(original) if not retained.is_empty else MultiPolygon([])
 # Enforce min area after round-trip; no rounding or snapping of coordinates.
 geo=MultiPolygon([p for p in polys(make_valid(geo)) if metricarea(p)>=10.0])
 assert geo.is_valid,block_id
 extra=metricarea(geo.difference(original)); assert extra<0.001,(block_id,extra)
 removed=make_valid(original.difference(geo))
 row={'block_id':block_id,'before_area_m2':metricarea(original),'after_area_m2':metricarea(geo),'removed_area_m2':metricarea(removed),'parts_before':len(original.geoms),'parts_after':len(geo.geoms),'outside_original_m2':extra}
 rows.append(row)
 if geo.is_empty: vanished.append(block_id)
 else: out.append({'type':'Feature','properties':{'block_id':block_id,'area_m2':round(row['after_area_m2'],2)},'geometry':mapping(geo)})
 if not removed.is_empty: removed_features.append({'type':'Feature','properties':{'block_id':block_id,'removed_m2':round(row['removed_area_m2'],3)},'geometry':mapping(MultiPolygon(polys(removed)))})
data={'type':'FeatureCollection','name':'courtyard-areas__spb-center__v1.1.0','crs':source['crs'],'features':out}
layer.write_text(json.dumps(data,ensure_ascii=False,indent=2)+'\n',encoding='utf-8'); new.write_bytes(layer.read_bytes())
removed_data={'type':'FeatureCollection','name':'courtyard-slivers-removed-v1.1.0','crs':source['crs'],'features':removed_features}
(base/'reports/courtyard-slivers-removed-v1.1.0.geojson').write_text(json.dumps(removed_data,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
for f in json.loads(new.read_text(encoding='utf-8'))['features']:
 assert shape(f['geometry']).is_valid and shape(f['geometry']).area>0
assert len({f['properties']['block_id'] for f in out})==len(out)
assert sha(new)==sha(layer)
assert hashes=={str(p.relative_to(base)):sha(p) for p in protected}
with (base/'reports/courtyard-slivers-balances-v1.1.0.csv').open('w',encoding='utf-8-sig',newline='') as fp:
 w=csv.DictWriter(fp,fieldnames=list(rows[0])); w.writeheader(); w.writerows(rows)
before_area=sum(r['before_area_m2'] for r in rows); after_area=sum(r['after_area_m2'] for r in rows)
report={'version':'1.1.0','date':'2026-12-02','source_sha256':sha(saved),'output_sha256':sha(layer),'erosion_and_dilation_radius_m':0.5,'approx_removed_strip_width_m':1.0,'min_retained_part_area_m2':10,'method':'Disk morphological opening in EPSG:32636 (buffer -0.5 m, +0.5 m, quad_segs=8), clipped to original, parts under 10 m2 removed; inverse-projected, made valid and clipped again to source geometry. All eligible parts retained; no accessibility classification. Corners are slightly rounded; narrow passages can be cut.','before_features':len(source['features']),'after_features':len(out),'before_parts':sum(r['parts_before'] for r in rows),'after_parts':sum(r['parts_after'] for r in rows),'before_area_m2':before_area,'after_area_m2':after_area,'net_area_reduction_m2':before_area-after_area,'net_area_reduction_percent':100*(before_area-after_area)/before_area,'newly_empty_block_ids':vanished,'max_outside_original_m2':max(r['outside_original_m2'] for r in rows),'originals_and_saved_versions_and_other_current_hashes_unchanged':True,'checks':'Serialized geometries valid, IDs unique, current/layers hash match; per-block result contained in source to <0.001 m2; previous versions and source files unchanged.','removed_geometry_file':'reports/courtyard-slivers-removed-v1.1.0.geojson'}
(base/'reports/courtyard-slivers-v1.1.0.json').write_text(json.dumps(report,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
print(json.dumps(report,ensure_ascii=False))
