"""Recursive one-sided tests at EVERY exponent, before constructing a tail."""
from math import prod
from bisect import bisect_left
from pathlib import Path
from time import monotonic
import importlib.util
import numpy as np
import sys
if not __debug__: raise RuntimeError("Run without -O.")
HERE=Path(__file__).resolve().parent
spec=importlib.util.spec_from_file_location('support',HERE/'support.py')
base=importlib.util.module_from_spec(spec)
spec.loader.exec_module(base)

def next_level(P,R,k,m,previous,prev_width,shortcut,pack=None):
    # T_k(z) = product_p (1+v_p(z)/k). Current score is scaled by k^m.
    # Previous scores H have denominator (k+1)^prev_width in common.
    F,H,S=zip(*previous)
    n=len(F)
    assert F[0]==1 and H[0]==(k+1)**prev_width
    lo=[None]*n
    hi=[None]*n
    for i,(f,h,x) in enumerate(previous):
        d=0
        cost=den=1
        num=h
        while x+d<m and num>H[0]*den:
            d+=1
            num*=k
            den*=k+1
            j=bisect_left(H,(num+den-1)//den,0,i+1)
            g=F[j]
            cost*=P[x+d-1]
            if cost*g<f:
                l,r=x,m-d+1
                while l+1<r:
                    t=(l+r)//2
                    if g*prod(P[t:t+d])<f: l=t
                    else: r=t
                x=r
                if x+d>m: break
                cost=prod(P[x:x+d])
            if shortcut and j>0 and lo[j-1]<=x+d and cost*F[j-1]>=f: break
        lo[i]=x
    for i in range(n-1,-1,-1):
        f,num,_=previous[i]
        y=m
        cost=den=1
        d=0
        while d<y:
            d+=1
            num*=k+1
            den*=k
            if num>H[-1]*den: break
            j=bisect_left(H,(num+den-1)//den,i+1)
            g=F[j]
            cost*=P[y-d]
            if f*cost>g:
                l,r=d-1,y
                while l+1<r:
                    t=(l+r)//2
                    if f*prod(P[t-d:t])>g: r=t
                    else: l=t
                y=l
                if y<=d: break
                cost=prod(P[y-d:y])
            if shortcut and j-1>i and hi[j-1]>=y-d and f*cost<=F[j-1]: break
        hi[i]=y
    # Cancel common factors first. S[i] <= s guarantees exact division.
    U=[(k+1)**j for j in range(m+1)]
    V=[k**(m-j) for j in range(m+1)]
    out=[]
    for i,(f,h,w) in enumerate(previous):
        for s in range(lo[i],hi[i]+1):
            if s>=prev_width: t=h*U[s-prev_width]
            else:
                t,rem=divmod(h,U[prev_width-s])
                assert rem==0
            out.append((R[s]*f if pack is None else pack(s,f),t*V[s],s))
    out.sort()
    assert all(out[i-1][0]<out[i][0] and out[i-1][1]<out[i][1] for i in range(1,len(out)))
    return out

def load_price(R):
    """High bits are rigorous intervals. A close call reconstructs both integers."""
    bits=112
    class Price:
        __slots__=('s','tail','e','m')
        ties=0
        def __init__(self,s,tail):
            self.s=s
            self.tail=tail
            x=R[s]
            u=max(0,x.bit_length()-bits-32)
            v=max(0,tail.bit_length()-bits-32)
            a,b=x>>u,tail>>v
            low=a*b
            high=(a+bool(u))*(b+bool(v))
            t=max(0,low.bit_length()-bits)
            if low>>t!=high>>t:
                z=x*tail
                self.e=max(0,z.bit_length()-bits)
                self.m=z>>self.e
            else:
                self.e=t+u+v
                self.m=low>>t
        def exact(self):
            return R[self.s]*self.tail
        def __lt__(self,p):
            if self.e!=p.e: return self.e<p.e
            if self.m!=p.m: return self.m<p.m
            return self.exact()<p.exact()
        def __mul__(self,c): return Multiple(self,c)
        __rmul__=__mul__
    class Multiple:
        __slots__=('base','c')
        def __init__(self,base,c):
            self.base=base
            self.c=c
        def cmp(self,p):
            x=self.base
            z=x.m*self.c
            e=x.e-p.e
            if e>=0:
                if (z<<e)>=p.m+1: return 1
                if ((z+self.c)<<e)<=p.m: return -1
            else:
                if z>=((p.m+1)<<-e): return 1
                if z+self.c<=(p.m<<-e): return -1
            Price.ties+=1
            return x.exact()*self.c-p.exact()
        def __lt__(self,p): return self.cmp(p)<0
        def __gt__(self,p): return self.cmp(p)>0
        def __le__(self,p): return self.cmp(p)<=0
        def __ge__(self,p): return self.cmp(p)>=0
    return Price

def calculate(K,check=False,compressed=True):
    begin=monotonic()
    margin=max(256,K//8)
    while True:
        P=base.primes_for(K+margin+64)
        W,B=base.rectangle(P,K+margin)
        if B.bit_length()<=margin: break
        margin=B.bit_length()*2
    print("Support",K,"prime",P[K-1],"bounds",W,"bits",B.bit_length(),flush=True)
    R=[1]
    for p in P[:W[0]]: R.append(R[-1]*p)
    prev=[(1,1,0)]
    encoder=load_price(R) if compressed else None
    last=0
    for k in range(len(W)+1,1,-1):
        m=W[k-2]
        new=next_level(P,R,k,m,prev,last,True,encoder if k==2 else None)
        if check:
            exact=next_level(P,R,k,m,prev,last,False)
            if k==2 and compressed:
                assert [(f.exact(),h,s) for f,h,s in new]==exact
            else: assert exact==new
        if k==2:
            tails={g:base.shape(g,R[:last+1]) for g,_,_ in prev}
        if k<=4:
            print("level",k,"records",len(new),"seconds",round(monotonic()-begin,1),flush=True)
        last=m
        prev=new
    states=prev
    unit=2**W[0]
    assert (states[-1][0].exact() if compressed else states[-1][0])<=B and (states[-1][1]//unit).bit_length()<=margin
    lo,hi=base.endpoints(P,K,states,unit,True,True)
    if check: assert (lo,hi)==base.endpoints(P,K,states,unit,False)
    rows=np.zeros((sum(x<=y for x,y in zip(lo,hi)),2+len(W)),dtype=np.int32)
    pos=0
    for (f,h,s),a,b in zip(states,lo,hi):
        if a>b: continue
        if compressed: g=f.tail
        else:
            g=f//R[s]
            assert g*R[s]==f
        v=[s]+tails[g] if s else []
        assert s<=a<=b<=K and (s==v[0] if v else not s)
        assert len(v)<=len(W) and all(t<=w for t,w in zip(v,W))
        rows[pos,:2]=a,b
        rows[pos,2:2+len(v)]=v
        pos+=1
    print("Fast result",K,len(rows),"stalks",int((rows[:,1]-rows[:,0]+1).sum())+1,
          "HCN including 1",round(monotonic()-begin,1),"seconds",flush=True)
    if compressed: print("Ambiguous comparisons resolved by full integers",encoder.ties,flush=True)
    return rows

def run(K):
    rows=calculate(K,K<=2500,'--full' not in sys.argv)
    with np.load(HERE.parent/'intervals_1000000.npz',allow_pickle=False) as data:
        base.compare_through(rows,data['rows'],min(K,160000))
    for file in sorted(HERE.glob("support_*.npz")):
        if '.partial' in file.name: continue
        j=int(file.stem.split('_')[1])
        if j<=K:
            with np.load(file,allow_pickle=False) as data:
                base.compare_through(rows,data["rows"],j)
    base.save(K,rows)
if __name__=="__main__": run(int(sys.argv[1]))
