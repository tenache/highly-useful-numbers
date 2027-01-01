"""Audit the largest-prime replacement rule and its 17 exceptions.

Reads the compact HCN intervals, the archived list of double records and
the large witnesses. Run million.py and cover.py first to regenerate them.
"""
import numpy as np
from pathlib import Path
from math import gcd,prod,isqrt
from time import monotonic
from bisect import bisect_left,bisect_right
if not __debug__: raise RuntimeError("Enable assertions (no -O).")
HERE=Path(__file__).resolve().parent

def primes(N):
    sieve=np.ones(N+1,dtype=bool)
    sieve[:2]=False
    for p in range(2,isqrt(N)+1):
        if sieve[p]: sieve[p*p::p]=False
    return np.flatnonzero(sieve).tolist()

def totals(bucket):
    # The score at u is the sum of the initial buckets indexed by divisors of u.
    # Work in descending order so that every propagated weight is still original.
    for d in range(len(bucket)-1,0,-1):
        if bucket[d]:
            for u in range(2*d,len(bucket),d): bucket[u]+=bucket[d]
    return bucket

def ordinary(prefix,t,limit):
    hist=[0]*(limit+1)
    for d in prefix:
        j=d//gcd(d,t)
        if j<=limit: hist[j]+=1
    return totals(hist)

def early(P,R,V,lo,hi,F):
    cut=10**961
    K=bisect_left(R,cut)
    starts=lo.copy()
    nodes=[]
    parts=[]
    for f in np.flatnonzero(lo<K):
        a,b=int(lo[f]),int(hi[f])
        parts.append((a,b,F[f]))
        r=a
        while r<=b and r<K and R[r]*F[f]<cut:
            nodes.append((R[r]*F[f],r,int(f)))
            r+=1
        starts[f]=r
    nodes.sort()
    archive={int(n):int(h) for i,d,h,n in (s.split() for s in
        (HERE/'double_records.tsv').read_text().splitlines()[1:])}
    prefix=[1]
    passed=[(1,1)]
    best=1
    exceptions=[]
    wins=0
    for i,(n,r,f) in enumerate(nodes,1):
        assert n>prefix[-1]
        prefix.append(n)
        p=P[r-1]
        if F[f]%p==0:
            # Removing the last prime of 36 does not shorten its support.
            scores=ordinary(prefix,n//p,p)
            h=scores[p]
        else:
            assert V[f,0]<r
            # At tip r, t=R_(r-1) F. All HCN with tip >=r are
            # divisible by p, so cannot divide t*u with 1 <= u < p.
            buckets=[0]*p
            h=buckets[1]=1
            base=F[f]
            for a,b,G in parts:
                if a>r: continue
                need=G//gcd(G,base)
                if need==1: h+=min(b+1,r+1)-a
                if need<p: buckets[need]+=min(b+1,r)-a
            scores=totals(buckets)
        record=h>best
        best=max(best,h)
        value=max(scores[1:p])
        if value>=h:
            assert n not in archive
            wins+=1
            continue
        if n in archive:
            assert record and archive[n]==h
            passed.append((n,h))
            continue
        # The 17 exceptions to the P-test get an independent recount with
        # full HCN rather than repeated parts. Search for a small replacement.
        check=ordinary(prefix,n//p,p)
        assert scores[1:p]==check[1:p] and h==check[p]
        assert h==sum(n%d==0 for d in prefix)
        assert value==sum((n//p*scores.index(value,1,p))%d==0 for d in prefix)
        witness=None
        for q in range(2,p+1):
            if n%q: continue
            trial=ordinary(prefix,n//q,q-1)
            u=next((x for x in range(1,q) if trial[x]>=h),None)
            if u:
                witness=q,u,trial[u]
                break
        assert witness
        q,u,new=witness
        m=n//q*u
        assert 0<m<n and new==sum(m%d==0 for d in prefix) and new>=h
        exceptions.append([i,len(str(n)),p,h,value,q,u,new,int(record),n])
    assert dict(passed)==archive and len(passed)==107
    assert len(exceptions)==17 and sum(x[-2] for x in exceptions)==6
    cols="index_excl_1 digits P h best_last_prime remove insert rival_h record_among_hcn n"
    data="\t".join(cols.split())+"\n"+"".join("\t".join(map(str,row))+"\n" for row in exceptions)
    path=HERE/'seventeen.tsv'
    if path.exists(): assert path.read_text()==data
    else: path.write_text(data,encoding="ascii")
    print("Early HCN including 1",len(nodes)+1,"P replacements",wins,"HUN",len(passed),flush=True)
    for row in exceptions: print(*row[:-1])
    return starts,wins,len(nodes)+1

def late(P,V,lo,hi,F,starts):
    # No bit masks. Any loss occurs at a tip covered by a fitting interval.
    # The maximum overlap is attained at a or at one of the later births.
    order=np.argsort(lo,kind="stable")
    X,Y,W=lo[order],hi[order],V[order]
    running=np.maximum.accumulate(Y).tolist()
    births=X.tolist()
    seen=set()
    n=0
    for line in (HERE/'witness_1000000.txt').read_text().splitlines():
        f,a,b,u,loss,gain,*gs=map(int,line.split())
        assert 0<=f<len(lo) and f not in seen and starts[f]==a<=b==hi[f]
        assert a>V[f,0] and 1<=u<P[a-1] and len(gs)==len(set(gs))
        seen.add(f)
        begin=bisect_left(running,a)
        end=bisect_right(births,b)
        sl=slice(begin,end)
        fits=(Y[sl]>=a)&np.all(W[sl]<=V[f],axis=1)
        L=np.maximum(a,X[sl][fits])
        H=np.sort(Y[sl][fits])
        assert len(L)>0
        count=np.arange(1,len(L)+1)-np.searchsorted(H,L,side='left')
        assert int(count.max())==loss
        bonus=0
        for g in gs:
            assert 0<=g<len(lo) and lo[g]<a and F[f]%F[g]!=0 and F[f]*u%F[g]==0
            assert np.any(V[g]>V[f])
            bonus+=min(a,int(hi[g])+1)-int(lo[g])
        assert bonus==gain and gain>=loss
        n+=b-a+1
        if len(seen)%30000==0: print("Reviewed",len(seen),"witnesses",flush=True)
    assert seen==set(np.flatnonzero(starts<=hi)) and len(seen)==115080
    print(len(seen),"witnesses for",n,"HCN")
    return n

def main():
    t0=monotonic()
    P=primes(3000000)
    with np.load(HERE/'intervals_1000000.npz',allow_pickle=False) as data:
        raw=data['rows']
    assert raw.shape==(116153,43)
    lo,hi=raw[:,:2].T
    V=raw[:,2:]
    assert (0<lo).all() and (lo<=hi).all() and hi.max()<=len(P)
    assert (V[:,0]<=lo).all() and (V[:,:-1]>=V[:,1:]).all() and V.min()>=0
    assert V.max()<=32767
    V=np.ascontiguousarray(V,dtype=np.int16)
    R=[1]
    for p in P:
        R.append(R[-1]*p)
        if R[-1]>10**961 and len(R)>int(V.max()): break
    F=[prod(R[t] for t in v) for v in V]
    assert all(f<g for f,g in zip(F,F[1:]))
    starts,wins,small=early(P,R,V,lo,hi,F)
    large=late(P,V,lo,hi,F,starts)
    assert small+large==95080218==1+int((hi-lo+1).sum())
    assert wins+large==95080094
    print("Successful P replacements",wins+large,"seconds",round(monotonic()-t0,1))
if __name__=="__main__": main()
