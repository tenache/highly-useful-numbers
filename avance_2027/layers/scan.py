"""Whole-stalk certificates with one absent prime power. No global h table."""
import importlib.util
import sys,os,json
from math import prod
from pathlib import Path
from time import monotonic
import numpy as np
if not __debug__: raise RuntimeError("Run without -O.")
HERE=Path(__file__).resolve().parent
spec=importlib.util.spec_from_file_location('support',HERE/'support.py')
support=importlib.util.module_from_spec(spec)
spec.loader.exec_module(support)

def atomic(name,text):
    path=HERE/name
    t=path.with_suffix('.partial'+path.suffix)
    t.write_text(text,encoding="utf-8")
    os.replace(t,path)

def guaranteed_digits(P,K):
    # Lower bound R_(K+1) by a power of 2. Conservative decimal conversion.
    assert 2**100000>10**30102
    bits=sum(prod(P[i:min(i+512,K+1)]).bit_length()-1 for i in range(0,K+1,512))
    return (bits*30102)//100000

def frequency(A,B,V,a,ids):
    # Count events with a strictly higher level, only in the relevant
    # window of births. No mask intersection or complete h calculation.
    K=int(B.max())
    order=np.argsort(A,kind='stable')
    starts=A[order]
    ends=B[order]
    best=np.zeros(len(A),np.int64)
    lev=np.zeros(len(A),np.int16)
    for k,col in enumerate(V.T,2):
        values=col[order]
        min_birth=np.full(int(col.max())+2,K+1,np.int32)
        np.minimum.at(min_birth,values,starts)
        min_birth=np.minimum.accumulate(min_birth[::-1])[::-1]
        targets=ids[np.argsort(col[ids],kind='stable')]
        cuts=1+np.flatnonzero(np.diff(col[targets]))
        for jj in np.split(targets,cuts):
            v=int(col[jj[0]])
            x=int(min_birth[v+1])
            y=int(a[jj].max())
            if x>y: continue
            j=jj[a[jj]>=x]
            sl=slice(int(starts.searchsorted(x)),int(starts.searchsorted(y,side='right')))
            more=values[sl]>v
            first=starts[sl][more]-x
            last=np.minimum(ends[sl][more],y)-x+1
            L=y-x+2
            diff=np.bincount(first,minlength=L)-np.bincount(last,minlength=L)
            misses=diff.cumsum().cumsum()[a[j]-x]
            keep=misses>best[j]
            best[j[keep]]=misses[keep]
            lev[j[keep]]=k
    return best,lev

def ceiling(A,V,K,R):
    # The repeated part increases only at the first time a level reaches j.
    changes={}
    for col in V.T:
        first=np.full(int(col.max())+1,K+1,np.int32)
        np.minimum.at(first,col,A)
        for t,start in enumerate(np.minimum.accumulate(first[::-1])[::-1][1:],1):
            s=int(start)
            changes[s]=changes.get(s,1)*(R[t]//R[t-1])
    C=[1]*(K+1)
    cuts=sorted(changes)
    c=1
    for start,stop in zip(cuts,cuts[1:]+[K+1]):
        c*=changes[start]
        C[start:stop]=[c]*(stop-start)
    return C

def setup(K):
    with np.load(HERE/("support_%d.npz"%K),allow_pickle=False) as data:
        rows=data["rows"]
    A,B=rows[:,:2].T
    V=np.ascontiguousarray(rows[:,2:],dtype=np.int16)
    assert np.array_equal(rows[:,2:],V)
    assert (A>0).all() and (A<=B).all() and B.max()==K and (A>=V[:,0]).all()
    assert V.min()>=0 and np.all(V[:,:-1]>=V[:,1:])
    live=np.cumsum(np.bincount(A,minlength=K+2)-np.bincount(B+1,minlength=K+2))[:-1]
    assert live[1:].min()>0 and live[0]==0
    P=support.primes_for(K+1)
    R=[1]
    for p in P[:V.max()]: R.append(R[-1]*p)
    a=np.maximum(A,10000)
    ids=np.flatnonzero(a<=B)
    with np.load(HERE.parent/'intervals_1000000.npz',allow_pickle=False) as data:
        support.compare_through(rows,data['rows'],9999)
    return A,B,V,live,P,R,a,ids

def scan(K):
    t0=monotonic()
    A,B,V,live,P,R,a,ids=setup(K)
    C=ceiling(A,V,K,R)
    print("Intervals",len(A),"active above threshold",len(ids),"max layer",max(live),flush=True)
    miss,lev=frequency(A,B,V,a,ids)
    print("Frequency scan",round(monotonic()-t0,1),"s",flush=True)
    count=int(live.sum())+1
    cert=np.zeros((len(ids),5),dtype=np.int64)
    worst=None
    worst_fixed=None
    failures=[]
    maximum=0
    largest_id=None
    previous=0
    fixed=0
    for z,idx in enumerate(ids.tolist()):
        f=prod(R[t] for t in V[idx])
        assert previous<f
        previous=f
        x,y=int(a[idx]),int(B[idx])
        power=P[int(V[idx,int(lev[idx])-2])] if lev[idx] else 0
        # Find the smallest safe offset using whole-stalk endpoint bounds.
        d=1
        tail=P[x-1]
        while f*tail<=C[y-d]:
            d+=1
            assert d<=x
            tail*=P[x-d]
        width=int(live[x-d+1:y+1].max())
        budget=d*width
        m=int(miss[idx])
        if d>maximum:
            maximum=d
            largest_id=idx
        if worst is None or m*worst[1]<worst[0]*budget:
            worst=[m,budget,idx,x,y,power,int(lev[idx]),d,width]
        if d<=14:
            cost=14*int(live[x-13:y+1].max())
            if cost<=m: fixed+=1
        if budget>m:
            failures.append([idx,x,y,m,budget,d])
        cert[z]=idx,d,lev[idx],m,width
        if z%100000==99999: print("checked",z+1,round(monotonic()-t0,1),"s",flush=True)
    path=HERE/("cert_%d.npz"%K)
    tmp=path.with_suffix('.partial.npz')
    np.savez_compressed(tmp,cert=cert)
    os.replace(tmp,path)
    out=dict(K=K,last_prime=P[K-1],guaranteed_digits=guaranteed_digits(P,K),hcn=count,
             stalks=len(A),targets=len(ids),large_hcn=int(live[10000:].sum()),
             max_layer=int(live.max()),max_offset=maximum,max_offset_id=largest_id,
             fixed14=fixed,worst=worst,failures=len(failures),first_failures=failures[:10])
    atomic("scan_%d.json"%K,json.dumps(out,indent=2))
    print("Scan",out,round(monotonic()-t0,1),"s",flush=True)
    return out

if __name__=="__main__": scan(int(sys.argv[1]))
