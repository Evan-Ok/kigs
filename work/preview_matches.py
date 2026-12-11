from merge_buildings import *
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
old,current,rows,og,ag,aw,repairs=load()
analysis=json.loads((ROOT/'work/merge_match_analysis.json').read_text(encoding='utf-8'))
accepted=analysis['accepted_pairs']; med=sorted([p for p in accepted if p['confidence']=='medium'],key=lambda p:p['iou'])
high=sorted([p for p in accepted if p['confidence']=='high'],key=lambda p:p['iou'])
selected=[med[0],med[len(med)//4],med[len(med)//2],med[-1],high[0],high[len(high)//2]]
matched={p['osm_index'] for p in accepted}
unresolved=[pairs[0] for i,pairs in analysis['candidates_by_osm'].items() if int(i) not in matched and pairs and pairs[0]['iou']>.35]
unresolved.sort(key=lambda p:p['iou'],reverse=True)
selected+=unresolved[:3]
fig,axes=plt.subplots(3,4,figsize=(16,12))
def draw(ax,g,color,label):
    for poly in ([g] if g.geom_type=='Polygon' else g.geoms):
        if poly.geom_type!='Polygon': continue
        x,y=poly.exterior.xy; ax.plot(x,y,color=color,lw=1.5,label=label); label=None
        for ring in poly.interiors:
            x,y=ring.xy; ax.plot(x,y,color=color,lw=1)
for n,ax in enumerate(axes.flat):
    if n<len(selected):
        p=selected[n]; i,j=p['osm_index'],p['age_index']; draw(ax,og[i],'#1768ac','OSM'); draw(ax,ag[j],'#d2691e','Ages')
        ax.set_title(f"{p.get('confidence','REVIEW')} | IoU {p['iou']:.2f}\n{current[i]['properties']['building_id']} / ages {rows[j]['fid']}",fontsize=9)
    else:
        g=analysis['split_group_candidates'][n-len(selected)]; j=g['age_index']
        for p in g['members']: draw(ax,og[p['osm_index']],'#1768ac','OSM')
        draw(ax,ag[j],'#d2691e','Ages'); ax.set_title(f"REVIEW split | {len(g['members'])} OSM pieces\nages {rows[j]['fid']}",fontsize=9)
    ax.set_aspect('equal'); ax.ticklabel_format(style='plain',useOffset=True); ax.tick_params(labelsize=7)
    if n==0: ax.legend(fontsize=8)
fig.suptitle('Building contour matching: blue = OSM, orange = Ages\nLocal metric CRS EPSG:32636; accepted pairs and unresolved examples',fontsize=14)
fig.tight_layout(rect=(0,0,1,.95)); dest=BASE/'reports/buildings-enriched-match-examples.png'
fig.savefig(dest,dpi=130); print(str(dest))
