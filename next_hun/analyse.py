# Round analysis: every probe so far, against the map and against controls.
#   python next_hun/analyse.py
import os,sys,json,glob
import numpy as np
HERE=os.path.dirname(os.path.abspath(__file__));sys.path.insert(0,HERE)
Z=np.load(os.path.join(HERE,'map_scan.npz'));Ds,rel=Z['Ds'],Z['rel']
Zl=np.load(os.path.join(HERE,'map_scan_low.npz'))
def map_rel(D):
    if D>=Ds[0]:return float(np.interp(np.log(D),np.log(Ds),rel))
    return float(np.interp(np.log(D),np.log(Zl['Ds']),Zl['rel'])) if D>=Zl['Ds'][0] else float('nan')
ctrl=set()
for l in open(os.path.join(HERE,'fallback.txt')):
    if 'control' in l:ctrl.add(float(l.split()[0]))
for l in open(os.path.join(HERE,'queue.txt')):
    if 'control' in l and not l.startswith('#'):ctrl.add(float(l.split()[0]))
ctrl|={81880.0,76139.0,20315.0,28209.0,36766.0,102492.0}   # controls queued by hand
rows=[]
for f in glob.glob(os.path.join(HERE,'results','probe_*.json')):
    d=json.load(open(f));s=d['summary'];R=[r for r in d['records'] if r['record'] and r.get('gain_est') is not None]
    if not R:continue
    b=min(R,key=lambda r:r['gain_est']);bx=min(R,key=lambda r:r['gain_exact'])
    rows.append(dict(D=s['D'],tag=s['tag'],map=map_rel(s['D']),control=s['D'] in ctrl,recs=len(R),gain=b['gain_est'],sd=b['gain_sd'],
        gL=b['gain_est']/max(b['L'],1),exact_min=bx['gain_exact'],open=sum(r['gain_exact']<0 for r in R),certain=all(r['certain'] for r in R),
        L=b['L'],misses=b['misses'],first=b['first_level_ahead'],swap=b['swap'],sec=s['sec_total'],digits=b['digits'],
        median_gain=float(np.median([r['gain_est'] for r in R]))))
rows.sort(key=lambda r:r['D'])
print(f"{'probe':>34} {'map':>6} {'ctl':>3} {'recs':>4} {'best gain':>10} {'sd':>5} {'gain/L':>6} {'exact min':>9} {'open':>4} {'L':>5} {'misses':>7}  swap / misses by first level ahead")
for r in rows:
    print(f"{r['tag']:>34} {r['map']:6.2f} {'C' if r['control'] else '':>3} {r['recs']:4d} {r['gain']:10.0f} {r['sd']:5.0f} {r['gL']:6.1f} {r['exact_min']:9d} {r['open']:4d} {r['L']:5d} {r['misses']:7.0f}  {r['swap']} {dict(sorted(r['first'].items(),key=lambda kv:int(kv[0])))} {'' if r['certain'] else 'NOT-CERTAIN'} {r['sec']}s")
m=[r for r in rows if not r['control'] and r['D']>46000];c=[r for r in rows if r['control']]
if m and c:print(f"R2: median gain/L, map picks {np.median([r['gL'] for r in m]):.1f} ({len(m)}) vs controls {np.median([r['gL'] for r in c]):.1f} ({len(c)})")
if len(rows)>3:
    x=np.array([r['map'] for r in rows if r['D']>46000]);y=np.array([r['gL'] for r in rows if r['D']>46000])
    if len(x)>3:print(f"corr(map, gain/L) beyond 46,000 digits: {np.corrcoef(x,y)[0,1]:.2f} over {len(x)} probes")
