import os
_dll=os.add_dll_directory('C:/Program Files/QGIS 3.44.14/bin')
os.environ['PROJ_DATA']='C:/Program Files/QGIS 3.44.14/share/proj'
import json,csv,hashlib,math
from collections import defaultdict
from pathlib import Path
from shapely.geometry import shape
from shapely.ops import transform
from shapely import get_coordinates
from pyproj import Transformer
from osgeo import ogr
ogr.UseExceptions()
root=Path(__file__).resolve().parents[1];b=root/'outputs/spb-geodata';sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
report_path=b/'reports/population-allocation-v3.1.0.json';r=json.loads(report_path.read_bytes())
old=json.loads((b/'layers/buildings-enriched__spb-center__v3.0.4.geojson').read_bytes())['features']
new=json.loads((b/'current/buildings-enriched__spb-center.geojson').read_bytes())['features']
assert len(old)==len(new)==6297
for a,c in zip(old,new):
    assert a['geometry']==c['geometry']
    assert c['properties'].keys()-a['properties'].keys()=={'population_estimate'}
    assert all(c['properties'][k]==v for k,v in a['properties'].items())
for path,digest in r['protected_hashes'].items():
    if path.replace('\\','/').endswith('current/buildings-enriched__spb-center.geojson'):continue
    assert sha(root/path)==digest
weights=list(csv.DictReader((b/'reports/population-building-weights-v3.1.0.csv').open(encoding='utf-8-sig',newline='')))
by_house=defaultdict(int);by_mo=defaultdict(int)
for row in weights:
    value=int(row['population_allocated']);assert value>=0
    by_house[row['building_id']]+=value;by_mo[row['mo_id']]+=value
    assert abs(float(row['population_unrounded'])-value)<1.00000001
for f in new:
    p=f['properties']
    if p['is_living'] is True:assert p['population_estimate']==by_house[p['building_id']]
    else:assert p['population_estimate'] is None
assert len(by_house)==3044
for m in r['municipal_balances']:
    assert by_mo[m['mo_id']]==m['allocated_population']
    assert m['allocated_population']+m['unallocated_inside_study']+m['outside_study_population_budget']==m['population']
assert sum(by_house.values())==sum(by_mo.values())==184130
original_mo=json.loads((root/'inputs/население.geojson').read_bytes())['features']
clean_mo=json.loads((b/'current/municipal-population__spb-center.geojson').read_bytes())['features']
back=Transformer.from_crs(4326,32436,always_xy=True).transform
maxerror=0
for a,c in zip(original_mo,clean_mo):
    assert c['properties']['mo_id']=='mo-'+str(a['properties']['OSM_ID'])
    aa=get_coordinates(shape(a['geometry']));cc=get_coordinates(transform(back,shape(c['geometry'])))
    assert aa.shape==cc.shape;err=float(((aa-cc)**2).sum(axis=1).max()**.5);maxerror=max(maxerror,err);assert err<.01
assert sha(b/'current/buildings-enriched__spb-center.geojson')==sha(b/'layers/buildings-enriched__spb-center__v3.1.0.geojson')==r['building_sha256']
assert sha(b/'current/municipal-population__spb-center.geojson')==sha(b/'layers/municipal-population__spb-center__v1.0.0.geojson')==r['municipal_layer_sha256']
ds=ogr.Open(str(b/'current/buildings-enriched__spb-center.geojson'),0);layer=ds.GetLayer(0)
assert layer.GetFeatureCount()==6297 and layer.GetLayerDefn().GetFieldCount()==16
assert sum(f.GetField('population_estimate') is not None for f in layer)==3044
ds2=ogr.Open(str(b/'current/municipal-population__spb-center.geojson'),0);assert ds2.GetLayer(0).GetFeatureCount()==13
r['independent_verification']={'passed':True,'exact_geometries_and_original_attributes_checked':6297,'building_population_sums_recomputed_from_saved_weights':True,'integer_rounding_error_less_than_one_person_each_MO_link':True,'every_MO_population_balance_recomputed':True,'old_versions_and_sources_hashes_unchanged':True,'MO_coordinate_roundtrip_maximum_error_m':maxerror,'GDAL_building_features':6297,'GDAL_building_fields':16,'GDAL_MO_features':13}
report_path.write_text(json.dumps(r,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
print(json.dumps(r['independent_verification'],indent=2))
