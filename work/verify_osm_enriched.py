from merge_buildings import *
import re

path=BASE/'current/buildings-enriched__spb-center.geojson'
version=BASE/'layers/buildings-enriched__spb-center__v1.0.0.geojson'
report_path=BASE/'reports/buildings-enriched-v1.0.0.json'
report=json.loads(report_path.read_bytes())
original=json.loads(OSM_PATH.read_bytes())['features']
result=json.loads(path.read_bytes())['features']
metadata=json.loads(path.read_bytes())['merge_metadata']
audit=json.loads((BASE/'reports/buildings-enriched-ages-source-audit.json').read_bytes())
assert len(result)==len(original)==6297
assert sha(path)==sha(version)==report['sha256']
for p,digest in report['protected_existing_file_hashes'].items(): assert sha(ROOT/p)==digest
con=sqlite3.connect(AGE_PATH.resolve().as_uri()+'?mode=ro&immutable=1',uri=True); con.row_factory=sqlite3.Row
source={r['fid']:dict(r) for r in con.execute('SELECT * FROM pasted_features')}; con.close()
assert set(source)=={r['ages_fid'] for r in audit}
embedded={}
for feature in result:
    raw=feature['properties']['ages_records_json']
    for r in json.loads(raw) if raw else []: embedded[r['fid']]=r['attributes']
for r in metadata['unmatched_ages_records']: embedded[r['ages_fid']]=r['attributes']
assert set(embedded)==set(source)
for fid,attrs in embedded.items(): assert all(v==source[fid][k] for k,v in attrs.items())
for rec in audit:
    assert all(v==source[rec['ages_fid']][k] for k,v in rec['attributes'].items())
matrix=list(csv.DictReader((BASE/'reports/buildings-enriched-matches.csv').open(encoding='utf-8-sig',newline='')))
by_base=defaultdict(list); by_donor=defaultdict(list)
for m in matrix: by_base[m['building_id']].append(m); by_donor[int(m['ages_fid'])].append(m)
for fid,ms in by_donor.items(): assert sum(float(m['quarters_allocation_fraction']) for m in ms)<=1.00000001
for before,after in zip(original,result):
    p=after['properties']; ms=by_base.get(p['building_id'],[])
    assert before['geometry']==after['geometry']
    assert all(p['osm__'+k]==v for k,v in before['properties'].items())
    assert p['ages_record_count']==len(ms)
    valid_year=[]; expected_q=[]
    for m in ms:
        r=source[int(m['ages_fid'])]; w=float(m['effective_intersection_m2'])
        y=r['r_year_int']
        if y is None and r['r_years_str'] and re.fullmatch(r'\s*(1\d{3}|20\d{2})\s*',r['r_years_str']): y=int(r['r_years_str'])
        if y is not None and 1000<=y<=2026: valid_year.append((y,w))
        if r['livingQuarters'] is not None: expected_q.append(r['livingQuarters']*float(m['quarters_allocation_fraction']))
    if valid_year:
        weighted=sum(y*w for y,w in valid_year)/sum(w for y,w in valid_year)
        assert abs(p['construction_year_estimate']-weighted)<=.005001
        assert abs(p['age_years_estimate']-(2026-weighted))<=.005001
        assert p['construction_year_min']<=p['construction_year_estimate']<=p['construction_year_max']
    else: assert p['construction_year_estimate'] is None
    if expected_q: assert abs(p['livingQuarters']-sum(expected_q))<=.000000501
    else: assert p['livingQuarters'] is None
    if before['properties']['is_living'] is True: assert p['is_living'] is True
    floor=before['properties']['building:levels']
    if floor is not None and floor>0: assert p['building:levels']==floor
    if p['ages_records_json']:
        for r in json.loads(p['ages_records_json']):
            assert all(v==source[r['fid']][k] for k,v in r['attributes'].items())
from osgeo import ogr
ds=ogr.Open(str(path),0); assert ds is not None
layer=ds.GetLayer(0); assert layer.GetFeatureCount()==6297
assert layer.GetLayerDefn().GetFieldCount()==len(result[0]['properties'])
report['verification']={'passed':True,'checks':['exact 6297 original OSM geometries and order','all 18 original OSM fields retained for every row','all 5827 Ages attribute records retained in audit without changes','both output copies identical','all existing source/current/version file hashes unchanged','years and premises independently recalculated from saved matching table','per-source premises fractions never exceed 1','positive original floors and original residential true retained','all raw attributes in linked source records checked against GeoPackage','GDAL/OGR read succeeded: 6297 features and 90 fields'],'gdal_field_count':layer.GetLayerDefn().GetFieldCount()}
report_path.write_text(json.dumps(report,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
print(json.dumps(report['verification'],indent=2))
