import json, hashlib, shutil, csv, collections, copy, xml.etree.ElementTree as ET
from pathlib import Path
root=Path(r'D:\WORK\CHATGPT КИГС'); base=root/'outputs/spb-geodata'; incoming=root/'inputs/ПОДЛОЖКА'
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
protected={p:sha(p) for d in ('originals','layers','current') for p in (base/d).rglob('*') if p.is_file()}
archive=base/'originals/ingest-0013'
assert not archive.exists()
files=sorted(p for p in incoming.iterdir() if p.is_file())
assert len(files)==10 and {p.suffix for p in files}=={'.qml','.geojson'}
archive.mkdir()
for p in files:
    shutil.copy2(p,archive/p.name)
    assert sha(p)==sha(archive/p.name)
results=[]
for source in sorted(archive.glob('*.geojson')):
    is_building=source.name.startswith('buildings')
    theme='buildings' if is_building else source.stem.replace('_','-')
    stem=f'basemap-{theme}__spb__v1.0.0'
    layer=base/'layers'/f'{stem}.geojson'; current=base/'current'/f'{stem}__clean.geojson'
    assert not layer.exists() and not current.exists()
    d=json.loads(source.read_text(encoding='utf-8-sig')); fs=d['features']
    fields=list(dict.fromkeys(k for f in fs for k in f['properties']))
    clean={k:v for k,v in d.items() if k not in ('features','name')}; clean['name']=stem
    clean['features']=[{'type':'Feature','properties':{'BUILDING':f['properties']['BUILDING']} if is_building else {},'geometry':f['geometry']} for f in fs]
    layer.write_text(json.dumps(clean,ensure_ascii=False,separators=(',',':'))+'\n',encoding='utf-8'); shutil.copy2(layer,current)
    rd=json.loads(current.read_text(encoding='utf-8'))
    assert len(rd['features'])==len(fs) and rd.get('crs')==d.get('crs')
    assert all(a['geometry']==b['geometry'] and b['properties']==({'BUILDING':a['properties']['BUILDING']} if is_building else {}) for a,b in zip(fs,rd['features']))
    assert sha(layer)==sha(current)
    # Keep visual rendering, omit form configuration and labels based on deleted attributes.
    oldstyle=ET.parse(source.with_suffix('.qml')).getroot()
    attrs=dict(oldstyle.attrib); attrs.update({'labelsEnabled':'0','styleCategories':'Symbology|Rendering|Labeling'})
    style=ET.Element('qgis',attrs)
    for tag in ('renderer-v2','blendMode','featureBlendMode','layerOpacity','layerGeometryType'):
        element=oldstyle.find(tag)
        if element is not None: style.append(copy.deepcopy(element))
    style_path=layer.with_suffix('.qml'); current_style=current.with_suffix('.qml')
    ET.ElementTree(style).write(style_path,encoding='utf-8',xml_declaration=True); shutil.copy2(style_path,current_style)
    assert ET.tostring(ET.parse(current_style).getroot().find('renderer-v2'))==ET.tostring(oldstyle.find('renderer-v2'))
    mapping=base/'reports'/f'basemap-{theme}-source-map-v1.0.0.csv'
    with mapping.open('w',encoding='utf-8-sig',newline='') as fp:
        w=csv.writer(fp); w.writerow(['clean_feature_index_1based','source_feature_index_1based','source_fid','source_osm_type','source_osm_id']); w.writerows((i,i,f['properties'].get('fid'),f['properties'].get('OSM_TYPE'),f['properties'].get('OSM_ID')) for i,f in enumerate(fs,1))
    categories=None
    if is_building:
        rules={'Больница':{'hospital','clinic','doctors','policlinic','polyclinic'},'Образование':{'school','university','university;yes','kindergarten','kindergarten;yes'},'Гаражи':{'garage','garages'}}
        categories=dict(collections.Counter(next((name for name,values in rules.items() if f['properties']['BUILDING'] in values),'Здания') for f in fs))
    results.append({'theme':theme,'source':source.name,'source_sha256':sha(source),'source_bytes':source.stat().st_size,'count':len(fs),'geometry_types':dict(collections.Counter((f['geometry'] or {}).get('type','null') for f in fs)),'source_fields':fields,'kept_fields':['BUILDING'] if is_building else [],'removed_fields':[k for k in fields if not(is_building and k=='BUILDING')],'removed_feature_keys':sorted({k for f in fs for k in f if k not in ('type','properties','geometry')}),'current':current.name,'layer':layer.name,'clean_sha256':sha(current),'clean_bytes':current.stat().st_size,'style_sha256':sha(current_style),'categories':categories,'geometry_crs_order_and_kept_values_unchanged':True,'renderer_xml_unchanged':True})
report={'ingest':'0013','date':'2026-12-11','purpose':'Visualization basemap only; attribute removal explicitly requested','geometry_simplification':False,'coordinate_rounding':False,'source_files':{p.name:sha(p) for p in archive.iterdir()},'layers':results,'not_checked':['OGC/GEOS geometry validity','completeness and source date','QGIS rendered appearance'],'labels':'Disabled: original labels use deleted address/name fields'}
(base/'reports/basemap-v1.0.0.json').write_text(json.dumps(report,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
rows='\n'.join(f"| {r['theme']} | {r['count']} | {', '.join(r['kept_fields']) or 'Нет'} | {r['source_bytes']/1e6:.2f} | {r['clean_bytes']/1e6:.2f} |" for r in results)
schema='\n\n'.join(f"### {r['theme']}\n\nСохранены: {', '.join(r['kept_fields']) or 'нет'}. Удалены по прямому запросу пользователя: {', '.join(r['removed_fields'])}. Связь со строками и исходными идентификаторами: reports/basemap-{r['theme']}-source-map-v1.0.0.csv.\n\nРабочий файл: [GeoJSON](current/{r['current']}); рядом одноимённый QML. Геометрии: {r['geometry_types']}." for r in results)
doc=f'''# Облегчённая подложка — 1.0.0

Поступление 0013 от 2026-12-11: пять GeoJSON и пять QML из inputs/ПОДЛОЖКА. Исходники побайтово сохранены в originals/ingest-0013. Источник, лицензия и дата актуальности не установлены; дата поступления не является датой данных.

По прямому запросу пользователя все атрибуты удалены, кроме BUILDING у зданий. Это отдельная подложка для отображения, а не замена аналитических buildings-enriched, улиц или других слоёв. Исходные BUILDING сохранены без перекодирования, чтобы работали фильтры QGIS со скриншота. Все координаты, геометрии, порядок объектов и CRS84 сохранены точно. Геометрия не упрощалась, координаты не округлялись. GeoJSON записан без отступов и лишних пробелов.

| Слой | Объектов | Поля | Исходник, МБ | Рабочий, МБ |
|---|---:|---|---:|---:|
{rows}

Суммарно GeoJSON: {sum(r['source_bytes'] for r in results)/1e6:.2f} → {sum(r['clean_bytes'] for r in results)/1e6:.2f} МБ. Архивы сохраняются отдельно и поэтому не уменьшаются.

## Стили QGIS

Рядом с каждым рабочим GeoJSON размещён QML с тем же базовым именем. Renderer (правила, символы, цвета и масштабные выражения) сохранён по XML. Для зданий категории: {next(r['categories'] for r in results if r['theme']=='buildings')}. Подписи отключены, поскольку использовали удалённые NAME и A_HSNMBR. Настройки форм и удалённых полей исключены. Оригинальные QML сохранены в архиве. Если QGIS не подхватил стиль автоматически, загрузите соответствующий QML через свойства слоя. Внешний вид в QGIS здесь не проверялся.

## Схема и соответствия

Поля стабильных ID убраны из рабочей подложки по прямому указанию пользователя; происхождение объектов сохраняется во внешних CSV по порядку строк. Не применять эту схему к аналитическим слоям и не перезаписывать ручные решения зданий.

{schema}

## Проверки

Проверены SHA-256 всех исходников и копий, повторное чтение всех GeoJSON/QML, количество объектов, точное равенство исходных геометрий/CRS/порядка и BUILDING, пустота остальных атрибутов и совпадение renderer XML. Топология, геометрическая валидность и достоверность категорий не проверялись. Полная исходная и рабочая схемы, размеры, хеши — [отчёт](reports/basemap-v1.0.0.json).
'''
(base/'BASEMAP.md').write_text(doc,encoding='utf-8')
def append(p,t):
    with p.open('a',encoding='utf-8') as fp:fp.write('\n'+t+'\n')
p=base/'CURRENT.md'; t=p.read_text(encoding='utf-8').replace('каждого из девяти слоёв','каждого из четырнадцати слоёв')
newrows=''.join(f"| basemap-{r['theme']} | [{r['current']}](current/{r['current']}) | [1.0.0](layers/{r['layer']}) | Подложка; {r['count']} объектов; {'только BUILDING' if r['kept_fields'] else 'без атрибутов'}; рядом QML, BASEMAP.md |\n" for r in results)
t=t.replace('|---|---|---|---|\n','|---|---|---|---|\n'+newrows,1)
t=t.replace('|---|---:|---|\n','|---|---:|---|\n'+''.join(f"| {r['current']} | {r['count']} | `{r['clean_sha256']}` |\n" for r in results),1)
p.write_text(t,encoding='utf-8')
append(base/'CATALOG.md','## Поступление 0013 — облегчённая подложка, 2026-12-11\n\nПять GeoJSON и пять QML сохранены в originals/ingest-0013. Пять отдельных слоёв basemap-* версии 1.0.0 добавлены в current/layers. У зданий только BUILDING, у остальных properties пустые; координаты не менялись. Подробные схемы, соответствия и размеры: [BASEMAP.md](BASEMAP.md), хеши каждого исходника и версии: reports/basemap-v1.0.0.json. Рабочие QML сохраняют renderer, подписи отключены из-за удаления атрибутов. Аналитические слои не затронуты.')
append(base/'CHANGELOG.md','## 2026-12-11 — подложка 1.0.0, ingest-0013\n\nПо запросу пользователя созданы пять компактных GeoJSON: все поля убраны, кроме BUILDING у зданий. Геометрии/CRS/порядок сохранены. Стили перенесены с сохранением renderer, подписи отключены. Исходные 10 файлов архивированы и проверены перед удалением входящих копий. Описание BASEMAP.md.')
append(base/'README.md','Облегчённая подложка (пять слоёв basemap-* и QML): [BASEMAP.md](BASEMAP.md). Только для отображения; аналитические слои остаются отдельными.')
append(root/'AGENTS.md','- 2026-12-11: подложка ingest-0013 — пять basemap-* 1.0.0 в current/layers и одноимённые QML. По прямому запросу все поля удалены, кроме исходного BUILDING у зданий. Это исключение из правила сохранения ID в рабочем слое: соответствия во внешних CSV по порядку, все 10 исходников в originals/ingest-0013. Геометрии/CRS сохранены точно, GeoJSON компактный. Стили renderer сохранены, подписи отключены из-за удаления NAME/A_HSNMBR. BASEMAP.md. Не заменять этой подложкой аналитические здания и улицы.')
# Keep the user's explicitly named local-only project outside future commits.
ignore=root/'.gitignore'; text=ignore.read_text(encoding='utf-8')
entry='/мой проект - не пихай в гит/'
if entry not in text:append(ignore,entry)
assert all(sha(p)==h for p,h in protected.items())
assert all(sha(p)==sha(archive/p.name) for p in files)
for p in files:p.unlink()
if not any(incoming.iterdir()):incoming.rmdir()
print(json.dumps({'layers':[{k:r[k] for k in ('theme','count','source_bytes','clean_bytes','categories')} for r in results],'total_before':sum(r['source_bytes'] for r in results),'total_after':sum(r['clean_bytes'] for r in results),'protected_files_unchanged':len(protected)},ensure_ascii=True))
