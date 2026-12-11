import json,re
from pathlib import Path
from collections import Counter
root=Path(__file__).resolve().parents[1]; base=root/'outputs/spb-geodata'
full=json.loads((base/'layers/buildings-enriched__spb-center__v1.0.0.geojson').read_bytes())['features']
current={f['properties']['building_id']:f['properties'] for f in json.loads((base/'current/buildings-enriched__spb-center.geojson').read_bytes())['features']}
patterns={'institution':r'музе|замок|дворец|школ|гимнази|лицей|училищ|институт|университет|академ|библиотек|архив|администра|правитель|комитет|суд|банк|бизнес|офис|посоль|консуль|театр|церков|храм|собор|монастыр|подворь|больниц|поликлиник|НИИ|управлен|совет|тамож|министер|издатель|типограф|полици|казарм|приют|фабрик|завод|комбинат', 'hotel':r'гостиниц|отель|хостел|апарт.?отел', 'technical':r'трансформатор|подстанц|котельн|хозяйствен|гараж|торгово-хозяйствен|производствен|мастерск|конюш|каретн|склад'}
items=[]
for f in full:
    p=f['properties']; c=current[p['building_id']]
    if p['is_living_source']!='ages_positive_apartment_evidence' or not c['is_living']:continue
    name=p['name'] or ''; risk=[k for k,pat in patterns.items() if re.search(pat,name,re.I)]
    if p['osm__building'] not in (None,'yes','apartments','residential','house','dormitory'):risk.append('osm_nonresidential_type')
    if p['match_confidence']=='low' or p['apartment_evidence_coverage']<.8:risk.append('weak_or_partial_geometry')
    if p['livingQuarters'] is None or p['livingQuarters']<=0:risk.append('no_positive_premises')
    raw=json.loads(p['ages_records_json']) if p['ages_records_json'] else []
    items.append({'building_id':p['building_id'],'name':name,'full_address':c['full_address'],'building_type':p['osm__building'],'livingQuarters':p['livingQuarters'],'match_confidence':p['match_confidence'],'apartment_coverage':p['apartment_evidence_coverage'],'ages_fids':p['ages_fids'],'source_urls':p['history_source_urls'],'risk_flags':risk,'source_records':raw,'initial_decision':None})
assert len(items)==302
(root/'work/residential_audit_candidates.json').write_text(json.dumps(items,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
print('FLAGS',dict(Counter(flag for r in items for flag in r['risk_flags'])))
for r in items:
    if any(v in r['risk_flags'] for v in ['institution','hotel','technical','osm_nonresidential_type']):
        print(r['building_id'],r['building_type'],round(r['apartment_coverage'],2),r['name'],';',r['full_address'],';',r['source_urls'])
