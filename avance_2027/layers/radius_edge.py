"""One support at which six square-root lengths are insufficient."""
from pathlib import Path
import numpy as np
from itertools import combinations
from math import isqrt
import importlib.util
here=Path(__file__).resolve().parent
spec=importlib.util.spec_from_file_location('stream',here/'extension_check.py')
stream=importlib.util.module_from_spec(spec)
spec.loader.exec_module(stream)
if not __debug__: raise RuntimeError('Assertions required')
def direct(name,r,lengths):
    need=(r+39)//40
    parts=[]
    for a,b,raw in stream.stream(here/name):
        if a>r: break
        if b<=r-7*isqrt(r): continue
        parts.append(np.pad(raw,((0,0),(0,64-raw.shape[1]))))
    data=np.concatenate(parts)
    a,b=data[:,:2].T
    live=data[(a<=r)&(b>=r)]
    if r==17868841:
        assert len(live)==1897 and (live[:,26]>=2).sum()==17
        assert not np.any((live[:,26]>=2)&(live[:,2]>=9303))
        assert stream.odd_sieve(10000)[9302]==96601
    results=[]
    for j in lengths:
        x=r-j+1
        weights=np.maximum(0,np.minimum(b,r)-np.maximum(a,x)+1)
        if r==17868841:
            assert weights[data[:,26]>=2].sum(dtype=np.int64)==(446721 if j==26735 else 446738)
            assert weights[data[:,2]>=9303].sum(dtype=np.int64)==683179
        values={}
        for k in range(2,64):
            lo,hi=0,int(data[:,k].max())+1
            while lo+1<hi:
                c=(lo+hi)//2
                if int(weights[data[:,k]>=c].sum(dtype=np.int64))>=need: lo=c
                else: hi=c
            if lo: values[k]=lo
        pairs=[(k,l) for k,l in combinations(values,2)
               if not np.any((live[:,k]>=values[k])&(live[:,l]>=values[l]))]
        if j==lengths[0]:
            assert not pairs
            if r==17866322:
                assert np.all((live[:,2]<9302)|(live[:,4]<102)|(live[:,41]<1))
                assert values[2]==9302 and values[4]==102 and values[41]==1
        else: assert pairs
        results.append((j,x,len(live),len(values),pairs,values))
    return results
for r,lengths in [(17866322,(6*isqrt(17866322),7*isqrt(17866322))),(17868841,(26735,26736))]:
    first=direct('islands_400_15990001.bin',r,lengths)
    assert first==direct('islands_525_15999991.bin',r,lengths)
    for j,x,n,k,pairs,v in first:
        print(r,j,x,n,k,(r+39)//40,len(pairs),[(i,v[i],t,v[t]) for i,t in pairs[:5]])
