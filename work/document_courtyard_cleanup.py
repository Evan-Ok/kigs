import json,hashlib
from pathlib import Path
root=Path.cwd(); base=root/'outputs/spb-geodata'; rp=base/'reports/courtyard-slivers-v1.1.0.json'
r=json.loads(rp.read_text(encoding='utf-8'))
r['method']='Disk morphological opening in EPSG:32636 (buffer -0.5 m, +0.5 m, quad_segs=8), polygon parts under 10 m2 removed; inverse-projected, made valid and clipped to source geometry; min 10 m2 reapplied after clipping. No accessibility classification. Corners slightly rounded; narrow passages can be cut.'
rp.write_text(json.dumps(r,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
old='courtyard-areas__spb-center__v1.0.0'; new='courtyard-areas__spb-center__v1.1.0'
p=base/'COURTYARD_AREAS.md'; text=p.read_text(encoding='utf-8')
text=text.replace('# Дворовые территории — базовое вычитание 1.0.0','# Дворовые территории — актуальная версия 1.1.0',1)
text=text.replace(f'current/{old}__clean.geojson',f'current/{new}__clean.geojson')
intro=f'''## Очистка щелей — 1.1.0, 2026-12-02

По запросу пользователя выполнено геометрическое раскрытие: сжатие на 0,5 м и расширение на 0,5 м (круглые соединения, quad_segs=8) в EPSG:32636; убраны отдельные части меньше 10 м². После возврата в CRS84 результат пересечён с исходной дворовой территорией, а минимальная площадь проверена повторно. Узкие полосы примерно до 1 м и тонкие хвосты исчезают; углы немного скругляются. Это эвристическая очистка, она может убрать реальные узкие проходы и небольшие площадки. Все исходные слои сохранены.

После очистки 293 объекта кварталов и 2 563 отдельных части вместо 301 и 5 499. Убрано около 6 721 м² (0,194% площади); осталось около 3,455 км². У 8 кварталов после очистки остаток пуст: {', '.join(r['newly_empty_block_ids'])}. Вместе с block-000170, пустым уже в 1.0.0, они отсутствуют в текущем GeoJSON, но отражены в отчётах.

Схема прежняя: block_id и area_m2. Current содержит только 1.1.0; обе версии неизменны в layers. У всех сохранённых геометрий проверены валидность и нахождение внутри исходной территории (погрешность менее 0,001 м² на объект), ID уникальны; хеши всех исходников, прежних версий и других рабочих слоёв не изменились.

SHA-256 current и layers 1.1.0: `{r['output_sha256']}`.

Для сравнения: [все удалённые участки](reports/courtyard-slivers-removed-v1.1.0.geojson), [баланс по кварталам](reports/courtyard-slivers-balances-v1.1.0.csv), [метод и проверки](reports/courtyard-slivers-v1.1.0.json). Удалённые участки — диагностический слой, он может содержать мелкие геометрические остатки. Их можно наложить на результат в QGIS.

## Сохранённая базовая версия 1.0.0

Далее описана базовая версия до очистки; числа относятся к 1.0.0.

'''
text=text.replace('## Метод\n',intro+'## Метод\n',1)
p.write_text(text,encoding='utf-8')
p=base/'CURRENT.md'; text=p.read_text(encoding='utf-8')
lines=text.splitlines()
for i,line in enumerate(lines):
 if line.startswith('| courtyard-areas-spb-center |'):
  lines[i]=f'| courtyard-areas-spb-center | [{new}__clean.geojson](current/{new}__clean.geojson) | [1.1.0](layers/{new}.geojson) | Щели примерно до 1 м и части менее 10 м² убраны; 293 объекта, 2 563 части; см. COURTYARD_AREAS.md |'
text='\n'.join(lines)+'\n'
text=text.replace('SHA-256 дворовых территорий 1.0.0 (current и layers):','SHA-256 базовых дворовых территорий 1.0.0 (сохранены в layers):')
text+=f'\nSHA-256 актуальных дворовых территорий 1.1.0 (current и layers): `{r["output_sha256"]}`. Версия 1.0.0 сохранена для сравнения.\n'; p.write_text(text,encoding='utf-8')
with (base/'CATALOG.md').open('a',encoding='utf-8') as fp: fp.write(f'\n## Дворовые территории — очистка 1.1.0, 2026-12-02\n\nПо запросу пользователя убраны щели примерно до 1 м (сжатие/расширение на 0,5 м) и части менее 10 м². Результат ограничен исходными дворовыми территориями. 293 объекта, 2563 части; площадь 3 454 919,59 м², сокращение на 6 721,01 м² (0,194%). 8 новых пустых остатков отмечены в отчёте. Current/{new}__clean.geojson и layers/{new}.geojson совпадают; SHA-256 `{r["output_sha256"]}`. Базовая 1.0.0 остаётся в layers. Исходники и прочие слои не изменены. Удалённые геометрии сохранены в reports/courtyard-slivers-removed-v1.1.0.geojson, метод и ограничения — COURTYARD_AREAS.md. Узкие реальные проходы тоже могут быть удалены этим порогом.\n')
p=base/'CHANGELOG.md'; text=p.read_text(encoding='utf-8').replace('# История данных\n','# История данных\n\n## 2026-12-02 — очистка щелей дворов, 1.1.0\n\nПо запросу пользователя убраны полосы примерно уже 1 м и части меньше 10 м²: 293 объекта и 2563 части, уменьшение площади на 0,194%. Удалённые участки сохранены отдельно в reports. Current обновлён на 1.1.0, прежняя версия 1.0.0 сохранена в layers. Проверены валидность результата, отсутствие существенного выхода за исходную территорию и неизменность всех исходников/прочих слоёв. Метод и ограничения в COURTYARD_AREAS.md.\n',1); p.write_text(text,encoding='utf-8')
p=base/'README.md'; text=p.read_text(encoding='utf-8').replace('предварительный слой courtyard-areas 1.0.0 (кварталы минус все здания)','слой courtyard-areas 1.1.0 (кварталы минус все здания, очищены щели примерно до 1 м и части менее 10 м²)'); p.write_text(text,encoding='utf-8')
with (root/'AGENTS.md').open('a',encoding='utf-8') as fp: fp.write('\n- Пользователь разрешил очистку щелей дворов 2026-12-02. Courtyard-areas 1.1.0: раскрытие радиусом 0,5 м (сжатие/расширение), порог части 10 м², ограничение исходной геометрией. 293 объекта, 2563 части, убрано 0,194% площади. 1.0.0 сохранена в layers; актуальная только 1.1.0 в current. Метод может удалять реальные узкие проходы; не считать очистку подтверждением назначения/доступности дворов. Удалённое в reports/courtyard-slivers-removed-v1.1.0.geojson, подробности COURTYARD_AREAS.md.\n')
sha=lambda p: hashlib.sha256(p.read_bytes()).hexdigest()
oldpath=base/f'current/{old}__clean.geojson'; oldarchive=base/f'layers/{old}.geojson'
assert sha(oldpath)==sha(oldarchive)==r['source_sha256']
assert sha(base/f'current/{new}__clean.geojson')==sha(base/f'layers/{new}.geojson')==r['output_sha256']
oldpath.unlink()
assert len(list((base/'current').glob('courtyard-areas*.geojson')))==1
print('Current updated to 1.1.0; baseline and removed geometries preserved.')
