import json, hashlib
from pathlib import Path
root=Path(__file__).resolve().parents[1]; base=root/'outputs/spb-geodata'
source=base/'layers/buildings-enriched__spb-center__v3.0.1.geojson'; current=base/'current/buildings-enriched__spb-center.geojson'
sha=lambda p: hashlib.sha256(p.read_bytes()).hexdigest()
assert sha(source)==sha(current)=='ab9f83f77fb9d76372599ba77ed2ec88c04e9f5f49c1babfd08d1f4fd57a7b12'
data=json.loads(source.read_bytes()); original=json.loads(source.read_bytes())
targets=[f for f in data['features'] if f['properties']['building_id']=='bldg-006051']; assert len(targets)==1
props=targets[0]['properties']; before={k:props[k] for k in ['construction_year_estimate','construction_period']}
props['construction_year_estimate']=1933; props['construction_period']='1926-1950'
entry={'date':'2026-12-01','building_id':'bldg-006051','source':'explicit user correction','before':before,'after':{'construction_year_estimate':1933,'construction_period':'1926-1950'},'version':'3.0.2'}
overrides_path=base/'manual_overrides.json'
overrides=json.loads(overrides_path.read_bytes()) if overrides_path.exists() else []
overrides.append(entry)
data['name']='buildings-enriched__spb-center__v3.0.2'
data['merge_metadata']['manual_overrides_file']='manual_overrides.json'
data['merge_metadata']['manual_year_corrections']=[{'building_id':'bldg-006051','year':1933,'period':'1926-1950','source':'user'}]
changes=[]
for a,b in zip(original['features'],data['features']):
    assert a['geometry']==b['geometry']
    for k,v in a['properties'].items():
        if v!=b['properties'][k]: changes.append((b['properties']['building_id'],k))
assert changes==[('bldg-006051','construction_year_estimate'),('bldg-006051','construction_period')]
payload=('{'+'\n"type":"FeatureCollection",\n"name":'+json.dumps(data['name'])+',\n"crs":'+json.dumps(data['crs'])+',\n"merge_metadata":'+json.dumps(data['merge_metadata'],ensure_ascii=False,separators=(',',':'))+',\n"features":[\n'+',\n'.join(json.dumps(f,ensure_ascii=False,separators=(',',':'),allow_nan=False) for f in data['features'])+'\n]\n}\n').encode('utf-8')
version=base/'layers/buildings-enriched__spb-center__v3.0.2.geojson'
with version.open('xb') as f:f.write(payload)
assert len(json.loads(version.read_bytes())['features'])==6297
current.write_bytes(payload); assert sha(current)==sha(version)
assert sha(source)=='ab9f83f77fb9d76372599ba77ed2ec88c04e9f5f49c1babfd08d1f4fd57a7b12'
overrides_path.write_text(json.dumps(overrides,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
report={**entry,'sha256':sha(current),'feature_count':6297,'only_target_year_and_period_changed':True,'geometries_unchanged':True,'source_version_unchanged':True}
(base/'reports/buildings-enriched-v3.0.2.json').write_text(json.dumps(report,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
for filename in ['CURRENT.md','CATALOG.md']:
    p=base/filename; lines=p.read_text(encoding='utf-8-sig').splitlines()
    for i,line in enumerate(lines):
        if line.startswith('| buildings-enriched-spb-center |'):
            lines[i]=line.replace('[3.0.1](layers/buildings-enriched__spb-center__v3.0.1.geojson)','[3.0.2](layers/buildings-enriched__spb-center__v3.0.2.geojson)').replace('| 3.0.1 |','| 3.0.2 |')
        if filename=='CURRENT.md' and line.startswith('SHA-256 актуальных объединённых зданий'):
            lines[i]=f'SHA-256 актуальных объединённых зданий 3.0.2 (current и layers): `{sha(current)}`. Геометрии и прежние версии сохранены; ручная правка bldg-006051: год 1933, период 1926-1950.'
    s='\n'.join(lines)+'\n'
    if filename=='CATALOG.md': s+='\n## Ручная правка года — buildings-enriched 3.0.2\n\nПо прямому указанию пользователя у bldg-006051 construction_year_estimate изменён с 1883 на 1933; construction_period с 1876-1900 на 1926-1950. Другие атрибуты и все геометрии не менялись. Правка записана в manual_overrides.json и reports/buildings-enriched-v3.0.2.json; учитывать её при будущих пересборках.\n'
    p.write_text(s,encoding='utf-8')
p=base/'BUILDINGS_ENRICHED.md'; s=p.read_text(encoding='utf-8-sig').replace('Актуальная версия **3.0.1**','Актуальная версия **3.0.2**'); s=s.replace('## Этажность в актуальной версии 3.0.1','''## Ручные уточнения версии 3.0.2

Пользователь уточнил год для bldg-006051: 1933 вместо 1883; период обновлён на 1926-1950. Другие поля и геометрии не менялись. Правка сохранена в manual_overrides.json и имеет приоритет над автоматической оценкой при пересборке слоя. Версия 3.0.1 неизменна в layers.

## Этажность, сохранённая из версии 3.0.1''',1); p.write_text(s,encoding='utf-8')
p=base/'CHANGELOG.md'; s=p.read_text(encoding='utf-8-sig').replace('# История данных','''# История данных

## 2026-12-01 — buildings-enriched 3.0.2: ручное уточнение года

- По указанию пользователя bldg-006051: год 1883 → 1933, период 1876-1900 → 1926-1950.
- Изменены только эти два атрибута одного объекта; все геометрии и прочие значения сохранены. Версия 3.0.1 не изменена, новая 3.0.2 сохранена в layers и current.
- manual_overrides.json сохраняет указание пользователя для последующих пересборок.

''',1); p.write_text(s,encoding='utf-8')
p=root/'AGENTS.md'; s=p.read_text(encoding='utf-8-sig').replace('компактная версия 3.0.1 с 15 полями','компактная версия 3.0.2 с 15 полями'); s+='\n- Ручные уточнения пользователя хранить в outputs/spb-geodata/manual_overrides.json и применять поверх автоматического объединения. bldg-006051: год 1933 и период 1926-1950 по прямому указанию пользователя; не возвращать автоматический 1883 при обновлениях. Актуальная версия после этой правки — 3.0.2.\n'; p.write_text(s,encoding='utf-8')
print(json.dumps(report,ensure_ascii=True,indent=2))
