"""Trial 01: potential street conflicts on residential sections 1.5.0. Python QGIS."""
from pathlib import Path
import numpy as np
import collections, json, hashlib, csv, io

root=Path(__file__).resolve().parents[1]/'outputs/spb-geodata'
src=root/'layers/residential-sections__spb-center__v1.5.0.geojson'
raw=src.read_bytes()
assert hashlib.sha256(raw).hexdigest()=='b4aa5500a5cb2d892529955d62b52659ad7aa178543ae0ca877311cd671b0a2c'
doc=json.loads(raw)
p=[f['properties'] for f in doc['features']]
assert len(p)==len({r['section_id'] for r in p})==2007

def col(k):
    return np.array([r[k] for r in p],float)

def pct(x):
    # Mid-distribution rank over all sections with data for this indicator.
    m=np.isfinite(x)
    _,inv,counts=np.unique(x[m],return_inverse=True,return_counts=True)
    y=np.full(len(x),np.nan)
    y[m]=((counts.cumsum()-counts*.5)/m.sum())[inv]
    return y

def norm(x):
    assert np.nanmin(x)>=0
    return x/(1+x)

def rounded(v):
    return round(float(v),7) if np.isfinite(v) else None

# Replicate the initial calculation, excluding bars from the background mix.
T=(pct(col('choice'))+pct(col('choice_800')))/2
other=col('poi_window')-col('bars_window')
reference=(col('poi_count')-col('bars_count')).sum()/col('length_m').sum()
A=.4*norm(other/col('window_m')/reference)+.4*norm(col('night_index'))+.2*norm(col('bars_index'))
M=np.where(np.isfinite(col('street_width_m')),1+.1*np.clip((col('hw_ratio')-1)/.5,-1,1),1)
assert np.all(np.isfinite(M))
prior=(T+A)/2*M
pr=pct(col('pop_index'))
fr=pct(col('res_win_pct'))
exposure=pr+fr-1
mult=1+.20*exposure
final=prior*mult
valid=np.isfinite(final)
base=np.where(valid,prior,np.nan)
delta=final-base
assert np.nanmin(mult)>=.80 and np.nanmax(mult)<=1.20
assert np.isfinite(prior).sum()==1870 and valid.sum()==1869
assert abs(np.nanmedian(prior)-.422111605945778)<1e-8
assert np.all(M[~np.isfinite(col('hw_ratio'))]==1)
def band(x):
    return np.digitize(x,[.2,.4,.6,.8])+1

cols=dict(k_transit=T,k_activity=A,k_hw=M,pop_rank=pr,front_rank=fr,k_res=mult,
          k_before=base,k_conflict=final,k_change=delta)
for i,r in enumerate(p):
    r.update({k:rounded(x[i]) for k,x in cols.items()})
    flags=[]
    if not np.isfinite(T[i]):flags.append('no_transit')
    if not np.isfinite(A[i]):flags.append('no_hours')
    elif r['hours_known']<5:flags.append('few_hours')
    if not np.isfinite(mult[i]):flags.append('no_front')
    if r['win_unknown_m']>0:flags.append('partial_front')
    if r['hw_ratio'] is None:flags.append('no_hw')
    elif r['width_status']=='review' and r['street_width_m'] is not None:flags.append('width_review')
    r.update(k_class=int(band(final[i])) if valid[i] else None,k_flags=','.join(flags) or None)
    if valid[i]:
        assert abs(r['k_conflict']-r['k_before']*r['k_res'])<2e-7
        assert r['k_class']==band(r['k_conflict'])
    else:
        assert r['k_conflict'] is None and r['k_change'] is None and r['k_before'] is None

def top(q):
    return set(np.where(q>=np.nanpercentile(q,90))[0])
def summary(q):
    return dict(p10_p50_p90_max=np.nanpercentile(q,[10,50,90,100]).round(6).tolist(),
                by_class=np.bincount(band(q[valid]),minlength=6)[1:].tolist(),top=len(top(q)))
stats=dict(n=len(p),paired=int(valid.sum()),before=summary(base),after=summary(final),
           source_sha256=hashlib.sha256(raw).hexdigest(),
           spearman_pop_front=float(np.corrcoef(pct(col('pop_index')[valid]),pct(col('res_win_pct')[valid]))[0,1]),
           missing=int(sum(~valid)),flags_valid=collections.Counter(
           f for i,r in enumerate(p) if valid[i] and r['k_flags'] for f in r['k_flags'].split(',')),
           top_overlap={str(w):len(top(final)&top(base*(1+w*exposure))) for w in [0,.1,.3]},
           class_changes=dict(up=int(sum(band(final[valid])>band(base[valid]))),
                              down=int(sum(band(final[valid])<band(base[valid])))))
assert sum(stats['after']['by_class'])==stats['paired']
stats['top_after_by_name']=collections.Counter(p[i]['name'] for i in sorted(top(final))).most_common()
print({k:v for k,v in stats.items() if k!='top_after_by_name'})
print(stats['top_after_by_name'][:10])
doc['name']='residential-conflict-trial-01'
prefix=root/'reports'/doc['name']
def save(suffix,data):
    path=Path(str(prefix)+suffix)
    if not path.exists():
        with path.open('xb') as fd:fd.write(data)
    assert path.read_bytes()==data
data=(json.dumps(doc,ensure_ascii=False,separators=(',',':'),allow_nan=False)+'\n').encode()
for x,y in zip(json.loads(raw)['features'],json.loads(data)['features'],strict=True):
    assert x['geometry']==y['geometry'] and x['properties'].items()<=y['properties'].items()
save('.geojson',data)
stats['sha256']=hashlib.sha256(data).hexdigest()
save('.json',(json.dumps(stats,ensure_ascii=False,indent=2)+'\n').encode())
buf=io.StringIO()
fields=['section_id','name','length_m','window_m','hours_known','win_unknown_m','pop_win_100m','res_win_pct',
        *cols,'k_class','k_flags']
out=csv.DictWriter(buf,fieldnames=fields,extrasaction='ignore',delimiter=';')
out.writeheader()
out.writerows(sorted(p,key=lambda q:-(q['k_conflict'] if q['k_conflict'] is not None else -1)))
save('.csv',buf.getvalue().encode('utf-8-sig'))
