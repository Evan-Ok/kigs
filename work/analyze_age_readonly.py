import json, sqlite3, struct, math, hashlib, statistics
from pathlib import Path
from collections import Counter, defaultdict
root=Path(__file__).resolve().parents[1]
path=root/'inputs/buildingAges.gpkg'
initial=hashlib.sha256(path.read_bytes()).hexdigest()
con=sqlite3.connect(path.resolve().as_uri()+'?mode=ro&immutable=1',uri=True)
con.execute('PRAGMA query_only=ON'); con.row_factory=sqlite3.Row
rows=list(con.execute('SELECT * FROM pasted_features')); con.close()
def wkb(blob):
    flags=blob[3]; env=(flags>>1)&7; off=8+{0:0,1:32,2:48,3:48,4:64}[env]
    def parse(off):
        order='<' if blob[off]==1 else '>'; typ=struct.unpack_from(order+'I',blob,off+1)[0]; off+=5
        hasz=bool(typ&0x80000000); hasm=bool(typ&0x40000000); srid=bool(typ&0x20000000)
        typ &= 0x1fffffff
        dimtype=typ//1000; basic=typ%1000; dim=2+int(hasz or dimtype in (1,3))+int(hasm or dimtype in (2,3))
        if srid: off+=4
        count=struct.unpack_from(order+'I',blob,off)[0]; off+=4
        result=[]
        if basic==3:
            for _ in range(count):
                n=struct.unpack_from(order+'I',blob,off)[0]; off+=4
                ring=[]
                for _ in range(n): ring.append(struct.unpack_from(order+'d'*dim,blob,off)); off+=8*dim
                result.append(ring)
        elif basic==6:
            for _ in range(count):
                child,off=parse(off); result.append(child)
        else: raise ValueError(typ)
        return result,off
    geom,end=parse(off); assert end==len(blob), (end,len(blob))
    return geom
age=[wkb(r['geom']) for r in rows]
osm=json.loads((root/'outputs/spb-geodata/current/buildings__spb-center.geojson').read_bytes())['features']
R=6378137.0
def project(p):
    lon,lat=p[:2]; return (R*math.radians(lon),R*math.log(math.tan(math.pi/4+math.radians(lat)/2)))
def inverse(p): return (math.degrees(p[0]/R),math.degrees(2*math.atan(math.exp(p[1]/R))-math.pi/2))
og=[]
for f in osm: og.append([[[project(p) for p in ring] for ring in poly] for poly in f['geometry']['coordinates']])
def info(g):
    pts=[p for poly in g for ring in poly for p in ring]; total=0; cx=0; cy=0
    for poly in g:
        for ri,ring in enumerate(poly):
            ox,oy=ring[0][:2]; twice=0; xx=0; yy=0
            for a,b in zip(ring,ring[1:]):
                ax,ay=a[0]-ox,a[1]-oy; bx,by=b[0]-ox,b[1]-oy; v=ax*by-bx*ay
                twice+=v; xx+=(ax+bx)*v; yy+=(ay+by)*v
            if twice:
                area=abs(twice/2)*(1 if ri==0 else -1)
                total+=area; cx+=area*(ox+xx/(3*twice)); cy+=area*(oy+yy/(3*twice))
    if not total: center=(sum(p[0] for p in pts)/len(pts),sum(p[1] for p in pts)/len(pts))
    else: center=(cx/total,cy/total)
    return {'area':total,'center':center,'bbox':(min(p[0] for p in pts),min(p[1] for p in pts),max(p[0] for p in pts),max(p[1] for p in pts)),'vertices':len(pts)}
ai=[info(g) for g in age]; oi=[info(g) for g in og]
def canon_ring(r,step):
    pts=[]
    for p in r:
        q=(round(p[0]/step),round(p[1]/step))
        if not pts or pts[-1]!=q: pts.append(q)
    if pts and pts[0]==pts[-1]: pts.pop()
    if not pts: return ()
    # compare all rotations starting at the lowest coordinate, in both orientations
    candidates=[]
    for seq in (pts,list(reversed(pts))):
        v=min(seq)
        for i,p in enumerate(seq):
            if p==v: candidates.append(tuple(seq[i:]+seq[:i]))
    return min(candidates)
def sig(g,step):
    return tuple(sorted((canon_ring(poly[0],step),tuple(sorted(canon_ring(r,step) for r in poly[1:]))) for poly in g))
matches={}
for step in (0.01,0.1,1.0):
    index=defaultdict(list)
    for i,g in enumerate(og): index[sig(g,step)].append(i)
    pairs=[(i,index[sig(g,step)]) for i,g in enumerate(age) if sig(g,step) in index]
    matches[str(step)]={'age_features_matched':len(pairs),'osm_features_matched':len({j for _,js in pairs for j in js}),'pairs_sample':[(rows[i]['fid'],[osm[j]['properties']['building_id'] for j in js]) for i,js in pairs[:5]]}
grid=defaultdict(list); cell=200
for i,v in enumerate(oi): grid[(math.floor(v['center'][0]/cell),math.floor(v['center'][1]/cell))].append(i)
nearest=[]
for i,v in enumerate(ai):
    x,y=v['center']; gx,gy=math.floor(x/cell),math.floor(y/cell)
    candidates=[j for dx in (-1,0,1) for dy in (-1,0,1) for j in grid.get((gx+dx,gy+dy),[])]
    if not candidates: continue
    j=min(candidates,key=lambda j:(oi[j]['center'][0]-x)**2+(oi[j]['center'][1]-y)**2)
    latitude=inverse((x,y))[1]; scale=math.cos(math.radians(latitude))
    dist=math.dist(v['center'],oi[j]['center'])*scale
    ratio=v['area']/oi[j]['area'] if oi[j]['area'] else None
    nearest.append((i,j,dist,ratio))
boundary=json.loads((root/'outputs/spb-geodata/current/analysis-boundary__spb-center.geojson').read_bytes())['features'][0]['geometry']['coordinates'][0][0]
br=[project(p) for p in boundary]
def inside(p):
    x,y=p; hit=False
    for (ax,ay),(bx,by) in zip(br,br[1:]):
        if (ay>y)!=(by>y) and x<(bx-ax)*(y-ay)/(by-ay)+ax: hit=not hit
    return hit
age_inside=sum(inside(v['center']) for v in ai); osm_inside=sum(inside(v['center']) for v in oi)
zvalues=Counter(p[2] if len(p)>2 else None for g in age for poly in g for ring in poly for p in ring)
years=[r['r_year_int'] for r in rows if r['r_year_int'] is not None]
year_strings=[r['r_years_str'] for r in rows if r['r_years_str']]
multi_year=[(r['fid'],r['r_year_int'],r['r_years_str']) for r in rows if r['r_years_str'] and not str(r['r_years_str']).strip().isdigit()]
ratios=[r['area_python']/r['area_qgis'] for r in rows if r['area_python'] is not None and r['area_qgis'] and r['area_qgis']>0]
area_errors=[abs(v['area']-r['area_python'])/r['area_python'] for r,v in zip(rows,ai) if r['area_python'] and r['area_python']>0]
summary={'age_count':len(age),'osm_count':len(og),'age_bbox_lonlat':[*inverse((min(v['bbox'][0] for v in ai),min(v['bbox'][1] for v in ai))),*inverse((max(v['bbox'][2] for v in ai),max(v['bbox'][3] for v in ai)))],'osm_bbox_lonlat':[min(p[0] for f in osm for poly in f['geometry']['coordinates'] for ring in poly for p in ring),min(p[1] for f in osm for poly in f['geometry']['coordinates'] for ring in poly for p in ring),max(p[0] for f in osm for poly in f['geometry']['coordinates'] for ring in poly for p in ring),max(p[1] for f in osm for poly in f['geometry']['coordinates'] for ring in poly for p in ring)],'z_distribution':zvalues.most_common(6),'matching_canonical_xy_in_3857_quantization_units':matches,'age_centroids_inside_boundary':age_inside,'age_centroids_outside_boundary':len(age)-age_inside,'osm_centroids_inside_boundary':osm_inside,'nearest_centroid_approx_ground_metres':{str(t):sum(d<=t for i,j,d,r in nearest) for t in (1,2,5,10,20,50)},'near_2m_area_ratio_0.8_to_1.25':sum(d<=2 and r is not None and .8<=r<=1.25 for i,j,d,r in nearest),'year_non_null':len(years),'year_min':min(years),'year_max':max(years),'year_non_integral':sum(v!=int(v) for v in years),'year_multivalue_strings':len(multi_year),'year_multivalue_samples':multi_year[:15],'floors_positive':sum(r['r_floors'] is not None and r['r_floors']>0 for r in rows),'floors_zero':sum(r['r_floors']==0 for r in rows),'floors_negative':sum(r['r_floors'] is not None and r['r_floors']<0 for r in rows),'livingQuarters_min':min(r['livingQuarters'] for r in rows if r['livingQuarters'] is not None),'livingQuarters_max':max(r['livingQuarters'] for r in rows if r['livingQuarters'] is not None),'area_python_over_area_qgis':{'min':min(ratios),'median':statistics.median(ratios),'max':max(ratios)},'geometry_planar_area_vs_area_python_relative_error':{'median':statistics.median(area_errors),'max':max(area_errors)},'unchanged_sha256':initial}
assert hashlib.sha256(path.read_bytes()).hexdigest()==initial
print(json.dumps(summary,ensure_ascii=True,indent=2))

# Sample all original vertices against the opposite boundary for the nearest-centroid candidate.
# This is a vertex-to-segment diagnostic, not polygon overlay or continuous Hausdorff distance.
def boundary_segments(g): return [(a[:2],b[:2]) for poly in g for ring in poly for a,b in zip(ring,ring[1:])]
def dist2(p,a,b):
    x,y=p[:2]; ax,ay=a; bx,by=b; dx=bx-ax; dy=by-ay; norm=dx*dx+dy*dy
    t=max(0,min(1,((x-ax)*dx+(y-ay)*dy)/norm)) if norm else 0
    return (x-ax-t*dx)**2+(y-ay-t*dy)**2
def directed(g,segs):
    return max(min(dist2(p,a,b) for a,b in segs) for poly in g for ring in poly for p in ring)
diagnostics=[]
for i,j,d,ratio in nearest:
    if d>20 or ratio is None or not .5<=ratio<=2: continue
    scale=math.cos(math.radians(inverse(ai[i]['center'])[1]))
    deviation=math.sqrt(max(directed(age[i],boundary_segments(og[j])),directed(og[j],boundary_segments(age[i]))))*scale
    diagnostics.append((i,j,deviation,d,ratio))
good=[v for v in diagnostics if v[2]<=2 and .8<=v[4]<=1.25]
fractions_x=Counter(round(p[0]%1,6) for g in age for poly in g for ring in poly for p in ring)
fractions_y=Counter(round(p[1]%1,6) for g in age for poly in g for ring in poly for p in ring)
print('comparison_detail',json.dumps({'nearest_centroid_candidates_tested':len(diagnostics),'symmetric_vertex_to_segment_max_approx_ground_metres':{str(t):sum(v[2]<=t for v in diagnostics) for t in (.25,.5,1,2,5,10)},'deviation_at_most_2m_and_area_ratio_0.8_to_1.25':len(good),'distinct_osm_in_good':len({v[1] for v in good}),'median_age_vertices':statistics.median(v['vertices'] for v in ai),'median_osm_vertices':statistics.median(v['vertices'] for v in oi),'x_fractional_top':fractions_x.most_common(5),'y_fractional_top':fractions_y.most_common(5)},ensure_ascii=True,indent=2))
assert hashlib.sha256(path.read_bytes()).hexdigest()==initial
