import json, hashlib, math
from pathlib import Path
from decimal import Decimal, ROUND_HALF_UP
from collections import Counter

ROOT=Path(__file__).resolve().parents[1]; BASE=ROOT/'outputs/spb-geodata'
source=BASE/'layers/buildings-enriched__spb-center__v1.0.0.geojson'
current=BASE/'current/buildings-enriched__spb-center.geojson'
version=BASE/'layers/buildings-enriched__spb-center__v2.0.0.geojson'
sha=lambda p: hashlib.sha256(p.read_bytes()).hexdigest()
assert sha(source)==sha(current)=='247099fdf6a754d80838148ceed60203f5e76093b3e78d998ceecaca26a2855a'
protected={str(p.relative_to(ROOT)):sha(p) for p in set(BASE.glob('layers/*.geojson'))|{ROOT/'inputs/buildingAges.gpkg',BASE/'originals/ingest-0004/building_all.geojson'}}
data=json.loads(source.read_bytes())
keep=['building_id','name','full_address','building','abandoned','is_living','building:levels','livingQuarters','livingQuarters_method','construction_year_estimate','construction_period','age_years_estimate','construction_year_text','architectural_style','architect','match_confidence','year_coverage','needs_review']
def period(y):
    if y is None: return None
    year=int(Decimal(str(y)).quantize(Decimal('1'),rounding=ROUND_HALF_UP))
    assert year>=1700, 'Review historical period scheme for dates before 1700'
    if year<=1725: return '1700-1725'
    upper=((year+24)//25)*25
    return f'{upper-24}-{upper}'
for year,label in [(1700,'1700-1725'),(1725,'1700-1725'),(1726,'1726-1750'),(1750,'1726-1750'),(1751,'1751-1775'),(1775,'1751-1775'),(1776,'1776-1800'),(1800,'1776-1800'),(1801,'1801-1825'),(1900,'1876-1900'),(2000,'1976-2000'),(1725.49,'1700-1725'),(1725.5,'1726-1750'),(None,None)]: assert period(year)==label
def address(p):
    if p['full_address']: return p['full_address']
    variants=[]
    for street,house in [('addr:street','addr:housenumber'),('addr2:street','addr2:housenumber'),('addr:street2','addr:housenumber')]:
        parts=[p.get(street),p.get(house)]
        s=', '.join(str(v) for v in parts if v is not None and str(v).strip())
        if s and s not in variants: variants.append(s)
    if not variants: return None
    if p.get('addr:postcode'): variants[0]=str(p['addr:postcode'])+', '+variants[0]
    return ' | '.join(variants)
output=[]
for f in data['features']:
    p=f['properties']; props={k:(period(p['construction_year_estimate']) if k=='construction_period' else address(p) if k=='full_address' else p[k]) for k in keep}
    output.append({'type':'Feature','properties':props,'geometry':f['geometry']})
assert len(output)==len(data['features'])==6297
for a,b in zip(data['features'],output):
    assert a['geometry']==b['geometry']
    for k in keep:
        if k not in ('construction_period','full_address'): assert a['properties'][k]==b['properties'][k]
    if a['properties']['full_address']: assert a['properties']['full_address']==b['properties']['full_address']
assert sum(f['properties']['construction_period'] is not None for f in output)==4592
metadata={'reference_year':2026,'full_source_version':'layers/buildings-enriched__spb-center__v1.0.0.geojson','full_source_sha256':sha(source),'period_basis':'construction_year_estimate rounded to nearest whole year, half up; 1700-1725, 1726-1750, 1751-1775, 1776-1800, 1801-1825, etc.; no overlaps','warning':'Construction year and period are estimates from source data; consult match_confidence and year_coverage. livingQuarters is premises, not inhabitants. Full raw values and audit fields remain in v1.0.0 and reports.'}
payload=('{'+'\n"type":"FeatureCollection",\n"name":"buildings-enriched__spb-center__v2.0.0",\n"crs":'+json.dumps(data['crs'])+',\n"merge_metadata":'+json.dumps(metadata,ensure_ascii=False,separators=(',',':'))+',\n"features":[\n'+',\n'.join(json.dumps(f,ensure_ascii=False,separators=(',',':'),allow_nan=False) for f in output)+'\n]\n}\n').encode('utf-8')
with version.open('xb') as f: f.write(payload)
assert json.loads(version.read_bytes())['features']==json.loads(json.dumps(output))
current.write_bytes(payload)
assert sha(current)==sha(version)
for p,digest in protected.items(): assert sha(ROOT/p)==digest
report={'date':'2026-12-01','version':'2.0.0','source_version':'1.0.0','source_sha256':sha(source),'sha256':sha(version),'file_bytes':len(payload),'feature_count':len(output),'fields_before':90,'fields_after':len(keep),'kept_fields':keep,'removed_fields':[k for k in data['features'][0]['properties'] if k not in keep],'new_fields':['construction_period'],'period_distribution':dict(sorted(Counter(f['properties']['construction_period'] for f in output if f['properties']['construction_period']).items())),'missing_period':sum(f['properties']['construction_period'] is None for f in output),'period_rule':metadata['period_basis'],'year_values_unchanged':True,'exact_geometries_unchanged':True,'all_historical_version_and_source_hashes_unchanged':True,'protected_hashes':protected,'full_address_filled_from_original_address':sum(not a['properties']['full_address'] and bool(b['properties']['full_address']) for a,b in zip(data['features'],output)),'checks_passed':['6297 geometries unchanged','all retained analytical values unchanged','all quarter boundaries and rounding checked','4592 periods filled, 1705 unknown preserved','all old versions and sources unchanged','current and version copies identical']}
with (BASE/'reports/buildings-enriched-v2.0.0.json').open('x',encoding='utf-8') as f: json.dump(report,f,ensure_ascii=False,indent=2); f.write('\n')
print(json.dumps({k:v for k,v in report.items() if k not in ['protected_hashes','removed_fields']},ensure_ascii=True,indent=2))
