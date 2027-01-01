"""Optimize the coefficient of floor(sqrt(r)) for the common pair test."""
from pathlib import Path
from fractions import Fraction
from math import isqrt
import numpy as np
from itertools import combinations
import importlib.util
import time,sys,json
here=Path(__file__).resolve().parent
spec=importlib.util.spec_from_file_location('radius',here/'radius.py')
radius=importlib.util.module_from_spec(spec)
spec.loader.exec_module(radius)
if not __debug__: raise RuntimeError('Assertions required')
def pair(pool,x,y,length):
    z=y-length+1
    if x-z+1<length//2: return []
    a,b=pool[:,:2].T
    v=pool[(a<=y)&(b>=x)]
    m=(y+39)//40
    idx=(a<=x)&(b>=z)
    sample=pool[idx]
    w=(np.minimum(sample[:,1],x)-np.maximum(sample[:,0],z)+1).astype(np.int64)
    assert w.sum()>=m
    masks={}
    for k in range(2,64):
        col=sample[:,k]
        hist=np.zeros(int(col.max())+1,np.int64)
        np.add.at(hist,col,w)
        i=int(len(hist)-1-hist[::-1].cumsum().searchsorted(m))
        if i<=int(v[:,k].min()): continue
        mask=int.from_bytes(np.packbits(v[:,k]>=i).tobytes(),'little')
        for (j,h),prev in masks.items():
            if not mask&prev:
                return [[j,h],[k,i]]
        masks[k,i]=mask
    return []
def run(stop):
    score=Fraction(6)
    best=None
    evidence=[]
    def visit(pool,x,y):
        nonlocal score,best
        if time.monotonic()>stop: raise TimeoutError
        den=isqrt(x)
        length=int(score*den)
        win=pair(pool,x,y,length)
        if not win:
            if x<y:
                mid=(x+y)//2
                visit(pool,x,mid)
                visit(pool,mid+1,y)
                return
            lo,hi=length,7*den
            assert pair(pool,x,x,hi)
            while hi-lo>1:
                mid=(lo+hi)//2
                if pair(pool,x,x,mid): hi=mid
                else: lo=mid
            score=Fraction(hi,den)
            best=[x,hi,den]
            print('record',best,str(score),flush=True)
            win=pair(pool,x,x,hi)
            assert win and not pair(pool,x,x,hi-1)
        evidence.append([x,y,win])
    for x,y,pool in radius.pieces(525): visit(pool,x,y)
    assert best
    radius.check(evidence,score)
    result=dict(best=best,blocks=evidence)
    (here/'radius_max.json').write_text(json.dumps(result))
if __name__=='__main__': run(time.monotonic()+float(sys.argv[1]) if len(sys.argv)>1 else float('inf'))
