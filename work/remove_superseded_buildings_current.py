import json,hashlib
from pathlib import Path
root=Path(__file__).resolve().parents[1];b=root/'outputs/spb-geodata';cur=b/'current'
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
name='buildings__spb-center__v1.0.0__clean.geojson';target=cur/name;saved=b/'layers/buildings__spb-center__v1.0.0.geojson'
assert target.parent.resolve()==cur.resolve()
assert sha(target)==sha(saved)=='01ac5203c2a919881f0bd36387ef8f60ccb67af558249351c53bb17a29062f90'
target.unlink()
assert not target.exists() and saved.exists()
# Retry the already-authorized removal of the obsolete, unversioned enriched copy.
old=cur/'buildings-enriched__spb-center.geojson';clean=cur/'buildings-enriched__spb-center__v3.1.0__clean.geojson'
locked=False
if old.exists():
    assert sha(old)==sha(clean)==sha(b/'layers/buildings-enriched__spb-center__v3.1.0.geojson')
    try:old.unlink()
    except PermissionError as exc:
        if getattr(exc,'winerror',None) not in (32,33):raise
        locked=True
p=b/'CURRENT.md';s=p.read_text(encoding='utf-8-sig');lines=s.splitlines()
lines=[line for line in lines if not line.startswith('| buildings-spb-center |')]
s='\n'.join(lines)+'\n'
s=s.replace('В `current/` шесть рабочих слоёв.','В `current/` пять рабочих слоёв.').replace('В current шесть рабочих слоёв.','В current пять рабочих слоёв.')
s=s.replace('Для совместных атрибутов зданий использовать новый buildings-enriched; прежний buildings сохранён для сравнения.','Для зданий использовать только buildings-enriched; прежний buildings сохранён в layers для сравнения и исключён из current по указанию пользователя.')
heading='## Старые имена, временно занятые открытой программой'
if heading in s:s=s.split(heading)[0].rstrip()+'\n'
if locked:s+='\n'+heading+'\n\n- `buildings-enriched__spb-center.geojson` — старый дубль, удаление ждёт освобождения программой. Актуален файл с __v3.1.0__clean.\n'
s+='\nОбычный buildings исключён из рабочего набора 2026-12-02 по указанию пользователя: его заменяет buildings-enriched. Исходник и версия buildings 1.0.0 в layers сохранены.\n';p.write_text(s,encoding='utf-8')
p=b/'CATALOG.md';s=p.read_text(encoding='utf-8-sig');lines=s.splitlines()
for i,line in enumerate(lines):
    if line.startswith('| buildings-spb-center |'):lines[i]='| buildings-spb-center | Прежний базовый слой зданий, заменён buildings-enriched | 1.0.0, архив | [Сохранённая версия](layers/buildings__spb-center__v1.0.0.geojson) | Исключён из current 2026-12-02 по указанию пользователя; исходник и версия сохранены |'
s='\n'.join(lines)+'\n';s+='\n## 2026-12-02 — базовый buildings убран из current\n\nПо указанию пользователя обычный buildings дублирует нужный buildings-enriched и исключён из актуального рабочего набора. Перед удалением рабочей копии хеш совпал с layers/buildings__spb-center__v1.0.0.geojson; исходники и сохранённая версия не изменены. В дальнейшем не возвращать этот слой в current без отдельной необходимости.\n';p.write_text(s,encoding='utf-8')
p=b/'README.md';s=p.read_text(encoding='utf-8-sig');s+='\n## Какие здания входят в current\n\nПо решению пользователя от 2026-12-02 в current нужен только buildings-enriched. Обычный buildings исключён как дублирующий базовый слой; сохранённая версия 1.0.0 остаётся в layers, полный исходник — в originals/ingest-0004. Не возвращать его автоматически в рабочий набор. Ссылки на прежнюю рабочую копию в исторических разделах следует читать как историю; для открытия использовать сохранённую версию layers.\n';p.write_text(s,encoding='utf-8')
p=b/'CHANGELOG.md';s=p.read_text(encoding='utf-8-sig');entry='## 2026-12-02 — из current убран дублирующий buildings\n\nПо указанию пользователя удалена только рабочая копия buildings__spb-center__v1.0.0__clean.geojson. Перед удалением SHA-256 совпал с сохранённой версией layers; исходник и история сохранены. В актуальном наборе для зданий оставлен buildings-enriched.\n\n';p.write_text(s.replace('# История данных','# История данных\n\n'+entry,1),encoding='utf-8')
p=root/'AGENTS.md';s=p.read_text(encoding='utf-8-sig');s+='\n- Пользователь 2026-12-02 исключил обычный buildings из current: он дублирует buildings-enriched. В актуальном наборе для зданий оставлять только buildings-enriched; базовый buildings 1.0.0 хранить в layers и originals, не возвращать автоматически. Правило включать принятые слои не отменяет это явное исключение.\n';p.write_text(s,encoding='utf-8')
p=b/'reports/current-filename-migration-2026-12-01.json';r=json.loads(p.read_bytes());r['pending_locked_old_names']=['buildings-enriched__spb-center.geojson'] if locked else [];r['excluded_from_current_by_user']=[{'name':name,'date':'2026-12-02','reason':'superseded by buildings-enriched','preserved_version':'layers/buildings__spb-center__v1.0.0.geojson'}];p.write_text(json.dumps(r,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
print(json.dumps({'removed':name,'base_version_preserved':saved.exists(),'old_enriched_still_locked':locked,'current':[p.name for p in cur.glob('*.geojson')]},indent=2))
