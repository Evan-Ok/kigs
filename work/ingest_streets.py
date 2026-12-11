import json, hashlib, shutil, collections, csv, math
from pathlib import Path

root = Path(r'D:\WORK\CHATGPT КИГС')
base = root/'outputs/spb-geodata'
src = root/'inputs/streets_without_embankments.geojson'
sha = lambda p: hashlib.sha256(p.read_bytes()).hexdigest()
source_hash = sha(src)
assert not any(sha(p)==source_hash for p in (base/'originals').rglob('*') if p.is_file()), 'Already registered'
protected = {p:sha(p) for folder in ('current','layers','originals') for p in (base/folder).rglob('*') if p.is_file()}
data = json.loads(src.read_text(encoding='utf-8-sig'))
fs = data['features']
assert len(fs)==1654
ids = [f['properties']['segment_id'] for f in fs]
assert len(set(ids))==len(ids) and all(isinstance(x,int) for x in ids)
removed = {
    'tunnel':'Все 1654 значения null; отсутствие сведений не означает отсутствие тоннелей.',
    'width_before_m':'Точный дубль street_width_m у всех объектов.',
    'width_method':'Постоянное значение building_to_building_modal_median; сохранено в описании слоя.',
    'width_basis':'Постоянное значение building_to_building; сохранено в описании слоя.',
    'is_embankment':'Постоянное false; заявленное исключение набережных отражено в имени и описании, независимо не проверено.'
}
assert all(f['properties']['tunnel'] is None and f['properties']['width_before_m']==f['properties']['street_width_m'] and f['properties']['width_method']=='building_to_building_modal_median' and f['properties']['width_basis']=='building_to_building' and f['properties']['is_embankment'] is False for f in fs)
fields=list(dict.fromkeys(k for f in fs for k in f['properties']))
profile={k:{'null_count':sum(f['properties'].get(k) is None for f in fs),'unique_non_null':len({json.dumps(f['properties'].get(k),ensure_ascii=False) for f in fs if f['properties'].get(k) is not None}),'types':dict(collections.Counter(type(f['properties'].get(k)).__name__ for f in fs))} for k in fields}
null_ids=[f['properties']['segment_id'] for f in fs if f['geometry'] is None]
geoms=collections.defaultdict(list)
for f in fs:
    if f['geometry'] is not None:
        assert f['geometry']['type']=='LineString'
        assert len(f['geometry']['coordinates'])>=2
        assert all(len(p)>=2 and all(math.isfinite(x) for x in p) for p in f['geometry']['coordinates'])
        geoms[json.dumps(f['geometry'],sort_keys=True)].append(f['properties']['segment_id'])
dups=[v for v in geoms.values() if len(v)>1]
width_diff=[f['properties']['segment_id'] for f in fs if f['properties']['width_m']!=f['properties']['street_width_m']]
short=[f['properties']['segment_id'] for f in fs if f['properties']['length_m']<1]
stem='streets-without-embankments__spb-center__v1.0.0'
archive=base/'originals/ingest-0012'/src.name
layer=base/'layers'/f'{stem}.geojson'
current=base/'current'/f'{stem}__clean.geojson'
assert not archive.parent.exists() and not layer.exists() and not current.exists()
archive.parent.mkdir()
shutil.copy2(src,archive)
assert sha(archive)==source_hash
clean={**data,'name':stem,'features':[{**f,'properties':{k:v for k,v in f['properties'].items() if k not in removed}} for f in fs]}
layer.write_text(json.dumps(clean,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
shutil.copy2(layer,current)
reread=json.loads(current.read_text(encoding='utf-8'))
assert clean==reread and clean.get('crs')==data.get('crs')
assert all(a['geometry']==b['geometry'] and all(a['properties'][k]==v for k,v in b['properties'].items()) for a,b in zip(fs,reread['features']))
assert sha(layer)==sha(current)
clean_hash=sha(layer)
report={'ingest':'0012','version':'1.0.0','source_file':src.name,'source_sha256':source_hash,'clean_sha256':clean_hash,'feature_count':len(fs),'geometry_types':{'LineString':1637,'null':17},'crs':data.get('crs'),'source_fields':profile,'removed_fields':removed,'working_fields':[k for k in fields if k not in removed],'null_geometry_segment_ids':null_ids,'exact_duplicate_geometry_segment_ids':dups,'length_m_below_1_segment_ids':short,'width_difference_segment_ids':width_diff,'checks':{'geometry_crs_order_and_retained_values_exactly_preserved':True,'unique_segment_id':True,'archive_hash_matches_input':True,'current_hash_matches_layer':True,'json_reread':True,'finite_coordinates_and_minimum_line_vertices':True},'not_checked':['OGC/GEOS geometry validity','network connectivity and crossings','boundary coverage','metric length accuracy','width accuracy and derivation','source author and data date','independent exclusion of embankments']}
(base/'reports/streets-without-embankments-v1.0.0.json').write_text(json.dumps(report,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
with (base/'reports/streets-segment-id-map-v1.0.0.csv').open('w',encoding='utf-8-sig',newline='') as fp:
    w=csv.writer(fp); w.writerow(['source_feature_index_1based','segment_id','osm_id']); w.writerows((i,f['properties']['segment_id'],f['properties']['osm_id']) for i,f in enumerate(fs,1))
schema='\n'.join(f"| {k} | {profile[k]['null_count']} | {'Убрано: '+removed[k] if k in removed else 'Сохранено без переименования и изменения значений'} |" for k in fields)
doc=f'''# Улицы без набережных — версия 1.0.0

Принят 2026-12-11, ingest-0012. Источник: `{src.name}`. Автор, дата актуальности и подробная методика подготовки неизвестны. Название и исходный is_embankment=false заявляют исключение набережных; независимо оно не проверено.

Рабочий файл: [GeoJSON](current/{current.name}). Архив: [исходник](originals/ingest-0012/{src.name}). Версия: [1.0.0](layers/{layer.name}).

1654 записи: 1637 LineString и 17 с geometry=null; CRS84 (долгота, широта). Все записи, геометрии, CRS, порядок и значения оставленных полей сохранены точно. Не выполнялись исправления, обрезка, удаление дублей, соединение линий и пересчёт длин/ширин.

`segment_id` — уникальный исходный целочисленный ID; его сохранять при обновлениях, не перенумеровывать. `osm_id` не уникален (235 разных значений), поэтому не является ключом сегмента. Связь со строкой исходника — [CSV](reports/streets-segment-id-map-v1.0.0.csv). `source_ids`, `manual_row`, `axis_type`, `edit_type` и диагностические поля оставлены для происхождения и проверки; их точная внешняя семантика не подтверждена.

## Ширина и длина

`width_m` и `street_width_m` сохранены: различаются у 63 записей, у обоих 55 пропусков. Нельзя автоматически заменять одно другим. `width` — отдельный исходный строковый атрибут (5 заполненных записей), его смысл не приравнивается к этим оценкам. Заявленные постоянные метод и основание: `width_method=building_to_building_modal_median`, `width_basis=building_to_building`. Это оценки расстояния между зданиями, не подтверждённая ширина проезжей части. Названия методов взяты из файла, алгоритм не воспроизведён. Пропуски не заменены нулями. `width_confidence`, `width_sd_m` и samples_* сохранены; повторяющиеся статистики не суммировать как независимые наблюдения без методики источника.

`length_m` сохранено из источника, не пересчитано; у 322 записей значение меньше 1 м. Это могут быть соединительные части или дефекты, автоматически удалять их нельзя.

## Схема

Исходных полей {len(fields)}, рабочих {len(fields)-len(removed)}. Все исходные значения доступны в архиве. Переименований и новых полей нет.

| Поле | Пропусков | Решение |
|---|---:|---|
{schema}

## Проверки и ограничения

17 segment_id без геометрии: {', '.join(map(str,null_ids))}. Точные дубли геометрий (по структуре координат): {dups}. Все сохранены. Задача STR-001 — проверить отсутствие геометрии, дубли, короткие сегменты и расхождения ширин до сетевой аналитики и расчёта площадей.

Проверены чтение JSON, уникальность ID, конечность координат, минимум две вершины линий, точное сохранение данных и SHA-256 копий. Полная OGC/GEOS-валидация, связность сети, пересечения, покрытие границы, точность длин и ширин не проверялись. Слой не объявляется готовой сетью маршрутизации.

SHA-256 исходника: `{source_hash}`. SHA-256 current/layers: `{clean_hash}`.

[Полный отчёт и списки ID](reports/streets-without-embankments-v1.0.0.json).
'''
(base/'STREETS.md').write_text(doc,encoding='utf-8')
def append(p,t):
    with p.open('a',encoding='utf-8') as fp: fp.write('\n'+t+'\n')
append(base/'CATALOG.md',f'## Поступление 0012 — улицы без набережных, 2026-12-11\n\nИсходник `{src.name}` ({archive.stat().st_size} байт), архив `originals/ingest-0012/{src.name}`, SHA-256 `{source_hash}`. Рабочая версия [1.0.0](current/{current.name}), сохранённая `layers/{layer.name}`, SHA-256 `{clean_hash}`. 1654 записи, 1637 линий и 17 без геометрии; CRS84; исходный segment_id сохранён. Источник/дата неизвестны. Геометрии и оставленные атрибуты не изменены. Схема, ограничения и отчёты — [STREETS.md](STREETS.md); STR-001. Входящая копия удаляется только после регистрации и проверки архивного хеша.')
p=base/'CURRENT.md'; t=p.read_text(encoding='utf-8').replace('Обновлено 2026-12-06.','Обновлено 2026-12-11.').replace('каждого из восьми слоёв','каждого из девяти слоёв')
row=f'| streets-without-embankments-spb-center | [{current.name}](current/{current.name}) | [1.0.0](layers/{layer.name}) | 1654 сегмента; 17 без геометрии, дубль линии, короткие части; ширины оценочные, STR-001. STREETS.md |\n'
t=t.replace('|---|---|---|---|\n','|---|---|---|---|\n'+row,1)
t=t.replace('|---|---:|---|\n',f'|---|---:|---|\n| {current.name} | 1654 | `{clean_hash}` |\n',1)
p.write_text(t,encoding='utf-8')
p=base/'CHANGELOG.md'; t=p.read_text(encoding='utf-8'); t=t.replace('# История данных\n',f'# История данных\n\n## 2026-12-11 — улицы без набережных, 1.0.0\n\nПринят ingest-0012: 1654 записи, исходный segment_id, геометрии/CRS сохранены точно. Убраны пустой tunnel, точный дубль width_before_m и три константных поля, описанные в STREETS.md. Все остальные значения сохранены. 17 отсутствующих геометрий, дубль и 322 коротких сегмента отмечены STR-001; 63 расхождения ширин не исправлялись. Исходник архивирован, хеш проверен перед очисткой inputs.\n',1); p.write_text(t,encoding='utf-8')
append(base/'README.md','Улицы без набережных — streets-without-embankments 1.0.0: [схема и ограничения](STREETS.md).')
append(base/'TODO.md','- **STR-001:** улицы 1.0.0: проверить 17 записей без геометрии, одну пару точных дублей, 322 значения length_m < 1 м, 63 расхождения width_m/street_width_m. Уточнить методику ширин, источник и дату; проверить связность/пересечения и покрытие территории перед сетевой аналитикой. Данные не исправлены; списки ID — reports/streets-without-embankments-v1.0.0.json, описание STREETS.md.')
append(root/'AGENTS.md',f'- 2026-12-11: улицы без набережных приняты как ingest-0012, streets-without-embankments 1.0.0 в current/layers. 1654 записи (1637 LineString, 17 geometry=null), CRS84, {len(fields)-len(removed)} полей. Сохранять исходный уникальный segment_id. Геометрии и оставленные значения не менялись. width_m и street_width_m различаются у 63 сегментов — не подменять автоматически; ширины оценочные между зданиями, не подтверждённая проезжая часть. 17 отсутствующих геометрий, точный дубль и короткие части отмечены STR-001. STREETS.md. Исходник сохранён в originals/ingest-0012, inputs очищается после проверки хеша.')
assert all(sha(p)==h for p,h in protected.items()), 'Existing data changed'
assert sha(src)==sha(archive)==source_hash and sha(current)==sha(layer)==clean_hash
src.unlink()
print(json.dumps({'features':len(fs),'working_fields':len(fields)-len(removed),'source_sha256':source_hash,'clean_sha256':clean_hash,'protected_files_unchanged':len(protected),'inputs_remaining':[p.name for p in (root/'inputs').iterdir()]},ensure_ascii=True))
