from merge_buildings import *
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.colors import Normalize
old,current,rows,og,ag,aw,repairs=load()
final=json.loads((BASE/'current/buildings-enriched__spb-center.geojson').read_bytes())['features']
source_by_fid={r['fid']:j for j,r in enumerate(rows)}
selected=['bldg-001380','bldg-001459','bldg-001934']
fig,axes=plt.subplots(1,3,figsize=(15,5)); cmap=plt.get_cmap('viridis'); norm=Normalize(1750,2026)
for ax,key in zip(axes,selected):
    f=next(f for f in final if f['properties']['building_id']==key); p=f['properties']; i=int(key.split('-')[1])-1
    records=json.loads(p['ages_records_json'])
    for r in records:
        g=ag[source_by_fid[r['fid']]]; y=r['attributes']['r_year_int']; color=cmap(norm(y)) if y else '#aaaaaa'
        part=g.intersection(og[i])
        for poly in ([part] if part.geom_type=='Polygon' else getattr(part,'geoms',[])):
            if poly.geom_type!='Polygon': continue
            x,yy=poly.exterior.xy; ax.fill(x,yy,color=color,alpha=.6); ax.plot(x,yy,color=color,lw=2)
        point=part.representative_point()
        if not point.is_empty: ax.text(point.x,point.y,str(int(y)) if y else '?',ha='center',fontsize=10)
    for poly in ([og[i]] if og[i].geom_type=='Polygon' else og[i].geoms):
        x,y=poly.exterior.xy; ax.plot(x,y,'k-',lw=1.6)
        for hole in poly.interiors:
            x,y=hole.xy; ax.fill(x,y,color='white'); ax.plot(x,y,'k-',lw=1.2)
    ax.set_title(f"{key}: {len(records)} Ages records\nWeighted year {p['construction_year_estimate']}; source range {p['construction_year_min']}-{p['construction_year_max']}",fontsize=10)
    ax.set_aspect('equal'); ax.set_xticks([]); ax.set_yticks([])
fig.suptitle('Original OSM boundary (black) with source years on intersecting Ages parts\nWeighted estimates describe parts; they are not exact construction dates',fontsize=12)
fig.tight_layout(rect=(0,0,1,.88)); path=BASE/'reports/buildings-enriched-aggregation-examples.png'; fig.savefig(path,dpi=140); print(str(path))
