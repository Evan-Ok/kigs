# Актуальный рабочий набор

Обновлено 2026-12-20. В `current/` и `layers/` по одной актуальной версии 25 слоёв и 10 стилей. [Прежние версии](ARCHIVE.md) хранятся в истории Git, исходники — в `originals/`. Пометка `__clean` означает компактную схему. Ограничения данных указаны в таблице.

| Слой | Рабочий файл | Версия в layers | Ограничения |
|---|---|---|---|
| map-frames | [map-frames__spb-center__v1.0.0__clean.geojson](current/map-frames__spb-center__v1.0.0__clean.geojson) | [1.0.0](layers/map-frames__spb-center__v1.0.0.geojson) | Охваты двух макетов, 8 × 8 и 12 × 12 км. Использовать геометрию четырёх углов. [Источники и проверка](CATALOG.md#map-frames-spb-center) |
| courtyard-services | [GeoJSON](current/анализ%20дворов/courtyard-services__spb-center__v1.0.0__clean.geojson) · [QML](current/анализ%20дворов/courtyard-services__spb-center__v1.0.0__clean.qml) | [1.0.0](layers/courtyard-services__spb-center__v1.0.0.geojson) · [QML](layers/courtyard-services__spb-center__v1.0.0.qml) | Предварительная оценка S по 1 945 дворам. У 527 есть привязанные точки, у 491 из них основание только геометрическое по фасаду. [Методика и стиль](current/анализ%20дворов/SERVICES.md) |
| courtyard-morphology | [GeoJSON](current/анализ%20дворов/courtyard-morphology__spb-center__v1.1.0__clean.geojson) · [QML](current/анализ%20дворов/courtyard-morphology__spb-center__v1.1.0__clean.qml) | [1.1.0](layers/courtyard-morphology__spb-center__v1.1.0.geojson) · [QML](layers/courtyard-morphology__spb-center__v1.1.0.qml) | 1 945 жилых исторических дворов, 216,27 га. [Уточнённые контуры](reports/courtyard-areas__spb-center__v2.1.0__living-audit.geojson). Проходимость 60 %, пропорции 40 %. Неизвестный режим допускает проход. [Методика и стиль](current/анализ%20дворов/README.md) |
| street-population | [GeoJSON](current/анализ%20улиц/street-population__spb-center__v1.0.0__clean.geojson) · [QML](current/анализ%20улиц/street-population__spb-center__v1.0.0__clean.qml) | [1.0.0](layers/street-population__spb-center__v1.0.0.geojson) · [QML](layers/street-population__spb-center__v1.0.0.qml) | 166 названий, 233 полосы. Поправка ±20 %. Для 3 из 2 007 участков взято среднее по улице. [Методика](current/анализ%20улиц/POPULATION.md) |
| street-services | [GeoJSON](current/анализ%20улиц/street-services__spb-center__v1.0.0__clean.geojson) · [QML](current/анализ%20улиц/street-services__spb-center__v1.0.0__clean.qml) | [1.0.0](layers/street-services__spb-center__v1.0.0.geojson) · [QML](layers/street-services__spb-center__v1.0.0.qml) | 233 полосы, 166 названий. Все 2 007 участков оценены. На 137 участках ночной вклад принят за ноль из-за отсутствия распознанных графиков. [Методика и стиль](current/анализ%20улиц/SERVICES.md) |
| street-morphology | [GeoJSON](current/анализ%20улиц/street-morphology__spb-center__v1.0.0__clean.geojson) · [QML](current/анализ%20улиц/street-morphology__spb-center__v1.0.0__clean.qml) | [1.0.0](layers/street-morphology__spb-center__v1.0.0.geojson) · [QML](layers/street-morphology__spb-center__v1.0.0.qml) | 233 группы ширины, 166 названий. Цвет по среднему М улицы. 55 оценок ширины требуют проверки. [Описание](current/анализ%20улиц/README.md) |
| residential-sections | [residential-sections__spb-center__v1.5.1__clean.geojson](current/residential-sections__spb-center__v1.5.1__clean.geojson) | [1.5.1](layers/residential-sections__spb-center__v1.5.1.geojson) | 2 007 участков с шириной, 441 с отметкой `review`, 137 без расписаний. [Реестр показателей](INDICATORS.md) · [Методика](RESIDENTIAL_SECTIONS.md) · [Ширина](RESIDENTIAL_WIDTHS.md) · [H/W](RESIDENTIAL_HW.md) у 2 001 секции · [Население и фронт](RESIDENTIAL_POPULATION.md) |
| residential-continuous | [residential-continuous__spb-center__v1.4.4__clean.geojson](current/residential-continuous__spb-center__v1.4.4__clean.geojson) | [1.4.4](layers/residential-continuous__spb-center__v1.4.4.geojson) | Ширина есть у всех осей, 55 с отметкой `review`. choice и choice_800 заполнены у 220 из 221 осей. Соединения не подтверждают жилую застройку на всей длине. [Методика](RESIDENTIAL_STREETS.md) · [Ширина](RESIDENTIAL_WIDTHS.md) |
| opening-hours | [opening-hours__spb__v1.1.0__clean.geojson](current/opening-hours__spb__v1.1.0__clean.geojson) | [1.1.0](layers/opening-hours__spb__v1.1.0.geojson) | Четыре булевых признака режима работы; без привязки к POI/домам; OPENING_HOURS.md |
| poi-nextgis | [poi-nextgis__spb-center-plus-1km__v1.1.0__clean.geojson](current/poi-nextgis__spb-center-plus-1km__v1.1.0__clean.geojson) | [1.1.0](layers/poi-nextgis__spb-center-plus-1km__v1.1.0.geojson) | 15830 тематических POI для анализа конфликтности; группы и основания отбора; территория + 1 км; POI_NEXTGIS.md |
| analysis-buffer-1km | [analysis-buffer-1km__spb-center__v1.0.0__clean.geojson](current/analysis-buffer-1km__spb-center__v1.0.0__clean.geojson) | [1.0.0](layers/analysis-buffer-1km__spb-center__v1.0.0.geojson) | Положительный метрический буфер 1000 м; не пешая доступность; POI_NEXTGIS.md |
| basemap-buildings | [basemap-buildings__spb__v1.0.0__clean.geojson](current/подложки/basemap-buildings__spb__v1.0.0__clean.geojson) · [QML](current/подложки/basemap-buildings__spb__v1.0.0__clean.qml) | [1.0.0](layers/basemap-buildings__spb__v1.0.0.geojson) · [QML](layers/basemap-buildings__spb__v1.0.0.qml) | Подложка; 46630 объектов; только BUILDING; рядом QML, BASEMAP.md |
| basemap-green-zones | [basemap-green-zones__spb__v1.0.0__clean.geojson](current/подложки/basemap-green-zones__spb__v1.0.0__clean.geojson) · [QML](current/подложки/basemap-green-zones__spb__v1.0.0__clean.qml) | [1.0.0](layers/basemap-green-zones__spb__v1.0.0.geojson) · [QML](layers/basemap-green-zones__spb__v1.0.0.qml) | Подложка; 4831 объектов; без атрибутов; рядом QML, BASEMAP.md |
| basemap-highway | [basemap-highway__spb__v1.0.0__clean.geojson](current/подложки/basemap-highway__spb__v1.0.0__clean.geojson) · [QML](current/подложки/basemap-highway__spb__v1.0.0__clean.qml) | [1.0.0](layers/basemap-highway__spb__v1.0.0.geojson) · [QML](layers/basemap-highway__spb__v1.0.0.qml) | Подложка; 13062 объектов; без атрибутов; рядом QML, BASEMAP.md |
| basemap-vegetation | [basemap-vegetation__spb__v1.0.0__clean.geojson](current/подложки/basemap-vegetation__spb__v1.0.0__clean.geojson) · [QML](current/подложки/basemap-vegetation__spb__v1.0.0__clean.qml) | [1.0.0](layers/basemap-vegetation__spb__v1.0.0.geojson) · [QML](layers/basemap-vegetation__spb__v1.0.0.qml) | Подложка; 3607 объектов; без атрибутов; рядом QML, BASEMAP.md |
| basemap-water | [basemap-water__spb__v1.0.0__clean.geojson](current/подложки/basemap-water__spb__v1.0.0__clean.geojson) · [QML](current/подложки/basemap-water__spb__v1.0.0__clean.qml) | [1.0.0](layers/basemap-water__spb__v1.0.0.geojson) · [QML](layers/basemap-water__spb__v1.0.0.qml) | Подложка; 319 объектов; без атрибутов; рядом QML, BASEMAP.md |
| streets-without-embankments-spb-center | [streets-without-embankments__spb-center__v1.0.0__clean.geojson](current/streets-without-embankments__spb-center__v1.0.0__clean.geojson) | [1.0.0](layers/streets-without-embankments__spb-center__v1.0.0.geojson) | 1654 сегмента; 17 без геометрии, дубль линии, короткие части; ширины оценочные, STR-001. STREETS.md |
| courtyard-areas-spb-center | [courtyard-areas__spb-center__v2.1.0__clean.geojson](current/courtyard-areas__spb-center__v2.1.0__clean.geojson) | [2.1.0](layers/courtyard-areas__spb-center__v2.1.0.geojson) | 2 560 дворов; правки пользователя сохранены, добавлен is_historical по жилым зданиям до 1925 (строго). См. COURTYARD_AREAS.md |
| building-blocks-spb-center | [building-blocks__spb-center__v1.0.0__clean.geojson](current/building-blocks__spb-center__v1.0.0__clean.geojson) | [1.0.0](layers/building-blocks__spb-center__v1.0.0.geojson) | 302 квартала по линии застройки, block_id; CRS84; 4 невалидных контура, см. BUILDING_BLOCKS.md |
| pzz-zones-spb-center | [pzz-zones__spb-center__v1.0.1__clean.geojson](current/pzz-zones__spb-center__v1.0.1__clean.geojson) | [1.0.1](layers/pzz-zones__spb-center__v1.0.1.geojson) | Сохранена изменённая рабочая копия; 744 зоны, zone_id и zone, CRS84; 38 невалидных геометрий, покрытие 78,75%, наложения; см. PZZ.md |
| municipal-population-spb-center | [municipal-population__spb-center__v1.0.0__clean.geojson](current/municipal-population__spb-center__v1.0.0__clean.geojson) | [1.0.0](layers/municipal-population__spb-center__v1.0.0.geojson) | 13 МО, население сверено с Петростатом на 2025-01-01; Коломна исправлена до 33 543; 5 полей, CRS84 |
| buildings-enriched-spb-center | [buildings-enriched__spb-center__v3.2.0__clean.geojson](current/buildings-enriched__spb-center__v3.2.0__clean.geojson) | [3.2.0](layers/buildings-enriched__spb-center__v3.2.0.geojson) | 18 полей, добавлены employee_count и institutions; 400 записей источника, составные связи оценочные. Геометрии и прежние атрибуты сохранены. BUILDING_EMPLOYMENT.md |
| station-markers-spb-center | [station-markers__spb-center__v1.0.0__clean.geojson](current/station-markers__spb-center__v1.0.0__clean.geojson) | [1.0.0](layers/station-markers__spb-center__v1.0.0.geojson) | Только визуализация, не геоаналитика. CRS EPSG:32635 сохранена; перед показом в веб-карте требуется корректное преобразование координат. Все 8 точек, включая два входа Гостиного двора, сохранены |
| analysis-boundary-spb-center | [analysis-boundary__spb-center__v1.0.0__clean.geojson](current/analysis-boundary__spb-center__v1.0.0__clean.geojson) | [1.0.0](layers/analysis-boundary__spb-center__v1.0.0.geojson) | Повторы и возвратный отрезок исправлены, попарная проверка отрезков пройдена; полная проверка OGC/GEOS не выполнялась |
| station-buffers-spb-center | [station-buffers__spb-center__v1.0.0__clean.geojson](current/station-buffers__spb-center__v1.0.0__clean.geojson) | [1.0.0](layers/station-buffers__spb-center__v1.0.0.geojson) | Население отсутствует и требует пересчёта (POP-001); полная топология не проверена; площадь оставлена из источника |

## Контрольные суммы

Проверено точное совпадение каждой рабочей копии с указанной версией в layers и повторное чтение всех GeoJSON.

| Файл | Объектов | SHA-256 |
|---|---:|---|
| map-frames__spb-center__v1.0.0__clean.geojson | 2 | `e20bf4831b2bec5de6576167d5b91091276dec59204ec51e4f9e11d2cf5f6f61` |
| анализ дворов/courtyard-services__spb-center__v1.0.0__clean.geojson | 1 945 | `b971424b3d6c3ec68cf7d170073582f2a9d8ba48ae29c92820153bdcc5735b55` |
| анализ дворов/courtyard-services__spb-center__v1.0.0__clean.qml | Стиль | `2bd616332d88a7f30b43d5f9a4fb4f6360a9a5837f3bf3b3c1bb9bca4f43a5a7` |
| анализ дворов/courtyard-morphology__spb-center__v1.1.0__clean.geojson | 1 945 | `8fc523b762997fdfebe8bb323e363bbd99d2587132574e98d50741cd20ad3b72` |
| анализ дворов/courtyard-morphology__spb-center__v1.1.0__clean.qml | Стиль | `988a70b282a5ad02dd5506a87c263ad936e935500899a878d7468254db16282a` |
| анализ улиц/street-population__spb-center__v1.0.0__clean.geojson | 233 | `d309e5fc9c4a9bc8930e0b32cc2d83c32e43c1dd6bdcefd1a4ac8a487168ab7e` |
| анализ улиц/street-population__spb-center__v1.0.0__clean.qml | Стиль | `2d054c2da73a4a7fd07cf9e526d83136e49a12fe7cbf4dd11722ffe97b227990` |
| анализ улиц/street-services__spb-center__v1.0.0__clean.geojson | 233 | `2beb0c95935ee92287b9fe116be755f34d485af588849aa2776394195b101730` |
| анализ улиц/street-services__spb-center__v1.0.0__clean.qml | Стиль | `ef8c168f28776aabbf2db3f0dc63ebe49e49991169b0a46169c70564a8792f60` |
| анализ улиц/street-morphology__spb-center__v1.0.0__clean.geojson | 233 | `3e4d492405828649c2836ccdff877e7aad776ca5fff704b7b20d01ba17cbeb47` |
| анализ улиц/street-morphology__spb-center__v1.0.0__clean.qml | Стиль | `9b4e4773a7b43128e489dac19f4b096e595e0336dc2d752190869a853087ab34` |
| residential-sections__spb-center__v1.5.1__clean.geojson | 2007 | `d3f128af6cba8916ba4ca030f4407ae544cc16a88c61430da683306d37ece788` |
| residential-continuous__spb-center__v1.4.4__clean.geojson | 221 | `41a786c433eaa32482fffdbc47bfc870b73adb6f848d73def325dfcfcc4dc2af` |
| opening-hours__spb__v1.1.0__clean.geojson | 13873 | `3f080a9ae4ef33a55e94f519a3b87fc4bce0bf4fe1b705a6c091cce388cc8730` |
| poi-nextgis__spb-center-plus-1km__v1.1.0__clean.geojson | 15830 | `aabf6c6e1ed72152f674957f5fc23805c058653ed0638cbb034d1c3b2c6ebcea` |
| analysis-buffer-1km__spb-center__v1.0.0__clean.geojson | 1 | `74764b167a75614c5df3cd4768f5e8ec8ed10abcf5bd8c47931ae095dc8d3452` |
| подложки/basemap-buildings__spb__v1.0.0__clean.geojson | 46630 | `6532dc7a865e571206de236fc17890778786ccf6127e89839c170439d175e028` |
| подложки/basemap-buildings__spb__v1.0.0__clean.qml | Стиль | `78dd43e89c945a8bd58651b443e45ef49f93708ba646ce439fad26659e935367` |
| подложки/basemap-green-zones__spb__v1.0.0__clean.geojson | 4831 | `d37df6250363feaae9c7cb65669ed1357a074a1aefd98d93802988ca80dd9afa` |
| подложки/basemap-green-zones__spb__v1.0.0__clean.qml | Стиль | `2fd2b25e69fb47847d7161dd72408427d0a62bc85035244c88550af3eb52dd39` |
| подложки/basemap-highway__spb__v1.0.0__clean.geojson | 13062 | `e2d924dc0effffae7a729b98336b504bda66f68ff2b066d3a7bd6a91d1fff16c` |
| подложки/basemap-highway__spb__v1.0.0__clean.qml | Стиль | `09752baade4b3e5e145996f6e4ce6dec1c70a640e63b1260599b87cf3d0114a6` |
| подложки/basemap-vegetation__spb__v1.0.0__clean.geojson | 3607 | `b33d53ed4e5e58bc0241d183ea6b35e1bdc33301a473b065dc1ac414fa6e0370` |
| подложки/basemap-vegetation__spb__v1.0.0__clean.qml | Стиль | `0d8ddb86263412dfe0d13b935c5f37fdd54685cb33bbc21b170af7c426d768c8` |
| подложки/basemap-water__spb__v1.0.0__clean.geojson | 319 | `6535ec642ff42042421a9d119c9fdd3530096522e53d942a384e7b094e47abe9` |
| подложки/basemap-water__spb__v1.0.0__clean.qml | Стиль | `9526f36a0012963cb345da80a43489b42557b77c449aedfa02c55fa6a98dcd57` |
| streets-without-embankments__spb-center__v1.0.0__clean.geojson | 1654 | `cbf3c5abfb92b4dc22a7707c36a0d3c9a6773c0eac183aacbcc5629262e35628` |
| analysis-boundary__spb-center__v1.0.0__clean.geojson | 1 | `e3c90fdf0607288fdc3cc08a13ccbf81be58eb5b3c1e66cda6a7d4ef85264228` |
| building-blocks__spb-center__v1.0.0__clean.geojson | 302 | `deaaff9d4eccd8d5082b65f8fd042ef865ed008835581efea161e45f425f3294` |
| buildings-enriched__spb-center__v3.2.0__clean.geojson | 6297 | `336691e2017e323300cdfd7ca887a0217d665fcb935b285640ab509c4bd1c32d` |
| courtyard-areas__spb-center__v2.1.0__clean.geojson | 2560 | `ee204dc8064542f5d81d61536c2a24d245b7c41537706a3c8b8fad163a1bfffd` |
| municipal-population__spb-center__v1.0.0__clean.geojson | 13 | `bfc3fa7e352ad64be88c174e8859ca54013f32b70d1c44c3574b3173bf82a5bf` |
| pzz-zones__spb-center__v1.0.1__clean.geojson | 744 | `3dfabcc325823900a7e6718f835fb6a328324ec2aa390a50df347925f6673842` |
| station-buffers__spb-center__v1.0.0__clean.geojson | 7 | `70aae5ccaa9d2371c2f82470965165e1a84410349710246e442cedf28e43b4a9` |
| station-markers__spb-center__v1.0.0__clean.geojson | 8 | `27566a126fe6ca1adc7b9c7ac82145f4683a8122c2f2e274ded0f8a2de41b6db` |

Для зданий использовать только buildings-enriched; базовый buildings доступен в [архиве](ARCHIVE.md). Ages хранится как исходник и использован при обогащении зданий, отдельным рабочим слоем не включён.

Актуальные дворы — 2.1.0: ручные изменения пользователя из 2.0.0 сохранены в originals/ingest-0009. Их нельзя заменять автоматическим пересчётом прежних классификаций. Метод и ограничения — COURTYARD_AREAS.md.

Наличие файла в current не означает завершённости всех проверок. Ограничения остаются в таблице и документации соответствующих слоёв; задачи — TODO.md. История прежних версий и их контрольные суммы — CATALOG.md, CHANGELOG.md, reports/.

Сотрудники и организации добавлены в buildings-enriched 3.2.0; исходный файл ingest-0011, метод и ограничения BUILDING_EMPLOYMENT.md.

Подложка размещена в current/подложки/: пять GeoJSON и пять одноимённых QML. В папке «анализ улиц» находятся [морфология](current/анализ%20улиц/README.md), [сервисы](current/анализ%20улиц/SERVICES.md) и [население](current/анализ%20улиц/POPULATION.md) с одноимёнными стилями QGIS. В папке «анализ дворов» находятся [морфология](current/анализ%20дворов/README.md) и [сервисы](current/анализ%20дворов/SERVICES.md) со стилями QGIS. Остальные слои находятся непосредственно в current/.

[Пробная оценка конфликтности](CONFLICT_TRIAL.md) опубликована в `reports/` и не дублирует рабочий слой. Исходная «Проба 01» основана на Sections 1.5.0. В `current` для новых расчётов используются Sections 1.5.1. Промежуточные расчёты [1.3.3](https://github.com/Evan-Ok/kigs/blob/43ae16697a980920fd3be83ee2b6863ec60218f7/outputs/spb-geodata/layers/residential-sections__spb-center__v1.3.3.geojson) и [1.4.0](https://github.com/Evan-Ok/kigs/blob/43ae16697a980920fd3be83ee2b6863ec60218f7/outputs/spb-geodata/layers/residential-sections__spb-center__v1.4.0.geojson) доступны в архиве версий. [Передача проекта](../../PROJECT_HANDOFF.md).

[Пробный расчёт Т без парковок](reports/transport-01/README.md) хранится в отчётах до утверждения.
