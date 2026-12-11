import os,json,hashlib,shutil,csv,collections,math
from pathlib import Path
dll=os.add_dll_directory('C:/Program Files/QGIS 3.44.14/bin')
from shapely import make_valid
from shapely.geometry import shape
from shapely.strtree import STRtree
root=Path.cwd(); base=root/'outputs/spb-geodata'
oldname='courtyard-areas__spb-center__v2.0.0'; newname='courtyard-areas__spb-center__v2.1.0'
src=base/f'current/{oldname}__clean.geojson'; archive=base/f'originals/ingest-0009/{src.name}'
layer=base/f'layers/{newname}.geojson'; current=base/f'current/{newname}__clean.geojson'
hp=base/'current/buildings-enriched__spb-center__v3.1.0__clean.geojson'
sha=lambda p: hashlib.sha256(p.read_bytes()).hexdigest()
assert not archive.exists() and not layer.exists() and not current.exists()
protected=list((base/'layers').glob('*.geojson'))+list((base/'originals').rglob('*.*'))+list((base/'current').glob('*.geojson'))
hashes={str(p.relative_to(base)):sha(p) for p in protected}
archive.parent.mkdir(); shutil.copy2(src,archive); assert sha(src)==sha(archive)
data=json.loads(archive.read_text(encoding='utf-8-sig')); original=json.loads(archive.read_text(encoding='utf-8-sig'))
houses=json.loads(hp.read_text(encoding='utf-8')); living=[f for f in houses['features'] if f['properties'].get('is_living') is True]
hg=[make_valid(shape(f['geometry'])) for f in living]; tree=STRtree(hg)
rows=[]; invalid=[]
for f in data['features']:
 cid=f['properties']['courtyard_id']; g=shape(f['geometry'])
 if not g.is_valid: invalid.append(cid)
 ids=sorted(int(i) for i in tree.query(make_valid(g),predicate='intersects'))
 dated=[]; unknown=[]
 for i in ids:
  year=living[i]['properties'].get('construction_year_estimate')
  if isinstance(year,(int,float)) and not isinstance(year,bool) and math.isfinite(year): dated.append((i,year))
  else: unknown.append(i)
 old=[i for i,y in dated if y<1925]
 flag=True if old else False if ids and not unknown else None
 f['properties']['is_historical']=flag
 rows.append({'courtyard_id':cid,'block_id':f['properties']['block_id'],'is_historical':flag,'touching_living_buildings':len(ids),'unknown_year_count':len(unknown),'historic_building_ids':';'.join(living[i]['properties']['building_id'] for i in old),'dated_living_buildings':';'.join(f'{living[i]["properties"]["building_id"]}:{y}' for i,y in dated)})
data['name']=newname
layer.write_text(json.dumps(data,ensure_ascii=False,indent=2)+'\n',encoding='utf-8'); current.write_bytes(layer.read_bytes())
readback=json.loads(current.read_text(encoding='utf-8'))
assert len(readback['features'])==len(original['features'])==2560
assert readback['crs']==original['crs']
assert len({f['properties']['courtyard_id'] for f in readback['features']})==2560
for a,b in zip(original['features'],readback['features']):
 assert a['geometry']==b['geometry']
 assert all(b['properties'][k]==v for k,v in a['properties'].items())
assert sha(layer)==sha(current)
assert hashes=={str(p.relative_to(base)):sha(p) for p in protected}
editreport=json.loads((root/'work/courtyard-user-edits.json').read_text(encoding='utf-8'))
(base/'reports/courtyard-user-edits-v2.1.0.json').write_text(json.dumps(editreport,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
with (base/'reports/courtyard-historical-v2.1.0.csv').open('w',encoding='utf-8-sig',newline='') as fp:
 w=csv.DictWriter(fp,fieldnames=list(rows[0])); w.writeheader(); w.writerows(rows)
counts=collections.Counter('null' if r['is_historical'] is None else str(r['is_historical']).lower() for r in rows)
report={'version':'2.1.0','date':'2026-12-02','source_sha256':{str(archive.relative_to(base)):sha(archive),str(hp.relative_to(base)):sha(hp)},'baseline_saved_v2.0.0_sha256':sha(base/f'layers/{oldname}.geojson'),'output_sha256':sha(layer),'features':2560,'counts':dict(counts),'source_invalid_courtyard_ids':invalid,'method':'is_historical true when any intersecting/touching residential building has finite numeric construction_year_estimate <1925 (strict). False only with at least one adjacent residential building and all its known years >=1925, no missing years. Otherwise null. Geometry make_valid used only on temporary analysis copies; original user-edited courtyard coordinates and all existing fields retained exactly. is_liiving not recomputed.','user_edit_summary':{'deleted_ids':editreport['removed_ids'],'changed_features':len(editreport['changes']),'changed_coordinate_arrays':sum(r['geometry'] for r in editreport['changes'])},'checks':'Readback, unique IDs, exact user geometry/previous properties/CRS/order preserved, protected file hashes unchanged, current/layers identical. area_m2 retained from user file; not automatically recalculated after geometry edits.'}
rp=base/'reports/courtyard-historical-v2.1.0.json'; rp.write_text(json.dumps(report,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
p=base/'COURTYARD_AREAS.md'; text=p.read_text(encoding='utf-8').replace('актуальная версия 2.0.0','актуальная версия 2.1.0',1).replace(f'current/{oldname}__clean.geojson',f'current/{newname}__clean.geojson')
intro=f'''## Ручные правки и историческая застройка — 2.1.0

Сохранён файл 2.0.0, отредактированный пользователем: 2 560 объектов, 3 удаления, 179 изменённых массивов координат и одно изменение is_liiving относительно сохранённой 2.0.0. Эти различия не обязательно все означают ручное изменение формы: редактор может менять порядок/запись координат. Полный пользовательский файл побайтово сохранён в originals/ingest-0009/{src.name}; старая layers/2.0.0 не перезаписывалась. [Перечень изменений](reports/courtyard-user-edits-v2.1.0.json).

Добавлено is_historical: true при касании/пересечении хотя бы одного жилого здания с известным construction_year_estimate **строго меньше 1925** (1925 не включён); false, если жилые соседи есть, все годы известны и ни один не меньше 1925; null, если нет жилого соседа или остаётся неизвестный год при отсутствии найденного исторического здания. Использованы buildings-enriched 3.1.0, исходное is_living зданий, без расстояний и буферов. Это оценка по окружающим зданиям, не дата возникновения двора.

true — {counts['true']}, false — {counts['false']}, null — {counts['null']}. Годы зданий оценочные и частично неполные. Ручной is_liiving, все остальные поля, геометрии, порядок и CRS пользовательского файла сохранены точно. area_m2 оставлено как у пользователя, после правок контуров автоматически не пересчитывалось. Входных невалидных дворов: {len(invalid)}; при необходимости make_valid применяется только временно в анализе, не к сохранённым координатам.

Поля актуального файла: courtyard_id, block_id, area_m2, is_liiving, is_historical. SHA-256 current и layers 2.1.0: `{sha(layer)}`. [Отчёт](reports/courtyard-historical-v2.1.0.json), [основания по каждому двору](reports/courtyard-historical-v2.1.0.csv).

'''
text=text.replace('## Отдельные дворы и любое пересечение',intro+'## Отдельные дворы и любое пересечение',1); p.write_text(text,encoding='utf-8')
p=base/'CURRENT.md'; lines=p.read_text(encoding='utf-8').splitlines()
for i,line in enumerate(lines):
 if line.startswith('| courtyard-areas-spb-center |'):
  lines[i]=f'| courtyard-areas-spb-center | [{newname}__clean.geojson](current/{newname}__clean.geojson) | [2.1.0](layers/{newname}.geojson) | 2 560 дворов; правки пользователя сохранены, добавлен is_historical по жилым зданиям до 1925 (строго). См. COURTYARD_AREAS.md |'
text='\n'.join(lines)+'\n'; text=text.replace('SHA-256 актуальных дворов 2.0.0 (current и layers):','SHA-256 предыдущих дворов 2.0.0 (сохранены в layers):')
text+=f'\nSHA-256 актуальных дворов 2.1.0 (current и layers): `{sha(layer)}`. Пользовательская копия 2.0.0 сохранена отдельно в originals/ingest-0009.\n'; p.write_text(text,encoding='utf-8')
with (base/'CATALOG.md').open('a',encoding='utf-8') as fp: fp.write(f'\n## Поступление 0009 — ручные правки дворов и версия 2.1.0\n\n2026-12-02 сохранена изменённая пользователем рабочая 2.0.0: originals/ingest-0009/{src.name}, SHA-256 `{sha(archive)}`. Не поступление из inbox, а снимок ручной работы в current. 2560 объектов, 3 удаления; прежняя layers 2.0.0 сохранена. Новая версия 2.1.0 сохраняет все координаты и прежние атрибуты пользовательской копии; добавлено is_historical по касанию жилых зданий с construction_year_estimate <1925. true {counts["true"]}, false {counts["false"]}, null {counts["null"]}. current/{newname}__clean.geojson и layers/{newname}.geojson совпадают, SHA-256 `{sha(layer)}`. Метод и ограничения COURTYARD_AREAS.md, reports/courtyard-historical-v2.1.0.*, изменения reports/courtyard-user-edits-v2.1.0.json.\n')
p=base/'CHANGELOG.md'; text=p.read_text(encoding='utf-8').replace('# История данных\n',f'# История данных\n\n## 2026-12-02 — правки пользователя и is_historical, 2.1.0\n\nСнимок пользовательской 2.0.0 сохранён как ingest-0009. 2560 дворов, 3 удаления; ручные поля и геометрии сохранены точно. Добавлен исторический статус по жилым зданиям с оценочным годом <1925: true {counts["true"]}, false {counts["false"]}, null {counts["null"]}. Сохранённая 2.0.0 не перезаписана.\n',1); p.write_text(text,encoding='utf-8')
with (root/'AGENTS.md').open('a',encoding='utf-8') as fp: fp.write(f'\n- Дворы 2.1.0: сохранены ручные изменения пользователя из current/2.0.0 (2560 объектов, 3 удаления, одно изменение is_liiving, 179 различий координат); точный снимок originals/ingest-0009. Не перезаписывать ручной is_liiving автоматической классификацией. Добавлено is_historical по любому касанию жилого здания с construction_year_estimate <1925 (строго); true {counts["true"]}, false {counts["false"]}, null {counts["null"]}. False только когда есть жилые соседи и все их годы известны >=1925; иначе без исторического совпадения null. Геометрии и прежние поля сохранены точно, area_m2 оставлено из ручного файла. Метод COURTYARD_AREAS.md, отчёты courtyard-historical-v2.1.0 и courtyard-user-edits-v2.1.0.\n')
pending=[]
for p in list((base/'current').glob('courtyard-areas*.geojson')):
 if p==current: continue
 preserved=archive if p==src else base/'layers'/p.name.replace('__clean.geojson','.geojson')
 assert preserved.exists() and sha(p)==sha(preserved)
 try:p.unlink()
 except PermissionError:pending.append(p.name)
report['locked_obsolete_current_files']=pending; rp.write_text(json.dumps(report,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
if pending:
 for name in ['CURRENT.md','COURTYARD_AREAS.md']:
  with (base/name).open('a',encoding='utf-8') as fp: fp.write('\nАктуальна 2.1.0. Прежняя рабочая копия временно занята приложением: '+', '.join(pending)+'. Правки уже сохранены в ingest-0009; убрать рабочую копию после снятия блокировки и проверки хеша.\n')
print(json.dumps({'features':2560,'counts':dict(counts),'invalid_input':len(invalid),'pending':pending},ensure_ascii=False))
