"""Exact HCN enumeration by support size. No decimal cutoff or logarithm."""
from pathlib import Path
import importlib.util
from math import prod
from bisect import bisect_left
from time import monotonic
import os,sys
import numpy as np
if not __debug__: raise RuntimeError("Run without -O.")
HERE=Path(__file__).resolve().parent
def load(path):
    spec=importlib.util.spec_from_file_location(path.stem,path)
    mod=importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod
alt=load(HERE.parent/'alternate.py')
shape=load(HERE.parent/'million.py').shape

def primes_for(K):
    n=max(1000,20*K)
    while True:
        P=alt.primes_up_to(n)
        if len(P)>=K: return P
        n*=2

def rectangle(P,limit):
    # Bound repeated levels of every HCN with at most limit primes.
    Q=P[limit+63]
    width=limit
    widths=[]
    bound=1
    for k in range(2,2*(Q.bit_length()-1)+1):
        for j in range(1,65):
            if j>width: break
            a,b=(k+1)**j,k**j
            g=0
            while a>(b<<g): g+=1
            ceiling=Q**g
            if prod(P[width-j:width])<=ceiling: continue
            l,r=j-1,width
            while l+1<r:
                m=(l+r)//2
                if prod(P[m-j:m])<=ceiling: l=m
                else: r=m
            width=l
        widths.append(width)
        bound*=prod(P[:width])
    return widths,bound

def endpoints(P,K,states,unit,shortcut=True,verbose=False):
    # Two monotone sweeps. Any skipped comparisons follow from the
    # already verified one-sided endpoint of the cheaper predecessor.
    F,H,S=zip(*states)
    n=len(F)
    lo=[None]*n
    hi=[None]*n
    t0=monotonic()
    for sign in (1,-1):
        ops=stops=0
        for z in range(n):
            i=z if sign==1 else n-1-z
            f,h=F[i],H[i]
            x,y=max(1,S[i]),K
            cost=1
            d=0
            if sign==1:
                target=h
                while x<=K and target>unit:
                    d+=1
                    target=(target+1)//2
                    j=bisect_left(H,target,0,i+1)
                    g=F[j]
                    cost*=P[x+d-1]
                    if cost*g<f:
                        left,right=x,K+1
                        while left+1<right:
                            mid=(left+right)//2
                            if prod(P[mid:mid+d])*g<f: left=mid
                            else: right=mid
                        x=right
                        if x>K: break
                        cost=prod(P[x:x+d])
                    if shortcut and j>0 and lo[j-1]<=min(x+d,K) and cost*F[j-1]>=f:
                        stops+=1
                        break
                lo[i]=x
            else:
                target=h
                while d<y and target*2<=H[-1]:
                    d+=1
                    target*=2
                    j=bisect_left(H,target,i+1)
                    g=F[j]
                    cost*=P[y-d]
                    if f*cost>g:
                        left,right=d-1,y
                        while left+1<right:
                            mid=(left+right)//2
                            if f*prod(P[mid-d:mid])>g: right=mid
                            else: left=mid
                        y=left
                        if y<=d: break
                        cost=prod(P[y-d:y])
                    if shortcut and j-1>i and hi[j-1]>=y-d and f*cost<=F[j-1]:
                        stops+=1
                        break
                hi[i]=y
            ops+=d
            if verbose and ((z+1)%50000==0 or z+1==n):
                print("sweep",sign,z+1,"of",n,"steps",ops,"cuts",stops,
                      "seconds",round(monotonic()-t0,1),flush=True)
    return lo,hi

def compute(K,compare=False,verbose=True):
    t0=monotonic()
    margin=max(256,K//8)
    while True:
        P=primes_for(K+margin+64)
        W,B=rectangle(P,K+margin)
        if B.bit_length()<=margin: break
        margin=B.bit_length()*2
    if verbose: print("K",K,"last prime",P[K-1],"margin",margin,"bits",B.bit_length(),
                      "level widths",W,flush=True)
    states,unit=alt.frontier(P,W)
    if verbose: print("frontier",len(states),"seconds",round(monotonic()-t0,1),flush=True)
    assert states[-1][0]<=B and (states[-1][1]//unit).bit_length()<=margin
    lo,hi=endpoints(P,K,states,unit,True,verbose)
    if compare:
        assert (lo,hi)==endpoints(P,K,states,unit,False)
        if verbose: print("Both endpoint arrays agree with full comparisons.",flush=True)
    R=[1]
    for p in P[:W[0]]: R.append(R[-1]*p)
    rows=np.zeros((sum(x<=y for x,y in zip(lo,hi)),2+len(W)),dtype=np.int32)
    pos=0
    for (f,h,s),a,b in zip(states,lo,hi):
        if a>b: continue
        v=shape(f,R)
        assert s<=a<=b<=K and (s==v[0] if v else not s)
        assert all(t<=w for t,w in zip(v,W))
        rows[pos,:2]=a,b
        rows[pos,2:2+len(v)]=v
        pos+=1
    if verbose: print("All stalks",len(rows),"HCN including 1",1+int((rows[:,1]-rows[:,0]+1).sum()),
                      "seconds",round(monotonic()-t0,1),flush=True)
    return rows

def compare_through(rows,prior,r):
    def clip(x):
        m=x[x[:,0]<=r].copy()
        m[:,1]=np.minimum(m[:,1],r)
        return m[:,:int(np.flatnonzero(m.any(axis=0))[-1])+1]
    a,b=clip(rows),clip(prior)
    assert np.array_equal(a,b),(a.shape,b.shape)
    print("Match through support",r,len(a),"families",int((a[:,1]-a[:,0]+1).sum()),flush=True)
def save(K,rows):
    path=HERE/('support_%d.npz'%K)
    if path.exists():
        with np.load(path,allow_pickle=False) as data: assert np.array_equal(rows,data['rows'])
    else:
        tmp=path.with_suffix('.partial.npz')
        np.savez_compressed(tmp,rows=rows)
        os.replace(tmp,path)
def run(K):
    rows=compute(K,compare=(K<=2500))
    with np.load(HERE.parent/'intervals_1000000.npz',allow_pickle=False) as data:
        compare_through(rows,data['rows'],min(K,160000))
    for file in HERE.glob("support_*.npz"):
        j=int(file.stem.split('_')[1])
        if j<K:
            with np.load(file,allow_pickle=False) as data:
                compare_through(rows,data["rows"],j)
    save(K,rows)
    return rows
if __name__=="__main__":
    run(int(sys.argv[1]))
