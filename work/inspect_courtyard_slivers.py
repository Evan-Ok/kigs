import os,json
from pathlib import Path
dll=os.add_dll_directory('C:/Program Files/QGIS 3.44.14/bin')
from shapely.geometry import shape
from shapely.ops import transform
from pyproj import Transformer
base=Path.cwd()/'outputs/spb-geodata'
data=json.loads((base/'layers/courtyard-areas__spb-center__v1.0.0.geojson').read_text(encoding='utf-8'))
tx=Transformer.from_crs('OGC:CRS84','EPSG:32636',always_xy=True).transform
parts=[transform(tx,p) for f in data['features'] for p in shape(f['geometry']).geoms]
print('PARTS',len(parts),'AREA',sum(p.area for p in parts))
for cutoff in [1,5,10,20,50]:
 pp=[p for p in parts if p.area<cutoff]
 print('BELOW_AREA',cutoff,'COUNT',len(pp),'AREA_M2',sum(p.area for p in pp))
for radius in [0.5,0.75,1.0,1.5]:
 vanished=[p for p in parts if p.buffer(-radius).is_empty]
 print('NO_CORE_RADIUS',radius,'COUNT',len(vanished),'AREA_M2',sum(p.area for p in vanished))
