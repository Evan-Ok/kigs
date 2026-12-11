import json,hashlib,shutil,collections
from pathlib import Path
root=Path(r'D:\WORK\CHATGPT КИГС');base=root/'outputs/spb-geodata';src=root/'inputs/opening_hours.geojson';sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
old={p:sha(p) for d in ('originals','layers','current') for p in (base/d).rglob('*') if p.is_file()}
archive=base/'originals/ingest-0015'/src.name;assert not archive.parent.exists();archive.parent.mkdir();shutil.copy2(src,archive);assert sha(src)==sha(archive)
d=json.loads(src.read_text(encoding='utf-8-sig'));keys=['full_id','opening_hours','amenity','shop','tourism','leisure','office'];fs=d['features'];assert len(fs)==13873 and len({f['properties']['full_id'] for f in fs})==len(fs)
clean={k:v for k,v in d.items() if k!='features'};stem='opening-hours__spb__v1.0.0';clean['name']=stem;clean['features']=[{**f,'properties':{k:f['properties'].get(k) for k in keys}} for f in fs]
layer=base/'layers'/f'{stem}.geojson';current=base/'current'/f'{stem}__clean.geojson';assert not layer.exists() and not current.exists();layer.write_text(json.dumps(clean,ensure_ascii=False,separators=(',',':'))+'\n',encoding='utf-8');shutil.copy2(layer,current)
r=json.loads(current.read_text(encoding='utf-8'));assert len(r['features'])==len(fs) and all(a['geometry']==b['geometry'] and all(a['properties'].get(k)==b['properties'][k] for k in keys) for a,b in zip(fs,r['features']));assert sha(layer)==sha(current)
report={'source_sha256':sha(src),'current_sha256':sha(current),'features':len(fs),'source_fields':list(fs[0]['properties']),'kept_fields':keys,'dropped_fields':[k for k in fs[0]['properties'] if k not in keys],'opening_hours_non_null':sum(f['properties']['opening_hours'] is not None for f in fs),'geometry_types':dict(collections.Counter((f['geometry'] or {}).get('type','null') for f in fs))}
(base/'reports/opening-hours-v1.0.0.json').write_text(json.dumps(report,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
doc=f'''# Часы работы — отдельный слой 1.0.0

Поступление 0015 от 2026-12-11. Рабочий файл: [opening-hours](current/{current.name}). Полный исходник: originals/ingest-0015/opening_hours.geojson. {len(fs)} точек, CRS84. Из 597 исходных полей сохранены full_id, opening_hours, amenity, shop, tourism, leisure, office. Значения и координаты не изменены; полный набор атрибутов доступен в исходнике. full_id уникален.

Слой не привязан к POI и зданиям. Для оценки окружения дома впоследствии следует определить радиус/метрику расстояния и относительный показатель, например долю работающих ночью среди точек с определимым режимом работы в этом радиусе. Для выходных использовать отдельный показатель. Пустые и сложные/неоднозначные записи часов не приравнивать к закрытым заведениям. Часы не нормализованы и признаки ночной/выходной работы пока не вычислены. Наличие OSM-тега не подтверждает текущий режим работы или что это заведение.

SHA-256 исходника `{sha(src)}`; рабочей версии `{sha(current)}`. Схема и проверка: [JSON](reports/opening-hours-v1.0.0.json).
''';(base/'OPENING_HOURS.md').write_text(doc,encoding='utf-8')
def append(p,t):
 with p.open('a',encoding='utf-8') as fp:fp.write('\n'+t+'\n')
p=base/'CURRENT.md';t=p.read_text(encoding='utf-8').replace('каждого из шестнадцати слоёв','каждого из семнадцати слоёв');t=t.replace('|---|---|---|---|\n',f'|---|---|---|---|\n| opening-hours | [{current.name}](current/{current.name}) | [1.0.0](layers/{layer.name}) | Отдельный слой часов работы; без привязки к POI/домам; OPENING_HOURS.md |\n',1).replace('|---|---:|---|\n',f'|---|---:|---|\n| {current.name} | {len(fs)} | `{sha(current)}` |\n',1);p.write_text(t,encoding='utf-8')
note=f'## 2026-12-11 — часы работы, ingest-0015\n\nПринят opening_hours.geojson: {len(fs)} точек; отдельный слой 1.0.0 в current/layers. Семь рабочих полей, исходные координаты и значения сохранены. Связь с POI и зданиями не выполнялась. Метод будущей оценки окружения и ограничения: OPENING_HOURS.md.'
for n in ('CATALOG.md','CHANGELOG.md'):append(base/n,note)
append(base/'README.md','Отдельный слой часов работы: [OPENING_HOURS.md](OPENING_HOURS.md).')
append(root/'AGENTS.md','- 2026-12-11: opening_hours.geojson принят как ingest-0015, отдельный opening-hours 1.0.0. 13873 точек; в current семь полей full_id, opening_hours, amenity, shop, tourism, leisure, office; полный исходник в originals. Не привязывать к POI/заведениям. Будущая задача — относительные показатели ночной и выходной активности вокруг каждого дома с явным радиусом, знаменателем и обработкой неизвестных часов. OPENING_HOURS.md.')
assert all(sha(p)==h for p,h in old.items()) and sha(src)==sha(archive);src.unlink();print(json.dumps({'features':len(fs),'source_bytes':archive.stat().st_size,'current_bytes':current.stat().st_size,'hours_non_null':report['opening_hours_non_null']}))
