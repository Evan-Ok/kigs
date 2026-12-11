import json,hashlib,re
from pathlib import Path
root=Path.cwd(); base=root/'outputs/spb-geodata'; folder=base/'current'
sha=lambda p: hashlib.sha256(p.read_bytes()).hexdigest()
doc=base/'CURRENT.md'; text=doc.read_text(encoding='utf-8')
table=[line for line in text.splitlines() if line.startswith('|')]
expected=set(re.findall(r'\]\(current/([^\)]+)\)', '\n'.join(table)))
assert len(expected)==8
rows=[]; removed=[]; pending=[]
for path in list(folder.iterdir()):
 assert path.is_file(),f'Unexpected directory {path}'
 assert path.resolve().parent==folder.resolve()
 if path.name in expected:
  saved=base/'layers'/path.name.replace('__clean.geojson','.geojson')
  assert saved.exists(),path.name
  assert sha(path)==sha(saved),f'Unsaved manual changes: {path.name}'
  data=json.loads(path.read_text(encoding='utf-8-sig'))
  rows.append({'file':path.name,'sha256':sha(path),'features':len(data['features']),'version_copy':str(saved.relative_to(base))})
 else:
  assert path.name.endswith('__clean.geojson'),f'Unexpected extra file {path.name}'
  saved=base/'layers'/path.name.replace('__clean.geojson','.geojson')
  assert saved.exists() and sha(path)==sha(saved),f'Extra file not archived exactly: {path.name}'
  item={'file':path.name,'sha256':sha(path),'preserved':str(saved.relative_to(base))}
  try:path.unlink(); removed.append(item)
  except PermissionError:pending.append(item)
assert {r['file'] for r in rows}==expected
rows.sort(key=lambda r:r['file'])
fresh='''# Актуальный рабочий набор

Проверено 2026-12-02. В `current/` — по одной актуальной версии каждого из восьми слоёв; версии и исходники сохранены в `layers/` и `originals/`. Пометка `__clean` означает компактную схему, а не отсутствие ограничений анализа.

'''+ '\n'.join(table)+'''\n
## Контрольные суммы

Проверено точное совпадение каждой рабочей копии с указанной версией в layers и повторное чтение всех GeoJSON.

| Файл | Объектов | SHA-256 |
|---|---:|---|
'''+''.join(f'| {r["file"]} | {r["features"]} | `{r["sha256"]}` |\n' for r in rows)+'''
Для зданий использовать только buildings-enriched; базовый buildings сохранён в layers. Ages хранится как исходник и использован при обогащении зданий, отдельным рабочим слоем не включён.

Актуальные дворы — 2.1.0: ручные изменения пользователя из 2.0.0 сохранены в originals/ingest-0009. Их нельзя заменять автоматическим пересчётом прежних классификаций. Метод и ограничения — COURTYARD_AREAS.md.

Наличие файла в current не означает завершённости всех проверок. Ограничения остаются в таблице и документации соответствующих слоёв; задачи — TODO.md. История прежних версий и их контрольные суммы — CATALOG.md, CHANGELOG.md, reports/.
'''
if pending:
 fresh+='\nВременно остаются занятые приложением устаревшие копии: '+', '.join(r['file'] for r in pending)+'. Актуальные файлы перечислены в таблице.\n'
doc.write_text(fresh,encoding='utf-8')
p=base/'COURTYARD_AREAS.md'; paragraphs=p.read_text(encoding='utf-8').split('\n\n')
stale_prefixes=('Временное исключение:', 'Прежняя рабочая копия занята приложением', 'Актуальна 2.0.0. Прежняя рабочая копия', 'Актуальна 2.1.0. Прежняя рабочая копия')
paragraphs=[para for para in paragraphs if not para.startswith(stale_prefixes)]
if pending:paragraphs.append('Временно заняты приложением прежние рабочие копии: '+', '.join(r['file'] for r in pending)+'. Актуальна 2.1.0.')
p.write_text('\n\n'.join(paragraphs),encoding='utf-8')
report={'date':'2026-12-02','active_files':rows,'removed_obsolete_current_copies':removed,'pending_locked_files':pending,'archives_and_layers_preserved':True}
(base/'reports/current-cleanup-2026-12-02.json').write_text(json.dumps(report,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
for name in ['courtyard-residential-v1.2.0.json','courtyard-parts-v2.0.0.json','courtyard-historical-v2.1.0.json']:
 p=base/'reports'/name
 if p.exists():
  d=json.loads(p.read_text(encoding='utf-8'))
  if 'locked_obsolete_current_files' in d:
   d['locked_obsolete_current_files']=[n for n in d['locked_obsolete_current_files'] if (folder/n).exists()]
   d['lock_status_checked_date']='2026-12-02'
   p.write_text(json.dumps(d,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
p=base/'CHANGELOG.md'; text=p.read_text(encoding='utf-8').replace('# История данных\n','# История данных\n\n## 2026-12-02 — уборка current\n\nПроверены восемь актуальных GeoJSON, их читаемость и точное совпадение хешей с layers. Устаревшие рабочие копии убраны после проверки сохранённых версий. CURRENT.md упрощён до актуального состава и проверенных хешей; убраны устаревшие сообщения о блокировках. Исходники и сохранённые версии не изменены. Итог — reports/current-cleanup-2026-12-02.json.\n',1); p.write_text(text,encoding='utf-8')
with (base/'CATALOG.md').open('a',encoding='utf-8') as fp:fp.write('\n## Уборка current — 2026-12-02\n\nПроверены восемь актуальных слоёв, SHA-256 и читаемость; устаревшие рабочие копии удаляются только при точном совпадении с сохранённой версией. Актуальный состав и хеши — CURRENT.md, итог — reports/current-cleanup-2026-12-02.json. Исходники и layers сохранены.\n')
with (root/'AGENTS.md').open('a',encoding='utf-8') as fp:fp.write('\n- Уборка current 2026-12-02: актуальный набор из 8 слоёв заново проверен по хешам и чтению. CURRENT.md содержит только актуальную таблицу/хеши. Прежние сообщения о блокировках считать историческими; фактический текущий остаток блокировок — reports/current-cleanup-2026-12-02.json. Актуальные дворы 2.1.0.\n')
print(json.dumps({'active_files':len(rows),'removed':[r['file'] for r in removed],'pending':[r['file'] for r in pending],'remaining_files':len(list(folder.iterdir()))},ensure_ascii=False))
