import json, hashlib, math
from collections import Counter
from pathlib import Path
root=Path(__file__).resolve().parents[1]
data=json.loads((root/'inputs/building_all.geojson').read_bytes())
boundary=json.loads((root/'outputs/spb-geodata/current/analysis-boundary__spb-center.geojson').read_bytes())['features'][0]['geometry']['coordinates'][0][0]
segments=list(zip(boundary,boundary[1:]))
def inside(p):
    x,y=p; hit=False
    for (ax,ay),(bx,by) in segments:
        if min(ax,bx)-1e-10<=x<=max(ax,bx)+1e-10 and min(ay,by)-1e-10<=y<=max(ay,by)+1e-10 and abs((bx-ax)*(y-ay)-(by-ay)*(x-ax))<=1e-13:
            return True
        if (ay>y)!=(by>y) and x<(bx-ax)*(y-ay)/(by-ay)+ax: hit=not hit
    return hit
fs=data['features']; coords=[]; outside=[]; invalid=[]; duplicates=Counter(); rings=0; open_rings=0; repeated=0
cache={}
for i,f in enumerate(fs):
    g=f['geometry']; duplicates[hashlib.sha256(json.dumps(g,sort_keys=True,separators=(',',':')).encode()).hexdigest()]+=1
    bad=0
    for poly in g['coordinates']:
        for r in poly:
            rings+=1; open_rings+=int(not r or r[0]!=r[-1]); repeated+=sum(a==b for a,b in zip(r,r[1:]))
            for p in r:
                if len(p)!=2 or not all(isinstance(v,(int,float)) and math.isfinite(v) for v in p): invalid.append(i); continue
                coords.append(p); key=tuple(p)
                if key not in cache: cache[key]=inside(p)
                if not cache[key]: bad+=1
    if bad: outside.append({'feature_index_zero_based':i,'outside_positions':bad,'source_id':f['properties'].get('id')})
summary={'features':len(fs),'bbox':[min(p[0] for p in coords),min(p[1] for p in coords),max(p[0] for p in coords),max(p[1] for p in coords)],'position_count':len(coords),'ring_count':rings,'open_rings':open_rings,'adjacent_duplicates':repeated,'invalid_coordinate_features':sorted(set(invalid)),'exact_geometry_duplicate_excess':sum(n-1 for n in duplicates.values()),'features_with_positions_outside_boundary':len(outside),'outside_details':outside,'clip_check_method':'Vertex inclusion against current boundary with numerical tolerance. Not full polygon containment/overlay; vertices on boundary count inside. No geometry modification.'}
for k in ['building','building:levels','is_living','abandoned']:
    summary[k]=dict(Counter(str(f['properties'].get(k)) for f in fs))
summary['id_stats']={}
for k in ['id','@id']:
    vals=[f['properties'].get(k) for f in fs if f['properties'].get(k) is not None]
    c=Counter(vals); summary['id_stats'][k]={'non_null':len(vals),'unique_non_null':len(c),'repeated_values':sum(n>1 for n in c.values()),'duplicate_excess':len(vals)-len(c)}
summary['both_source_ids']=sum(f['properties'].get('id') is not None and f['properties'].get('@id') is not None for f in fs)
summary['different_source_ids_when_both']=sum(f['properties'].get('id') is not None and f['properties'].get('@id') is not None and f['properties']['id']!=f['properties']['@id'] for f in fs)
out=root/'work/buildings_profile.json'; out.write_text(json.dumps(summary,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
print(json.dumps({k:v for k,v in summary.items() if k!='outside_details'},ensure_ascii=True,indent=2))
