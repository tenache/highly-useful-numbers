"""Build the extended table, with a compact profile representation for checking."""
from pathlib import Path
from math import prod
from time import monotonic
import importlib.util
import numpy as np
if not __debug__: raise RuntimeError("Enable assertions (no -O).")
HERE=Path(__file__).resolve().parent
def load(module):
    spec=importlib.util.spec_from_file_location(module,HERE/(module+'.py'))
    obj=importlib.util.module_from_spec(spec)
    spec.loader.exec_module(obj)
    return obj

def shape(F,R):
    z=F
    v=[]
    while z>1:
        lo=1
        hi=(v[-1] if v else len(R)-1)+1
        while hi-lo>1:
            mid=(lo+hi)//2
            if z%R[mid]==0: lo=mid
            else: hi=mid
        z,r=divmod(z,R[lo])
        assert r==0
        v.append(lo)
    assert prod(R[t] for t in v)==F
    return v

def build(digits):
    alt=load('alternate')
    P=alt.primes_up_to(3000000)
    N=10**digits-1
    t=monotonic()
    table=alt.reconstruct(P,N,True)
    stamp=monotonic()
    print("Computed",len(table),"stalks",1+sum(b-a+1 for a,b in table.values()),"HCN including 1 in",round(stamp-t,1),"seconds",flush=True)
    _,W=alt.strip_bound(P,1,N)
    R=[1]
    for p in P[:W[0]]: R.append(R[-1]*p)
    rows=[]
    for f,(a,b) in table.items():
        v=shape(f,R)
        assert not v or (v[0]<=a and len(v)<=len(W) and all(t<=w for t,w in zip(v,W)))
        rows.append([a,b]+v+[0]*(len(W)-len(v)))
    mat=np.array(rows,dtype=np.int32)
    new=HERE/("intervals_%d.npz"%digits)
    if new.exists():
        with np.load(new,allow_pickle=False) as stored:
            assert np.array_equal(mat,stored['rows'])
        print("All compact rows reproduced.")
    else:
        np.savez_compressed(new,rows=mat)
    print("Saved",mat.shape,new.name,"elapsed",round(monotonic()-t,1),flush=True)
if __name__=="__main__":
    build(1000000)
