"""Compare the explicit offset with the local one at two actual stalk births."""
from pathlib import Path
from math import isqrt,prod
import numpy as np
if not __debug__: raise RuntimeError("Enable assertions")
root=Path(__file__).resolve().parent
def explicit(L):
    D=0
    for k in range(2,2*L-1):
        H=0
        while k**L<<H < (k+1)**L: H+=1
        ell=isqrt(((1<<H)-1)//L)+1
        assert L*(ell-1)**2<1<<H<=L*ell**2
        D+=3*L*ell
    return D
with np.load(root/'support_8000000.npz',allow_pickle=False) as t: x=t['rows']
with np.load(root/'cert_8000000.npz',allow_pickle=False) as t: cert=t['cert']
a,b=x[:,:2].T
V=x[:,2:]
pmax=141650939
flags=np.ones(pmax+1,bool)
flags[:2]=False
for p in range(2,isqrt(pmax)+1):
    if flags[p]: flags[p*p::p]=False
P=np.flatnonzero(flags)
assert len(P)==8000000
R=[1]
for p in P[:V.max()]: R.append(R[-1]*int(p))
for left,right in [(10000,20000),(4000000,8000000)]:
    group=cert[(a[cert[:,0]]>=left)&(a[cert[:,0]]<=right)]
    f,d,k,m,w=map(int,min(group,key=lambda u:float(u[3])/(u[1]*u[4])))
    r=int(a[f])
    D=min(r,explicit(int(P[r-1]).bit_length()))
    lengths=lambda s:np.maximum(0,np.minimum(b,s)+1-a)
    fits=np.all(V<=V[f],axis=1)
    h=int(lengths(r)[fits].sum())+1
    F=prod(R[t] for t in V[f])
    print("family",f,"r",r,"P",P[r-1],"h",h,"best single miss",m)
    l,u=0,r
    while l+1<u:
        mid=(l+u)//2
        if int(lengths(r-mid).sum())+1>=h: l=mid
        else: u=mid
    print(" largest shift meeting the count test",l)
    for shift in [d,l,l+1,D]:
        s=r-shift
        C=prod(R[t] for t in V[a<=s].max(axis=0)) if s else 1
        assert C<F*prod(map(int,P[s:r]))
        N=int(lengths(s).sum())+1
        print(" d",shift,"N",N,"N-h",N-h)
        if shift==d: assert N>=h
