"""Verify the obstruction to one common pair at support 13728."""
import numpy as np
from pathlib import Path
from math import prod,isqrt
from itertools import combinations
here=Path(__file__).resolve().parent
if not __debug__: raise RuntimeError('Assertions required')
r=13728
rows=np.load(here/'support_8000000.npz')['rows']
a,b=rows[:,:2].T
V=rows[:,2:]
p=np.ones(200000,bool)
p[:2]=False
for i in range(2,isqrt(len(p))+1):
    if p[i]: p[i*i::i]=False
P=list(map(int,np.flatnonzero(p)))
R=[1]
for v in P[:r]: R.append(R[-1]*v)
live=V[(a<=r)&(b>=r)]
assert len(live)==337
minimum=R[r]*min(prod(R[t] for t in v) for v in live)
def lcm(s):
    return R[s]*prod(R[t] for t in V[a<=s].max(axis=0))
assert lcm(r-8)<minimum<=lcm(r-7)
w=np.maximum(0,np.minimum(b,r)-a+1)
needed=int((w-np.maximum(0,np.minimum(b,r-8)-a+1)).sum(dtype=np.int64))
assert needed==2718
maxima=[]
for col in V.T:
    lo,hi=0,int(col.max())+1
    while lo+1<hi:
        i=(lo+hi)//2
        if w[col>=i].sum(dtype=np.int64)>=needed: lo=i
        else: hi=i
    if not lo: break
    maxima.append(lo)
assert len(maxima)==24
for i,j in combinations(range(len(maxima)),2):
    assert np.any((live[:,i]>=maxima[i])&(live[:,j]>=maxima[j]))
print('276 pairs, none covers the layer. Required count',needed)
miss=np.zeros(len(live),bool)
for k,i in [(2,180),(4,15),(15,2)]:
    assert maxima[k-2]==i
    print(P[i-1],k,'count',w[V[:,k-2]>=i].sum(dtype=np.int64))
    miss|=live[:,k-2]<i
assert miss.all()
print('Triple covers',len(live))
import json
ids=[19802,19460,19751]
indices=np.flatnonzero((a<=r)&(b>=r))
where=[int(np.flatnonzero(indices==i)[0]) for i in ids]
absent=live[:,:len(maxima)]<np.array(maxima)
assert [(np.flatnonzero(absent[i])+2).tolist() for i in where]==[[4],[2,5],[3,15,16]]
assert np.all(absent[where].sum(axis=0)<=1)
demo=dict(masks=[sum((1<<j) for j,bad in enumerate(row) if bad) for row in absent],
          powers=[[P[t-1],k,int(w[V[:,k-2]>=t].sum(dtype=np.int64))] for k,t in enumerate(maxima,2)],
          examples=where)
import sys
if '--check-only' in sys.argv: assert json.loads((here/'three.json').read_text())==demo
else: (here/'three.json').write_text(json.dumps(demo))
