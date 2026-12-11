import os,json,hashlib,csv,collections
from pathlib import Path
dll=os.add_dll_directory('C:/Program Files/QGIS 3.44.14/bin')
from shapely import make_valid
from shapely.geometry import shape,mapping
from shapely.ops import transform
from shapely.strtree import STRtree
from pyproj import Transformer
root=Path.cwd(); base=root/'outputs/spb-geodata'
oldname='courtyard-areas__spb-center__v1.2.0'; newname='courtyard-areas__spb-center__v2.0.0'
src=base/f'layers/{oldname}.geojson'; hp=base/'current/buildings-enriched__spb-center__v3.1.0__clean.geojson'
layer=base/f'layers/{newname}.geojson'; current=base/f'current/{newname}__clean.geojson'
assert not layer.exists() and not current.exists()
sha=lambda p: hashlib.sha256(p.read_bytes()).hexdigest()
protected=list((base/'layers').glob('*.geojson'))+list((base/'originals').rglob('*.*'))+list((base/'current').glob('*.geojson'))
hashes={str(p.relative_to(base)):sha(p) for p in protected}
source=json.loads(src.read_text(encoding='utf-8')); houses=json.loads(hp.read_text(encoding='utf-8'))
living=[f for f in houses['features'] if f['properties'].get('is_living') is True]
living_geoms=[make_valid(shape(f['geometry'])) for f in living]; tree=STRtree(living_geoms)
tx=Transformer.from_crs('OGC:CRS84','EPSG:32636',always_xy=True).transform
out=[]; audit=[]; matches=[]
for f in source['features']:
 block_id=f['properties']['block_id']; assert f['geometry']['type']=='MultiPolygon'
 for i,coords in enumerate(f['geometry']['coordinates'],1):
  geometry={'type':'Polygon','coordinates':coords}; poly=shape(geometry)
  assert poly.is_valid and not poly.is_empty
  courtyard_id=f'yard-{block_id.removeprefix("block-")}-{i:04d}'
  hits=sorted(int(j) for j in tree.query(poly,predicate='intersects'))
  value=bool(hits)
  props={'courtyard_id':courtyard_id,'block_id':block_id,'area_m2':round(transform(tx,poly).area,2),'is_liiving':value}
  out.append({'type':'Feature','properties':props,'geometry':geometry})
  audit.append({'courtyard_id':courtyard_id,'block_id':block_id,'source_part_index_1based':i,'area_m2':props['area_m2'],'is_liiving':value,'living_building_count':len(hits)})
  for j in hits: matches.append({'courtyard_id':courtyard_id,'building_id':living[j]['properties']['building_id']})
data={'type':'FeatureCollection','name':newname,'crs':source['crs'],'features':out}
layer.write_text(json.dumps(data,ensure_ascii=False,indent=2)+'\n',encoding='utf-8'); current.write_bytes(layer.read_bytes())
checked=json.loads(current.read_text(encoding='utf-8'))
assert len(checked['features'])==2563
assert len({f['properties']['courtyard_id'] for f in checked['features']})==2563
expected=[{'type':'Polygon','coordinates':coords} for f in source['features'] for coords in f['geometry']['coordinates']]
assert all(a==b['geometry'] for a,b in zip(expected,checked['features']))
assert all(shape(f['geometry']).is_valid for f in checked['features'])
assert sha(layer)==sha(current)
assert hashes=={str(p.relative_to(base)):sha(p) for p in protected}
for name,rows,fields in [('courtyard-parts-v2.0.0.csv',audit,list(audit[0])),('courtyard-living-building-links-v2.0.0.csv',matches,['courtyard_id','building_id'])]:
 with (base/'reports'/name).open('w',encoding='utf-8-sig',newline='') as fp:
  w=csv.DictWriter(fp,fieldnames=fields); w.writeheader(); w.writerows(rows)
counts=collections.Counter(str(f['properties']['is_liiving']).lower() for f in out)
report={'version':'2.0.0','date':'2026-12-02','source_sha256':{str(p.relative_to(base)):sha(p) for p in [src,hp]},'output_sha256':sha(layer),'features':len(out),'blocks':len({f['properties']['block_id'] for f in out}),'counts':dict(counts),'living_buildings_considered':len(living),'courtyard_building_links':len(matches),'fields':['courtyard_id','block_id','area_m2','is_liiving'],'method':'Each original Polygon part becomes its own Feature; coordinates, holes and part order retained exactly. is_liiving=true iff intersects at least one source residential building (including boundary/point touch). No buffer, distance tolerance, majority criterion, or classification by whole block. make_valid only temporary residential building copies; saved sources unchanged.','id_rule':'yard-<6-digit block suffix>-<4-digit part ordinal in source v1.2.0>; preserve these IDs by geometric matching in future geometry updates, not by arbitrary reorder.','checks':'2563 unique IDs, all serialized polygons valid, exact source coordinate equality for every part, block link retained, unchanged protected file hashes, identical current/layers bytes.'}
rp=base/'reports/courtyard-parts-v2.0.0.json'; rp.write_text(json.dumps(report,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
p=base/'COURTYARD_AREAS.md'; text=p.read_text(encoding='utf-8').replace('актуальная версия 1.2.0','актуальная версия 2.0.0',1).replace(f'current/{oldname}__clean.geojson',f'current/{newname}__clean.geojson')
intro=f'''## Отдельные дворы и любое пересечение с жилым зданием — 2.0.0

По уточнению пользователя каждый из 2 563 полигонов версии 1.2.0 стал отдельным объектом Polygon. Все координаты и внутренние кольца сохранены точно. Принадлежность к 293 кварталам хранится в block_id. Добавлен уникальный courtyard_id вида yard-000001-0001: номер квартала и порядковый номер части в сохранённой 1.2.0. При будущих обновлениях сохранять ID сопоставлением контуров, не перенумеровывать по новому порядку.

is_liiving=true, если сам этот полигон пересекается хотя бы с одним зданием is_living=true из buildings-enriched 3.1.0. Касание границы или точки тоже считается. Большинство площади и класс квартала больше не используются. Нет буфера или порога расстояния: щель между геометриями не считается касанием. Отверстия в зданиях учитываются. Исходная классификация жилых зданий остаётся условно достоверной; это не подтверждает доступность/использование двора.

Итог: true — {counts['true']}, false — {counts['false']}. Поля актуального файла: courtyard_id, block_id, area_m2, is_liiving. Площадь пересчитана для каждой отдельной части в EPSG:32636; геометрия CRS84 не менялась. Предыдущие версии сохранены в layers.

SHA-256 current и layers 2.0.0: `{sha(layer)}`. [Отчёт](reports/courtyard-parts-v2.0.0.json), [связь частей с кварталами](reports/courtyard-parts-v2.0.0.csv), [соответствия дворов жилым зданиям](reports/courtyard-living-building-links-v2.0.0.csv).

Ниже — история методов предыдущих версий; их критерии не относятся к актуальному is_liiving.

'''
text=text.replace('## Жилая застройка —',intro+'## Жилая застройка —',1); p.write_text(text,encoding='utf-8')
p=base/'CURRENT.md'; lines=p.read_text(encoding='utf-8').splitlines()
for i,line in enumerate(lines):
 if line.startswith('| courtyard-areas-spb-center |'):
  lines[i]=f'| courtyard-areas-spb-center | [{newname}__clean.geojson](current/{newname}__clean.geojson) | [2.0.0](layers/{newname}.geojson) | 2 563 отдельных двора; courtyard_id, block_id, area_m2, is_liiving по любому пересечению/касанию жилого здания. См. COURTYARD_AREAS.md |'
text='\n'.join(lines)+'\n'; text=text.replace('SHA-256 актуальных дворовых территорий 1.2.0 (current и layers):','SHA-256 предыдущих дворовых территорий 1.2.0 (сохранены в layers):')
text+=f'\nSHA-256 актуальных дворов 2.0.0 (current и layers): `{sha(layer)}`. true {counts["true"]}, false {counts["false"]}; 2563 отдельных Polygon, принадлежность к кварталу сохранена.\n'; p.write_text(text,encoding='utf-8')
with (base/'CATALOG.md').open('a',encoding='utf-8') as fp: fp.write(f'\n## Дворы 2.0.0 — отдельные части и жилое окружение, 2026-12-02\n\nПо запросу пользователя MultiPolygon разбиты на 2563 отдельных Polygon без изменения координат. Добавлен courtyard_id, сохранён block_id исходного квартала (293 квартала), area_m2 пересчитан для каждой части. is_liiving=true при любом пересечении/касании с жилым зданием: true {counts["true"]}, false {counts["false"]}. Без расстояний и большинства. current/{newname}__clean.geojson и layers/{newname}.geojson совпадают; SHA-256 `{sha(layer)}`. Старые версии сохранены. Отчёт и соответствия в reports/courtyard-parts-v2.0.0.*, reports/courtyard-living-building-links-v2.0.0.csv. Метод/ограничения COURTYARD_AREAS.md.\n')
p=base/'CHANGELOG.md'; text=p.read_text(encoding='utf-8').replace('# История данных\n',f'# История данных\n\n## 2026-12-02 — отдельные дворы 2.0.0\n\nПо уточнению пользователя 2563 полигона стали отдельными объектами с courtyard_id и block_id. Геометрии частей сохранены точно. is_liiving теперь по любому пересечению/касанию жилого здания, без большинства квартала: true {counts["true"]}, false {counts["false"]}. Прежние версии сохранены.\n',1); p.write_text(text,encoding='utf-8')
with (root/'AGENTS.md').open('a',encoding='utf-8') as fp: fp.write(f'\n- Уточнение пользователя 2026-12-02: актуальные дворы 2.0.0 разбиты на 2563 отдельных Polygon без изменения координат. Поля courtyard_id (уникальный), block_id (родительский квартал), area_m2, is_liiving. is_liiving=true при ЛЮБОМ пересечении/касании с жилым зданием is_living=true; БОЛЬШИНСТВО КВАРТАЛА ОТМЕНЕНО. Без буферов/допусков расстояния. true {counts["true"]}, false {counts["false"]}. Метод и история COURTYARD_AREAS.md, соответствия reports/courtyard-parts-v2.0.0.csv и courtyard-living-building-links-v2.0.0.csv.\n')
pending=[]
for oldpath in list((base/'current').glob('courtyard-areas*.geojson')):
 if oldpath==current: continue
 archive=base/'layers'/oldpath.name.replace('__clean.geojson','.geojson')
 assert archive.exists() and sha(oldpath)==sha(archive)
 try: oldpath.unlink()
 except PermissionError: pending.append(oldpath.name)
report['locked_obsolete_current_files']=pending; rp.write_text(json.dumps(report,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
if pending:
 for name in ['CURRENT.md','COURTYARD_AREAS.md']:
  with (base/name).open('a',encoding='utf-8') as fp: fp.write('\nАктуальна 2.0.0. Прежняя рабочая копия временно занята приложением: '+', '.join(pending)+'. Убрать после снятия блокировки и сверки с layers.\n')
print(json.dumps({'features':len(out),'blocks':report['blocks'],'counts':dict(counts),'pending':pending},ensure_ascii=False))
