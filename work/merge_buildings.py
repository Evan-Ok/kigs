import os
_dll=os.add_dll_directory('C:/Program Files/QGIS 3.44.14/bin')
os.environ['PROJ_DATA']='C:/Program Files/QGIS 3.44.14/share/proj'
import json, sqlite3, hashlib, math, statistics, csv
from pathlib import Path
from collections import Counter, defaultdict
from shapely import from_wkb, force_2d, make_valid, is_valid_reason, STRtree, normalize
from shapely.geometry import shape, mapping, MultiPolygon, Polygon, GeometryCollection
from shapely.ops import transform, unary_union
from pyproj import Transformer

ROOT=Path(__file__).resolve().parents[1]
BASE=ROOT/'outputs/spb-geodata'
OSM_PATH=BASE/'originals/ingest-0004/building_all.geojson'
AGE_PATH=ROOT/'inputs/buildingAges.gpkg'

def sha(path): return hashlib.sha256(path.read_bytes()).hexdigest()
def polygonal(g):
    if g.geom_type in ('Polygon','MultiPolygon'): return g
    parts=[]
    if hasattr(g,'geoms'):
        for child in g.geoms:
            p=polygonal(child)
            if not p.is_empty: parts.append(p)
    return unary_union(parts) if parts else Polygon()

def load():
    data=json.loads(OSM_PATH.read_bytes()); old=data['features']
    current=json.loads((BASE/'current/buildings__spb-center.geojson').read_bytes())['features']
    assert len(current)==len(old)
    for a,b in zip(old,current): assert a['geometry']==b['geometry']
    con=sqlite3.connect(AGE_PATH.resolve().as_uri()+'?mode=ro&immutable=1',uri=True)
    con.execute('PRAGMA query_only=ON'); con.row_factory=sqlite3.Row
    rows=[dict(r) for r in con.execute('SELECT * FROM pasted_features ORDER BY fid')]; con.close()
    to_local=Transformer.from_crs(4326,32636,always_xy=True).transform
    age_local=Transformer.from_crs(3857,32636,always_xy=True).transform
    age_wgs=Transformer.from_crs(3857,4326,always_xy=True).transform
    old_geo=[]; age_geo=[]; age_wgs_geo=[]; repairs=[]
    for side,items in [('osm',old),('ages',rows)]:
        for i,r in enumerate(items):
            if side=='osm': g=shape(r['geometry']); projected=transform(to_local,g)
            else:
                blob=r['geom']; env=(blob[3]>>1)&7; offset=8+{0:0,1:32,2:48,3:48,4:64}[env]
                g=force_2d(from_wkb(blob[offset:])); projected=transform(age_local,g)
                age_wgs_geo.append(transform(age_wgs,g))
            if not projected.is_valid:
                reason=is_valid_reason(projected); projected=polygonal(make_valid(projected))
                repairs.append({'source':side,'index':i,'reason':reason,'use':'matching only; input geometry unchanged'})
            if projected.is_empty or projected.area<=0:
                repairs.append({'source':side,'index':i,'reason':'No positive polygon area after validation','use':'excluded from matching; original feature retained'})
            (old_geo if side=='osm' else age_geo).append(projected)
    return old,current,rows,old_geo,age_geo,age_wgs_geo,repairs

def compare(old_geo,age_geo):
    tree=STRtree(age_geo); by_osm=defaultdict(list); by_age=defaultdict(list)
    for i,g in enumerate(old_geo):
        if g.is_empty or g.area<=0: continue
        for j0 in tree.query(g,predicate='intersects'):
            j=int(j0); a=age_geo[j]
            if a.is_empty or a.area<=0: continue
            intersection=g.intersection(a).area
            if intersection<=.01: continue
            co=intersection/g.area; ca=intersection/a.area; iou=intersection/(g.area+a.area-intersection)
            if max(co,ca)<.05: continue
            pair={'osm_index':i,'age_index':j,'iou':iou,'osm_coverage':co,'age_coverage':ca,'intersection_m2':intersection,'centroid_distance_m':g.centroid.distance(a.centroid)}
            by_osm[i].append(pair); by_age[j].append(pair)
        if i and i%1500==0: print('compared',i,flush=True)
    for d in (by_osm,by_age):
        for pairs in d.values(): pairs.sort(key=lambda p:p['iou'],reverse=True)
    accepted=[]
    for i,pairs in by_osm.items():
        p=pairs[0]; j=p['age_index']; alternatives=by_age[j]
        if alternatives[0]['osm_index']!=i: continue
        om=p['iou']-(pairs[1]['iou'] if len(pairs)>1 else 0)
        am=p['iou']-(alternatives[1]['iou'] if len(alternatives)>1 else 0)
        mincov=min(p['osm_coverage'],p['age_coverage'])
        if p['iou']>=.75 and mincov>=.8 and min(om,am)>=.15:
            accepted.append({**p,'method':'mutual_best_overlap','confidence':'high','osm_margin':om,'age_margin':am})
        elif p['iou']>=.65 and mincov>=.75 and min(om,am)>=.15 and p['centroid_distance_m']<=5:
            haus=old_geo[i].hausdorff_distance(age_geo[j])
            if haus<=7:
                accepted.append({**p,'method':'mutual_best_overlap_and_boundary','confidence':'medium','boundary_distance_m':haus,'osm_margin':om,'age_margin':am})
        elif p['iou']>=.55 and mincov>=.65 and min(om,am)>=.2 and p['centroid_distance_m']<=5:
            haus=old_geo[i].hausdorff_distance(age_geo[j])
            if haus<=3:
                accepted.append({**p,'method':'mutual_best_overlap_and_boundary','confidence':'medium','boundary_distance_m':haus,'osm_margin':om,'age_margin':am})
    return by_osm,by_age,accepted

def analyze():
    old,current,rows,og,ag,aw,repairs=load()
    print('loaded',len(old),len(rows),'repaired_for_matching',len(repairs),flush=True)
    bo,ba,accepted=compare(og,ag)
    matched_o={p['osm_index'] for p in accepted}; matched_a={p['age_index'] for p in accepted}
    groups=[]
    for j,g in enumerate(ag):
        if g.is_empty or g.area<=0: continue
        if j in matched_a: continue
        members=[p for p in ba.get(j,[]) if p['osm_index'] not in matched_o and p['osm_coverage']>=.9 and p['age_coverage']>=.05]
        if len(members)<2: continue
        union=unary_union([og[p['osm_index']] for p in members])
        coverage=union.intersection(g).area/g.area
        if coverage>=.85:
            groups.append({'age_index':j,'age_fid':rows[j]['fid'],'members':members,'union_age_coverage':coverage})
    result={'input_sha256':{'osm':sha(OSM_PATH),'ages':sha(AGE_PATH)},'counts':{'osm':len(old),'ages':len(rows),'pairs':sum(map(len,bo.values())),'accepted':len(accepted),'accepted_by_confidence':dict(Counter(p['confidence'] for p in accepted)),'matched_age_with_year':sum(rows[j]['r_year_int'] is not None for j in matched_a),'osm_unmatched':len(old)-len(matched_o),'ages_unmatched':len(rows)-len(matched_a),'split_group_candidates':len(groups)},'geometry_matching_repairs':repairs,'best_iou_counts':{str(t):sum(pairs[0]['iou']>=t for pairs in bo.values()) for t in (.25,.5,.65,.75,.9,.95)},'accepted_pairs':accepted,'split_group_candidates':groups,'unmatched_ages_summary':{'has_year':sum(rows[j]['r_year_int'] is not None for j in range(len(rows)) if j not in matched_a),'best_iou':{str(t):sum(bool(ba.get(j)) and ba[j][0]['iou']>=t for j in range(len(rows)) if j not in matched_a) for t in (.25,.5,.65,.75)}},'candidates_by_osm':{str(i):p for i,p in bo.items()}}
    (ROOT/'work/merge_match_analysis.json').write_text(json.dumps(result,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
    print(json.dumps({k:v for k,v in result.items() if k not in ['accepted_pairs','split_group_candidates','candidates_by_osm','geometry_matching_repairs']},indent=2),flush=True)
    print('split_samples',json.dumps([{'age_fid':g['age_fid'],'members':len(g['members']),'coverage':g['union_age_coverage']} for g in groups[:10]]),flush=True)

if __name__=='__main__': analyze()
