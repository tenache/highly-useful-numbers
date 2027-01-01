"""Can two prime powers ever suffice for every HCN at a fixed support?"""
from pathlib import Path
import numpy as np
from itertools import combinations
from math import prod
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
    data=json.loads((here/'fine.json').read_text())
    rows=np.load(here/'support_8000000.npz')['rows']
    P=load('support').primes_for(8000001)
    R=[1]
    for p in P[:int(rows[:,2].max())]: R.append(R[-1]*p)
    A,B=rows[:,:2].T
    V=rows[:,2:]
    found={}
    for x,y,d,m,t in data:
        if len(t)<3: continue
        for r in sorted(set([x,y,(x+y)//2])):
            active=(A<=r)&(B>=r)
            v=V[active]
            prior=A<=r
            roof=V[prior].max(axis=0)
            if len(smallest(v,roof))==3:
                print('even for threshold one',r,flush=True)
                found['one']=r
            low=v.min(axis=0)
            options=[{i:R[i]//R[a] for i in np.unique(col)} for a,col in zip(low,v.T)]
            F=prod(R[t] for t in low)*min(prod(w[t] for w,t in zip(options,row)) for row in v)
            d=1
            while prod(R[t] for t in V[A<=r-d].max(axis=0))>=F*prod(P[r-d:r]): d+=1
            w=np.maximum(0,np.minimum(B,r)-A+1)
            m=int((w-np.maximum(0,np.minimum(B,r-d)-A+1)).sum(dtype=np.int64))
            quant=[]
            for col in V[prior].T:
                counts=np.zeros(col.max()+1,np.int64)
                np.add.at(counts,col,w[prior])
                quant.append(len(counts)-1-counts[::-1].cumsum().searchsorted(m))
            q=np.array(quant)
            terms=smallest(v,q)
            if len(terms)>2 and 'exact' not in found:
                pairs=[]
                levels=np.flatnonzero(q>0)
                for i,j in combinations(levels,2):
                    witness=np.flatnonzero(active&(V[:,i]>=q[i])&(V[:,j]>=q[j]))
                    assert len(witness)>0
                    pairs.append([int(i)+2,int(j)+2,int(witness[0])])
                found['exact']=dict(r=r,d=d,m=m,active=int(active.sum()),levels=len(levels),
                    terms=terms,thresholds=q.tolist(),pairs=pairs)
                print('exact',r,d,m,len(v),len(pairs),terms,flush=True)
            if 'exact' in found and 'one' in found: break
        if 'exact' in found and 'one' in found: break
        if x>100000 and 'exact' in found: break
    (here/'triple.json').write_text(json.dumps(found))
if __name__=='__main__': run()
