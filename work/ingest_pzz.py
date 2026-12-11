import json,hashlib,shutil,csv
from pathlib import Path
root=Path.cwd(); base=root/'outputs/spb-geodata'; src=root/'inputs/PZZ.geojson'
stats=json.loads((root/'work/pzz-inventory.json').read_text(encoding='utf-8'))
sha=lambda p: hashlib.sha256(p.read_bytes()).hexdigest()
assert sha(src)==stats['source_sha256']
archive=base/'originals/ingest-0007/PZZ.geojson'
layer=base/'layers/pzz-zones__spb-center__v1.0.0.geojson'
current=base/'current/pzz-zones__spb-center__v1.0.0__clean.geojson'
assert not archive.exists() and not layer.exists() and not current.exists()
archive.parent.mkdir(); shutil.copy2(src,archive); assert sha(src)==sha(archive)
data=json.loads(src.read_text(encoding='utf-8-sig'))
clean={k:v for k,v in data.items() if k!='features'}
clean['name']='pzz-zones__spb-center__v1.0.0'
clean['features']=[]
for i,f in enumerate(data['features'],1):
 g=dict(f); g['properties']={'zone_id':f'pzz-{i:06d}','zone':f['properties']['zone']}; clean['features'].append(g)
layer.write_text(json.dumps(clean,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
shutil.copy2(layer,current)
reread=json.loads(current.read_text(encoding='utf-8'))
assert len(reread['features'])==744 and reread['crs']==data['crs']
assert all(a['geometry']==b['geometry'] and a['properties']['zone']==b['properties']['zone'] for a,b in zip(data['features'],reread['features']))
assert len({f['properties']['zone_id'] for f in reread['features']})==744
assert sha(layer)==sha(current)
with (base/'reports/pzz-zone-id-map-v1.0.0.csv').open('w',encoding='utf-8-sig',newline='') as fp:
 w=csv.writer(fp); w.writerow(['zone_id','source_feature_index_1based']); w.writerows((f'pzz-{i:06d}',i) for i in range(1,745))
stats.update({'ingest':'0007','version':'1.0.0','clean_sha256':sha(layer),'geometry_and_zone_values_unchanged':True,'exact_duplicate_geometries':0,'working_fields':['zone_id','zone'],'geometry_repair':'Only temporary copies for coverage calculations; stored geometry unchanged','source_authority_and_date':'Unknown; legal currency not verified'})
(base/'reports/pzz-zones-v1.0.0.json').write_text(json.dumps(stats,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
counts='\n'.join(f'| {k} | {v} |' for k,v in stats['zone_counts'].items())
doc=f'''# Зоны ПЗЗ — версия 1.0.0

Принят 2026-12-02 как поступление 0007. Рабочий файл: [pzz-zones__spb-center__v1.0.0__clean.geojson](current/{current.name}). Неизменённый исходник: [PZZ.geojson](originals/ingest-0007/PZZ.geojson).

744 объекта MultiPolygon, CRS84 (долгота, широта). Геометрии, порядок объектов и значения zone сохранены точно. Обрезка по территории исследования и исправление геометрии не выполнялись.

## Поля

| Поле | Содержание |
|---|---|
| zone_id | Добавленный идентификатор pzz-000001…pzz-000744; связь с номером объекта исходника сохранена в reports/pzz-zone-id-map-v1.0.0.csv |
| zone | Исходное название категории зоны без изменений |

В исходнике только zone: удалённых или переименованных полей нет. Идентификаторы закреплены для этой загрузки; при обновлении сопоставлять объекты по сохранённой карте и контурам, не перенумеровывать по новому порядку.

## Состав

| Категория | Объектов |
|---|---:|
{counts}

## Проверки и ограничения

38 геометрий не проходят проверку GEOS из-за самопересечений. Список объектов и причины — [отчёт](reports/pzz-zones-v1.0.0.json); index в нём — номер объекта исходника с 1, ему соответствует zone_id. Точных дубликатов геометрии нет. Два объекта имеют категории «Не указано» и «Не определено»; значения сохранены как в источнике.

Покрытие территории исследования — около 78,75% по площади. Часть слоя выходит за границу исследования (около 18,03 км²). Сумма площадей отдельных объектов превышает площадь их объединения примерно на 0,052 км²: имеются наложения, нельзя складывать площади зон без проверки. Для этих диагностических расчётов использованы временные исправленные геометрии и EPSG:32636; сохранённые геометрии не менялись. Пробелы покрытия не означают отсутствие регулирования.

Источник публикации, дата и редакция ПЗЗ не указаны в файле; юридическая актуальность не проверена. Поле zone содержит обобщённые категории, без кодов территориальных зон и регламентов. Не считать категорию «Жилые зоны» доказательством жилого назначения каждого здания и не менять автоматически is_living. Для визуализации слой доступен; перед пересечениями и площадной аналитикой требуется решение по дефектам и наложениям (PZZ-001).

SHA-256 исходника: `{sha(archive)}`.

SHA-256 current и layers: `{sha(layer)}`. Повторное чтение, совпадение геометрий/атрибутов, уникальность ID и хеши проверены.
'''
(base/'PZZ.md').write_text(doc,encoding='utf-8')
with (base/'CATALOG.md').open('a',encoding='utf-8') as fp:
 fp.write(f'\n## Поступление 0007 — ПЗЗ, 2026-12-02\n\nИсходник PZZ.geojson, {archive.stat().st_size:,} байт; архив originals/ingest-0007/PZZ.geojson; SHA-256 `{sha(archive)}`. 744 MultiPolygon, CRS84, 10 категорий zone. Чистовая версия 1.0.0: current/{current.name}, копия в layers/{layer.name}; SHA-256 `{sha(layer)}`. Оставлено zone, добавлен стабильный zone_id; ничего не удалено из атрибутов. Геометрии сохранены точно. 38 невалидных объектов, покрытие территории 78,75%, имеются наложения; дата и редакция источника неизвестны. Описание и схема — [PZZ.md](PZZ.md), проверки — reports/pzz-zones-v1.0.0.json, соответствие ID — reports/pzz-zone-id-map-v1.0.0.csv. Входящая копия убрана после архивирования, регистрации и проверки хешей.\n')
p=base/'CURRENT.md'; text=p.read_text(encoding='utf-8')
row=f'| pzz-zones-spb-center | [{current.name}](current/{current.name}) | [1.0.0](layers/{layer.name}) | 744 зоны, zone_id и zone, CRS84; 38 невалидных геометрий, покрытие 78,75%, наложения; см. PZZ.md |\n'
text=text.replace('|---|---|---|---|\n','|---|---|---|---|\n'+row,1).replace('пять рабочих слоёв','шесть рабочих слоёв')
text+=f'\nSHA-256 ПЗЗ 1.0.0 (current и layers): `{sha(layer)}`. Геометрии и исходное поле zone сохранены без изменений. Подробности: [PZZ.md](PZZ.md).\n'
p.write_text(text,encoding='utf-8')
p=base/'CHANGELOG.md'; text=p.read_text(encoding='utf-8'); text=text.replace('# История данных\n','# История данных\n\n## 2026-12-02 — принят ПЗЗ 1.0.0\n\nАрхив ingest-0007, 744 зоны; рабочая и сохранённая версии созданы. Добавлен zone_id, zone и все геометрии сохранены. Выявлены 38 невалидных геометрий, неполное покрытие и наложения; PZZ-001. Описание PZZ.md, отчёт и карта ID в reports. Входящая копия убрана после проверки и регистрации.\n',1); p.write_text(text,encoding='utf-8')
with (base/'README.md').open('a',encoding='utf-8') as fp: fp.write('\nПЗЗ принят отдельным слоем версии 1.0.0; состав полей, категории и ограничения: [PZZ.md](PZZ.md).\n')
with (base/'TODO.md').open('a',encoding='utf-8') as fp: fp.write('\n- **PZZ-001:** перед площадной аналитикой согласовать исправление 38 невалидных геометрий ПЗЗ, проверить наложения и причины покрытия лишь 78,75% территории. Уточнить источник, дату/редакцию; исходные контуры пока не менять. См. PZZ.md и reports/pzz-zones-v1.0.0.json.\n')
with (root/'AGENTS.md').open('a',encoding='utf-8') as fp: fp.write('\n- ПЗЗ принят 2026-12-02: ingest-0007, pzz-zones 1.0.0 в current и layers, 744 объекта, zone_id+zone. Исходные геометрии и CRS84 сохранены точно. 38 невалидных, покрытие территории 78,75%, наложения; до исправления не использовать для автоматической площадной классификации зданий и не менять is_living по zone. Источник/редакция неизвестны. PZZ.md и PZZ-001. Входящая копия удалена после архивирования/проверки.\n')
assert sha(src)==sha(archive)==stats['source_sha256']
src.unlink()
print(json.dumps({'accepted':744,'fields':['zone_id','zone'],'invalid_geometry':len(stats['invalid']),'archive_sha256':sha(archive),'clean_sha256':sha(current),'inputs':list(p.name for p in (root/'inputs').iterdir())},ensure_ascii=False))
