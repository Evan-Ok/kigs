# Актуальный рабочий набор

Обновлено 2026-12-17. В `current/` — по одной актуальной версии каждого из девятнадцати слоёв; версии и исходники сохранены в `layers/` и `originals/`. Пометка `__clean` означает компактную схему, а не отсутствие ограничений анализа.

| Слой | Рабочий файл | Версия в layers | Ограничения |
|---|---|---|---|
| residential-sections | [residential-sections__spb-center__v1.3.3__clean.geojson](current/residential-sections__spb-center__v1.3.3__clean.geojson) | [1.3.3](layers/residential-sections__spb-center__v1.3.3.geojson) | 2 007 участков, 137 без расписаний. [Реестр показателей](INDICATORS.md) · [Методика](RESIDENTIAL_SECTIONS.md) · [Ширина](RESIDENTIAL_WIDTHS.md) |
| residential-continuous | [residential-continuous__spb-center__v1.4.3__clean.geojson](current/residential-continuous__spb-center__v1.4.3__clean.geojson) | [1.4.3](layers/residential-continuous__spb-center__v1.4.3.geojson) | choice и choice_800 заполнены у 220 из 221 осей. Соединения не подтверждают жилую застройку на всей длине. [Методика](RESIDENTIAL_STREETS.md) · [Ширина](RESIDENTIAL_WIDTHS.md) |
| opening-hours | [opening-hours__spb__v1.1.0__clean.geojson](current/opening-hours__spb__v1.1.0__clean.geojson) | [1.1.0](layers/opening-hours__spb__v1.1.0.geojson) | Четыре булевых признака режима работы; без привязки к POI/домам; OPENING_HOURS.md |
| poi-nextgis | [poi-nextgis__spb-center-plus-1km__v1.1.0__clean.geojson](current/poi-nextgis__spb-center-plus-1km__v1.1.0__clean.geojson) | [1.1.0](layers/poi-nextgis__spb-center-plus-1km__v1.1.0.geojson) | 15830 тематических POI для анализа конфликтности; группы и основания отбора; территория + 1 км; POI_NEXTGIS.md |
| analysis-buffer-1km | [analysis-buffer-1km__spb-center__v1.0.0__clean.geojson](current/analysis-buffer-1km__spb-center__v1.0.0__clean.geojson) | [1.0.0](layers/analysis-buffer-1km__spb-center__v1.0.0.geojson) | Положительный метрический буфер 1000 м; не пешая доступность; POI_NEXTGIS.md |
| basemap-buildings | [basemap-buildings__spb__v1.0.0__clean.geojson](current/подложки/basemap-buildings__spb__v1.0.0__clean.geojson) | [1.0.0](layers/basemap-buildings__spb__v1.0.0.geojson) | Подложка; 46630 объектов; только BUILDING; рядом QML, BASEMAP.md |
| basemap-green-zones | [basemap-green-zones__spb__v1.0.0__clean.geojson](current/подложки/basemap-green-zones__spb__v1.0.0__clean.geojson) | [1.0.0](layers/basemap-green-zones__spb__v1.0.0.geojson) | Подложка; 4831 объектов; без атрибутов; рядом QML, BASEMAP.md |
| basemap-highway | [basemap-highway__spb__v1.0.0__clean.geojson](current/подложки/basemap-highway__spb__v1.0.0__clean.geojson) | [1.0.0](layers/basemap-highway__spb__v1.0.0.geojson) | Подложка; 13062 объектов; без атрибутов; рядом QML, BASEMAP.md |
| basemap-vegetation | [basemap-vegetation__spb__v1.0.0__clean.geojson](current/подложки/basemap-vegetation__spb__v1.0.0__clean.geojson) | [1.0.0](layers/basemap-vegetation__spb__v1.0.0.geojson) | Подложка; 3607 объектов; без атрибутов; рядом QML, BASEMAP.md |
| basemap-water | [basemap-water__spb__v1.0.0__clean.geojson](current/подложки/basemap-water__spb__v1.0.0__clean.geojson) | [1.0.0](layers/basemap-water__spb__v1.0.0.geojson) | Подложка; 319 объектов; без атрибутов; рядом QML, BASEMAP.md |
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
| residential-sections__spb-center__v1.3.3__clean.geojson | 2007 | `ea27ae0e7d8877a1db85f2057997e72362078935d597b7b0f5e7c9e248a261ee` |
| residential-continuous__spb-center__v1.4.3__clean.geojson | 221 | `715a95718f2d1cd1f7e8019344989d9589d1344796c67e3672de087d25ed666f` |
| opening-hours__spb__v1.1.0__clean.geojson | 13873 | `3f080a9ae4ef33a55e94f519a3b87fc4bce0bf4fe1b705a6c091cce388cc8730` |
| poi-nextgis__spb-center-plus-1km__v1.1.0__clean.geojson | 15830 | `aabf6c6e1ed72152f674957f5fc23805c058653ed0638cbb034d1c3b2c6ebcea` |
| analysis-buffer-1km__spb-center__v1.0.0__clean.geojson | 1 | `74764b167a75614c5df3cd4768f5e8ec8ed10abcf5bd8c47931ae095dc8d3452` |
| basemap-buildings__spb__v1.0.0__clean.geojson | 46630 | `6532dc7a865e571206de236fc17890778786ccf6127e89839c170439d175e028` |
| basemap-green-zones__spb__v1.0.0__clean.geojson | 4831 | `d37df6250363feaae9c7cb65669ed1357a074a1aefd98d93802988ca80dd9afa` |
| basemap-highway__spb__v1.0.0__clean.geojson | 13062 | `e2d924dc0effffae7a729b98336b504bda66f68ff2b066d3a7bd6a91d1fff16c` |
| basemap-vegetation__spb__v1.0.0__clean.geojson | 3607 | `b33d53ed4e5e58bc0241d183ea6b35e1bdc33301a473b065dc1ac414fa6e0370` |
| basemap-water__spb__v1.0.0__clean.geojson | 319 | `6535ec642ff42042421a9d119c9fdd3530096522e53d942a384e7b094e47abe9` |
| streets-without-embankments__spb-center__v1.0.0__clean.geojson | 1654 | `cbf3c5abfb92b4dc22a7707c36a0d3c9a6773c0eac183aacbcc5629262e35628` |
| analysis-boundary__spb-center__v1.0.0__clean.geojson | 1 | `e3c90fdf0607288fdc3cc08a13ccbf81be58eb5b3c1e66cda6a7d4ef85264228` |
| building-blocks__spb-center__v1.0.0__clean.geojson | 302 | `deaaff9d4eccd8d5082b65f8fd042ef865ed008835581efea161e45f425f3294` |
| buildings-enriched__spb-center__v3.2.0__clean.geojson | 6297 | `336691e2017e323300cdfd7ca887a0217d665fcb935b285640ab509c4bd1c32d` |
| courtyard-areas__spb-center__v2.1.0__clean.geojson | 2560 | `ee204dc8064542f5d81d61536c2a24d245b7c41537706a3c8b8fad163a1bfffd` |
| municipal-population__spb-center__v1.0.0__clean.geojson | 13 | `bfc3fa7e352ad64be88c174e8859ca54013f32b70d1c44c3574b3173bf82a5bf` |
| pzz-zones__spb-center__v1.0.1__clean.geojson | 744 | `3dfabcc325823900a7e6718f835fb6a328324ec2aa390a50df347925f6673842` |
| station-buffers__spb-center__v1.0.0__clean.geojson | 7 | `70aae5ccaa9d2371c2f82470965165e1a84410349710246e442cedf28e43b4a9` |
| station-markers__spb-center__v1.0.0__clean.geojson | 8 | `27566a126fe6ca1adc7b9c7ac82145f4683a8122c2f2e274ded0f8a2de41b6db` |

Для зданий использовать только buildings-enriched; базовый buildings сохранён в layers. Ages хранится как исходник и использован при обогащении зданий, отдельным рабочим слоем не включён.

Актуальные дворы — 2.1.0: ручные изменения пользователя из 2.0.0 сохранены в originals/ingest-0009. Их нельзя заменять автоматическим пересчётом прежних классификаций. Метод и ограничения — COURTYARD_AREAS.md.

Наличие файла в current не означает завершённости всех проверок. Ограничения остаются в таблице и документации соответствующих слоёв; задачи — TODO.md. История прежних версий и их контрольные суммы — CATALOG.md, CHANGELOG.md, reports/.

Сотрудники и организации добавлены в buildings-enriched 3.2.0; исходный файл ingest-0011, метод и ограничения BUILDING_EMPLOYMENT.md.

Подложка размещена в current/подложки/: пять GeoJSON и пять одноимённых QML. Остальные аналитические слои остаются непосредственно в current/.

Временное исключение 2026-12-11: старый current/opening-hours__spb__v1.0.0__clean.geojson удерживается приложением (WinError 32). Актуальна 1.1.0; после освобождения удалить только старую рабочую копию, сверив хеш с layers/1.0.0.





Приложение удерживает старые копии residential-continuous__spb-center__v1.3.0__clean.geojson, residential-sections__spb-center__v1.1.0__clean.geojson, residential-sections__spb-center__v1.3.0__clean.geojson. Убрать после освобождения и сверки с layers.
