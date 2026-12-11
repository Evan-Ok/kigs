import json,hashlib,csv
from pathlib import Path
root=Path(__file__).resolve().parents[1]; b=root/'outputs/spb-geodata'
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
source=b/'layers/buildings-enriched__spb-center__v3.0.3.geojson'; current=b/'current/buildings-enriched__spb-center.geojson'
assert sha(source)==sha(current)=='36f2023d38db2dd77859e5860751f23d3fd4a511e8cd6d068837546915ae1897'
audit=json.loads((root/'work/residential_audit_decisions.json').read_bytes())
fix={r['building_id']:r for r in audit if r['decision'] is False}; assert len(fix)==22
data=json.loads(source.read_bytes()); old=json.loads(source.read_bytes()); changes=[]
for f in data['features']:
    p=f['properties']
    if p['building_id'] in fix:
        assert p['is_living'] is True; p['is_living']=False; r=fix[p['building_id']]
        changes.append({'building_id':p['building_id'],'name':p['name'],'before':True,'after':False,'reason':r['reason'],'evidence_urls':r['evidence_urls']})
for a,c in zip(old['features'],data['features']):
    assert a['geometry']==c['geometry']
    for k,v in a['properties'].items():
        if not (a['properties']['building_id'] in fix and k=='is_living'):assert c['properties'][k]==v
assert len(changes)==22 and len(data['features'])==6297
data['name']='buildings-enriched__spb-center__v3.0.4'; data['merge_metadata']['residential_review']='Only obvious nonresidential corrections applied; remaining disputed promotions unchanged per user request for a quick review. See reports/residential-obvious-corrections-v3.0.4.json.'
payload=('{'+'\n"type":"FeatureCollection",\n"name":'+json.dumps(data['name'])+',\n"crs":'+json.dumps(data['crs'])+',\n"merge_metadata":'+json.dumps(data['merge_metadata'],ensure_ascii=False,separators=(',',':'))+',\n"features":[\n'+',\n'.join(json.dumps(f,ensure_ascii=False,separators=(',',':'),allow_nan=False) for f in data['features'])+'\n]\n}\n').encode('utf-8')
version=b/'layers/buildings-enriched__spb-center__v3.0.4.geojson'
with version.open('xb') as f:f.write(payload)
assert len(json.loads(version.read_bytes())['features'])==6297
current.write_bytes(payload); assert sha(current)==sha(version)
assert sha(source)=='36f2023d38db2dd77859e5860751f23d3fd4a511e8cd6d068837546915ae1897'
p=b/'manual_overrides.json'; overrides=json.loads(p.read_bytes())
for r in changes: overrides.append({'date':'2026-12-01','version':'3.0.4','building_id':r['building_id'],'source':'quick obvious nonresidential review authorized by user','before':{'is_living':True},'after':{'is_living':False},'reason':r['reason'],'source_urls':r['evidence_urls']})
p.write_text(json.dumps(overrides,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
report={'date':'2026-12-01','version':'3.0.4','sha256':sha(current),'scope':'quick review of obvious errors only; no full registry verification','changed_count':22,'remaining_promotions_unchanged':280,'residential_count':sum(f['properties']['is_living'] is True for f in data['features']),'geometries_and_all_other_fields_unchanged':True,'changes':changes,'note':'No uncertain classifications changed to null. Mixed-use homes not excluded merely for containing a school/museum/cinema. Further extensive checking stopped at user request.'}
(b/'reports/residential-obvious-corrections-v3.0.4.json').write_text(json.dumps(report,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
with (b/'reports/residential-obvious-corrections-v3.0.4.csv').open('x',encoding='utf-8-sig',newline='') as f:
    w=csv.DictWriter(f,fieldnames=list(changes[0])); w.writeheader(); w.writerows(changes)
for filename in ['CURRENT.md','CATALOG.md']:
    p=b/filename; lines=p.read_text(encoding='utf-8-sig').splitlines()
    for i,line in enumerate(lines):
        if line.startswith('| buildings-enriched-spb-center |'):lines[i]=line.replace('[3.0.3](layers/buildings-enriched__spb-center__v3.0.3.geojson)','[3.0.4](layers/buildings-enriched__spb-center__v3.0.4.geojson)').replace('| 3.0.3 |','| 3.0.4 |')
        if filename=='CURRENT.md' and line.startswith('SHA-256 актуальных объединённых зданий'):lines[i]=f'SHA-256 актуальных объединённых зданий 3.0.4: `{sha(current)}`. Жилых объектов 3 044; применены только 22 очевидных исправления назначения, прочие атрибуты и геометрии сохранены.'
    s='\n'.join(lines)+'\n'
    if filename=='CATALOG.md':s+='\n## Быстрая проверка жилого назначения — 3.0.4\n\nПо уточнению пользователя глубокая проверка прекращена. Исправлены только 22 очевидных нежилых объекта (12 институциональных/общественных и 10 навесов roof). Остальные 280 повышений Ages оставлены без изменений и не считаются независимо подтверждёнными. Жилых объектов 3 044. Перечень и основания — reports/residential-obvious-corrections-v3.0.4.csv; геометрии, годы и прочие атрибуты неизменны.\n'
    p.write_text(s,encoding='utf-8')
p=b/'BUILDINGS_ENRICHED.md'; s=p.read_text(encoding='utf-8-sig').replace('Актуальная версия **3.0.3**','Актуальная версия **3.0.4**'); s=s.replace('## Уточнение жилого признака версии 3.0.3','''## Быстрая проверка назначения — актуальная 3.0.4

Пользователь попросил не тратить время и токены на глубокую проверку. Применены только 22 очевидных исправления is_living на false: 12 общественных/институциональных контуров и 10 навесов roof. Точный список — reports/residential-obvious-corrections-v3.0.4.csv. Остальные 280 повышений по Ages не менялись и не объявляются проверенными. Неопределённые значения null не вводились. В текущей жилой выборке 3 044 объекта. Геометрии и другие поля сохранены; ручные правки закреплены в manual_overrides.json.

## Уточнение жилого признака версии 3.0.3''',1); p.write_text(s,encoding='utf-8')
p=b/'CHANGELOG.md'; s=p.read_text(encoding='utf-8-sig').replace('# История данных','''# История данных

## 2026-12-01 — buildings-enriched 3.0.4: только очевидные нежилые

- Пользователь ограничил объём: без глубокой проверки и лишних затрат. Применены 22 очевидных исправления is_living=false, включая 10 roof; прочие 280 повышений Ages оставлены как были.
- Смешанное использование не отменялось автоматически по наличию школы/музея/кинотеатра. Никаких null вместо жилого признака не добавлялось.
- Жилых объектов 3 044. Все геометрии, даты, этажность и другие атрибуты сохранены. Версия 3.0.3 неизменна. Подробный перечень — reports/residential-obvious-corrections-v3.0.4.csv.

''',1); p.write_text(s,encoding='utf-8')
p=b/'TODO.md'; s=p.read_text(encoding='utf-8-sig'); s=s.replace('## RES-001 — проверка изменений жилого признака по Ages','''## RES-001 — проверка изменений жилого признака по Ages

**Актуальное решение пользователя:** глубокую проверку не продолжать без отдельного запроса; достаточно исправлять очевидные нежилые объекты. В 3.0.4 исправлены 22 объекта, 280 остальных повышений не менялись. Подробности ниже — исторический план, а не поручение продолжать полный аудит. Текущая жилая выборка — 3 044; старые сводки требуют пересчёта.
''',1); p.write_text(s,encoding='utf-8')
p=root/'AGENTS.md'; s=p.read_text(encoding='utf-8-sig').replace('компактная версия 3.0.3 с 15 полями','компактная версия 3.0.4 с 15 полями'); s+='\n- ВАЖНО: пользователь уточнил, что не нужно тратить много времени/токенов на глубокую проверку назначения зданий. Исправлять очевидные нежилые, не запускать полный аудит по реестрам без нового запроса. В 3.0.4 исправлены 22 очевидных случая (12 общественных/институциональных, 10 roof); остальные 280 повышений Ages оставлены без изменений, не считать их независимо проверенными. Жилых объектов 3 044; ручные решения в manual_overrides.json. Не применять подготовленные в work предварительные решения о null — они не приняты.\n'; p.write_text(s,encoding='utf-8')
print(json.dumps({k:v for k,v in report.items() if k!='changes'},ensure_ascii=False,indent=2))
