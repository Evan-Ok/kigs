import os,json,hashlib,csv,collections
from pathlib import Path
dll=os.add_dll_directory('C:/Program Files/QGIS 3.44.14/bin')
from shapely import make_valid
from shapely.geometry import shape
from shapely.ops import unary_union,transform
from shapely.strtree import STRtree
from pyproj import Transformer
root=Path.cwd(); base=root/'outputs/spb-geodata'
oldname='courtyard-areas__spb-center__v1.1.0'; newname='courtyard-areas__spb-center__v1.2.0'
src=base/f'layers/{oldname}.geojson'; layer=base/f'layers/{newname}.geojson'; current=base/f'current/{newname}__clean.geojson'
assert not layer.exists() and not current.exists()
sha=lambda p: hashlib.sha256(p.read_bytes()).hexdigest()
bp=base/'current/building-blocks__spb-center__v1.0.0__clean.geojson'; hp=base/'current/buildings-enriched__spb-center__v3.1.0__clean.geojson'
protected=list((base/'layers').glob('*.geojson'))+list((base/'originals').rglob('*.*'))+list((base/'current').glob('*.geojson'))
hashes={str(p.relative_to(base)):sha(p) for p in protected}
data=json.loads(src.read_text(encoding='utf-8')); blocks=json.loads(bp.read_text(encoding='utf-8')); houses=json.loads(hp.read_text(encoding='utf-8'))
blockmap={f['properties']['block_id']:make_valid(shape(f['geometry'])) for f in blocks['features']}
hg=[make_valid(shape(f['geometry'])) for f in houses['features']]; tree=STRtree(hg)
tx=Transformer.from_crs('OGC:CRS84','EPSG:32636',always_xy=True).transform
area=lambda g:transform(tx,g).area
rows=[]
for feature in data['features']:
 block_id=feature['properties']['block_id']; block=blockmap[block_id]
 ids=[int(i) for i in tree.query(block,predicate='intersects')]
 allbuilt=unary_union([hg[i] for i in ids]).intersection(block)
 living=unary_union([hg[i] for i in ids if houses['features'][i]['properties'].get('is_living') is True]).intersection(block)
 nonliving=unary_union([hg[i] for i in ids if houses['features'][i]['properties'].get('is_living') is False]).intersection(block)
 # Conflicting overlapping source footprints are treated as unknown, not counted twice.
 conflict=living.intersection(nonliving)
 total=area(allbuilt); la=area(living.difference(conflict)); na=area(nonliving.difference(conflict))
 value=True if total>0 and la/total>0.5 else False if total>0 and na/total>0.5 else None
 feature['properties']['is_liiving']=value
 rows.append({'block_id':block_id,'is_liiving':value,'all_building_footprint_m2':total,'residential_footprint_m2':la,'nonresidential_footprint_m2':na,'residential_share':la/total if total else None,'nonresidential_share':na/total if total else None,'conflicting_overlap_m2':area(conflict),'building_count':len(ids)})
data['name']=newname
layer.write_text(json.dumps(data,ensure_ascii=False,indent=2)+'\n',encoding='utf-8'); current.write_bytes(layer.read_bytes())
original=json.loads(src.read_text(encoding='utf-8')); checked=json.loads(current.read_text(encoding='utf-8'))
assert len(checked['features'])==len(original['features'])==293
assert checked['crs']==original['crs']
for old,new in zip(original['features'],checked['features']):
 assert old['geometry']==new['geometry']
 assert all(new['properties'][k]==v for k,v in old['properties'].items())
 assert new['properties']['is_liiving'] is None or isinstance(new['properties']['is_liiving'],bool)
assert sha(layer)==sha(current)
assert hashes=={str(p.relative_to(base)):sha(p) for p in protected}
with (base/'reports/courtyard-residential-v1.2.0.csv').open('w',encoding='utf-8-sig',newline='') as fp:
 w=csv.DictWriter(fp,fieldnames=list(rows[0])); w.writeheader(); w.writerows(rows)
counts=collections.Counter('null' if r['is_liiving'] is None else str(r['is_liiving']).lower() for r in rows)
report={'version':'1.2.0','date':'2026-12-02','field':'is_liiving','counts':dict(counts),'features':293,'method':'Per original block: union of building footprints clipped to block, weighted by footprint area (not floors). Strict majority (>50%) known living yields true; strict majority nonliving yields false; otherwise null. Overlap between living/nonliving footprints excluded from both known classes. All disconnected courtyard parts of one block receive same classification.','sources':{str(p.relative_to(base)):sha(p) for p in [src,bp,hp]},'output_sha256':sha(layer),'checks':'All 293 source geometries, ordering, previous properties and CRS exactly unchanged; other files unchanged; added value boolean/null; current/layers identical.'}
(base/'reports/courtyard-residential-v1.2.0.json').write_text(json.dumps(report,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
p=base/'COURTYARD_AREAS.md'; text=p.read_text(encoding='utf-8').replace('актуальная версия 1.1.0','актуальная версия 1.2.0',1).replace(f'current/{oldname}__clean.geojson',f'current/{newname}__clean.geojson')
intro=f'''## Жилая застройка — 1.2.0, 2026-12-02

Добавлено поле `is_liiving` (именно такое написание запросил пользователь). true — более 50% площади контуров зданий внутри исходного квартала относится к зданиям с is_living=true; false — более 50% приходится на is_living=false; null — нет определённого большинства или площадных зданий. Площадь определяется по объединению контуров в пределах квартала, не по этажности. Перекрытия жилых/нежилых зданий исключаются из обеих определённых категорий. Здания — buildings-enriched 3.1.0; временное исправление геометрии только для расчёта.

Итог по 293 объектам: true — {counts['true']}, false — {counts['false']}, null — {counts['null']}. Исходные геометрии, порядок, block_id и area_m2 версии 1.1.0 сохранены точно. Поля актуального файла: block_id, area_m2, is_liiving.

Это квартальная оценка окружения, а не проверка назначения каждого отдельного двора: все раздельные части дворов одного квартала наследуют одинаковый флаг. В смешанной застройке возможны исключения. Достоверность зависит от исходного is_living, в том числе непроверенных повышений из Ages; классификация не подтверждает доступность двора. ПЗЗ для определения флага не использовались.

SHA-256 current и layers 1.2.0: `{sha(layer)}`. Расчёт долей по каждому кварталу: [CSV](reports/courtyard-residential-v1.2.0.csv); [метод и проверки](reports/courtyard-residential-v1.2.0.json).

'''
text=text.replace('## Очистка щелей —',intro+'## Очистка щелей —',1)
text=text.replace('Актуальна версия 1.1.0; обе версии неизменны в layers.','Версии 1.0.0 и 1.1.0 неизменны в layers; актуальна 1.2.0.')
p.write_text(text,encoding='utf-8')
p=base/'CURRENT.md'; lines=p.read_text(encoding='utf-8').splitlines()
for i,line in enumerate(lines):
 if line.startswith('| courtyard-areas-spb-center |'):
  lines[i]=f'| courtyard-areas-spb-center | [{newname}__clean.geojson](current/{newname}__clean.geojson) | [1.2.0](layers/{newname}.geojson) | 293 объекта, is_liiving по большинству площади зданий квартала; контуры очищенной версии не изменены. См. COURTYARD_AREAS.md |'
text='\n'.join(lines)+'\n'; text=text.replace('SHA-256 актуальных дворовых территорий 1.1.0 (current и layers):','SHA-256 предыдущих дворовых территорий 1.1.0 (сохранены в layers):')
text+=f'\nSHA-256 актуальных дворовых территорий 1.2.0 (current и layers): `{sha(layer)}`. is_liiving: true {counts["true"]}, false {counts["false"]}, null {counts["null"]}.\n'; p.write_text(text,encoding='utf-8')
with (base/'CATALOG.md').open('a',encoding='utf-8') as fp: fp.write(f'\n## Дворовые территории 1.2.0 — жилое окружение, 2026-12-02\n\nДобавлен is_liiving по запросу пользователя. Оценка по строгому большинству площади жилых/нежилых зданий исходного квартала. true {counts["true"]}, false {counts["false"]}, null {counts["null"]}. Все 293 геометрии и прежние атрибуты сохранены точно. current/{newname}__clean.geojson и layers/{newname}.geojson совпадают, SHA-256 `{sha(layer)}`. Метод и ограничения в COURTYARD_AREAS.md; доли и проверки reports/courtyard-residential-v1.2.0.csv/json. Предыдущие версии сохранены в layers.\n')
p=base/'CHANGELOG.md'; text=p.read_text(encoding='utf-8').replace('# История данных\n',f'# История данных\n\n## 2026-12-02 — is_liiving у дворов, 1.2.0\n\nДобавлена квартальная оценка жилого окружения по большинству площади контуров зданий: true {counts["true"]}, false {counts["false"]}, null {counts["null"]}. Геометрии и прежние атрибуты 1.1.0 не изменены; предыдущие версии сохранены.\n',1); p.write_text(text,encoding='utf-8')
with (root/'AGENTS.md').open('a',encoding='utf-8') as fp: fp.write(f'\n- Дворы обновлены до 1.2.0: добавлено поле is_liiving (написание пользователя). Квартальная оценка по строгому большинству (>50%) объединённой площади жилых/нежилых контуров в исходном квартале; не по этажности. true {counts["true"]}, false {counts["false"]}, null {counts["null"]}. Все части одного квартала получают один флаг; геометрии/прежние поля неизменны. COURTYARD_AREAS.md, reports/courtyard-residential-v1.2.0.csv/json. Предыдущие версии в layers.\n')
pending=[]
for oldpath in list((base/'current').glob('courtyard-areas*.geojson')):
 if oldpath==current: continue
 saved_name=oldpath.name.replace('__clean.geojson','.geojson'); archive=base/'layers'/saved_name
 assert archive.exists() and sha(oldpath)==sha(archive)
 try: oldpath.unlink()
 except PermissionError: pending.append(oldpath.name)
if pending:
 note='\nПрежняя рабочая копия занята приложением и пока остаётся рядом; актуальна 1.2.0: '+', '.join(pending)+'\n'
 for name in ['CURRENT.md','COURTYARD_AREAS.md']:
  with (base/name).open('a',encoding='utf-8') as fp: fp.write(note)
report['locked_obsolete_current_files']=pending
(base/'reports/courtyard-residential-v1.2.0.json').write_text(json.dumps(report,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
print(json.dumps({'counts':dict(counts),'features':293,'pending_locked_files':pending},ensure_ascii=False))
