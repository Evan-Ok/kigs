import os,json,hashlib,csv
from pathlib import Path
dll=os.add_dll_directory('C:/Program Files/QGIS 3.44.14/bin')
from shapely import make_valid
from shapely.geometry import shape,mapping,MultiPolygon
from shapely.ops import transform,unary_union
from shapely.strtree import STRtree
from pyproj import Transformer

root=Path.cwd(); base=root/'outputs/spb-geodata'
bp=base/'current/building-blocks__spb-center__v1.0.0__clean.geojson'
hp=base/'current/buildings-enriched__spb-center__v3.1.0__clean.geojson'
lp=base/'layers/courtyard-areas__spb-center__v1.0.0.geojson'
cp=base/'current/courtyard-areas__spb-center__v1.0.0__clean.geojson'
assert not lp.exists() and not cp.exists()
sha=lambda p: hashlib.sha256(p.read_bytes()).hexdigest()
before={str(p.relative_to(base)):sha(p) for p in (bp,hp)}
blocks=json.loads(bp.read_text(encoding='utf-8')); houses=json.loads(hp.read_text(encoding='utf-8'))
forward=Transformer.from_crs('OGC:CRS84','EPSG:32636',always_xy=True).transform
back=Transformer.from_crs('EPSG:32636','OGC:CRS84',always_xy=True).transform
def polygons(g):
 if g.geom_type=='Polygon': return [g] if not g.is_empty and g.area>0 else []
 if hasattr(g,'geoms'): return [p for child in g.geoms for p in polygons(child)]
 return []
def prepare(g):
 # Overlay in source CRS avoids inverse-projection rounding of shared vertices.
 return unary_union(polygons(make_valid(g)))
def area(g):
 return transform(forward,g).area
rawhouses=[shape(f['geometry']) for f in houses['features']]
rawblocks=[shape(f['geometry']) for f in blocks['features']]
hg=[prepare(g) for g in rawhouses]; tree=STRtree(hg)
features=[]; rows=[]; empty=[]; invalid=[]
for source,g in zip(blocks['features'],rawblocks):
 block_id=source['properties']['block_id']; block=prepare(g)
 candidates=tree.query(block,predicate='intersects')
 built=unary_union([hg[int(i)] for i in candidates])
 removed=block.intersection(built)
 result=MultiPolygon(polygons(block.difference(built)))
 assert result.is_valid,block_id
 tolerance=max(1.0,area(block)*1e-8)
 overlap=area(result.intersection(built))
 outside=area(result.difference(block))
 residual=abs(area(block)-area(removed)-area(result))
 assert max(overlap,outside)<0.001,(block_id,overlap,outside)
 assert abs(block.area-removed.area-result.area)<max(1e-16,block.area*1e-9),block_id
 geo=result
 # Check the geometry actually saved in geographic coordinates as well.
 assert geo.is_valid,block_id
 if geo.is_empty: empty.append(block_id)
 else: features.append({'type':'Feature','properties':{'block_id':block_id,'area_m2':round(area(result),2)},'geometry':mapping(geo)})
 rows.append({'block_id':block_id,'block_area_m2':area(block),'removed_building_area_m2':area(removed),'courtyard_area_m2':area(result),'parts':len(result.geoms),'intersecting_building_contours':len(candidates),'balance_residual_m2':residual,'remaining_building_overlap_m2':overlap,'outside_block_m2':outside})
out={'type':'FeatureCollection','name':'courtyard-areas__spb-center__v1.0.0','crs':blocks['crs'],'features':features}
payload=json.dumps(out,ensure_ascii=False,indent=2)+'\n'
lp.write_text(payload,encoding='utf-8'); cp.write_bytes(lp.read_bytes())
readback=json.loads(cp.read_text(encoding='utf-8'))
assert len(readback['features'])==len(features)
assert all(shape(f['geometry']).is_valid and f['geometry']['type']=='MultiPolygon' for f in readback['features'])
assert len({f['properties']['block_id'] for f in features})==len(features)
assert sha(lp)==sha(cp)
assert before=={str(p.relative_to(base)):sha(p) for p in (bp,hp)}
with (base/'reports/courtyard-areas-balances-v1.0.0.csv').open('w',encoding='utf-8-sig',newline='') as fp:
 w=csv.DictWriter(fp,fieldnames=list(rows[0])); w.writeheader(); w.writerows(rows)
report={'version':'1.0.0','date':'2026-12-02','source_sha256':before,'output_sha256':sha(lp),'source_blocks':len(rawblocks),'source_buildings':len(rawhouses),'output_features':len(features),'parts':sum(r['parts'] for r in rows),'empty_blocks':empty,'source_invalid_blocks_repaired_in_memory':[f['properties']['block_id'] for f,g in zip(blocks['features'],rawblocks) if not g.is_valid],'source_invalid_buildings_repaired_in_memory':[f['properties']['building_id'] for f,g in zip(houses['features'],rawhouses) if not g.is_valid],'nonpolygon_building_sources_after_repair':[houses['features'][i]['properties']['building_id'] for i,g in enumerate(hg) if g.is_empty],'block_area_m2':sum(r['block_area_m2'] for r in rows),'removed_building_area_m2':sum(r['removed_building_area_m2'] for r in rows),'courtyard_area_m2':sum(r['courtyard_area_m2'] for r in rows),'max_balance_error_m2':max(r['balance_residual_m2'] for r in rows),'max_remaining_building_overlap_m2':max(r['remaining_building_overlap_m2'] for r in rows),'max_outside_block_m2':max(r['outside_block_m2'] for r in rows),'fields':['block_id','area_m2'],'metric_crs':'EPSG:32636','output_crs':'OGC:CRS84','method':'Per block: polygonal(make_valid(block)) minus union of polygonal(make_valid(all intersecting building contours)); temporary repairs only, all building categories included; no buffers, simplification, fragment filtering, access or courtyard classification. Disconnected parts retained in one MultiPolygon per block.','checks':'Valid serialized geometries; area balance, no positive-area intersection with buildings, containment within prepared block, unique block IDs, unchanged source file hashes, identical current/layers bytes.'}
(base/'reports/courtyard-areas-v1.0.0.json').write_text(json.dumps(report,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
print(json.dumps(report,ensure_ascii=False))
