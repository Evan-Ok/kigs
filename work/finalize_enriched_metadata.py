from merge_buildings import *
path=BASE/'current/buildings-enriched__spb-center.geojson'; version=BASE/'layers/buildings-enriched__spb-center__v1.0.0.geojson'
report_path=BASE/'reports/buildings-enriched-v1.0.0.json'; report=json.loads(report_path.read_bytes())
assert sha(path)==sha(version)==report['sha256']
data=json.loads(path.read_bytes()); audit=json.loads((BASE/'reports/buildings-enriched-ages-source-audit.json').read_bytes())
metadata={'method_version':'1.0.0','source_record_counts':{'osm':6297,'ages':5827},'unmatched_ages_records':[r for r in audit if r['used_in_osm_count']==0],'note':'Unmatched Ages attributes are retained here without adding any geometry; all matched source records are in each feature ages_records_json. No forced attribute transfer for these records.'}
payload=('{'+'\n"type":"FeatureCollection",\n"name":'+json.dumps(data['name'])+',\n"crs":'+json.dumps(data['crs'])+',\n"merge_metadata":'+json.dumps(metadata,ensure_ascii=False,separators=(',',':'),allow_nan=False)+',\n"features":[\n'+',\n'.join(json.dumps(f,ensure_ascii=False,separators=(',',':'),allow_nan=False) for f in data['features'])+'\n]\n}\n').encode('utf-8')
for p in (path,version): p.write_bytes(payload)
report['sha256']=sha(path); report['file_bytes']=len(payload)
report['all_source_attributes_embedded_in_single_geojson']=True
report['unmatched_ages_embedded_in_collection_metadata']=len(metadata['unmatched_ages_records'])
report_path.write_text(json.dumps(report,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
print(report['sha256'],len(payload))
