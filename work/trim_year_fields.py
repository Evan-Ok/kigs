import json, hashlib
from pathlib import Path
root=Path(__file__).resolve().parents[1]; base=root/'outputs/spb-geodata'
digest=lambda p: hashlib.sha256(p.read_bytes()).hexdigest()
source=base/'layers/buildings-enriched__spb-center__v2.0.0.geojson'
current=base/'current/buildings-enriched__spb-center.geojson'
assert digest(source)==digest(current)=='9a162d5ba3f4d173214add3de2b502934d6789a464f5b41dd0c47667eb18ef85'
protected={p:digest(p) for p in base.glob('layers/*.geojson')}
data=json.loads(source.read_bytes()); removed=['age_years_estimate','construction_year_text','year_coverage']
old=data['features']
features=[{'type':f['type'],'properties':{k:v for k,v in f['properties'].items() if k not in removed},'geometry':f['geometry']} for f in old]
assert len(features)==6297 and len(features[0]['properties'])==15
for before,after in zip(old,features):
    assert before['geometry']==after['geometry']
    assert all(v==before['properties'][k] for k,v in after['properties'].items())
    assert set(before['properties'])-set(after['properties'])==set(removed)
metadata=dict(data['merge_metadata']); metadata.pop('reference_year',None)
metadata['warning']='Construction year and period are computed estimates. Consult match_confidence and needs_review; detailed source dates and coverage are archived in versions 1.0.0 and 2.0.0. livingQuarters is premises, not inhabitants.'
payload=('{'+'\n"type":"FeatureCollection",\n"name":"buildings-enriched__spb-center__v3.0.0",\n"crs":'+json.dumps(data['crs'])+',\n"merge_metadata":'+json.dumps(metadata,ensure_ascii=False,separators=(',',':'))+',\n"features":[\n'+',\n'.join(json.dumps(f,ensure_ascii=False,separators=(',',':'),allow_nan=False) for f in features)+'\n]\n}\n').encode('utf-8')
version=base/'layers/buildings-enriched__spb-center__v3.0.0.geojson'
with version.open('xb') as f: f.write(payload)
parsed=json.loads(version.read_bytes()); assert len(parsed['features'])==6297
current.write_bytes(payload); assert digest(current)==digest(version)
for p,h in protected.items(): assert digest(p)==h
sha=digest(version)
report={'date':'2026-12-01','version':'3.0.0','source_version':'2.0.0','sha256':sha,'file_bytes':len(payload),'feature_count':6297,'fields_before':18,'fields_after':15,'removed_fields':removed,'temporal_fields_retained':['construction_year_estimate','construction_period'],'known_years':sum(f['properties']['construction_year_estimate'] is not None for f in features),'known_periods':sum(f['properties']['construction_period'] is not None for f in features),'geometries_and_all_retained_values_unchanged':True,'previous_versions_unchanged':True}
(base/'reports/buildings-enriched-v3.0.0.json').write_text(json.dumps(report,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
guide=base/'BUILDINGS_ENRICHED.md'; s=guide.read_text(encoding='utf-8-sig')
s=s.replace('Актуальная версия **2.0.0**','Актуальная версия **3.0.0**')
s=s.replace('## Компактная рабочая версия 2.0.0','''## Рабочая версия 3.0.0 — два поля времени

По решению пользователя для анализа оставлены только **construction_year_estimate** (одно вычисленное числовое значение года на объект) и **construction_period** (четверть столетия). Значения года и периода не пересчитывались и не менялись. У 4 592 объектов известны оба значения, у 1 705 — null.

Удалены из рабочей таблицы age_years_estimate, construction_year_text и year_coverage. Эти данные доступны в неизменённых версиях 1.0.0 и 2.0.0. Подробные исходные даты и качество покрытия при необходимости проверять там; в current сохранены match_confidence и needs_review.

Всего 15 полей: building_id, name, full_address, building, abandoned, is_living, building:levels, livingQuarters, livingQuarters_method, construction_year_estimate, construction_period, architectural_style, architect, match_confidence, needs_review.

Ровно 6 297 исходных геометрий OSM сохранены; остальные атрибуты не изменены. [Отчёт версии 3.0.0](reports/buildings-enriched-v3.0.0.json).

## Предыдущая компактная версия 2.0.0 — архив''')
guide.write_text(s,encoding='utf-8')
for filename in ['CURRENT.md','CATALOG.md']:
    p=base/filename; s=p.read_text(encoding='utf-8-sig'); lines=s.splitlines()
    for i,line in enumerate(lines):
        if line.startswith('| buildings-enriched-spb-center |'):
            line=line.replace('[2.0.0](layers/buildings-enriched__spb-center__v2.0.0.geojson)','[3.0.0](layers/buildings-enriched__spb-center__v3.0.0.geojson)')
            if filename=='CATALOG.md': line=line.replace('| 2.0.0 |','| 3.0.0 |')
            line=line.replace('Компактные 18 полей','Компактные 15 полей; по времени только вычисленный год и период')
            lines[i]=line
        if filename=='CURRENT.md' and line.startswith('SHA-256 актуальных объединённых зданий 2.0.0'):
            lines[i]=f'SHA-256 актуальных объединённых зданий 3.0.0 (current и layers): `{sha}`. Все 6 297 геометрий и оставленные значения сохранены. Версии 1.0.0 и 2.0.0 неизменны в layers.'
    s='\n'.join(lines)+'\n'
    if filename=='CATALOG.md': s+='\n## Обновление buildings-enriched — версия 3.0.0\n\nПо указанию пользователя оставлены только два временных поля: construction_year_estimate и construction_period. Удалены age_years_estimate, construction_year_text, year_coverage; они сохранены в предыдущих версиях. Всего 15 полей, 6 297 геометрий OSM без изменений, 4 592 известных года/периода. Остальные атрибуты не изменены. SHA-256: `'+sha+'`. Проверки: reports/buildings-enriched-v3.0.0.json.\n'
    p.write_text(s,encoding='utf-8')
p=root/'AGENTS.md'; s=p.read_text(encoding='utf-8-sig')
s=s.replace('компактная версия 2.0.0 с 18 полями','компактная версия 3.0.0 с 15 полями')
s+='\n- По последнему решению пользователя в рабочем buildings-enriched по времени оставить только construction_year_estimate (одно вычисленное числовое значение) и construction_period. Не возвращать age_years_estimate, construction_year_text и year_coverage в current; подробности дат и покрытия доступны в неизменённых архивных версиях 1.0.0 и 2.0.0. Неизвестный год не выдумывать.\n'
p.write_text(s,encoding='utf-8')
p=base/'CHANGELOG.md'; s=p.read_text(encoding='utf-8-sig'); entry='''## 2026-12-01 — buildings-enriched 3.0.0: два временных поля

- По указанию пользователя оставлены construction_year_estimate и construction_period; удалены age_years_estimate, construction_year_text и year_coverage из рабочей таблицы.
- Схема сокращена с 18 до 15 полей. Геометрии всех 6 297 объектов и все оставленные значения не изменены; 4 592 известных года/периода сохранены.
- Полные сведения остались в неизменённых версиях 1.0.0 и 2.0.0. Новая версия 3.0.0 сохранена в layers, current обновлён; контрольные суммы совпали.

'''
s=s.replace('# История данных','# История данных\n\n'+entry,1); p.write_text(s,encoding='utf-8')
print(json.dumps(report,ensure_ascii=True,indent=2))
