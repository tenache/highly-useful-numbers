"""Support-only size offsets and finite tests of the counting condition."""
from pathlib import Path
import importlib.util
from math import prod
from collections import defaultdict
from bisect import bisect_right
import numpy as np
here=Path(__file__).resolve().parent
spec=importlib.util.spec_from_file_location('packet',here/'packet.py')
packet=importlib.util.module_from_spec(spec)
spec.loader.exec_module(packet)
scan=packet.scan

def forced(P,K,J):
    widths,_=scan.support.rectangle(P,K)
    changes=defaultdict(lambda:1)
    for k,width in enumerate(widths,2):
        tests=[]
        for j in range(1,J+1):
            h=(((k+1)**j)//(k**j)).bit_length()-1
            if h and (not tests or h*tests[-1][0]>j*tests[-1][1]):
                tests.append((j,h))
        for c in range(1,width+1):
            start=K+1
            for cost,h,minimum in [(prod(P[c-1:c-1+j]),h,c-1+j+h) for j,h in tests]+[(P[c-1]**k,1,c+1)]:
                if minimum>=start or cost>=prod(P[start-1-h:start-1]): continue
                lo,hi=minimum-1,start-1
                while hi-lo>1:
                    m=(lo+hi)//2
                    if cost<prod(P[m-h:m]): hi=m
                    else: lo=m
                start=hi
            if start<=K: changes[start]*=P[c-1]
    return changes

def curve(changes):
    cuts=sorted(changes)
    vals=[1]
    for x in cuts: vals.append(vals[-1]*changes[x])
    return lambda r:vals[bisect_right(cuts,r)]

def run(K=8000000,J=128):
    A,B,V,live,P,R,a,ids=scan.setup(K)
    if len(P)<K+J: P=scan.support.primes_for(K+J)
    upper=packet.births(P,K,J)
    lower=forced(P,K,J)
    U,L=map(curve,(upper,lower))
    # Verify both inequalities against every observed endpoint via
    # level counts separately in an independent check if desired.
    cuts=sorted(set(upper)|set(lower)|{10000,K+1})
    events=[]
    for x,y in zip(cuts,cuts[1:]):
        if x<10000: continue
        d=1
        tail=P[x-1]
        while L(x)*tail<=U(x):
            d+=1
            assert d<=x
            tail*=P[x-d]
        events.append((x,y-1,d))
    # Refine the first band by simultaneous exchanges.
    spec2=importlib.util.spec_from_file_location('window',here/'window.py')
    win=importlib.util.module_from_spec(spec2)
    spec2.loader.exec_module(win)
    refined=win.check()
    print('intervals',len(events),'max',max(events,key=lambda e:e[2]),flush=True)
    offsets=np.zeros(K+1,np.int32)
    for x,y,d in events: offsets[x:y+1]=d
    for x,y,d,n in refined: offsets[x:y+1]=np.minimum(offsets[x:y+1],d)
    cert=np.load(here/('cert_%d.npz'%K))['cert']
    assert np.array_equal(cert[:,0],ids)
    H=np.cumsum(live)
    assert H.dtype.itemsize>=8
    # Only examine rows with small single-power margin.
    global_cost=int(offsets.max())*int(live.max())
    focus=cert[cert[:,3]<global_cost]
    print('focus',len(focus),flush=True)
    bad=[]
    fine=[]
    worst=None
    for i,d0,k,miss,_ in focus.tolist():
        x,y=int(a[i]),int(B[i])
        d=int(offsets[x:y+1].max())
        cost=d*int(live[x-d+1:y+1].max())
        row=[i,x,y,d0,d,miss,cost]
        if worst is None or miss*worst[-1]<cost*worst[-2]: worst=row
        if cost>miss:
            j=A<=x
            missing=np.any(V[j]>V[i],axis=1)
            exact=int((np.minimum(B[j][missing],x)-A[j][missing]+1).sum(dtype=np.int64))
            assert exact>=miss
            r=np.arange(x,y+1)
            loss=int((H[r]-H[r-offsets[r]]).max())
            fine.append(row+[exact,loss])
            if loss>exact: bad.append(fine[-1])
    out=dict(K=K,J=J,intervals=len(events),maximum=max(events,key=lambda e:e[2]),worst_focus=worst,
             refined=len(fine),first=fine[:3],last=fine[-3:],failures=len(bad),examples=bad[:5],
             offsets_at_examples=[int(offsets[r]) for r in (14200,5286860)])
    import json
    print(out,flush=True)
    scan.atomic('uniform_%d.json'%J,json.dumps(out,indent=2))
if __name__=='__main__': run()
