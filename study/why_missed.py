import sys;sys.path.insert(0,'.')
import numpy as np,search as S
from math import log10
L=np.array(S.LP)/np.log(10)
def hcn_upto(imax):
    out=[];guess=.7
    for i in range(imax):
        need,ch=S.step((i,guess));guess=min(.7,1.15*need);a=S.expo(i)
        for c in ch:
            v=a.copy()
            for p,d in c:v[p]+=d
            out.append(v)
    return out
# check against OEIS
ref=[int(l.split()[1]) for l in open('reference/b002182.txt') if l.strip()]
H=hcn_upto(int(sys.argv[1]))
from math import prod
small=[int(prod(S.P[j]**int(e) for j,e in enumerate(v) if e)) for v in H[:300]]
print("first 300 match OEIS (after 1):",small==ref[1:301])
W=max(len(np.flatnonzero(v)) for v in H)+2
M=np.array([np.pad(v[:W],(0,0)) for v in H]);dg=M@L[:W]
o=np.argsort(dg);M=M[o];dg=dg[o]
print("HCN",len(M),"up to digits",dg[-1])
for target in map(float,sys.argv[2:]):
    k=np.searchsorted(dg,target);best=None
    for j in range(k,min(k+60,len(M))):
        miss=np.flatnonzero((M[:j]>M[j]).any(1));
        if best is None or len(miss)<len(best[1]):best=(j,miss)
    j,miss=best;n=M[j]
    print(f"\n== best HCN near {target:.0f} digits ({dg[j]:.0f}): misses {len(miss)} of {j}")
    gap=dg[j]-dg[miss];print("  how far back (digits): median %.0f, 90%% within %.0f, furthest %.0f"%(np.median(gap),np.percentile(gap,90),gap.max()))
    ex=M[miss]>n;prs=[S.P[q] for q in range(W)]
    cnt={};first={}
    for r in ex:
        qs=tuple(np.flatnonzero(r));key='new prime' if any(n[q]==0 for q in qs) else ('extra '+'+'.join(str(prs[q]) for q in qs) if len(qs)<=2 else 'extra 3+ primes')
        cnt[key]=cnt.get(key,0)+1
    print("  why missed:",sorted(cnt.items(),key=lambda t:-t[1])[:8])
    print("  n's exponents of 2,3,5,7,11,13:",n[:6])
