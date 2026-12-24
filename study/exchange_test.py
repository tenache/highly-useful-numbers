# The other model's conjecture: an HCN N has an exchange N*p_i/p_j (one prime in, any one prime out,
# p_i < p_j) with h(N*p_i/p_j) >= h(N). In levels: raise level a by one (multiply by q_a = p_{c_a+1}),
# lower level b by one (divide by p_{c_b}, which must have exponent exactly b).
import numpy as np,sys
from multiprocessing import Pool
sys.argv=sys.argv[:1]+sys.argv[1:];exec(open('study/level_gain.py').read().split("if __name__")[0])
def exch(j):
    c=C[j];rows=C[:j+60];d=rows-c;K=int((c>0).sum())
    dom=(d<=0).all(1);loss=((d==0)&dom[:,None]).sum(0)          # loss[b]: dominated rows with level b full
    exc=(d>0);one=(exc.sum(1)==1)&(d.max(1)==1)                   # rows exceeding n by 1 in exactly one level
    a_of=np.argmax(exc[one],1);Dz=(d[one]==0)
    best=(-10**9,None)
    for a in range(1,K+1):                                       # level index a (0-based) = level a+1
        if a>=C.shape[1] or c[a]>=c[a-1] and a>0 and False:pass
        sel=a_of==a
        if a>=C.shape[1]:continue
        Ea=int(sel.sum());Eab=Dz[sel].sum(0)
        qa=LOGP[c[a]]                                            # prime added
        for b in range(0,K):
            if b==a:continue
            if b+1<C.shape[1] and c[b+1]>=c[b]:continue             # p_{c_b} must have exponent exactly b+1
            pb=LOGP[c[b]-1]
            if qa>=pb:continue
            g=Ea-int(Eab[b])-int(loss[b])
            if g>best[0]:best=(g,(a+1,b+1))
    return float(dg[j]),best[0],best[1]
if __name__=='__main__':
    Z=np.load('study/hcn_records.npz');rec=Z['rec'];H=Z['H']
    HUN=[float(l.split()[1]) for l in open('data/run1/hnn.txt') if l.split()[4]=='1']
    isH=lambda x:any(abs(x-u)<1e-6 for u in HUN)
    with Pool(8) as p:out=p.map(exch,[int(j) for j in rec],chunksize=10)
    print("HCN records:",len(out),"; HUN wrongly ruled out:",sum(o[1]>=0 for o in out if isH(o[0])))
    for a,b in((0,290),(290,1000),(1000,2000),(2000,3000),(3000,4000),(4000,5200)):
        q=[o for o in out if a<=o[0]<b and not isH(o[0])];u=[o for o in q if o[1]<0]
        print(f"  records {a}-{b}: non-HUN {len(q)}, not ruled out by one exchange {len(u)}",[round(o[0]) for o in u][:8])
    from collections import Counter
    print("  winning exchange (raised level, lowered level), over 1000 digits:",Counter(o[2] for o in out if o[0]>1000 and o[1]>=0).most_common(6))
    # every HCN, not only records (every 7th from 1000 digits on)
    js=[int(j) for j in np.flatnonzero(dg>=1000)[::7]]
    with Pool(8) as p:allo=p.map(exch,js,chunksize=40)
    bad=[o for o in allo if o[1]<0 and not isH(o[0])]
    print("every 7th HCN from 1000 digits:",len(allo),"; not ruled out by one exchange:",len(bad),[round(o[0]) for o in bad][:10])
