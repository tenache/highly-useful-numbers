"""Integer exchange bounds for the repeated part of any HCN."""
from math import prod
from collections import defaultdict, Counter
from bisect import bisect_right
from pathlib import Path
import importlib.util
import numpy as np
here=Path(__file__).resolve().parent
spec=importlib.util.spec_from_file_location('scan',here/'scan.py')
scan=importlib.util.module_from_spec(spec)
spec.loader.exec_module(scan)

def demand(a,b):
    return ((a-1)//b).bit_length()

def births(P,K,J):
    # For each possible k and c, necessary conditions for p_c^k.
    widths,_=scan.support.rectangle(P,K)
    assert len(P)>=K+J
    changes=defaultdict(lambda:1)
    prior=[0]*widths[0]
    for k,width in enumerate(widths,2):
        tests=[]
        for j in range(1,min(J,width)+1):
            g=demand((k+1)**j,k**j)
            if not tests or g*tests[-1][0]<j*tests[-1][1]:
                tests.append((j,g))
        vertical=[(b,demand(k+1,k-b+1)) for b in range(2,k)]
        last=0
        for c in range(1,width+1):
            p=P[c-1]
            last=max(last,c,prior[c-1])
            for amount,g in [(prod(P[c-j:c]),g) for j,g in tests if j<=c]+[(p**b,g) for b,g in vertical]:
                if amount<=prod(P[last:last+g]): continue
                lo,hi=last,K+1
                while hi-lo>1:
                    m=(lo+hi)//2
                    if amount<=prod(P[m:m+g]): hi=m
                    else: lo=m
                last=hi
                if last>K: break
            prior[c-1]=last
            if last<=K: changes[last]*=p
    return changes

def run(K=8000000,J=128):
    A,B,V,live,P,R,a,ids=scan.setup(K)
    if len(P)<K+J: P=scan.support.primes_for(K+J)
    changes=births(P,K,J)
    cuts=sorted(changes)
    U=[1]
    for x in cuts: U.append(U[-1]*changes[x])
    cert=np.load(here/('cert_%d.npz'%K))['cert']
    assert np.array_equal(cert[:,0],ids)
    hist=Counter()
    bad=[]
    worst=None
    for i,d0,k,miss,_ in cert.tolist():
        x,y=int(a[i]),int(B[i])
        f=prod(R[t] for t in V[i])
        d=1
        tail=P[x-1]
        while f*tail<=U[bisect_right(cuts,y-d)]:
            d+=1
            assert d<=x
            tail*=P[x-d]
        assert d>=d0
        budget=d*int(live[x-d+1:y+1].max())
        row=[i,x,y,d0,d,miss,budget]
        if worst is None or miss*worst[-1]<budget*worst[-2]: worst=row
        if budget>miss: bad.append(row)
        if x in (14200,5286860) and d0 in (7,9): print(row,flush=True)
        hist[d]+=1
    print('worst',worst,'bad',len(bad),bad[:3],bad[-3:],'hist',sorted(hist.items()),flush=True)
if __name__=='__main__': run()
