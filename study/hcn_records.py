# h(n) for every HCN up to 5,200 digits, the "HCN records" (h larger than every earlier HCN),
# and the level-swap test on each record.
import numpy as np,sys
from multiprocessing import Pool
sys.argv=sys.argv[:1];exec(open('study/level_gain.py').read().split("if __name__")[0])
def hh(j):return int((C[:j+1]<=C[j]).all(1).sum())
if __name__=='__main__':
    with Pool(10) as p:H=np.array(p.map(hh,range(len(C)),chunksize=200))
    rec=np.flatnonzero(H>np.maximum.accumulate(np.r_[-1,H[:-1]]))
    with Pool(10) as p:out=p.map(test,[int(j) for j in rec],chunksize=10)
    HUN=[float(l.split()[1]) for l in open('data/run1/hnn.txt') if l.split()[4]=='1']
    isH=np.array([any(abs(dg[j]-u)<1e-6 for u in HUN) for j in rec])
    g=np.array([o[2] for o in out]);np.savez('study/hcn_records.npz',H=H,rec=rec,gain=g,L=[o[1] for o in out])
    print("HCN",len(C),"records",len(rec),"HUN among records",isH.sum(),"of HUN up to 5200:",sum(u<5200 for u in HUN))
    print("HUN wrongly ruled out:",int((g[isH]>=0).sum()))
    for a,b in((0,100),(100,300),(300,1000),(1000,2000),(2000,3000),(3000,4000),(4000,5200)):
        w=(dg[rec]>=a)&(dg[rec]<b)&~isH;u=w&(g<0)
        print(f"  {a}-{b}: non-HUN records {w.sum()}, not ruled out {u.sum()}",np.round(dg[rec][u]).astype(int)[:12],"min gain",g[w].min() if w.any() else None)
