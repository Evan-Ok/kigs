import json, hashlib, shutil, csv, collections, math
from pathlib import Path
from osgeo import ogr
from shapely.geometry import shape, mapping, Point
from shapely.ops import transform, unary_union
from shapely import make_valid
from pyproj import Transformer
ogr.UseExceptions()

root=Path(r'D:\WORK\CHATGPT КИГС'); base=root/'outputs/spb-geodata'; src=root/'inputs/poi-point.gpkg'
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
protected={p:sha(p) for d in ('originals','layers','current') for p in (base/d).rglob('*') if p.is_file()}
boundary_path=base/'current/analysis-boundary__spb-center__v1.0.0__clean.geojson'
boundary=json.loads(boundary_path.read_text(encoding='utf-8-sig'))
forward=Transformer.from_crs(4326,32636,always_xy=True).transform
back=Transformer.from_crs(32636,4326,always_xy=True).transform
original=unary_union([transform(forward,shape(f['geometry'])) for f in boundary['features']])
valid_before=original.is_valid
area=original if valid_before else make_valid(original)
assert not area.is_empty and area.geom_type in ('Polygon','MultiPolygon')
buffer=area.buffer(1000,quad_segs=256)
assert buffer.is_valid and buffer.covers(area)
ds=ogr.Open(str(src),0); assert ds is not None
ly=ds.GetLayerByName('poi-point'); assert ly is not None
assert ly.GetSpatialRef().GetAuthorityCode(None)=='4326'
fields=[ly.GetLayerDefn().GetFieldDefn(i).GetName() for i in range(ly.GetLayerDefn().GetFieldCount())]
features=[]; links=[]; inside=0; invalid=0; count=0; maxdist=0; ids=[]
for f in ly:
    count+=1; g=f.GetGeometryRef()
    if g is None or g.IsEmpty(): invalid+=1; continue
    assert ogr.GT_Flatten(g.GetGeometryType())==ogr.wkbPoint
    x,y=g.GetX(),g.GetY(); assert math.isfinite(x) and math.isfinite(y)
    pt=Point(*forward(x,y))
    if not buffer.covers(pt): continue
    fid=f.GetFID(); pid=f'poi-{fid}'; props={'poi_id':pid,**{k:f.GetField(k) for k in fields}}
    features.append({'type':'Feature','properties':props,'geometry':{'type':'Point','coordinates':[x,y]}})
    ids.append(pid); links.append((pid,fid,props.get('OSM_TYPE'),props.get('OSM_ID')))
    inside+=int(area.covers(pt)); maxdist=max(maxdist,area.distance(pt))
assert len(set(ids))==len(ids) and maxdist<=1000.000001
ds=None; ly=None; f=None; g=None
archive=base/'originals/ingest-0014'/src.name
assert not archive.parent.exists()
source_hash=sha(src); archive.parent.mkdir(); shutil.copy2(src,archive); assert sha(archive)==source_hash
crs={'type':'name','properties':{'name':'urn:ogc:def:crs:OGC:1.3:CRS84'}}
products=[('poi-nextgis__spb-center-plus-1km__v1.0.0',features),('analysis-buffer-1km__spb-center__v1.0.0',[{'type':'Feature','properties':{'buffer_m':1000},'geometry':mapping(transform(back,buffer))}])]
outputs=[]
for stem,items in products:
    layer=base/'layers'/f'{stem}.geojson'; current=base/'current'/f'{stem}__clean.geojson'
    assert not layer.exists() and not current.exists()
    d={'type':'FeatureCollection','name':stem,'crs':crs,'features':items}
    layer.write_text(json.dumps(d,ensure_ascii=False,separators=(',',':'))+'\n',encoding='utf-8'); shutil.copy2(layer,current)
    rd=json.loads(current.read_text(encoding='utf-8')); assert rd==json.loads(json.dumps(d)) and sha(layer)==sha(current)
    outputs.append({'current':current.name,'layer':layer.name,'count':len(items),'sha256':sha(current)})
with (base/'reports/poi-nextgis-source-map-v1.0.0.csv').open('w',encoding='utf-8-sig',newline='') as fp:
    w=csv.writer(fp); w.writerow(['poi_id','source_fid','OSM_TYPE','OSM_ID']); w.writerows(links)
profile={k:{'null_count':sum(f['properties'][k] is None for f in features),'types':dict(collections.Counter(type(f['properties'][k]).__name__ for f in features))} for k in fields}
report={'ingest':'0014','source':src.name,'source_sha256':source_hash,'source_count':count,'selected_count':len(features),'inside_original_boundary':inside,'in_outer_1km_band':len(features)-inside,'excluded_count':count-len(features),'null_or_empty_geometry_count':invalid,'max_selected_distance_m':maxdist,'boundary_sha256':sha(boundary_path),'boundary_valid_in_metric_crs':valid_before,'temporary_make_valid':not valid_before,'buffer_m':1000,'metric_crs':'EPSG:32636','output_crs':'CRS84','buffer_quad_segs':256,'buffer_arc_max_sagitta_m':1000*(1-math.cos(math.pi/1024)),'predicate':'buffer.covers(point), boundary included','source_fields':fields,'selected_field_profile':profile,'removed_fields':[],'added_fields':['poi_id'],'source_fid_map':'poi-nextgis-source-map-v1.0.0.csv','outputs':outputs,'checks':{'all_selected_source_coordinates_and_attributes_preserved':True,'unique_poi_id':True,'max_distance_within_1000m':True,'json_reread_and_hash_equality':True},'limitations':['Source date and completeness not independently verified','Euclidean projected buffer, not walking distance','Arc approximation below 0.005 m; projection scale distortion not independently quantified']}
(base/'reports/poi-nextgis-v1.0.0.json').write_text(json.dumps(report,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
doc=f'''# Точки интереса NextGIS — территория + 1 км

Поступление 0014 от 2026-12-11. Источник poi-point.gpkg, слой poi-point, EPSG:4326; NextGIS — по сообщению пользователя, дата выгрузки/актуальности и полнота неизвестны. Исходник сохранён в originals/ingest-0014/poi-point.gpkg, SHA-256 `{source_hash}`.

Из {count} точек оставлено **{len(features)}**: внутри исходной территории {inside}, во внешней полосе до 1 км {len(features)-inside}. Исключено {count-len(features)}. Пустых/отсутствующих геометрий в источнике {invalid}.

Рабочие файлы: [точки](current/{outputs[0]['current']}) и [буфер 1 км](current/{outputs[1]['current']}). Предыдущие аналитические слои не изменялись.

## Метод

Граница analysis-boundary 1.0.0 переведена во временную метрическую копию EPSG:32636 (UTM 36N). Валидность исходной границы в метрической проекции: {valid_before}; временный make_valid: {not valid_before}. Исходный файл границы неизменен. Построен положительный буфер 1000 м, включая исходную территорию. Это расстояние по плоскости проекции, не пешая доступность и не только внешнее кольцо.

Отбор buffer.covers(point): точки на границе включаются. Круговые дуги аппроксимированы 256 сегментами на четверть окружности; максимальная стрела дуги менее 0,005 м (не учитывает искажения проекции). Буфер сохранён отдельным полигональным слоем в CRS84. Координаты выбранных точек точно сохранены из GeoPackage без округления и обратного преобразования. Максимальное измеренное расстояние выбранной точки до территории: {maxdist:.6f} м.

## Поля и связи

Сохранены все содержательные исходные поля без переименования и изменения значений: {', '.join(fields)}. NAME/NAME_EN/NAME_RU — названия; MAN_MADE, LEISURE, AMENITY, OFFICE, SHOP, TOURISM, SPORT — категории; OSM_TYPE и OSM_ID — происхождение. null не заменяется пустой строкой или нулём. Профиль заполненности — в отчёте. Предыдущее удаление атрибутов подложки на эти аналитические POI не распространяется.

Добавлен poi_id = poi-<исходный FID>. Уникальный исходный FID не потерян: таблица [соответствий](reports/poi-nextgis-source-map-v1.0.0.csv). При обновлении другой выгрузкой не считать новый FID прежним объектом автоматически — сопоставлять по OSM_TYPE/OSM_ID и геометрии. У буфера единственное поле buffer_m=1000.

## Проверки

Проверены чтение GeoPackage/GeoJSON, CRS, тип Point и конечность координат непустых объектов, уникальность poi_id, покрытие буфером, расстояние не более 1000 м, точное сохранение координат/атрибутов, контрольные суммы архивной копии и current/layers. Свойства выбранных POI не проверены по независимым источникам. [Полный отчёт](reports/poi-nextgis-v1.0.0.json).
'''
(base/'POI_NEXTGIS.md').write_text(doc,encoding='utf-8')
def append(p,t):
    with p.open('a',encoding='utf-8') as fp:fp.write('\n'+t+'\n')
p=base/'CURRENT.md'; t=p.read_text(encoding='utf-8').replace('каждого из четырнадцати слоёв','каждого из шестнадцати слоёв')
rows=''.join(f"| {'poi-nextgis' if i==0 else 'analysis-buffer-1km'} | [{o['current']}](current/{o['current']}) | [1.0.0](layers/{o['layer']}) | {'Точки внутри территории + 1 км; атрибуты источника сохранены' if i==0 else 'Положительный метрический буфер 1000 м; не пешая доступность'}; POI_NEXTGIS.md |\n" for i,o in enumerate(outputs))
t=t.replace('|---|---|---|---|\n','|---|---|---|---|\n'+rows,1).replace('|---|---:|---|\n','|---|---:|---|\n'+''.join(f"| {o['current']} | {o['count']} | `{o['sha256']}` |\n" for o in outputs),1); p.write_text(t,encoding='utf-8')
note=f'## 2026-12-11 — точки интереса NextGIS, ingest-0014\n\nАрхивирован poi-point.gpkg ({count} точек), SHA-256 `{source_hash}`. Отбор по положительному буферу 1000 м от analysis-boundary в EPSG:32636: {len(features)} точек, внутри границы {inside}, во внешней полосе {len(features)-inside}. Созданы POI и буфер 1.0.0 в current/layers; координаты точек и атрибуты сохранены, добавлен poi_id. Источник и метод: [POI_NEXTGIS.md](POI_NEXTGIS.md). Входящий файл убран после проверки хеша.'
for name in ('CATALOG.md','CHANGELOG.md'):append(base/name,note)
append(base/'README.md','Точки интереса NextGIS в границе исследования с внешним буфером 1 км: [POI_NEXTGIS.md](POI_NEXTGIS.md). Точки и буфер находятся в корне current/.')
append(root/'AGENTS.md',f'- 2026-12-11: ingest-0014 poi-point.gpkg (NextGIS по сообщению пользователя). POI 1.0.0: {len(features)} из {count} точек в положительном буфере 1000 м от границы исследования (EPSG:32636; covers включает границу). Сохранены координаты и все атрибуты, добавлен poi_id по FID с внешней таблицей; при обновлении сопоставлять OSM_TYPE/OSM_ID, не полагаться на стабильность нового FID. Точки poi-nextgis__spb-center-plus-1km и analysis-buffer-1km в current/layers. Это не пешая доступность. POI_NEXTGIS.md; исходник originals/ingest-0014, inputs очищен после сверки SHA-256.')
assert all(sha(p)==h for p,h in protected.items())
assert sha(src)==sha(archive)==source_hash
src.unlink()
print(json.dumps({'source':count,'selected':len(features),'inside_boundary':inside,'outer_band':len(features)-inside,'max_distance_m':maxdist,'boundary_valid':valid_before,'outputs':outputs},ensure_ascii=True))
