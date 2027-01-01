"""Exact test of Lemma B0 in Thomas's LCM approach for the generated stalks.
h here excludes 1. Input: intervals_1000000.npz. No score tables or logs.
"""
from pathlib import Path
import numpy as np
from bisect import bisect_left
from math import prod,lcm
from collections import defaultdict
from time import monotonic
import importlib.util
if not __debug__: raise RuntimeError("Enable assertions (no -O).")
HERE=Path(__file__).resolve().parent
spec=importlib.util.spec_from_file_location('cover',HERE/'cover.py')
helper=importlib.util.module_from_spec(spec)
spec.loader.exec_module(helper)

def lcm_events(lo,hi,V,P):
    # tau(R_r F)=2^(r-v[0]) times the product of (exponent+1)
    # over the repeated primes. Rank by binary length and normalized mantissa.
    raw=[prod((j+3)**(t-s) for j,(t,s) in enumerate(zip(v,v[1:]+[0]))) for v in V.tolist()]
    lens=[h.bit_length() for h in raw]
    maxlen=max(lens)
    mant=[z<<(maxlen-l) for z,l in zip(raw,lens)]
    uniq=sorted(set(mant))
    ranks={x:i for i,x in enumerate(uniq)}
    m=np.asarray([ranks[x] for x in mant],dtype=np.int64)
    stride=len(uniq)
    delta=np.asarray(lens,dtype=np.int64)-V[:,0]
    offset=delta*stride+m
    birth=offset+lo.astype(np.int64)*stride
    # Earliest row hitting any given prime-power threshold.
    # Families are sorted by F (and by the repeated score); the first one
    # alive at r minimizes tau at that tip. Use a minimum anyway.
    K=int(max(hi))
    INF=np.iinfo(np.int64).max
    lowest=np.full(K+1,INF,dtype=np.int64)
    for x,y,key in zip(lo,hi,offset):
        lowest[x:y+1]=np.minimum(lowest[x:y+1],key)
    valid=np.flatnonzero(lowest<INF)
    lowest[valid]+=valid*stride
    events=defaultdict(list)
    for k,col in enumerate([None,*V.T],1):
        if k==1:
            first=lowest
        else:
            first=np.full(int(col.max())+1,INF,dtype=np.int64)
            np.minimum.at(first,col,birth)
        when=np.minimum.accumulate(first[::-1])[::-1]
        for j,key in enumerate(when[1:]):
            events[int(key)].append((k,j))
    # Count ordinal positions of these sparse events via a Fenwick tree.
    # Every family visits one row per bucket over [lo+delta,hi+delta].
    changes=sorted([(int(l),int(x)+1,1) for l,x in zip(lo+delta,m)]+
                   [(int(r)+1,int(x)+1,-1) for r,x in zip(hi+delta,m)])
    bit=[0]*(stride+1)
    cur=total=active=idx=0
    threshold=[0]
    tip=[0]
    extras=[1]
    ceiling=[0]*(V.shape[1]+1)
    rowcount=int((hi-lo+1).sum())
    for key in sorted(events):
        bucket,rank=divmod(key,stride)
        while idx<len(changes) and changes[idx][0]<=bucket:
            at,q,step=changes[idx]
            total+=(at-cur)*active
            cur=at
            active+=step
            while q<=stride:
                bit[q]+=step
                q+=q&-q
            idx+=1
        ordinal=total+(bucket-cur)*active
        q=rank+1
        while q:
            ordinal+=bit[q]
            q-=q&-q
        assert threshold[-1]<ordinal<=rowcount,(ordinal,threshold[-1],bucket,rank)
        threshold.append(ordinal)
        B=extras[-1]
        for k,j in events[key]:
            assert j==ceiling[k-1]
            ceiling[k-1]+=1
            if k>1: B*=P[j]
        extras.append(B)
        tip.append(ceiling[0])
    assert np.array_equal(ceiling[1:],V.max(axis=0)) and ceiling[0]==K
    return np.array(threshold),np.array(tip),extras,offset,stride

def solve(digits=1000000):
    t0=monotonic()
    P=helper.load("alternate").primes_up_to(3000000)
    with np.load(HERE/("intervals_%d.npz"%digits),allow_pickle=False) as data:
        raw=data["rows"]
    order=np.argsort(raw[:,1],kind="stable")
    mat=raw[order].astype(np.int64)
    lo,hi=mat[:,:2].T
    V=mat[:,2:]
    R=[1]
    for p in P[:int(V[:,0].max())]: R.append(R[-1]*p)
    F=[prod(R[t] for t in row) for row in V]
    rank,Q,B,offset,stride=lcm_events(lo,hi,V,P)
    print("LCM increases",len(rank)-1,"elapsed",round(monotonic()-t0,1),flush=True)
    lengths=hi-lo+1
    span=int(lengths.max())
    weights=[helper.bits((lengths>>i)&1) for i in range(span.bit_length())]
    caps=[[helper.bits(c<=j) for j in range(int(c.max())+1)] for c in V.T]
    ends=hi.tolist()
    # Split exactly at 961 and 96000 digits. The latter is also the boundary
    # of the preceding, separately checked list. Compute allowable F by tip.
    def bounds(power):
        cut=10**power-1
        K=helper.load('alternate').crossing(P,cut)
        Z=prod(P[:K])
        maxF=max(F)
        limits=[]
        while Z*maxF>cut:
            limits.append(cut//Z)
            Z//=P[K-len(limits)]
        return [K-bisect_left(limits,f)+1 for f in F]
    low=bounds(961)
    high=bounds(96000) if digits>=96000 else [len(P)+1]*len(V)
    # Retain exact scores in order through 5200 digits, and use ordinary
    # integers to audit the first 100 decimal digits by direct division.
    audit=bounds(5200)
    first=bounds(100)
    sample=[]
    prefix=[]
    failures=[]
    totals=[0,0,0]
    minima=[None]*3
    # For rows in one family bound n/L_h from below before inspecting
    # individual ratios. With fixed r-Q>=0 the primorial quotient grows in r.
    def examine(f,a,b,band,index):
        if a>b: return
        totals[band]+=b-a+1
        shifts=np.arange(a,b+1)-Q[index]
        least=int(shifts.min())
        old=minima[band]
        if least>=0:
            # First try a power of two bound on the last half of the primes.
            if old:
                length=(least+1)//2
                nbits=F[f].bit_length()-1
                if length: nbits+=length*(P[a-length].bit_length()-1)
                dbits=B[index[-1]].bit_length()
                if nbits>=dbits+max(0,old[0].bit_length()-old[1].bit_length()+1): return
            length=min(least,128)
            # Even if the shift is larger, keep only the last length factors.
            lower=F[f]*prod(P[a-length:a])
            upper=B[index[-1]]
            if lower>upper and old and lower*old[1]>=old[0]*upper: return
        # The lower bound was inconclusive. Use exact individual ratios.
        for r,j in enumerate(index,a):
            q=int(Q[j])
            num=F[f]*prod(P[q:r])
            den=B[j]*prod(P[r:q])
            if num<=den:
                failures.append((r,int(order[f]),band))
            if old is None or num*old[1]<den*old[0]:
                old=(num,den,r,int(order[f]))
        minima[band]=old
    for f,(a,b) in enumerate(zip(lo.tolist(),hi.tolist())):
        allowed=-1
        for c,t in zip(caps,V[f]): allowed &= c[t]
        m=bisect_left(ends,a)
        full=allowed&((1<<m)-1)
        earlier=sum(((full&plane).bit_count()<<i) for i,plane in enumerate(weights))
        ids=helper.slice_ids(allowed,m,bisect_left(ends,b+span))
        ids=ids[lo[ids]<=b]
        earlier+=int(np.maximum(0,a-lo[ids]).sum())
        x=np.maximum(lo[ids],a)-a
        y=np.minimum(hi[ids],b)-a+1
        live=np.cumsum(np.bincount(x,minlength=b-a+2)-np.bincount(y,minlength=b-a+2))
        h=earlier+np.cumsum(live[:-1])
        assert live[-1]==0 and live[:-1].min()>0
        ind=rank.searchsorted(h,side="right")-1
        assert np.all((0<=ind)&(ind<len(Q)))
        if a<audit[f]:
            for r in range(a,min(b+1,audit[f])):
                prefix.append((int(offset[f])+stride*r,int(h[r-a]),r,int(order[f])))
                if r<first[f]:
                    j=ind[r-a]
                    sample.append((prod(P[:r])*F[f],int(h[r-a]),prod(P[:Q[j]])*B[j]))
        for band,(l,u) in enumerate(((a,min(b,low[f]-1)),(max(a,low[f]),min(b,high[f]-1)),(max(a,high[f]),b))):
            if l<=u: examine(f,l,u,band,ind[l-a:u-a+1])
        if (f+1)%20000==0: print("Stalks",f+1,"seconds",round(monotonic()-t0,1),flush=True)
    sample.sort()
    exact=[1]
    nums=[]
    for n,hval,claimed in sample:
        assert not nums or nums[-1]<n
        nums.append(n)
        exact.append(lcm(exact[-1],n))
        assert exact[-1]==prod(P[:Q[rank.searchsorted(len(nums),side='right')-1]])*B[rank.searchsorted(len(nums),side='right')-1]
        assert hval==sum(n%d==0 for d in nums) and exact[hval]==claimed
    print("Direct division and LCM checks",len(nums),flush=True)
    prefix.sort()
    bad={(r,i):k for r,i,k in failures}
    assert len(bad)==len(failures)
    records=[0]*3
    best=0
    key=-1
    lastidx=0
    saved=["index_excl_1\ttip\tfamily\th_excl_1\trecord_among_hcn"]
    for ix,(current,score,r,i) in enumerate(prefix,1):
        assert current>key
        key=current
        if (r,i) in bad:
            band=bad.pop((r,i))
            records[band]+=int(score>best)
            lastidx=ix
            saved.append("\t".join(map(str,[ix,r,i,score,int(score>best)])))
        best=max(best,score)
    print("Survivors setting a strict h-record among HCN",records,flush=True)
    print("Unresolved by prefix test above 5200 digits",len(bad),flush=True)
    if not bad: print("HCN after the last survivor",sum(totals)-lastidx,flush=True)
    assert sum(totals)==int(lengths.sum())
    print("Rows by band (excluding 1)",totals)
    print("LCM survivors by band",[sum(b==k for r,i,b in failures) for k in range(3)])
    for i,entry in enumerate(minima):
        if entry:
            num,den,r,f=entry
            print("Band",i,"worst ratio at",r,f,"numerator/denominator bit lengths",num.bit_length(),den.bit_length())
            if i==2:
                p=digits_below((num-1)//den)
                assert 10**p*den<num<=10**(p+1)*den
                print("Verified strict factor above 10^",p)
    # Compare exceptions by actual value. Large multiplications only on exceptions.
    inv=np.argsort(order)
    values=[(prod(P[:r])*F[f],r,int(order[f])) for r,i,k in failures for f in [int(inv[i])]]
    last,r,f=max(values)
    print("Largest survivor:",r,f,"digits via integer comparison",1+digits_below(last))
    if digits==1000000:
        assert totals==[25355,5204086,89850776]
        assert not bad and len(saved)==244 and records==[159,47,0] and digits_below(last)==5100
        out=HERE/"exceptions_1000000.tsv"
        data="\n".join(saved)+"\n"
        if out.exists(): assert out.read_text(encoding="ascii")==data
        else: out.write_text(data,encoding="ascii")
    print("Seconds",round(monotonic()-t0,1))

def digits_below(n):
    a=0
    b=n.bit_length()
    while b-a>1:
        mid=(a+b)//2
        if n>=10**mid: a=mid
        else: b=mid
    return a
if __name__=="__main__": solve()
