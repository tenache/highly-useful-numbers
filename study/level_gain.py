# Fast level-swap test for every HCN, using the formula
#   gain(S) = #{HCN exceeding n by exactly 1 in a nonempty subset of levels S, nowhere else, not using P}
#           - #{HCN dividing n that use P}
# where levels are c_k = number of primes with exponent >= k, and S is a set of levels k>=2
# whose raise costs (log of the prime added) sum to less than log P.
import numpy as np,itertools,sys
from collections import Counter
from multiprocessing import Pool
sys.path.insert(0,'.');import search as S
Z=np.load('study/hcn_table.npz');M=Z['M'];dg=Z['dg']
KM=int(M.max())+2
C=np.stack([(M>=k).sum(1) for k in range(1,KM+1)],1).astype(np.int32)
LOGP=np.log(np.array(S.P[:M.shape[1]+5],float))
CAP=40
def test(j,maxr=4):
    c=C[j];K=int((c>0).sum());rows=C[:j+60]
    d=rows-c;ok=(d<=1).all(1)&(d[:,0]<=0)
    usesP=ok&(rows[:,0]==c[0])&(d[:,1:]<=0).all(1)
    L=int(usesP.sum())
    ex=(d[:,1:]==1)&ok[:,None];bits=(ex*(1<<np.arange(KM-1))).sum(1)
    cnt=Counter(bits[ok&(rows[:,0]<c[0])&(bits>0)].tolist())
    budget=LOGP[c[0]-1]
    cost={k:LOGP[c[k-1]] for k in range(2,KM+1)}   # raising level k multiplies by the prime p_{c_k+1}
    cand=sorted([k for k in cost if cost[k]<budget],key=lambda k:cost[k])[:CAP]
    best=(-10**9,());
    for r in range(1,maxr+1):
        for Sset in itertools.combinations(cand,r):
            if sum(cost[k] for k in Sset)>=budget:continue
            m=sum(1<<(k-2) for k in Sset);g=sum(v for b,v in cnt.items() if b&m==b)-L
            if g>best[0]:best=(g,Sset)
    return float(dg[j]),L,best[0],best[1]
if __name__=='__main__':
    lo,hi,step=float(sys.argv[1]),float(sys.argv[2]),int(sys.argv[3])
    js=[int(j) for j in np.flatnonzero((dg>=lo)&(dg<hi))[::step]]
    with Pool(10) as p:out=p.map(test,js,chunksize=20)
    HUN=[float(l.split()[1]) for l in open('data/run1/hnn.txt') if l.split()[4]=='1']
    isH=lambda x:any(abs(x-u)<1e-6 for u in HUN)
    np.save(f'study/level_gain_{int(lo)}_{int(hi)}.npy',np.array([(o[0],o[1],o[2]) for o in out]))
    hun=[o for o in out if isH(o[0])];non=[o for o in out if not isH(o[0])]
    print(f"{lo}-{hi} every {step}th: tested {len(out)}; HUN {len(hun)}, wrongly ruled out {sum(o[2]>=0 for o in hun)}")
    for a,b in ((0,30),(30,100),(100,300),(300,1000),(1000,2000),(2000,3000),(3000,4000),(4000,5200)):
        q=[o for o in non if a<=o[0]<b];u=[o for o in q if o[2]<0]
        if q:print(f"  {a}-{b}: non-HUN {len(q)}, not ruled out {len(u)}",[round(o[0]) for o in u][:10],"min gain",min(o[2] for o in q))
