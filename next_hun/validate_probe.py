# Simulate the probe's sampling on the exact table (0-5,200 digits) and compare its swap gain with the exact gain.
import sys,os,numpy as np
from multiprocessing import Pool
HERE=os.path.dirname(os.path.abspath(__file__));sys.path.insert(0,HERE)
import probe as PR
ROOT=os.path.dirname(HERE)
Z=np.load(os.path.join(ROOT,'study','hcn_table.npz'));dg=Z['dg'];M=Z['M']
R=np.load(os.path.join(ROOT,'study','hcn_records.npz'));rec=R['rec'];gain=R['gain']
C=np.stack([(M>=k).sum(1) for k in range(1,PR.KM+1)],1).astype(np.int32)
STEP=np.searchsorted(PR.CUM,dg)
FULL,BACK,STRIDE=float(sys.argv[1]),float(sys.argv[2]),int(sys.argv[3])
def one(t):
    j=int(rec[t]);D=dg[j]
    lo=np.searchsorted(dg,D*(1-BACK));fe=np.searchsorted(dg,D*(1-FULL))
    i_f=STEP[fe];off=int(np.random.default_rng(int(D*1000)).integers(STRIDE))
    keep=np.zeros(j+1,bool);keep[fe:]=True
    samp=(np.arange(j+1)>=lo)&(np.arange(j+1)<fe)&(STEP[:j+1]<i_f-1)&((STEP[:j+1]-STEP[lo]-off)%STRIDE==0)
    idx=np.flatnonzero(keep|samp)
    ex=keep[idx];W=np.where(ex,1.,STRIDE)
    PR.init(C[idx],dg[idx],W,ex,STEP[idx],int(np.flatnonzero(ex)[0]+max(1,ex.sum()//10)))
    r=PR.pass2(len(idx)-1)
    return float(D),int(gain[t]),r['gain_est'],r['gain_sd'],r['gain_exact'],r['certain']
if __name__=='__main__':
    T=[t for t in range(len(rec)) if dg[rec[t]]>300 and gain[t]>-1e8]
    with Pool(20) as p:out=p.map(one,T,chunksize=4)
    A=np.array([(o[0],o[1],o[2] if o[2] is not None else np.nan,o[3] if o[3] is not None else np.nan,o[4] if o[4] is not None else np.nan,o[5] if o[5] is not None else 0) for o in out],float)
    D,g,ge,sd,gx,cert=A.T;ok=~np.isnan(ge)
    print(f"full {FULL} back {BACK} stride {STRIDE}: records tested {ok.sum()}")
    print(" exact gain < 0 (HUN):",int((g<0).sum()),"; probe estimate < 0 among them:",int(((g<0)&(ge<0)).sum()))
    print(" false candidates (estimate < 0, exact >= 0):",int(((ge<0)&(g>=0)).sum())," within 2 sd of 0 but exact >= 0:",int(((ge<2*sd)&(g>=0)).sum()))
    print(" certain rule-outs (exact part >= 0) that are really HUN:",int(((gx>=0)&(g<0)&(cert>0)).sum()))
    e=ge-g;print(f" estimate - exact: median {np.nanmedian(e):.1f}, mean {np.nanmean(e):.1f}; |error| <= 2 sd in {np.nanmean(np.abs(e)<=2*np.maximum(sd,1))*100:.0f}% of records")
    for a,b in ((300,1000),(1000,3000),(3000,5200)):
        w=ok&(D>=a)&(D<b);print(f"  {a}-{b}: median error {np.nanmedian(e[w]):.1f}, median |error|/exact {np.nanmedian(np.abs(e[w])/np.maximum(np.abs(g[w]),1)):.2f}, median sd {np.nanmedian(sd[w]):.1f}")
    np.save(os.path.join(HERE,'validation','probe_vs_exact.npy'),A)
