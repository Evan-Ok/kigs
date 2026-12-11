import json, hashlib
from pathlib import Path
root=Path(__file__).resolve().parents[1]; base=root/'outputs/spb-geodata'
digest=lambda p: hashlib.sha256(p.read_bytes()).hexdigest()
source=base/'layers/buildings-enriched__spb-center__v3.0.2.geojson'; current=base/'current/buildings-enriched__spb-center.geojson'
assert digest(source)==digest(current)=='64e4097d8e2bb04dc24bf994b2a70e12f0517794071d13d10f85e3ab13366686'
before=json.loads(source.read_bytes()); data=json.loads(source.read_bytes()); targets=[f for f in data['features'] if f['properties']['building_id']=='bldg-003882']; assert len(targets)==1
assert targets[0]['properties']['is_living'] is True
targets[0]['properties']['is_living']=False
changed=[]
for a,b in zip(before['features'],data['features']):
    assert a['geometry']==b['geometry']
    for k,v in a['properties'].items():
        if v!=b['properties'][k]: changed.append((b['properties']['building_id'],k))
assert changed==[('bldg-003882','is_living')]
entry={'date':'2026-12-01','building_id':'bldg-003882','source':'classification review prompted by user; original is_living=false and official museum use verified','source_url':'https://rusmuseum.ru/museums/mikhailovsky-castle/','before':{'is_living':True},'after':{'is_living':False},'version':'3.0.3','reason':'Mikhailovsky Castle is a museum. Ages isApartmentBuilding=1 is not reliable for this feature; preserve original non-residential class.'}
override_path=base/'manual_overrides.json'; overrides=json.loads(override_path.read_bytes()); overrides.append(entry)
data['name']='buildings-enriched__spb-center__v3.0.3'
data['merge_metadata']['manual_residential_corrections']=[{'building_id':'bldg-003882','is_living':False,'reason':'verified museum; erroneous apartment flag in Ages'}]
payload=('{'+'\n"type":"FeatureCollection",\n"name":'+json.dumps(data['name'])+',\n"crs":'+json.dumps(data['crs'])+',\n"merge_metadata":'+json.dumps(data['merge_metadata'],ensure_ascii=False,separators=(',',':'))+',\n"features":[\n'+',\n'.join(json.dumps(f,ensure_ascii=False,separators=(',',':'),allow_nan=False) for f in data['features'])+'\n]\n}\n').encode('utf-8')
version=base/'layers/buildings-enriched__spb-center__v3.0.3.geojson'
with version.open('xb') as f:f.write(payload)
assert len(json.loads(version.read_bytes())['features'])==6297
current.write_bytes(payload); assert digest(current)==digest(version)
assert digest(source)=='64e4097d8e2bb04dc24bf994b2a70e12f0517794071d13d10f85e3ab13366686'
assert next(f for f in data['features'] if f['properties']['building_id']=='bldg-006051')['properties']['construction_year_estimate']==1933
override_path.write_text(json.dumps(overrides,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
report={**entry,'sha256':digest(version),'feature_count':6297,'residential_count_after':sum(f['properties']['is_living'] is True for f in data['features']),'only_target_is_living_changed':True,'geometries_unchanged':True,'previous_version_unchanged':True,'remaining_unverified_ages_residential_promotions':302,'livingQuarters_not_changed_but_source_flagged_as_suspect':True}
(base/'reports/buildings-enriched-v3.0.3.json').write_text(json.dumps(report,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
for filename in ['CURRENT.md','CATALOG.md']:
    p=base/filename; lines=p.read_text(encoding='utf-8-sig').splitlines()
    for i,line in enumerate(lines):
        if line.startswith('| buildings-enriched-spb-center |'):
            lines[i]=line.replace('[3.0.2](layers/buildings-enriched__spb-center__v3.0.2.geojson)','[3.0.3](layers/buildings-enriched__spb-center__v3.0.3.geojson)').replace('| 3.0.2 |','| 3.0.3 |')
        if filename=='CURRENT.md' and line.startswith('SHA-256 актуальных объединённых зданий'):
            lines[i]=f'SHA-256 актуальных объединённых зданий 3.0.3 (current и layers): `{digest(current)}`. Михайловский замок bldg-003882 исправлен на is_living=false; жилых объектов 3 066. Геометрии и прежние версии сохранены.'
    text='\n'.join(lines)+'\n'
    if filename=='CATALOG.md': text+='\n## Исправление классификации — buildings-enriched 3.0.3\n\nМихайловский замок bldg-003882: is_living=true → false. В исходном OSM-файле было false; при объединении ошибочно применён isApartmentBuilding=1 из Ages. Музейное назначение подтверждено https://rusmuseum.ru/museums/mikhailovsky-castle/. Изменён только этот атрибут одного объекта; исходная геометрия, остальная информация и ручной год 1933 для bldg-006051 сохранены. Жилых объектов стало 3 066. Прежняя статистика на 3 067 включает ошибочно жилой замок; её нужно пересчитать. Правка записана в manual_overrides.json.\n'
    p.write_text(text,encoding='utf-8')
p=base/'BUILDINGS_ENRICHED.md'; s=p.read_text(encoding='utf-8-sig').replace('Актуальная версия **3.0.2**','Актуальная версия **3.0.3**')
s=s.replace('## Ручные уточнения версии 3.0.2','''## Уточнение жилого признака версии 3.0.3

Михайловский замок bldg-003882 исправлен на is_living=false. Исходное значение OSM было false; при объединении оно ошибочно изменилось на true из-за недостоверного isApartmentBuilding=1 в Ages. Музейное назначение проверено на официальном сайте Русского музея. Другие атрибуты не менялись. В жилой выборке теперь 3 066 объектов, прежние сводки на 3 067 требуют пересчёта.

Остальные 302 повышения жилого признака по Ages требуют отдельной проверки. Геометрическая уверенность high означает сходство контура, не истинность функционального назначения. Сам по себе isApartmentBuilding=1 из Ages больше не должен автоматически отменять нежилую классификацию источника без дополнительных подтверждений. Поля livingQuarters у замка и связанного служебного контура подозрительны и требуют проверки; пока сохранены, а не заменены вымышленным нулём.

## Ручные уточнения версии 3.0.2''',1); p.write_text(s,encoding='utf-8')
p=base/'TODO.md'; s=p.read_text(encoding='utf-8-sig').replace('# Открытые задачи по данным','''# Открытые задачи по данным

## RES-001 — проверка изменений жилого признака по Ages

- **Статус:** обнаружена ошибка: Михайловский замок bldg-003882 был ошибочно повышен из нежилого в жилое из-за Ages isApartmentBuilding=1. Исправлен на false в 3.0.3; подтверждение — официальный сайт Русского музея.
- Проверить оставшиеся 302 повышения по Ages. Не считать геометрическое совпадение проверкой назначения. Учесть смешанное использование и музеи/учреждения; не менять автоматически только по названию.
- Исходные флаги, источники и конфликтующие значения доступны в версии 1.0.0 и аудите. Ручные подтверждённые решения сохранять в manual_overrides.json и применять при пересборках.
- livingQuarters замка и связанного bldg-004240 требует проверки: источник содержит 43 помещения, но флаг многоквартирного дома ошибочен. Значения пока не удалены и не заменены нулём.
- Пересчитать сводки по стилям/периодам для 3 066 жилых объектов; прежние включали замок.

''',1); p.write_text(s,encoding='utf-8')
p=base/'CHANGELOG.md'; s=p.read_text(encoding='utf-8-sig').replace('# История данных','''# История данных

## 2026-12-01 — buildings-enriched 3.0.3: замок исключён из жилой выборки

- По замечанию пользователя проверен Михайловский замок bldg-003882. Источник OSM имел is_living=false; при объединении флаг ошибочно изменён из-за Ages isApartmentBuilding=1.
- Музейное назначение подтверждено официальным сайтом Русского музея; is_living возвращён в false. Другие атрибуты и геометрии не менялись. Сохранены версия 3.0.2 и ручное исправление года bldg-006051.
- Жилых объектов теперь 3 066. Оставшиеся 302 повышения по Ages и подозрительные livingQuarters замка внесены в RES-001 для проверки. Правка закреплена в manual_overrides.json.

''',1); p.write_text(s,encoding='utf-8')
p=root/'AGENTS.md'; s=p.read_text(encoding='utf-8-sig').replace('компактная версия 3.0.2 с 15 полями','компактная версия 3.0.3 с 15 полями'); s+='\n- В версии 3.0.3 исправлена ошибка: Михайловский замок bldg-003882 не жилой (is_living=false, первоначальный OSM-флаг восстановлен; музей проверен официально). Не возвращать true по Ages isApartmentBuilding=1. Применять manual_overrides.json; геометрическая уверенность не означает достоверность назначения. Оставшиеся 302 повышения по Ages требуют проверки (RES-001); не менять подтверждённое нежилое назначение на жилое только по непроверенному флагу Ages. Текущая жилая выборка — 3 066; прежние статистики на 3 067 устарели.\n'; p.write_text(s,encoding='utf-8')
print(json.dumps(report,ensure_ascii=True,indent=2))
