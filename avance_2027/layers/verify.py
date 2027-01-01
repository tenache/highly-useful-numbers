"""Verify the stored whole-stalk witnesses by direct interval summation."""
from pathlib import Path
from math import prod,isqrt
from time import monotonic
import json,sys,os
import numpy as np
if not __debug__: raise RuntimeError("Run without -O.")
HERE=Path(__file__).resolve().parent

def primes(N):
    flags=np.ones(N+1,bool)
    flags[:2]=False
    for p in range(2,isqrt(N)+1):
        if flags[p]: flags[p*p::p]=False
    return np.flatnonzero(flags).tolist()

def main(K):
    begin=monotonic()
    report=json.loads((HERE/("scan_%d.json"%K)).read_text())
    with np.load(HERE/("support_%d.npz"%K),allow_pickle=False) as data:
        raw=data['rows']
    with np.load(HERE/("cert_%d.npz"%K),allow_pickle=False) as data:
        cert=data['cert']
    A,B=raw[:,:2].T
    V=raw[:,2:]
    assert np.all((0<A)&(A<=B)&(B<=K)&(V[:,0]<=A))
    assert np.all(V[:,:-1]>=V[:,1:]) and V.min()>=0 and B.max()==K
    f,d,k,miss,width=cert.T
    assert np.array_equal(f,np.flatnonzero(B>=10000))
    assert np.all((k>=2)&(k<=V.shape[1]+1))
    a=np.maximum(10000,A[f])
    b=B[f]
    assert np.all((d>=1)&(d<=a))
    assert report['targets']==len(f) and report['hcn']==1+int((B-A+1).sum())
    assert report['large_hcn']==int((b-a+1).sum())
    P=primes(report['last_prime']+200)
    assert P[K-1]==report['last_prime']
    R=[1]
    for p in P[:V.max()]: R.append(R[-1]*p)
    # Distinct exact digit lower bound via sums of floors of block logs.
    # This proves independently that every integer up to the stated
    # digit cutoff has at most K different prime factors.
    assert 2**1000000>10**301029
    bitbound=sum(prod(P[i:min(i+1024,K+1)]).bit_length()-1 for i in range(0,K+1,1024))
    assert int(report['guaranteed_digits'])*1000000<=301029*bitbound
    order=np.argsort(A,kind='stable')
    sa=A[order]
    sb=B[order]
    sv=V[order]
    steps=np.arange(K+1)
    live=sa.searchsorted(steps,'right')-np.sort(B).searchsorted(steps,'left')
    assert live[1:].min()>0 and live.max()==report['max_layer']
    # Prefix maxima by actual birth order, in place.
    for j in np.unique(k):
        col=sv[:,j-2]
        group=np.flatnonzero(k==j)
        level=V[f[group],j-2]
        maxlevel=int(col.max())
        last=np.full(maxlevel+1,len(col),dtype=np.int64)
        np.minimum.at(last,col,np.arange(len(col)))
        first=np.minimum.accumulate(last[::-1])[::-1]
        for v in np.unique(level):
            sub=group[level==v]
            t=int(first[v+1])
            z=int(sa.searchsorted(a[sub].max(),'right'))
            sl=slice(t,z)
            pick=col[sl]>v
            low=sa[sl][pick].astype(np.int64)
            high=sb[sl][pick].astype(np.int64)
            # Sum clipped lengths by counting the events before each query.
            # Sum of (x+1-L)_+ minus sum of (x-H)_+.
            top=a[sub].astype(np.int64)
            def sums(points,query):
                idx=points.searchsorted(query)
                return query*idx-np.r_[np.int64(0),np.cumsum(points)][idx]
            got=sums(low,top+1)-sums(np.sort(high),top)
            assert np.array_equal(got,miss[sub])
            for i in (sub[0],sub[-1]):
                direct=int(np.maximum(0,np.minimum(high,int(a[i]))+1-low).sum())
                assert direct==miss[i]
    print("Selected frequencies verified",len(f),round(monotonic()-begin,1),flush=True)
    np.maximum.accumulate(sv,axis=0,out=sv)
    end_index=sa.searchsorted(b-d,'right')-1
    assert end_index.min()>=0
    uncovered=[]
    previous=0
    for j,i in enumerate(f.tolist()):
        x,y,e=int(a[j]),int(b[j]),int(d[j])
        F=prod(R[w] for w in V[i])
        assert previous<F
        previous=F
        cap=prod(R[w] for w in sv[end_index[j]])
        assert cap<F*prod(P[x-e:x])
        assert width[j]==live[x-e+1:y+1].max()
        if miss[j]<e*width[j]: uncovered.append(i)
    assert len(uncovered)==report["failures"]
    print("All size bounds and layer widths verified. Uncovered",len(uncovered),flush=True)
    status=dict(checked=K,covered=len(f)-len(uncovered),uncovered=uncovered,
                guaranteed_digits=report["guaranteed_digits"],hcn=report["hcn"])
    out=HERE/("audit_%d.json"%K)
    tmp=out.with_suffix(".partial.json")
    tmp.write_text(json.dumps(status,indent=2),encoding="ascii")
    os.replace(tmp,out)
    print("Seconds",round(monotonic()-begin,1))
if __name__=="__main__": main(int(sys.argv[1]))
