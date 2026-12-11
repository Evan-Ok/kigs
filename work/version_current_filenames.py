import json,hashlib
from pathlib import Path
root=Path(__file__).resolve().parents[1];b=root/'outputs/spb-geodata';cur=b/'current'
versions={'analysis-boundary__spb-center':'1.0.0','buildings__spb-center':'1.0.0','buildings-enriched__spb-center':'3.1.0','municipal-population__spb-center':'1.0.0','station-buffers__spb-center':'1.0.0','station-markers__spb-center':'1.0.0'}
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
mapping=[]
pending=[]
for stem,version in versions.items():
    old=cur/(stem+'.geojson');new=cur/(stem+'__v'+version+'__clean.geojson');saved=b/'layers'/(stem+'__v'+version+'.geojson')
    assert saved.is_file() and (old.is_file() or new.is_file())
    if old.exists():assert sha(old)==sha(saved)
    if new.exists():assert sha(new)==sha(saved)
    mapping.append({'old_name':old.name,'new_name':new.name,'version':version,'sha256':sha(saved),'saved_version':saved.relative_to(b).as_posix()})
for m in mapping:
    old=cur/m['old_name'];new=cur/m['new_name']
    if not new.exists():
        with new.open('xb') as f:f.write((b/m['saved_version']).read_bytes())
    assert sha(new)==m['sha256']
    if old.exists():
        try:old.unlink()
        except PermissionError as exc:
            if getattr(exc,'winerror',None) not in (32,33):raise
            pending.append(m['old_name'])
assert {m['new_name'] for m in mapping}<={p.name for p in cur.glob('*.geojson')}
docs=[root/'AGENTS.md']+list(b.glob('*.md'))
for p in docs:
    text=p.read_text(encoding='utf-8-sig')
    for m in mapping:
        text=text.replace('current/'+m['old_name'],'current/'+m['new_name'])
        text=text.replace('['+m['old_name']+']','['+m['new_name']+']')
    text=text.replace('один файл на слой с постоянным именем без версии','один актуальный файл на слой, с версией и пометкой __clean в имени')
    text=text.replace('один файл с постоянным именем на актуальный слой','один файл с версией и пометкой clean на актуальный слой')
    text=text.replace('один файл с постоянным именем','один актуальный файл с версией и пометкой clean в имени')
    text=text.replace('один файл на слой с постоянным именем','один актуальный файл на слой с версией и пометкой clean в имени')
    text=text.replace('один файл на слой с постоянным именем без номера версии','один актуальный файл на слой с версией и пометкой clean в имени')
    text=text.replace('На каждый включённый слой приходится один файл с постоянным именем.','На каждый включённый слой приходится один актуальный файл с версией и пометкой clean в имени.')
    text=text.replace('В `current/` пять рабочих слоёв.','В `current/` шесть рабочих слоёв.')
    p.write_text(text,encoding='utf-8')
p=b/'README.md';s=p.read_text(encoding='utf-8')
s=s.replace('Для актуальных копий в `current/`: `<theme>__<area>.geojson`.','Для актуальных копий в `current/`: `<theme>__<area>__v<major>.<minor>.<patch>__clean.geojson`.')
s=s.replace('- `current/` — актуальный рабочий набор: один актуальный файл на слой с версией и пометкой clean в имени без номера версии. Состав и ограничения перечислены в `CURRENT.md`.','- `current/` — актуальный очищенный рабочий набор: один файл на слой с версией и пометкой `__clean` в имени. Состав и ограничения перечислены в `CURRENT.md`.')
s+='\n## Имена актуальных файлов — принятое правило\n\nПо указанию пользователя имена в current включают версию и пометку очищенной схемы: `<theme>__<area>__v<major>.<minor>.<patch>__clean.geojson`. Например: `buildings-enriched__spb-center__v3.1.0__clean.geojson`. clean означает очищенные атрибуты, а не гарантированную достоверность всех значений.\n\nВ current только одна актуальная версия каждого слоя; все сохранённые версии остаются в layers. При следующем обновлении сохранить новую версию, убрать прежнюю рабочую копию из current только после проверки её сохранности в layers, поместить новую копию с новым номером и обновить CURRENT.md и ссылки. При переименовании данных хеши не меняются. Ранее сохранённые отчёты могут содержать прежние пути; соответствие имён записано в reports/current-filename-migration-2026-12-01.json. В проектах QGIS, использующих прежние имена, потребуется указать новые пути к источникам.\n';p.write_text(s,encoding='utf-8')
p=root/'AGENTS.md';s=p.read_text(encoding='utf-8');s+='\n- Имена current по последнему указанию пользователя: `<theme>__<area>__v<version>__clean.geojson`. В current один актуальный файл каждого слоя; безверсийные дубли не создавать. clean — очищенная схема, не проверка истинности всех данных. Брать фактическое имя из CURRENT.md, не использовать зашитые прежние пути из исторических скриптов work. При обновлении менять версию в имени и синхронизировать ссылки; старые версии сохраняются в layers. Переименование 2026-12-01 не изменило содержимое/хеши.\n';p.write_text(s,encoding='utf-8')
p=b/'CHANGELOG.md';s=p.read_text(encoding='utf-8').replace('# История данных','''# История данных

## 2026-12-01 — версии и пометка clean в current

- По указанию пользователя переименованы все шесть рабочих GeoJSON: добавлены актуальная версия и __clean. Например, buildings-enriched__spb-center__v3.1.0__clean.geojson.
- Содержимое, атрибуты, геометрии и SHA-256 не изменились; каждая копия по-прежнему совпадает с соответствующей версией в layers.
- Обновлены ссылки в документации и правила для будущих обновлений. Если старое имя удерживается открытой программой, его удаление отложено; канонические имена — с версией и clean. Старые отчёты сохранены как история, соответствие путей и отложенные удаления — в reports/current-filename-migration-2026-12-01.json.

''',1);p.write_text(s,encoding='utf-8')
if pending:
    p=b/'CURRENT.md';s=p.read_text(encoding='utf-8');s+='\n## Старые имена, временно занятые открытой программой\n\nНовые файлы с версиями и clean созданы и проверены. Следующие старые копии пока нельзя удалить из-за блокировки открытой программой; после освобождения удалить только их, сверив хеш с новой и сохранённой копиями. Не использовать их для новых изменений:\n\n'+''.join('- `'+name+'`\n' for name in pending);p.write_text(s,encoding='utf-8')
report={'date':'2026-12-01','reason':'user requested explicit version and clean marker in current filenames','data_content_unchanged':True,'all_current_files_match_saved_versions':True,'pending_locked_old_names':pending,'mapping':mapping}
(b/'reports/current-filename-migration-2026-12-01.json').write_text(json.dumps(report,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
print('\n'.join(m['new_name'] for m in mapping))
print('pending_locked_old_names',json.dumps(pending))
