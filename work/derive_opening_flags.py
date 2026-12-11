import json,re,hashlib,shutil,collections
from pathlib import Path
root=Path(r'D:\WORK\CHATGPT КИГС');base=root/'outputs/spb-geodata';oldstem='opening-hours__spb__v1.0.0';stem='opening-hours__spb__v1.1.0';old=base/'current'/f'{oldstem}__clean.geojson';prev=base/'layers'/f'{oldstem}.geojson';sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest();assert sha(old)==sha(prev)
data=json.loads(old.read_text(encoding='utf-8'));days=['Mo','Tu','We','Th','Fr','Sa','Su'];time_re=re.compile(r'^(?:(Mo|Tu|We|Th|Fr|Sa|Su)(?:-(Mo|Tu|We|Th|Fr|Sa|Su))?(?:,(Mo|Tu|We|Th|Fr|Sa|Su))?\s+)?((?:\d{1,2}:\d{2}-\d{1,2}:\d{2})(?:,\s*\d{1,2}:\d{2}-\d{1,2}:\d{2})*)$')
def parse(s):
 if not isinstance(s,str) or not s.strip():return None,'missing'
 if s.strip()=='24/7':return [[(0,1440)] for _ in range(7)],'24/7'
 week=[[] for _ in range(7)];covered=[False]*7
 for rule in s.split(';'):
  m=time_re.fullmatch(rule.strip())
  if not m:return None,'complex'
  start,end,extra,times=m.groups()
  if start:
   selected=list(range(days.index(start),days.index(end)+1)) if end and days.index(end)>=days.index(start) else ([i%7 for i in range(days.index(start),days.index(end)+8)] if end else [days.index(start)])
   if extra:selected.append(days.index(extra))
  else:selected=list(range(7))
  for item in times.split(','):
   a,b=item.strip().split('-')
   def minutes(x):
    h,mi=map(int,x.split(':'));assert 0<=h<=24 and 0<=mi<60 and (h<24 or mi==0);return h*60+mi
   try:a,b=minutes(a),minutes(b)
   except (ValueError,AssertionError):return None,'complex'
   if a==b:return None,'complex'
   for day in selected:
    covered[day]=True
    if b>a:week[day].append((a,b))
    else:week[day].append((a,1440));week[(day+1)%7].append((0,b))
 if not all(covered):pass
 return week,'parsed'
def covers(intervals,start,end):
 pos=start
 for a,b in sorted(intervals):
  if a>pos:break
  pos=max(pos,b)
  if pos>=end:return True
 return False
def classify(s):
 week,status=parse(s)
 if week is None:return (None,None,None,None),status
 weekend=any(b>a for day in (5,6) for a,b in week[day])
 late=any(max(a,1320)<min(b,1440) for day in week for a,b in day)
 night=any(max(a,0)<min(b,360) for day in week for a,b in day)
 full=any(covers(day,0,1440) for day in week)
 # An unmentioned day is closed for simple weekly OSM schedules.
 return (weekend,late,night,full),status
cases={'24/7':(True,True,True,True),'Mo 00:00-24:00':(False,True,True,True),'Mo-Fr 09:00-18:00':(False,False,False,False),'Mo-Su 18:00-22:30':(True,True,False,False),'Fr 18:00-02:00':(True,True,True,False),'Sa 22:00-24:00':(True,True,False,False)}
for s,want in cases.items():assert classify(s)[0]==want,(s,classify(s),want)
flags=['open_weekend','open_late_evening','open_night','open_24h_any_day'];out=[];counts=collections.Counter();stats={k:collections.Counter() for k in flags}
for f in data['features']:
 values,status=classify(f['properties']['opening_hours']);counts[status]+=1;props={**f['properties'],**dict(zip(flags,values)),'hours_parse_status':status};out.append({**f,'properties':props})
 for k,v in zip(flags,values):stats[k][str(v)]+=1
new={**data,'name':stem,'features':out};layer=base/'layers'/f'{stem}.geojson';current=base/'current'/f'{stem}__clean.geojson';assert not layer.exists() and not current.exists();layer.write_text(json.dumps(new,ensure_ascii=False,separators=(',',':'))+'\n',encoding='utf-8');shutil.copy2(layer,current);assert sha(layer)==sha(current)
rd=json.loads(current.read_text(encoding='utf-8'));assert len(rd['features'])==len(data['features']) and all(a['geometry']==b['geometry'] and all(a['properties'][k]==v for k,v in b['properties'].items()) for a,b in zip(rd['features'],data['features']))
report={'version':'1.1.0','source_sha256':sha(prev),'current_sha256':sha(current),'feature_count':len(out),'status_counts':dict(counts),'flag_counts':{k:dict(v) for k,v in stats.items()},'thresholds':{'weekend':'any open minutes Saturday or Sunday','late_evening':'any overlap 22:00-24:00','night':'any overlap 00:00-06:00, including spillover','full_day':'full 00:00-24:00 on at least one weekday'},'parser':'Strict weekly day selectors and numeric time intervals, 24/7; complex/date/holiday rules yield null for all four flags','checks':{'all_old_properties_and_geometries_unchanged':True,'current_hash_matches_layer':True,'example_cases_passed':True}}
(base/'reports/opening-hours-v1.1.0.json').write_text(json.dumps(report,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
p=base/'OPENING_HOURS.md';t=p.read_text(encoding='utf-8');t=t.replace('Рабочий файл: [opening-hours](current/opening-hours__spb__v1.0.0__clean.geojson).','Архивная версия 1.0.0: [opening-hours](layers/opening-hours__spb__v1.0.0.geojson).');t+='''\n## Признаки режима работы — актуальная версия 1.1.0\n\nРабочий файл: [opening-hours 1.1.0](current/opening-hours__spb__v1.1.0__clean.geojson). Добавлены четыре поля true/false/null: `open_weekend` — открыто хотя бы часть субботы или воскресенья; `open_late_evening` — пересечение с 22:00–24:00; `open_night` — пересечение с 00:00–06:00, включая продолжение после полуночи; `open_24h_any_day` — непрерывно открыто все 24 часа хотя бы одного дня недели. Даже 22:00–22:30 даёт true для позднего вечера.\n\n`hours_parse_status` различает `24/7`, `parsed`, `complex`, `missing`. Для сложных правил, праздников, дат и отсутствующих часов все четыре признака null. Простая недельная запись без указанного дня считает его закрытым. Ночные интервалы переносятся на следующий день, например пятница 18:00–02:00 даёт работу в субботу. Признаки характеризуют заявленный OSM-режим, не фактическую работу и не уровень конфликтности. Исходная строка и все прежние атрибуты/геометрии сохранены точно. Полный отчёт: [JSON](reports/opening-hours-v1.1.0.json).\n''';p.write_text(t,encoding='utf-8')
p=base/'CURRENT.md';t=p.read_text(encoding='utf-8').replace(old.name,current.name).replace(f'layers/{prev.name}',f'layers/{layer.name}').replace(f'| [1.0.0](layers/{layer.name})',f'| [1.1.0](layers/{layer.name})').replace(f'| {current.name} | {len(out)} | `{sha(prev)}` |',f'| {current.name} | {len(out)} | `{sha(current)}` |').replace('Отдельный слой часов работы; без привязки к POI/домам','Четыре булевых признака режима работы; без привязки к POI/домам');p.write_text(t,encoding='utf-8')
def append(p,t):
 with p.open('a',encoding='utf-8') as fp:fp.write('\n'+t+'\n')
note=f'2026-12-11: opening-hours 1.1.0 — добавлены open_weekend, open_late_evening, open_night, open_24h_any_day и hours_parse_status. Простые расписания разобраны; сложные/пустые дают null. 1.0.0 сохранена в layers. Подробности OPENING_HOURS.md и reports/opening-hours-v1.1.0.json.'
for n in ('CATALOG.md','CHANGELOG.md'):append(base/n,note)
append(root/'AGENTS.md',note)
old.unlink();print(json.dumps({'status':dict(counts),'flags':{k:dict(v) for k,v in stats.items()}},ensure_ascii=False))
