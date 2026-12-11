import json,hashlib,shutil,csv,math,collections
from pathlib import Path
root=Path.cwd(); base=root/'outputs/spb-geodata'; incoming=root/'inputs/здания_на_территории.geojson'
oldname='buildings-enriched__spb-center__v3.1.0'; newname='buildings-enriched__spb-center__v3.2.0'
src=base/f'current/{oldname}__clean.geojson'; prev=base/f'layers/{oldname}.geojson'
archive=base/'originals/ingest-0011'/incoming.name; layer=base/f'layers/{newname}.geojson'; current=base/f'current/{newname}__clean.geojson'
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
assert sha(src)==sha(prev)
assert not archive.exists() and not layer.exists() and not current.exists()
protected=list((base/'layers').glob('*.geojson'))+list((base/'originals').rglob('*.*'))+list((base/'current').glob('*.geojson'))
hashes={str(p.relative_to(base)):sha(p) for p in protected}
archive.parent.mkdir(); shutil.copy2(incoming,archive); assert sha(incoming)==sha(archive)
source=json.loads(archive.read_text(encoding='utf-8-sig')); original=json.loads(src.read_text(encoding='utf-8-sig')); data=json.loads(src.read_text(encoding='utf-8-sig'))
profiles=json.loads((root/'work/institutions-match-inventory.json').read_text(encoding='utf-8'))
targets={f['properties']['building_id']:f for f in data['features']}
allocations=collections.defaultdict(list); names=collections.defaultdict(list); links=[]; methods=collections.Counter(); donor_checks=[]
for profile in profiles:
 index=profile['source_index_1based']; raw=source['features'][index-1]['properties']
 workers=raw.get('Численность сотрудников'); name=raw.get('Наименование организации')
 assert workers==profile['employees'] and name==profile['name']
 assert workers is None or isinstance(workers,int) and workers>=0
 exact=profile['exact_target_ids']
 if len(exact)==1:
  candidates=[{'target_id':exact[0],'intersection_m2':None,'source_coverage':1.0,'weight':1.0}]; method='exact_geometry'
 else:
  candidates=[dict(r) for r in profile['top_spatial_matches'] if r['source_coverage']>=.01 and r['intersection_m2']>=1.0]
  assert candidates and sum(r['source_coverage'] for r in candidates)>=.9,index
  if len(candidates)==1: assert candidates[0]['source_coverage']>=.95,index
  method='spatial_split_area_estimate' if len(candidates)>1 else 'spatial_single_target'
  total=sum(r['intersection_m2'] for r in candidates)
  for c in candidates:c['weight']=c['intersection_m2']/total
 methods[method]+=1
 if workers is not None:
  quotas=[workers*c['weight'] for c in candidates]; ints=[math.floor(x) for x in quotas]
  for k in sorted(range(len(candidates)),key=lambda k:(-(quotas[k]-ints[k]),candidates[k]['target_id']))[:workers-sum(ints)]:ints[k]+=1
  assert sum(ints)==workers
 else:ints=[None]*len(candidates)
 donor_checks.append({'source_feature_index_1based':index,'employees_source':workers,'employees_transferred':sum(x for x in ints if x is not None),'target_count':len(candidates),'method':method})
 for c,number in zip(candidates,ints):
  tid=c['target_id']; assert tid in targets
  if number is not None:allocations[tid].append(number)
  if name and name not in names[tid]:names[tid].append(name)
  links.append({'source_feature_index_1based':index,'source_osm_type':raw['OSM_TYPE'],'source_osm_id':raw['OSM_ID'],'building_id':tid,'method':method,'source_coverage':c['source_coverage'],'weight':c['weight'],'employee_count':number,'source_employee_count':workers,'institutions_source_text':name})
for f in data['features']:
 bid=f['properties']['building_id']
 f['properties']['employee_count']=sum(allocations[bid]) if bid in allocations else None
 f['properties']['institutions']=' | '.join(names[bid]) if bid in names else None
data['name']=newname
layer.write_text(json.dumps(data,ensure_ascii=False,indent=2)+'\n',encoding='utf-8'); current.write_bytes(layer.read_bytes())
readback=json.loads(current.read_text(encoding='utf-8'))
assert len(readback['features'])==len(original['features'])==6297
assert readback['crs']==original['crs']
for a,b in zip(original['features'],readback['features']):
 assert a['geometry']==b['geometry']
 assert all(b['properties'][k]==v for k,v in a['properties'].items())
 assert set(b['properties'])==set(a['properties'])|{'employee_count','institutions'}
assert sha(layer)==sha(current)
assert hashes=={str(p.relative_to(base)):sha(p) for p in protected}
expected_total=sum(f['properties'].get('Численность сотрудников') or 0 for f in source['features'])
actual_total=sum(f['properties']['employee_count'] or 0 for f in data['features'])
assert expected_total==actual_total==15506
assert len(profiles)==sum(f['properties'].get('Численность сотрудников') is not None or bool(f['properties'].get('Наименование организации')) for f in source['features'])==400
for name,rows in [('building-employment-links-v3.2.0.csv',links),('building-employment-donor-balances-v3.2.0.csv',donor_checks)]:
 with (base/'reports'/name).open('w',encoding='utf-8-sig',newline='') as fp:
  w=csv.DictWriter(fp,fieldnames=list(rows[0])); w.writeheader(); w.writerows(rows)
employee_buildings=sum(f['properties']['employee_count'] is not None for f in data['features']); institution_buildings=sum(f['properties']['institutions'] is not None for f in data['features'])
report={'date':'2026-12-06','version':'3.2.0','ingest':'0011','source_sha256':sha(archive),'previous_sha256':sha(prev),'output_sha256':sha(layer),'source_features':len(source['features']),'source_populated_rows':400,'output_features':6297,'output_fields':18,'employee_count_populated_buildings':employee_buildings,'institutions_populated_buildings':institution_buildings,'source_and_output_employee_total':actual_total,'donor_methods':dict(methods),'zero_allocations':sum(f['properties']['employee_count']==0 for f in data['features']),'method':'Geometry only; normalized exact shape first. Otherwise intersections >=1 m2 and >=1% of donor area retained; >=90% total donor coverage required; single match >=95% donor coverage. Employees split by retained intersection area with largest-remainder integers; donor totals conserved. Multiple source contributions to one target summed. Institution source strings copied to all corresponding pieces; names thus may repeat across split buildings and are not counts of distinct institutions. No address matching. No employees for missing source records inferred.','checks':'6297 original geometries, ordering, CRS and all 16 previous fields retained exactly. Other files unchanged. All 400 populated source records represented. Every donor integer balance and global balance match. Current/layers identical and parse correctly.','limits':'Source names are organizations/companies, not necessarily public institutions. Date, accuracy, whether counts describe an establishment vs an entire legal entity, coverage and current operation not externally verified. Empty records mean no supplied information, not zero employees. Existing geographic/residential/year/population attributes unchanged.','pending_locked_files':[]}
rp=base/'reports/building-employment-v3.2.0.json'; rp.write_text(json.dumps(report,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
fields=sorted(set().union(*(f['properties'] for f in source['features'])))
doc=f'''# Сотрудники и организации — buildings-enriched 3.2.0

Принят 2026-12-06 файл «здания_на_территории.geojson»: 5 786 объектов, CRS84, 400 записей с организациями и численностью сотрудников. Архив originals/ingest-0011/здания_на_территории.geojson сохранён без изменений. Рабочий слой — [buildings-enriched 3.2.0](current/{current.name}).

## Новые поля

| Поле | Источник и смысл |
|---|---|
| employee_count | «Численность сотрудников»; целое число, при необходимости распределённое по площади пересечения контуров. null — сведений нет |
| institutions | «Наименование организации»; исходные строки названий, несколько записей соединены через ` | `. null — сведений нет |

Заполнено employee_count у {employee_buildings} зданий, institutions у {institution_buildings}. Сумма перенесённых значений — 15 506; это сумма сведений данного файла, не полная оценка рабочих мест территории. {report['zero_allocations']} нулевых значений получены только при целочисленном распределении малого исходного числа сотрудников, а не при замене пропусков.

Все 16 прежних атрибутов и 6 297 исходных геометрий/порядок/CRS сохранены точно. Новых контуров не добавлено; население, жилой статус, даты и этажность не менялись. В чистовом файле 18 полей. Предыдущая версия 3.1.0 сохранена в layers.

## Сопоставление

По геометрии, без адресов: {methods['exact_geometry']} точных нормализованных совпадений; {methods['spatial_single_target']} пространственных связей с одним зданием; {methods['spatial_split_area_estimate']} исходных контуров распределены между несколькими нашими контурами. Для неточных связей отбирались пересечения минимум 1 м² и 1% площади донора; покрытие выбранными контурами не менее 90%, при единственном получателе — не менее 95%. Микроскопические наложения не использованы. Числа для составных связей распределены пропорционально площади пересечений, целые остатки — методом наибольших остатков. По каждому донору и всему файлу сумма сохранена. Распределение оценочное.

Названия составного источника записаны у каждой соответствующей части: их повторение не означает несколько разных организаций. Исходные строки, включая необычные написания и разделители, сохранены; одинаковые имена в разных зданиях не объединялись как одна организация. Таблица связей хранит точное происхождение каждой записи и вес распределения.

В исходнике 400 заполненных строк с организациями, это не обязательно 400 отдельных учреждений: в строках могут перечисляться несколько компаний. Дата, полнота, фактическое размещение и смысл численности (это здание или всё юридическое лицо) внешне не проверялись. Не называть полученную сумму проверенным числом людей, одновременно работающих в зданиях. Не переносить это число в population_estimate.

## Схема исходника и архив

Полный набор полей исходника: {', '.join(fields)}. В рабочий слой из него перенесены только две запрошенные колонки с указанным переименованием; адресные, технические и прочие поля остались в полном архиве. Они не заменяли существующие поля buildings-enriched. OSM_ID/OSM_TYPE и индекс строки источника сохранены в таблице связей для воспроизводимости.

SHA-256 исходника: `{sha(archive)}`. SHA-256 current и layers 3.2.0: `{sha(layer)}`.

[Проверки](reports/building-employment-v3.2.0.json), [все связи и распределения](reports/building-employment-links-v3.2.0.csv), [баланс по донорам](reports/building-employment-donor-balances-v3.2.0.csv).
'''
(base/'BUILDING_EMPLOYMENT.md').write_text(doc,encoding='utf-8')
with (base/'BUILDINGS_ENRICHED.md').open('a',encoding='utf-8') as fp:fp.write('\n## Версия 3.2.0 — сотрудники и организации\n\nДобавлены employee_count и institutions; 18 полей. Все прежние 16 атрибутов и 6297 геометрий сохранены точно. Текущая версия 3.2.0; предыдущие в layers. Метод и ограничения: [BUILDING_EMPLOYMENT.md](BUILDING_EMPLOYMENT.md).\n')
with (base/'CATALOG.md').open('a',encoding='utf-8') as fp:fp.write(f'\n## Поступление 0011 — сотрудники и организации, 2026-12-06\n\nФайл «здания_на_территории.geojson», {archive.stat().st_size} байт; архив originals/ingest-0011/здания_на_территории.geojson, SHA-256 `{sha(archive)}`. 5786 объектов, 400 заполненных записей, исходная CRS84. Из «Численность сотрудников» и «Наименование организации» созданы employee_count и institutions в buildings-enriched 3.2.0. Заполнено у {employee_buildings}/{institution_buildings} зданий соответственно; сумма сотрудников 15506 без удвоения. Все 6297 геометрий/прежних 16 полей сохранены точно. SHA-256 результата `{sha(layer)}`. Метод, исходная/чистовая схема и ограничения BUILDING_EMPLOYMENT.md; отчёт и связи в reports/building-employment-*. Исходный входящий файл убран только после регистрации и проверки хеша.\n')
p=base/'CURRENT.md'; text=p.read_text(encoding='utf-8'); lines=text.splitlines()
for i,line in enumerate(lines):
 if line.startswith('| buildings-enriched-spb-center |'):
  lines[i]=f'| buildings-enriched-spb-center | [{current.name}](current/{current.name}) | [3.2.0](layers/{layer.name}) | 18 полей, добавлены employee_count и institutions; 400 записей источника, составные связи оценочные. Геометрии и прежние атрибуты сохранены. BUILDING_EMPLOYMENT.md |'
 elif line.startswith('| '+oldname+'__clean.geojson |'):
  lines[i]=f'| {current.name} | 6297 | `{sha(layer)}` |'
text='\n'.join(lines)+'\n'; text=text.replace('Проверено 2026-12-02.','Обновлено 2026-12-06.',1)
text+='\nСотрудники и организации добавлены в buildings-enriched 3.2.0; исходный файл ingest-0011, метод и ограничения BUILDING_EMPLOYMENT.md.\n';p.write_text(text,encoding='utf-8')
p=base/'CHANGELOG.md'; text=p.read_text(encoding='utf-8').replace('# История данных\n',f'# История данных\n\n## 2026-12-06 — сотрудники и организации зданий, 3.2.0\n\nПринят ingest-0011. Из 400 заполненных записей перенесены employee_count и institutions; сумма 15506 сохранена без удвоения. Сопоставление по контурам, составные связи распределены по площади. Все прежние поля и 6297 геометрий сохранены точно. Предыдущая 3.1.0 сохранена в layers; актуальная 3.2.0. Метод и ограничения BUILDING_EMPLOYMENT.md.\n',1);p.write_text(text,encoding='utf-8')
p=base/'README.md'; text=p.read_text(encoding='utf-8').replace(f'current/{oldname}__clean.geojson',f'current/{current.name}');text+='\nСотрудники и организации добавлены в buildings-enriched 3.2.0: [источник и метод](BUILDING_EMPLOYMENT.md).\n';p.write_text(text,encoding='utf-8')
with (root/'AGENTS.md').open('a',encoding='utf-8') as fp:fp.write(f'\n- 2026-12-06: актуальные здания buildings-enriched 3.2.0, 18 полей. Добавлены employee_count и institutions из ingest-0011 («здания_на_территории.geojson», 5786 контуров, 400 заполненных записей); исходник полный в originals, inputs очищен после проверки. Заполнено {employee_buildings}/{institution_buildings} зданий; сумма сотрудников 15506. Геометрии и прежние 16 полей сохранены точно. Сопоставление по контурам, составные связи — целочисленное распределение по площади с сохранением суммы; названия составного источника повторяются у частей (не суммировать как количество разных организаций). null означает нет сведений. Дата/полнота/смысл численности внешне не подтверждены. Метод и схема BUILDING_EMPLOYMENT.md, связи/балансы reports/building-employment-*. Не возвращать прежнюю 3.1.0 в current.\n')
assert sha(incoming)==sha(archive);incoming.unlink()
assert sha(src)==sha(prev)
try:src.unlink()
except PermissionError:report['pending_locked_files'].append(src.name)
if report['pending_locked_files']:
 with (base/'CURRENT.md').open('a',encoding='utf-8') as fp:fp.write('\nВременно остаётся занятая приложением прежняя копия зданий 3.1.0; актуальна 3.2.0. После снятия блокировки убрать старую current-копию, сверив хеш с layers.\n')
rp.write_text(json.dumps(report,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
print(json.dumps({'employee_buildings':employee_buildings,'institution_buildings':institution_buildings,'employee_sum':actual_total,'methods':dict(methods),'zero_allocations':report['zero_allocations'],'pending':report['pending_locked_files'],'inputs_remaining':[p.name for p in (root/'inputs').iterdir()]},ensure_ascii=False))
