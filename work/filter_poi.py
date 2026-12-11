import json, hashlib, shutil, csv, collections
from pathlib import Path
root=Path(r'D:\WORK\CHATGPT КИГС'); base=root/'outputs/spb-geodata'
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
oldstem='poi-nextgis__spb-center-plus-1km__v1.0.0'; stem='poi-nextgis__spb-center-plus-1km__v1.1.0'
old=base/'current'/f'{oldstem}__clean.geojson'; prev=base/'layers'/f'{oldstem}.geojson'
assert sha(old)==sha(prev)
protected={p:sha(p) for d in ('originals','layers','current') for p in (base/d).rglob('*') if p.is_file()}
data=json.loads(old.read_text(encoding='utf-8')); original=data['features']
groups={
 'Ночная жизнь':{'AMENITY':'bar pub nightclub hookah_lounge stripclub karaoke_box'},
 'Общепит':{'AMENITY':'cafe restaurant fast_food food_court ice_cream bakery'},
 'Размещение':{'TOURISM':'hotel hostel apartment guest_house motel','AMENITY':'hostel love_hotel student_accommodation'},
 'Социальные объекты':{'AMENITY':'pharmacy doctors dentist clinic hospital kindergarten childcare school college university social_facility language_school training music_school driving_school dancing_school library community_centre research_institute','OFFICE':'educational_institution university tutoring library research'},
 'Культура и посещение':{'AMENITY':'theatre cinema arts_centre events_venue exhibition_centre place_of_worship','TOURISM':'museum gallery attraction aquarium theme_park zoo viewpoint','OFFICE':'theatre museum'},
 'Спорт и досуг':{'LEISURE':'playground fitness_centre dance escape_game sauna fitness_station sports_centre pitch swimming_pool amusement_arcade sports_hall dog_park indoor_play bandstand tanning_salon bowling_alley ice_rink marina busking_spot','AMENITY':'dojo spa dive_centre studio rehearsal_studio music_rehearsal_place busking_spot'},
 'Транспорт и автосервис':{'AMENITY':'parking parking_entrance motorcycle_parking ferry_terminal fuel car_wash vehicle_inspection car_rental','SHOP':'car_repair motorcycle_repair tyres car car_parts motorcycle'},
 'Сбор отходов':{'AMENITY':'waste_disposal recycling'},
 'Коммерция и учреждения':{'AMENITY':'bank post_office parcel_locker post_locker marketplace internet_cafe veterinary veterinary_pharmacy coworking_space bureau_de_change payment_centre animal_boarding printing_establishment money_transfer credit_union police courthouse townhall fire_station rescue_station customs'}
}
rules={g:{k:set(v.split()) for k,v in values.items()} for g,values in groups.items()}
inactive={'no','vacant','closed','disused','abandoned','none','fixme'}
def tags(value):return {x.strip().lower() for x in str(value or '').split(';') if x.strip()}
features=[]; audit=[]; primary=collections.Counter(); allgroups=collections.Counter(); excluded=collections.Counter()
for f in original:
 p=f['properties']; found={}; token={k:tags(p.get(k)) for k in ('AMENITY','SHOP','OFFICE','TOURISM','LEISURE','SPORT','MAN_MADE')}
 for group,fieldrules in rules.items():
  hits=[f'{k}={v}' for k,values in fieldrules.items() for v in sorted(token[k]&values)]
  if hits:found[group]=hits
 commercial=[f'{k}={v}' for k in ('SHOP','OFFICE') for v in sorted(token[k]-inactive)]
 if commercial:found.setdefault('Коммерция и учреждения',[]).extend(commercial)
 if token['SPORT']-inactive:found.setdefault('Спорт и досуг',[]).extend('SPORT='+v for v in sorted(token['SPORT']-inactive))
 selected=[g for g in groups if g in found]
 basis=sorted({v for values in found.values() for v in values})
 audit.append([p['poi_id'],bool(selected),'; '.join(selected),'; '.join(basis)])
 if not selected:
  excluded.update(f'{k}={v}' for k,values in token.items() for v in values)
  continue
 primary[selected[0]]+=1; allgroups.update(selected)
 features.append({**f,'properties':{**p,'poi_group':selected[0],'poi_groups':'; '.join(selected),'selection_basis':'; '.join(basis)}})
assert len(features)<len(original) and features
layer=base/'layers'/f'{stem}.geojson'; current=base/'current'/f'{stem}__clean.geojson'
assert not layer.exists() and not current.exists()
out={**data,'name':stem,'features':features}
layer.write_text(json.dumps(out,ensure_ascii=False,separators=(',',':'))+'\n',encoding='utf-8');shutil.copy2(layer,current)
rd=json.loads(current.read_text(encoding='utf-8')); source={f['properties']['poi_id']:f for f in original}
assert len({f['properties']['poi_id'] for f in rd['features']})==len(features)
assert all(f['geometry']==source[f['properties']['poi_id']]['geometry'] and all(f['properties'][k]==v for k,v in source[f['properties']['poi_id']]['properties'].items()) for f in rd['features'])
assert sha(layer)==sha(current)
with (base/'reports/poi-conflict-selection-v1.1.0.csv').open('w',encoding='utf-8-sig',newline='') as fp:
 w=csv.writer(fp);w.writerow(['poi_id','selected','poi_groups','selection_basis']);w.writerows(audit)
report={'version':'1.1.0','source_version':'1.0.0','source_sha256':sha(prev),'clean_sha256':sha(current),'before':len(original),'selected':len(features),'excluded':len(original)-len(features),'primary_groups':dict(primary),'all_groups_non_additive':dict(allgroups),'explicit_rules':groups,'additional_rules':{'SHOP':'any nonempty token except inactive','OFFICE':'any nonempty token except inactive','SPORT':'any nonempty token except inactive','inactive_tokens':sorted(inactive)},'excluded_tag_counts_non_additive':dict(excluded),'checks':{'all_retained_attributes_and_geometries_unchanged':True,'unique_poi_id':True,'current_layers_hash_equal':True},'limitations':['Functional relevance is not evidence or a score of conflict','Office includes administrative/public institutions, not only private businesses','No capacity, opening hours, noise, attendance or current operation verified','Multiple mapped nodes may refer to one establishment; no deduplication','Point-only source may omit establishments mapped as polygons','Primary group uses documented precedence; poi_groups records overlaps']}
(base/'reports/poi-conflict-selection-v1.1.0.json').write_text(json.dumps(report,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
summary='\n'.join(f'| {g} | {primary[g]} |' for g in groups)
section=f'''## Актуальная тематическая выборка 1.1.0 — 2026-12-11

По запросу пользователя оставлены функции, полезные для оценки потенциальной конфликтности территории: потоки посетителей, вечерняя активность, обслуживание/доставка, чувствительные социальные функции, отдых и транспорт. Это гипотезы для последующего анализа, не доказательства конфликтов и не баллы опасности.

Из {len(original)} точек версии 1.0.0 оставлено **{len(features)}**, исключено {len(original)-len(features)}. Полная выборка 1.0.0 сохранена в layers; исходный GeoPackage — в originals. Рабочий файл: [POI 1.1.0](current/{current.name}). Буфер и координаты/прежние атрибуты выбранных точек не изменены.

| Основная группа | Точек |
|---|---:|
{summary}

Добавлены poi_group (одна основная группа), poi_groups (все подходящие группы через `; `), selection_basis (точные исходные теги отбора). При пересечении групп приоритет идёт в порядке таблицы сверху вниз; например, клиника с коммерческим тегом остаётся в основной социальной группе. Сумма основной группы равна числу точек; дополнительные группы нельзя складывать как уникальные объекты.

Все действующие по тегам SHOP и OFFICE сохранены, кроме no/vacant/closed/disused/abandoned/none/fixme. Фактическая деятельность не подтверждена. OFFICE включает государственные учреждения; категория не утверждает коммерческий статус каждого объекта. SPORT используется как признак спортивной функции. Составные значения разобраны по `;`, например vending_machine;cafe сохранено как общепит. Не выбирались только по наличию имени.

Лавочки, урны waste_basket, камеры, люки, вазоны, банкоматы, автоматы, часы, таблички, мелкие технические объекты и арт-объекты без другой подходящей функции исключены. Площадки waste_disposal/recycling оставлены отдельно от урн. Медицинские/образовательные объекты обозначают чувствительные функции, а не источники нарушения. Рабочие места, вместимость, режим работы, реальный шум и посещаемость не известны. Полнота точечной выгрузки и дубли организаций не проверены; не считать число POI точным числом учреждений.

Точные воспроизводимые правила, исключённые теги и проверки: [JSON](reports/poi-conflict-selection-v1.1.0.json). Решение для каждой из исходных {len(original)} точек: [CSV](reports/poi-conflict-selection-v1.1.0.csv).

Ниже — метод пространственного отбора полной версии 1.0.0.

'''
p=base/'POI_NEXTGIS.md'; text=p.read_text(encoding='utf-8'); first,rest=text.split('\n',1); rest=rest.replace(f'(current/{old.name})',f'(layers/{prev.name})').replace('Рабочие файлы: [точки]', 'Полная архивная выборка: [точки]'); p.write_text(first+'\n\n'+section+rest,encoding='utf-8')
p=base/'CURRENT.md';t=p.read_text(encoding='utf-8').replace(old.name,current.name).replace(f'layers/{prev.name}',f'layers/{layer.name}')
t=t.replace(f'| [1.0.0](layers/{layer.name})',f'| [1.1.0](layers/{layer.name})')
t=t.replace('Точки внутри территории + 1 км; атрибуты источника сохранены',f'{len(features)} тематических POI для анализа конфликтности; группы и основания отбора; территория + 1 км')
t=t.replace(f'| {current.name} | {len(original)} | `{sha(prev)}` |',f'| {current.name} | {len(features)} | `{sha(current)}` |');p.write_text(t,encoding='utf-8')
def append(p,t):
 with p.open('a',encoding='utf-8') as fp:fp.write('\n'+t+'\n')
note=f'## 2026-12-11 — тематический отбор POI 1.1.0\n\nПо запросу пользователя из {len(original)} точек оставлено {len(features)} для анализа потенциальной конфликтности. Добавлены poi_group, poi_groups, selection_basis; координаты и прежние атрибуты сохранены. Полная версия 1.0.0 остаётся в layers; current содержит только 1.1.0. Группы не являются оценкой конфликта. Метод и аудит: POI_NEXTGIS.md, reports/poi-conflict-selection-v1.1.0.json/csv.'
for name in ('CATALOG.md','CHANGELOG.md'):append(base/name,note)
append(root/'AGENTS.md',f'- 2026-12-11: актуальные POI NextGIS 1.1.0 — {len(features)} тематически отобранных точек для оценки потенциальной конфликтности (общепит, ночная жизнь, размещение, коммерция/учреждения, социальные объекты, культура, спорт/досуг, транспорт/автосервис, сбор отходов). Полные 24981 точки 1.0.0 сохранены в layers. Добавлены poi_group, poi_groups, selection_basis; старые значения и геометрии сохранены. Правила и аудит POI_NEXTGIS.md и reports/poi-conflict-selection-v1.1.0.*. Не выдавать наличие функции за установленный конфликт; не суммировать пересекающиеся группы как уникальные POI.')
assert all(sha(p)==h for p,h in protected.items())
assert sha(old)==sha(prev)
old.unlink()
print(json.dumps({'selected':len(features),'excluded':len(original)-len(features),'primary_groups':dict(primary),'sha256':sha(current)},ensure_ascii=True))
