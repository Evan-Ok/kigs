import json,hashlib,shutil,csv
from pathlib import Path
root=Path.cwd(); base=root/'outputs/spb-geodata'; src=root/'inputs/Общие дворы.geojson'
stats=json.loads((root/'work/blocks-inventory.json').read_text(encoding='utf-8'))
sha=lambda p: hashlib.sha256(p.read_bytes()).hexdigest()
assert sha(src)==stats['source_sha256']
archive=base/'originals/ingest-0008'/src.name
layer=base/'layers/building-blocks__spb-center__v1.0.0.geojson'
current=base/'current/building-blocks__spb-center__v1.0.0__clean.geojson'
assert not archive.exists() and not layer.exists() and not current.exists()
archive.parent.mkdir(); shutil.copy2(src,archive); assert sha(src)==sha(archive)
data=json.loads(src.read_text(encoding='utf-8-sig'))
clean={k:v for k,v in data.items() if k!='features'}
clean['name']='building-blocks__spb-center__v1.0.0'
clean['features']=[]
for i,f in enumerate(data['features'],1):
 assert f['properties']=={}
 g=dict(f); g['properties']={'block_id':f'block-{i:06d}'}; clean['features'].append(g)
layer.write_text(json.dumps(clean,ensure_ascii=False,indent=2)+'\n',encoding='utf-8'); shutil.copy2(layer,current)
reread=json.loads(current.read_text(encoding='utf-8'))
assert len(reread['features'])==302 and reread['crs']==data['crs']
assert all(a['geometry']==b['geometry'] for a,b in zip(data['features'],reread['features']))
assert len({f['properties']['block_id'] for f in reread['features']})==302
assert sha(layer)==sha(current)
with (base/'reports/building-blocks-id-map-v1.0.0.csv').open('w',encoding='utf-8-sig',newline='') as fp:
 w=csv.writer(fp); w.writerow(['block_id','source_feature_index_1based']); w.writerows((f'block-{i:06d}',i) for i in range(1,303))
stats.update({'ingest':'0008','version':'1.0.0','clean_sha256':sha(layer),'geometry_and_crs_unchanged':True,'working_fields':['block_id'],'purpose':'User-drawn building-block boundaries along the building frontage; not isolated courtyard voids','diagnostic_method':'GEOS; temporary make_valid geometries, EPSG:32636. No repair saved. Numerically negligible overlap (~5.6e-9 m2).','checks':{'reread':True,'unique_ids':True,'archive_hash_matches_input':True,'current_hash_matches_layer':True,'all_source_geometries_exactly_equal':True}})
(base/'reports/building-blocks-v1.0.0.json').write_text(json.dumps(stats,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
doc=f'''# Кварталы по линии застройки — версия 1.0.0

Принят 2026-12-02 как поступление 0008. Исходное имя «Общие дворы.geojson». По пояснению пользователя команда вручную обвела каждый квартал по линии застройки. Это контуры кварталов: они не означают только свободную площадь дворов между зданиями. Использовать для группировки зданий по кварталам и визуализации. Площадь квартала не равна площади двора.

Рабочий файл: [building-blocks__spb-center__v1.0.0__clean.geojson](current/{current.name}). Сохранённая версия: [1.0.0](layers/{layer.name}). Исходник: [Общие дворы.geojson](originals/ingest-0008/Общие%20дворы.geojson).

## Состав и поля

302 объекта Polygon, CRS84 (долгота, широта). Исходник не содержит полей атрибутов. В чистовую копию добавлено единственное поле block_id: block-000001…block-000302. Связь с исходным номером объекта с 1 — reports/building-blocks-id-map-v1.0.0.csv. Ни одного исходного атрибута не удалено.

Все геометрии, координаты, порядок и CRS сохранены точно. Идентификаторы закреплены за этой загрузкой; при поступлении новой версии сохранять их через сопоставление контуров, не перенумеровывать по порядку нового файла. До оценки изменений геометрии новый файл хранить как новое поступление.

## Проверки и ограничения

Нет пустых геометрий и точных дубликатов; существенных наложений между кварталами не обнаружено (сумма площадей минус площадь объединения около 0,000000006 м², численная погрешность). Все кварталы внутри границы исследования. Суммарная площадь около 8,703 км², или 56,34% площади исследования; оставшаяся площадь сама по себе не означает недостающих кварталов — улицы, вода и иные пространства могут находиться вне контуров застройки. Полнота ручной обводки не проверена.

4 геометрии не проходят проверку GEOS из-за самопересечений: block-000102, block-000153, block-000171, block-000182. Исправления в файлы не вносились; перед пространственными пересечениями и площадной аналитикой нужна проверка этих объектов (BLK-001). Для диагностических площадей использованы только временные исправленные копии в EPSG:32636. Здания, ПЗЗ и прочие слои не менялись; привязка зданий к кварталам ещё не рассчитывалась.

Подробности: [отчёт](reports/building-blocks-v1.0.0.json).

SHA-256 исходника: `{sha(archive)}`.

SHA-256 current и layers: `{sha(layer)}`. Проверены повторное чтение, уникальность ID, точное совпадение исходных геометрий и хешей копий.
'''
(base/'BUILDING_BLOCKS.md').write_text(doc,encoding='utf-8')
with (base/'CATALOG.md').open('a',encoding='utf-8') as fp:
 fp.write(f'\n## Поступление 0008 — контуры кварталов, 2026-12-02\n\nИсходник «Общие дворы.geojson», {archive.stat().st_size} байт; архив originals/ingest-0008/Общие дворы.geojson; SHA-256 `{sha(archive)}`. По пояснению пользователя — ручные контуры кварталов по линии застройки, не только свободные дворы. 302 Polygon, CRS84, исходных атрибутов нет. Добавлен block_id; геометрии и CRS сохранены точно. Рабочая версия current/{current.name}, сохранённая layers/{layer.name}, SHA-256 `{sha(layer)}`. 4 невалидных контура, точных дублей и существенных наложений нет; все внутри территории. Описание и схема — BUILDING_BLOCKS.md; отчёт и карта ID — reports/building-blocks-v1.0.0.json, reports/building-blocks-id-map-v1.0.0.csv. Исходник зарегистрирован и проверен перед очисткой inputs.\n')
p=base/'CURRENT.md'; text=p.read_text(encoding='utf-8')
row=f'| building-blocks-spb-center | [{current.name}](current/{current.name}) | [1.0.0](layers/{layer.name}) | 302 квартала по линии застройки, block_id; CRS84; 4 невалидных контура, см. BUILDING_BLOCKS.md |\n'
text=text.replace('|---|---|---|---|\n','|---|---|---|---|\n'+row,1).replace('шесть рабочих слоёв','семь рабочих слоёв')
text+=f'\nSHA-256 кварталов 1.0.0 (current и layers): `{sha(layer)}`. Геометрии и CRS исходника сохранены. [Описание](BUILDING_BLOCKS.md).\n'; p.write_text(text,encoding='utf-8')
p=base/'CHANGELOG.md'; text=p.read_text(encoding='utf-8'); text=text.replace('# История данных\n','# История данных\n\n## 2026-12-02 — приняты контуры кварталов 1.0.0\n\n«Общие дворы.geojson» зарегистрирован как ingest-0008. Созданы building-blocks 1.0.0 в current и layers: 302 квартала, добавлен block_id, исходные геометрии и CRS сохранены. 4 самопересечения отмечены в BLK-001; исправления не выполнялись. Исходник сохранён, хеши проверены, входящая копия убрана после регистрации. Описание BUILDING_BLOCKS.md.\n',1); p.write_text(text,encoding='utf-8')
with (base/'README.md').open('a',encoding='utf-8') as fp: fp.write('\nКварталы по линии застройки («Общие дворы») — отдельный слой building-blocks 1.0.0. Назначение, поля и ограничения: [BUILDING_BLOCKS.md](BUILDING_BLOCKS.md).\n')
with (base/'TODO.md').open('a',encoding='utf-8') as fp: fp.write('\n- **BLK-001:** перед площадной аналитикой проверить/согласовать исправление 4 самопересечений кварталов: block-000102, block-000153, block-000171, block-000182. Исходные контуры пока сохранены точно. См. BUILDING_BLOCKS.md и reports/building-blocks-v1.0.0.json.\n')
with (root/'AGENTS.md').open('a',encoding='utf-8') as fp: fp.write('\n- «Общие дворы.geojson» принят 2026-12-02 как ingest-0008: building-blocks 1.0.0, 302 Polygon, CRS84, единственное поле block_id (добавлено; исходных полей нет). По пояснению пользователя это вручную обведённые кварталы по линии застройки, не свободная площадь дворов. Геометрии/CRS сохранены точно, 4 самопересечения отмечены BLK-001; не исправлять без разрешения. Исходник в архиве, inputs очищен после проверки. BUILDING_BLOCKS.md; связь зданий с кварталами ещё не рассчитана.\n')
assert sha(src)==sha(archive)==stats['source_sha256']; assert sha(current)==sha(layer)
src.unlink()
print(json.dumps({'accepted_features':302,'invalid':4,'current':str(current),'archive_preserved':archive.exists(),'inputs_remaining':[p.name for p in (root/'inputs').iterdir()]},ensure_ascii=False))
