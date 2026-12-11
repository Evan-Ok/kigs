import os,json,collections
from pathlib import Path
dll=os.add_dll_directory('C:/Program Files/QGIS 3.44.14/bin')
from shapely.geometry import shape
from shapely import make_valid,normalize
from shapely.ops import transform
from shapely.strtree import STRtree
from pyproj import Transformer
root=Path.cwd(); base=root/'outputs/spb-geodata'
source=json.loads((root/'inputs/здания_на_территории.geojson').read_text(encoding='utf-8-sig'))
target=json.loads((base/'current/buildings-enriched__spb-center__v3.1.0__clean.geojson').read_text(encoding='utf-8-sig'))
tx=Transformer.from_crs('OGC:CRS84','EPSG:32636',always_xy=True).transform
tt=[shape(f['geometry']) for f in target['features']]; tree=STRtree(tt)
exact={}
for i,g in enumerate(tt):exact.setdefault(normalize(g).wkb,[]).append(i)
profiles=[]
print('INDEX_READY',flush=True)
for j,f in enumerate(source['features']):
 p=f['properties']
 if p.get('Численность сотрудников') is None and not p.get('Наименование организации'):continue
 g=shape(f['geometry']); matches=exact.get(normalize(g).wkb,[])
 areas=[]; ga=transform(tx,g).area if len(matches)!=1 else 0
 for i in ([] if len(matches)==1 else tree.query(g,predicate='intersects')):
  i=int(i); inter=transform(tx,make_valid(g).intersection(make_valid(tt[i]))).area
  if inter>0:
   ta=transform(tx,tt[i]).area
   areas.append({'target_id':target['features'][i]['properties']['building_id'],'intersection_m2':inter,'source_coverage':inter/ga if ga else 0,'target_coverage':inter/ta if ta else 0,'iou':inter/(ga+ta-inter) if ga+ta>inter else 1})
 areas.sort(key=lambda r:r['intersection_m2'],reverse=True)
 profiles.append({'source_index_1based':j+1,'osm_id':p.get('OSM_ID'),'osm_type':p.get('OSM_TYPE'),'name':p.get('Наименование организации'),'employees':p.get('Численность сотрудников'),'group':p.get('Группа_дома'),'accounting_contour':p.get('Учетный_контур'),'exact_target_ids':[target['features'][i]['properties']['building_id'] for i in matches],'top_spatial_matches':areas[:6]})
counts=collections.Counter('unique_exact' if len(p['exact_target_ids'])==1 else 'multiple_exact' if p['exact_target_ids'] else 'high_overlap' if p['top_spatial_matches'] and p['top_spatial_matches'][0]['iou']>=.8 else 'other' for p in profiles)
print('MATCH',dict(counts),'ROWS',len(profiles),'EMPLOYEES_SUM',sum(p['employees'] or 0 for p in profiles),'EMPLOYEES_RANGE',min(p['employees'] for p in profiles if p['employees'] is not None),max(p['employees'] for p in profiles if p['employees'] is not None))
for p in profiles:
 if len(p['exact_target_ids'])!=1:print('NONEXACT',json.dumps(p,ensure_ascii=False))
dups=collections.defaultdict(list)
for p in profiles:dups[p['name']].append(p)
print('REPEATED_ORGS',json.dumps([v for v in dups.values() if len(v)>1],ensure_ascii=False))
(root/'work/institutions-match-inventory.json').write_text(json.dumps(profiles,ensure_ascii=False,indent=2),encoding='utf-8')
