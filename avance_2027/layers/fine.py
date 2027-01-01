"""Recheck the hardest coverage blocks with exact tail costs and counts."""
from pathlib import Path
import numpy as np
from math import prod,isqrt
from collections import Counter
import json,importlib.util
here=Path(__file__).resolve().parent
def load(name):
    spec=importlib.util.spec_from_file_location(name,here/(name+'.py'))
    out=importlib.util.module_from_spec(spec)
    spec.loader.exec_module(out)
    return out
smallest=load('cover_degree').smallest
if not __debug__: raise RuntimeError('Assertions required')
def run():
    data=json.loads((here/'cover_degree.json').read_text())
    rows=np.load(here/'support_8000000.npz')['rows']
    P=load('support').primes_for(8000001)
    R=[1]
    for p in P[:int(rows[:,2].max())]: R.append(R[-1]*p)
    A,B=rows[:,:2].T
    V=rows[:,2:]
    H=(np.bincount(A,minlength=8000002)-np.bincount(B+1,minlength=8000002)).cumsum().cumsum()
    assert H[8000000]==10594415422
    def block(x,y):
        active=V[(A<=y)&(B>=x)]
        # Divide out common factors before exact comparisons.
        low=active.min(axis=0)
        choices=[{t:R[t]//R[a] for t in np.unique(col)} for a,col in zip(low,active.T)]
        F=prod(R[t] for t in low)*min(prod(w[t] for w,t in zip(choices,v)) for v in active)
        d=1
        roof=V[A<=y].max(axis=0)
        U=prod(R[t] for t in roof)
        while F*prod(P[x-d:x])<=U: d+=1
        m=int((H[x:y+1]-H[x-d:y-d+1]).max())
        z=x-5*isqrt(x)+1
        idx=(B>=z)&(A<=x)
        sample=V[idx]
        w=(np.minimum(B[idx],x)-np.maximum(A[idx],z)+1).astype(np.int64)
        quant=[]
        for col in sample.T:
            counts=np.zeros(col.max()+1,np.int64)
            np.add.at(counts,col,w)
            quant.append(len(counts)-1-counts[::-1].cumsum().searchsorted(m))
        terms=smallest(active,np.array(quant))
        for k,i in terms: assert w[sample[:,k-2]>=i].sum()>=m
        return [x,y,d,m,terms]
    refined=[]
    for x,y,m,terms in data:
        if len(terms)>2: refined.append(block(x,y))
    print(Counter(len(row[-1]) for row in refined),[t for t in refined if len(t[-1])>3][:3],flush=True)
    (here/'fine.json').write_text(json.dumps(refined))
if __name__=='__main__': run()
