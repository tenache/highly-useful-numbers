"""Smallest sets of frequent powers with no common HCN in each block."""
import numpy as np
from pathlib import Path
from itertools import combinations
from collections import Counter
import json
here=Path(__file__).resolve().parent
if not __debug__: raise RuntimeError('Assertions required')
def smallest(V,v):
    # A set bit means the profile contains this power.
    masks={k:int.from_bytes(np.packbits(V[:,k]>=i).tobytes(),'little')
           for k,i in enumerate(v) if i and i>V[:,k].min()}
    for n in range(1,len(masks)+1):
        for ks in combinations(masks,n):
            bits=masks[ks[0]]
            for k in ks[1:]: bits&=masks[k]
            if bits==0:
                assert np.all(np.any(V[:,ks]<v[list(ks)],axis=1))
                return [[k+2,int(v[k])] for k in ks]
    raise ValueError('No cover')
def run():
    data=np.load(here/'chain_ranges_800_24_40_w-5.npz')
    X,Y,M,C,Z=[data[k] for k in ['X','Y','M','C','Z']]
    table=np.load(here/'islands_400_1000.npz')['rows']
    A,B=table[:,:2].T
    V=table[:,2:]
    assert (A[1:]>=A[:-1]).all()
    result=[]
    tally=Counter()
    for x,y,m,v,z in zip(X,Y,M,C,Z):
        mask=(A.searchsorted(y,side='right'))
        # B is not sorted. Its cumulative maximum gives a safe lower index.
        if not result: reached=np.maximum.accumulate(B)
        sl=slice(int(reached.searchsorted(z+1)),int(mask))
        alive=B[sl]>=x
        vals=V[sl]
        powers=smallest(vals[alive],v)
        weights=np.maximum(0,np.minimum(B[sl],x)-np.maximum(A[sl],z+1)+1)
        for k,i in powers:
            assert weights[vals[:,k-2]>=i].sum(dtype=np.int64)>=m
        tally[len(powers)]+=1
        result.append([int(x),int(y),int(m),powers])
    print(tally,'worst',max(result,key=lambda v:len(v[3])))
    (here/'cover_degree.json').write_text(json.dumps(result))
if __name__=='__main__': run()
