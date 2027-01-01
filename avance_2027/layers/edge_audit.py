"""Recompute the tight example directly from primes and reverse-profile DP."""
from pathlib import Path
import importlib.util
import numpy as np
from math import isqrt
from itertools import combinations
here=Path(__file__).resolve().parent
spec=importlib.util.spec_from_file_location('reverse',here/'reverse.py')
rev=importlib.util.module_from_spec(spec)
spec.loader.exec_module(rev)
if not __debug__: raise RuntimeError('Assertions required')
r=17868841
K=r+1024
P=rev.islands.compact(K+256)
code=rev.islands.r
upper=code.stream(P,code.u.packet.births(P,K,128))
lower=code.stream(P,code.u.forced(P,K,128))
rows,n=rev.calculate(P,lower,upper,r-26736+1,r)
A,B=rows[:,:2].T
V=rows[B==r]
assert len(V)==1897 and P[9302]==96601
for length in [26735,26736]:
    w=B-np.maximum(A,r-length+1)+1
    assert w.min()>=0
    q=[]
    counts=[]
    for col in rows[:,2:].T:
        ids=np.argsort(col)[::-1]
        idx=w[ids].cumsum(dtype=np.int64).searchsorted((r+39)//40)
        largest=int(col[ids[idx]])
        if not largest: break
        q.append(largest)
    assert len(q)==40
    wins=[(i,j) for i,j in combinations(range(2,42),2) if np.all((V[:,i]<q[i-2])|(V[:,j]<q[j-2]))]
    assert len(wins)==(0 if length==26735 else 4)
    t=int(w[rows[:,26]>=2].sum(dtype=np.int64))
    assert t==(446721 if length==26735 else 446738)
    assert int(w[rows[:,2]>=9303].sum(dtype=np.int64))==683179
    print('reverse audit',r,length,n,len(V),t,wins,flush=True)
