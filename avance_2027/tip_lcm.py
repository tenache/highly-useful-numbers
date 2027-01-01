"""LCMs of complete layers of equal support size, using the million-digit table.
Ordinary Python integers for sizes, signed int64 arrays for bounded counts.
All counts here omit the HCN 1.
"""
from pathlib import Path
from math import lcm, prod
from bisect import bisect_left,bisect_right
from time import monotonic
import importlib.util
import numpy as np
if not __debug__: raise RuntimeError("Enable assertions (no -O).")
HERE=Path(__file__).resolve().parent
spec=importlib.util.spec_from_file_location('cover',HERE/'cover.py')
helper=importlib.util.module_from_spec(spec)
spec.loader.exec_module(helper)

def layers(lo,hi,V,R):
    K=int(max(hi))
    live=np.cumsum(np.bincount(lo,minlength=K+2)-np.bincount(hi+1,minlength=K+2))[:-1]
    assert np.all(live[1:]>0) and live[0]==0
    count=np.cumsum(live)
    assert count[-1]==int((hi-lo+1).sum())
    # Only births can change the repeated part of a layer-prefix LCM.
    E=np.zeros((K+1,V.shape[1]),np.int32)
    np.maximum.at(E,lo,V)
    np.maximum.accumulate(E,axis=0,out=E)
    changes=np.flatnonzero(np.any(E[1:]!=E[:-1],axis=1))+1
    C=[1]*(K+1)
    for j,k in zip(changes.tolist(),changes.tolist()[1:]+[K+1]):
        C[j:k]=[prod(R[t] for t in E[j])]*(k-j)
        assert C[j]%C[j-1]==0 and C[j]>C[j-1]
    return live,count,C,changes.tolist()

def one_level(lo,hi,V,F,P,C,live,order):
    # A sufficient test at the clipped birth of a stalk. One excessive
    # level among earlier HCN can pay for many complete final layers.
    a=np.maximum(lo,10000)
    ids=np.flatnonzero(hi>=a)
    miss=np.zeros(len(a),np.int64)
    level=np.zeros(len(a),np.int32)
    sizes=np.zeros(len(a),np.int64)
    for f in ids: sizes[f]=int(live[a[f]-13:hi[f]+1].max())
    available=np.zeros(len(a),np.int64)
    for k,col in enumerate(V.T,2):
        for v in np.unique(col[ids]):
            where=ids[col[ids]==v]
            higher=col>v
            if not np.any(higher): continue
            delta=np.bincount(lo[higher],minlength=len(C)+1)-np.bincount(hi[higher]+1,minlength=len(C)+1)
            bad=np.cumsum(np.cumsum(delta))[a[where]]
            available[where[bad>=14*sizes[where]]] |= 1<<(k-2)
            take=bad>miss[where]
            miss[where[take]]=bad[take]
            level[where[take]]=k
    M=100
    hardest=(0,0,0)
    fixed=0
    variable=[]
    tight=[]
    for f in ids:
        x,y=int(a[f]),int(hi[f])
        assert C[y-14]<F[f]*prod(P[x-14:x])
        width=int(live[x-13:y+1].max())
        if not hardest[1] or int(miss[f])*hardest[1]<hardest[0]*width:
            hardest=(int(miss[f]),width,f)
        M=min(M,int(miss[f])//width)
        if miss[f]>=14*width: fixed+=1
        e=1
        while C[y-e]>=F[f]*prod(P[x-e:x]): e+=1
        width=int(live[x-e+1:y+1].max())
        tight.append((int(miss[f]),e*width,f,e))
        if miss[f]<e*width: variable.append((x,y,int(miss[f]),e*width,e))
    assert fixed==len(ids)==100826 and not variable
    print("All HCN covered by fixed 14",int((hi[ids]-a[ids]+1).sum()))
    num,den,w=hardest
    print("Hardest fixed 14",int(order[w]),int(a[w]),int(hi[w]),num,den,int(level[w]))
    subset=0
    for bit in range(V.shape[1]):
        if np.any(available[ids]==1<<bit): subset+=1<<bit
    print("Forced levels",[k+2 for k in range(V.shape[1]) if subset>>k & 1],
          "remaining",int(np.sum((available[ids]&subset)==0)))
    print("Fixed 14 one level",fixed,"of",len(ids),"min allowed (width for 14)",M,flush=True)
    print("Flexible one-level failures",len(variable),variable[-5:],flush=True)
    numerator,denominator,g,d=tight[0]
    for num,den,f,e in tight:
        if num*denominator<numerator*den:
            numerator,denominator,g,d=num,den,f,e
    print("Tightest",numerator,denominator,int(a[g]),int(hi[g]),int(level[g]),d,flush=True)

def solve():
    begin=monotonic()
    P=helper.load("alternate").primes_up_to(3000000)
    with np.load(HERE/'intervals_1000000.npz',allow_pickle=False) as data:
        raw=data['rows']
    order=np.argsort(raw[:,1],kind="stable")
    mat=raw[order]
    lo,hi=mat[:,:2].T
    V=mat[:,2:]
    R=[1]
    for p in P[:max(100,int(V[:,0].max()))]: R.append(R[-1]*p)
    F=[prod(R[t] for t in row) for row in V]
    live,count,C,changes=layers(lo,hi,V,R)
    K=len(C)-1
    print("Tips",K,"max layer",max(live),"changes",len(changes),flush=True)
    lengths=hi-lo+1
    span=int(lengths.max())
    weights=[helper.bits((lengths>>i)&1) for i in range(span.bit_length())]
    caps=[[helper.bits(c<=j) for j in range(int(c.max())+1)] for c in V.T]
    ends=hi.tolist()
    def h_for_stalk(f,a,b):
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
        delta=np.bincount(x,minlength=b-a+2)-np.bincount(y,minlength=b-a+2)
        return earlier+np.cumsum(np.cumsum(delta)[:-1])
    # Direct integer audit for all candidates at the first 60 tips.
    direct=[]
    for f,a in enumerate(lo.tolist()):
        if a<=60:
            direct.extend((r,F[f]*R[r]) for r in range(a,min(int(hi[f]),60)+1))
    L=1
    for r in range(1,61):
        for s,n in direct:
            if s==r: L=lcm(L,n)
        assert L==R[r]*C[r] and count[r]==sum(s<=r for s,n in direct)
    print("Direct LCM audit",len(direct),flush=True)
    one_level(lo,hi,V,F,P,C,live,order)
    cuts=[1,1500,3000,5000,10000,15000,20000,30000,50000,75000,100000,125000,150000,K+1]
    # Per band, sharp common lower and upper bounds on d and two
    # conservative bounds using only birth misses and endpoint data.
    stats=[dict(n=0,bad=0,need=0,cap=K,coarse=0,allow=K) for _ in cuts[:-1]]
    last=[]
    weak=[]
    def smaller(f,r,d):
        s=max(0,r-d)
        return C[s]<F[f]*prod(P[s:r])
    def check(f,a,b,h,st):
        tips=np.arange(a,b+1)
        s=count.searchsorted(h)
        assert np.all(s<=tips) and np.all(s>=1)
        st['n']+=len(s)
        d=int((tips-s).min())
        if d<st['cap']:
            st['cap']=d
            st['cap_at']=(int(order[f]),int(tips[(tips-s).argmin()]))
        # Upper size bound for one full interval. Useful even on its own.
        e=st['coarse']
        while C[max(0,b-e)]>=F[f]*prod(P[max(0,a-e):a]):
            e+=1
        st['coarse']=e
        # The hardest exact size test for fixed d occurs at a or at
        # the first tip where C[r-d] changes. Recheck after raising d.
        e=st['need']
        while True:
            if F[f]*prod(P[max(0,a-e):a])>C[max(0,b-e)]: break
            j=bisect_right(changes,a-e)
            k=bisect_right(changes,b-e)
            bad=next((r for r in [a]+[s0+e for s0 in changes[j:k]] if not smaller(f,r,e)),None)
            if bad is None: break
            st['need_at']=(int(order[f]),bad)
            e+=1
        st['need']=e
        # A lower bound for all the misses is the number at the first tip.
        # The number in the last d layers is at most d * max(layer size).
        misses=int(count[a]-h[0])
        maxrow=int(live[max(1,a-100):b+1].max())
        st['allow']=min(st['allow'],100,misses//maxrow)
        if d<14:
            for j in np.flatnonzero(tips-s<14):
                r=int(tips[j])
                upper=r-int(s[j])
                lower=next((x for x in range(1,upper+1) if smaller(f,r,x)),None)
                if lower is not None: weak.append((upper,lower,r,int(order[f])))
        # Now let d vary individually, using the minimal s satisfying count.
        if F[f]*prod(P[a-min(d,80):a])<=C[int(s[-1])]:
            for r,t in enumerate(s,a):
                if not smaller(f,r,r-int(t)):
                    st['bad']+=1
                    last.append((r,int(order[f]),int(h[r-a])))
    for f,(a,b) in enumerate(zip(lo.tolist(),hi.tolist())):
        h=h_for_stalk(f,a,b)
        if a<=60:
            for r in range(a,min(b,60)+1):
                assert h[r-a]==sum((F[f]*R[r])%n==0 for s,n in direct if s<=r)
        i=bisect_right(cuts,a)-1
        u=a
        while u<=b:
            v=min(b,cuts[i+1]-1)
            check(f,u,v,h[u-a:v-a+1],stats[i])
            u=v+1
            i+=1
        if (f+1)%30000==0: print("Stalks",f+1,round(monotonic()-begin,1),flush=True)
    assert sum(st['n'] for st in stats)==95080217
    for a,b,st in zip(cuts,cuts[1:],stats): print(a,b-1,st)
    print("Survivors",len(last),"latest tips",sorted(last)[-5:])
    standard={tuple(map(int,t.split()[1:3])) for t in (HERE/'exceptions_1000000.tsv').read_text().splitlines()[1:]}
    here={(r,i) for r,i,_ in last}
    assert len(here)==len(last)==199 and len(here&standard)==168 and len(standard)==243
    assert max(r for r,i in here)==1344
    assert max(st['need'] for st in stats[4:])==14 and min(st['cap'] for st in stats[4:])==21
    assert all(any(lower<=d<=upper for d in [1,2,3,13]) for upper,lower,r,i in weak)
    assert all(lower<=4<=upper for upper,lower,r,i in weak if r>=1500)
    print("Intersection",len(here&standard),"only layers",len(here-standard),"only sorted",len(standard-here))
    inv=np.argsort(order)
    for group in (here,here&standard,here-standard):
        if not group: continue
        n,r,i=max((F[inv[i]]*prod(P[:r]),r,i) for r,i in group)
        digits=1
        while 10**digits<=n: digits+=1
        print("Latest by value",digits,r,i,"above 961 digits",sum(F[inv[g]]*prod(P[:q])>=10**961 for q,g in group))
    print("Requiring offset 4 or another alternative below 14 from r=1500",
          sum(r>=1500 for upper,lower,r,i in weak),"last r",max(r for upper,lower,r,i in weak))
    for start in [1,1345,1500,5000,10000]:
        selected=[]
        for upper,lower,r,i in sorted(weak):
            if r>=start and (not selected or selected[-1][0]<lower):
                selected.append((upper,lower,r,i))
        print("With 14 from",start,"also use",selected)
    print("Seconds",round(monotonic()-begin,1))
if __name__=="__main__": solve()
