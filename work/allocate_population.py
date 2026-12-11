import os
_dll=os.add_dll_directory('C:/Program Files/QGIS 3.44.14/bin')
os.environ['PROJ_DATA']='C:/Program Files/QGIS 3.44.14/share/proj'
import json,hashlib,math,csv
from pathlib import Path
from collections import defaultdict,Counter
from decimal import Decimal,ROUND_HALF_UP
from shapely import make_valid,is_valid_reason
from shapely.geometry import shape,mapping,MultiPolygon
from shapely.ops import transform,unary_union
from pyproj import Transformer

ROOT=Path(__file__).resolve().parents[1]; BASE=ROOT/'outputs/spb-geodata'
SOURCE=ROOT/'inputs/население.geojson'
BUILDINGS=BASE/'current/buildings-enriched__spb-center.geojson'
OFFICIAL_URL='https://78.rosstat.gov.ru/storage/mediabank/%D0%A1%D0%9F%D0%B1%20%D1%87%D0%B8%D1%81%D0%BB%20%D0%BD%D0%B0%2001.01.2025%20%D0%BF%D0%BE%20%D0%9C%D0%9E%20.pdf'
OFFICIAL={368288:28441,1121516:20342,1121517:33543,1123297:21698,1123298:32761,1123299:22109,1123300:23971,1198054:73545,1198055:7288,1198056:19523,1198057:49761,1198058:39786,1198059:8959}
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
def halfup(v):return int(Decimal(str(v)).quantize(Decimal('1'),rounding=ROUND_HALF_UP))
def polygonal(g):
    if g.geom_type in ('Polygon','MultiPolygon'):return g
    return unary_union([polygonal(c) for c in getattr(g,'geoms',[])]) if hasattr(g,'geoms') else MultiPolygon([])

def run():
    assert sha(BUILDINGS)=='40d4b466a6408ef816afee27d92417b5f23eb6f7dccc41d33336adacc7f40a6c'
    protected={str(p.relative_to(ROOT)):sha(p) for p in set(BASE.glob('layers/*.geojson'))|set(BASE.glob('current/*.geojson'))|{SOURCE}}
    mo_data=json.loads(SOURCE.read_bytes()); building_data=json.loads(BUILDINGS.read_bytes()); fs=building_data['features']
    assert len(fs)==6297 and sum(f['properties']['is_living'] is True for f in fs)==3044
    to_local=Transformer.from_crs(4326,32636,always_xy=True).transform
    native_local=Transformer.from_crs(32436,32636,always_xy=True).transform
    native_wgs=Transformer.from_crs(32436,4326,always_xy=True).transform
    study=polygonal(make_valid(transform(to_local,shape(json.loads((BASE/'current/analysis-boundary__spb-center.geojson').read_bytes())['features'][0]['geometry']))))
    municipalities=[]; source_checks=[]; clean_mos=[]
    for f in mo_data['features']:
        p=f['properties']; sid=p['OSM_ID']; g=polygonal(make_valid(transform(native_local,shape(f['geometry']))))
        population=OFFICIAL[sid]; share=min(1.,g.intersection(study).area/g.area)
        m={'mo_id':f'mo-{sid}','osm_relation_id':sid,'name':p['NAME'],'original_population':p['population'],'population':population,'reference_date':'2025-01-01','mo_area_m2':g.area,'study_intersection_m2':g.intersection(study).area,'study_area_share':share,'study_population_budget':halfup(population*share),'geometry':g,'links':[]}
        municipalities.append(m)
        source_checks.append({k:m[k] for k in ['mo_id','name','original_population','population','reference_date']}|{'matches_official':p['population']==population,'correction':population-p['population'],'source_url':OFFICIAL_URL})
        wg=transform(native_wgs,shape(f['geometry']))
        clean_mos.append({'type':'Feature','properties':{'mo_id':m['mo_id'],'name':p['NAME'],'oktmo':p.get('oktmo') or None,'population':population,'population_date':'2025-01-01'},'geometry':mapping(wg)})
    assert len(municipalities)==13 and sum(not r['matches_official'] for r in source_checks)==1
    overlaps=[]
    for i,a in enumerate(municipalities):
        for b in municipalities[i+1:]:
            area=a['geometry'].intersection(b['geometry']).area
            if area>1:overlaps.append({'a':a['mo_id'],'b':b['mo_id'],'area_m2':area})
    repairs=[]; building_links=defaultdict(list); unmatched=[]; fallback=[]; zero_area=[]
    for i,f in enumerate(fs):
        p=f['properties']
        if p['is_living'] is not True:continue
        g=transform(to_local,shape(f['geometry'])); original_g=g
        if not g.is_valid:
            repairs.append({'building_id':p['building_id'],'reason':is_valid_reason(g),'action':'repair in memory for area calculation only'})
            g=polygonal(make_valid(g))
        levels=p['building:levels']; assert isinstance(levels,int) and levels>0
        if g.is_empty or g.area<=0:
            point=original_g.centroid;assert not point.is_empty
            j=min(range(len(municipalities)),key=lambda j:point.distance(municipalities[j]['geometry']))
            m=municipalities[j];link={'building_id':p['building_id'],'building_index':i,'mo_index':j,'mo_id':m['mo_id'],'mo_name':m['name'],'footprint_intersection_m2':0.,'levels':levels,'floor_area_weight_m2':0.,'zero_area_geometry':True}
            m['links'].append(link);building_links[i].append(link);zero_area.append({'building_id':p['building_id'],'mo_id':m['mo_id'],'population_estimate':0,'reason':'No positive polygon area; zero model weight, not a confirmed absence of residents'})
            continue
        candidates=[]
        for j,m in enumerate(municipalities):
            inter=g.intersection(m['geometry']); area=inter.area
            if area>.0001:candidates.append((area,j))
        remaining=g
        for area,j in sorted(candidates,reverse=True):
            m=municipalities[j]; part=remaining.intersection(m['geometry']); area=part.area
            if area<=.0001:continue
            link={'building_id':p['building_id'],'building_index':i,'mo_index':j,'mo_id':m['mo_id'],'mo_name':m['name'],'footprint_intersection_m2':area,'levels':levels,'floor_area_weight_m2':area*levels}
            m['links'].append(link); building_links[i].append(link); remaining=remaining.difference(m['geometry'])
        if not building_links[i]:
            j=min(range(len(municipalities)),key=lambda j:g.distance(municipalities[j]['geometry']))
            dist=g.distance(municipalities[j]['geometry'])
            if dist<=15:
                m=municipalities[j]; link={'building_id':p['building_id'],'building_index':i,'mo_index':j,'mo_id':m['mo_id'],'mo_name':m['name'],'footprint_intersection_m2':g.area,'levels':levels,'floor_area_weight_m2':g.area*levels,'nearest_boundary_fallback_m':dist}
                m['links'].append(link);building_links[i].append(link);fallback.append({'building_id':p['building_id'],'distance_m':dist,'mo_id':m['mo_id']})
            else:unmatched.append({'building_id':p['building_id'],'nearest_mo_m':dist})
    assert not unmatched, unmatched
    totals=defaultdict(int); mo_report=[]
    for m in municipalities:
        links=m['links']; weight=math.fsum(r['floor_area_weight_m2'] for r in links); budget=m['study_population_budget']
        if weight:
            for r in links:
                exact=budget*r['floor_area_weight_m2']/weight
                r['population_unrounded']=exact; r['population_allocated']=math.floor(exact)
            remainder=budget-sum(r['population_allocated'] for r in links)
            ordered=sorted(links,key=lambda r:(-(r['population_unrounded']-r['population_allocated']),r['building_id']))
            for r in ordered[:remainder]:r['population_allocated']+=1
            assert sum(r['population_allocated'] for r in links)==budget
            for r in links:totals[r['building_index']]+=r['population_allocated']
        allocated=sum(r.get('population_allocated',0) for r in links)
        mo_report.append({k:v for k,v in m.items() if k not in ['geometry','links']}|{'residential_buildings_count':len(links),'residential_floor_area_weight_m2':weight,'allocated_population':allocated,'unallocated_inside_study':budget-allocated,'outside_study_population_budget':m['population']-budget,'population_balance_passed':allocated+(budget-allocated)+(m['population']-budget)==m['population']})
    output=[]
    for i,f in enumerate(fs):
        p=dict(f['properties']);p['population_estimate']=totals[i] if p['is_living'] is True else None
        output.append({'type':'Feature','properties':p,'geometry':f['geometry']})
    assert len(output)==6297 and len(output[0]['properties'])==16
    for a,b in zip(fs,output):
        assert a['geometry']==b['geometry']
        assert all(b['properties'][k]==v for k,v in a['properties'].items())
        if b['properties']['is_living'] is True:assert isinstance(b['properties']['population_estimate'],int) and b['properties']['population_estimate']>=0
        else:assert b['properties']['population_estimate'] is None
    total_alloc=sum(totals.values());assert total_alloc==sum(m['allocated_population'] for m in mo_report)
    model={'version':'3.1.0','population_reference_date':'2025-01-01','source_url':OFFICIAL_URL,'field':'population_estimate','weight':'footprint intersection area in EPSG:32636 times positive integer floors; residential buildings only','partial_MO_adjustment':'study population budget = official MO population times area(study boundary intersect MO) / area(MO), rounded half up; assumes uniform population density over MO footprint when estimating outside/inside share','allocation':'within each MO study budget allocated in proportion to floor-area weights of provided residential buildings, using largest remainders for exact integer totals','livingQuarters_used':False,'livingQuarters_exclusion_reason':'incomplete, partly area-allocated already, and unreliable positive flags in some nonresidential records; mixing it as a multiplier would distort relative weights','no_full_MO_building_inventory_available':True,'nonresidential_value':None,'geometry_unchanged':True}
    new_data={k:v for k,v in building_data.items() if k!='features'};new_data['name']='buildings-enriched__spb-center__v3.1.0';new_data.setdefault('merge_metadata',{})['population_model']=model
    new_data['features']=output
    def encode(d):
        head={k:v for k,v in d.items() if k!='features'}
        return (json.dumps(head,ensure_ascii=False,separators=(',',':'),allow_nan=False)[:-1]+',\n"features":[\n'+',\n'.join(json.dumps(f,ensure_ascii=False,separators=(',',':'),allow_nan=False) for f in d['features'])+'\n]}\n').encode('utf-8')
    archive=BASE/'originals/ingest-0006'/SOURCE.name;archive.parent.mkdir(parents=True,exist_ok=True)
    with archive.open('xb') as f:f.write(SOURCE.read_bytes())
    assert sha(archive)==sha(SOURCE)
    bversion=BASE/'layers/buildings-enriched__spb-center__v3.1.0.geojson';bpayload=encode(new_data)
    with bversion.open('xb') as f:f.write(bpayload)
    clean_mo_data={'type':'FeatureCollection','name':'municipal-population__spb-center__v1.0.0','crs':{'type':'name','properties':{'name':'urn:ogc:def:crs:OGC:1.3:CRS84'}},'population_source':{'date':'2025-01-01','url':OFFICIAL_URL},'features':clean_mos}
    mversion=BASE/'layers/municipal-population__spb-center__v1.0.0.geojson';mpayload=encode(clean_mo_data)
    with mversion.open('xb') as f:f.write(mpayload)
    bcheck=json.loads(bversion.read_bytes());mcheck=json.loads(mversion.read_bytes())
    assert len(bcheck['features'])==6297 and len(mcheck['features'])==13
    assert all(a['geometry']==b['geometry'] for a,b in zip(fs,bcheck['features']))
    for path,h in protected.items():assert sha(ROOT/path)==h,path
    BUILDINGS.write_bytes(bpayload);mcurrent=BASE/'current/municipal-population__spb-center.geojson';assert not mcurrent.exists();mcurrent.write_bytes(mpayload)
    assert sha(BUILDINGS)==sha(bversion) and sha(mcurrent)==sha(mversion)
    for path,h in protected.items():
        if ROOT/path!=BUILDINGS:assert sha(ROOT/path)==h,path
    linkrows=[r for m in municipalities for r in m['links']]
    report={'date':'2026-12-01','version':'3.1.0','source_building_version':'3.0.4','building_sha256':sha(bversion),'municipal_layer_sha256':sha(mversion),'population_input_sha256':sha(SOURCE),'population_input_bytes':SOURCE.stat().st_size,'input_declared_crs':'EPSG:32436 (WGS 72BE / UTM 36N), respected during transformation','population_source_checks':source_checks,'model':model,'counts':{'total_buildings':6297,'residential_buildings':3044,'estimated_residential_buildings':len(totals),'residential_buildings_with_zero_estimate':sum(output[i]['properties']['population_estimate']==0 for i in building_links),'municipalities':13,'municipalities_with_residential_buildings':sum(bool(m['links']) for m in municipalities),'cross_boundary_buildings':sum(len(v)>1 for v in building_links.values()),'geometry_repairs_in_memory':len(repairs),'nearest_boundary_fallbacks':len(fallback),'population_estimate_total':total_alloc,'official_population_total_all_13_MOs':sum(OFFICIAL.values())},'municipal_balances':mo_report,'municipal_overlaps_over_1m2':overlaps,'geometry_calculation_repairs':repairs,'boundary_fallbacks':fallback,'protected_hashes':protected,'checks':{'all_input_geometries_unchanged':True,'all_previous_building_attributes_unchanged':True,'old_versions_and_sources_unchanged':True,'population_nonnegative_integer_for_every_residential_feature':True,'all_municipal_population_balances_passed':all(m['population_balance_passed'] for m in mo_report),'integer_allocations_exact_for_each_MO_study_budget_with_houses':True},'limitations':['Inside/outside partial-MO population split uses MO land/geometry area, not full residential floor-area inventory; water and nonresidential land can bias that share.','Allocation assumes equal residential intensity per footprint area times floors within each MO study budget; commercial floors/voids/occupancy are not measured.','Some floors are estimates from neighbors; is_living includes unverified source-supported classifications.','livingQuarters not used; no claim of actual occupants per building.','Zero integer estimate possible for very small residential-labelled polygons. No population inferred for nonresidential features.']}
    report['zero_area_buildings']=zero_area
    (BASE/'reports/population-allocation-v3.1.0.json').write_text(json.dumps(report,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
    for filename,records in [('population-source-check-2025.csv',source_checks),('population-municipal-balances-v3.1.0.csv',mo_report),('population-building-weights-v3.1.0.csv',linkrows)]:
        with (BASE/'reports'/filename).open('x',encoding='utf-8-sig',newline='') as f:
            fields=list(dict.fromkeys(k for r in records for k in r));w=csv.DictWriter(f,fieldnames=fields);w.writeheader();w.writerows(records)
    print(json.dumps({k:v for k,v in report.items() if k in ['counts','checks','building_sha256','municipal_layer_sha256','population_input_sha256','population_input_bytes','municipal_balances']},ensure_ascii=False,indent=2),flush=True)

if __name__=='__main__':run()
