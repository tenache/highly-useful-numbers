# Level-swap test far out, without building every HCN from 1.
# Builds the HCN of a window [lo-back, hi] digits as level vectors (c_k = primes with exponent >= k),
# then tests every HCN in [lo, hi]. Rows older than the window are assumed to divide every tested HCN;
# the script checks that assumption on the oldest rows it holds.
import sys,itertools,numpy as np
from collections import Counter
from multiprocessing import Pool
sys.path.insert(0,'.');import search as S
L10=np.array(S.LP)/np.log(10);KM=48
cum=np.cumsum(L10[S.STI]);LOGP=np.array(S.LP)
def levels(a):return np.array([(a>=k).sum() for k in range(1,KM+1)],np.int32)
def build(i):
    need,ch=S.step((i,0.05));a=S.expo(i);c0=levels(a);base=float(a@L10);out=[]
    for chg in ch:
        c=c0.copy();x=base
        for p,d in chg:
            e=int(a[p])
            if d>0:c[e:e+d]+=1
            else:c[e+d:e]-=1
            x+=d*L10[p]
        out.append((x,c))
    return out
def test(args):
    j,=args;c=C[j];rows=C[:j];d=rows-c
    ok=(d<=1).all(1)&(d[:,0]<=0)
    L=int((ok&(rows[:,0]==c[0])&(d[:,1:]<=0).all(1)).sum())
    ex=(d[:,1:]==1)&ok[:,None];bits=(ex*(1<<np.arange(KM-1,dtype=np.int64))).sum(1)
    cnt=Counter(bits[ok&(rows[:,0]<c[0])&(bits>0)].tolist())
    if c[1]>=c[0]:return (float(X[j]),L,None,())
    budget=LOGP[c[0]-1];cost={k:LOGP[c[k-1]] for k in range(2,KM+1)}
    cand=sorted([k for k in cost if cost[k]<budget],key=lambda k:cost[k])[:40]
    best=(-10**9,())
    for r in range(1,5):
        for Sset in itertools.combinations(cand,r):
            if sum(cost[k] for k in Sset)>=budget:continue
            m=sum(1<<(k-2) for k in Sset);g=sum(v for b,v in cnt.items() if b&m==b)-L
            if g>best[0]:best=(g,Sset)
    hW=int((d<=0).all(1).sum())+1
    return (float(X[j]),L,best[0],best[1],hW)
if __name__=='__main__':
    lo,hi,back=map(float,sys.argv[1:4])
    i0=int(np.searchsorted(cum,lo-back))-1;i1=int(np.searchsorted(cum,hi))+1
    with Pool(10) as p:parts=p.map(build,range(i0,i1),chunksize=4)
    R=sorted([r for q in parts for r in q],key=lambda r:r[0])
    X=np.array([r[0] for r in R]);C=np.array([r[1] for r in R])
    np.savez_compressed(f'study/window_{int(lo)}.npz',X=X,C=C)
    js=[int(j) for j in np.flatnonzero((X>=lo)&(X<=hi))]
    # oldest rows: do they divide the tested HCN?
    old=C[:200];print("HCN in window",len(X),"tested",len(js),"; oldest 200 rows dividing every tested HCN:",bool(all((old<=C[j]).all() for j in js[::50])))
    with Pool(10) as p:out=p.map(test,[(j,) for j in js],chunksize=8)
    np.save(f'study/window_{int(lo)}_out.npy',np.array([(o[0],o[1],o[2] if o[2] is not None else np.nan,o[4] if len(o)>4 else -1) for o in out]))
    g=np.array([o[2] if o[2] is not None else np.nan for o in out]);hW=np.array([o[4] if len(o)>4 else -1 for o in out])
    rec=hW>np.maximum.accumulate(np.r_[-1,hW[:-1]])   # records within the tested stretch
    print("records in stretch",rec.sum(),"; records not ruled out:",int((rec&~(g>=0)).sum()),"; all HCN not ruled out:",int((~(g>=0)).sum()))
    print("smallest gain among records:",np.nanmin(g[rec]),"at",X[js][rec][np.nanargmin(g[rec])],"; loss median",int(np.median([o[1] for o in out])))
    w=np.argsort(np.where(rec,g,np.inf))[:5];print("5 tightest records:",[(round(out[k][0],1),out[k][1],out[k][2],out[k][3]) for k in w])
