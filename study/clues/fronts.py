# For every HCN record up to 5,200 digits (an HCN that divides more HCN than any smaller HCN):
# split the HCN it misses (smaller HCN that don't divide it) by the kind of prime that causes the miss:
#   top    : the missed HCN reaches a bigger largest prime (exponent 1 front)
#   square : the missed HCN squares the next prime (exponent 2 front)
#   small  : the missed HCN has one more copy of a prime already at exponent >= 2
# Also: is the HCN a superior HCN (SHCN)?
import numpy as np,sys,collections
from multiprocessing import Pool
sys.path.insert(0,'.');import search as S
Z=np.load('study/hcn_table.npz');dg=Z['dg'];M=Z['M']
R=np.load('study/hcn_records.npz');rec=R['rec']
F=np.load('study/clues/shortfall.npz');sf=F['sf']
LP=np.log(np.array(S.P[:M.shape[1]+2],float))
def shcn(a):
    k=int(np.flatnonzero(a).max())+2;a=a[:k].astype(float);lp=LP[:k]
    lo=np.log1p(1/(a+1))/lp;hi=np.where(a>0,np.log1p(1/np.maximum(a,1))/lp,np.inf)
    return lo.max()<hi.min()
def kinds(j):
    a=M[j];rows=M[:j]
    ex=rows>a;miss=ex.any(1)
    first=np.argmax(ex[miss],1);val=rows[miss][np.arange(miss.sum()),first]
    k=np.where(val==1,0,np.where(val==2,1,2))
    cnt=np.bincount(k,minlength=3)
    bad=collections.Counter(S.P[p] for p,v in zip(first,val) if v>=3)
    return int(miss.sum()),cnt.tolist(),dict(bad.most_common(5))
if __name__=='__main__':
    with Pool(12) as p:K=p.map(kinds,[int(j) for j in rec],chunksize=20)
    sh=np.array([shcn(M[j]) for j in rec]);allsh=np.array([shcn(M[j]) for j in range(len(M))])
    np.savez('study/clues/fronts.npz',rec=rec,dg=dg[rec],sf=sf[rec],missed=[k[0] for k in K],kinds=[k[1] for k in K],shcn=sh)
    hun=sf[rec]<0
    print("records",len(rec),"HUN among them",hun.sum(),"SHCN among HUN",sh[hun].sum(),"SHCN among records",sh.sum(),"SHCN overall",allsh.sum(),"HCN",len(M))
    print("SHCN that are HUN, by digits:",[round(x) for x in dg[rec][sh&hun]][:60])
    print("SHCN that are not HUN:",[(round(x),int(s)) for x,s in zip(dg[rec][sh&~hun],sf[rec][sh&~hun])][:40])
    for j,k,s in zip(rec,K,sf[rec]):
        if dg[j]>800 and (s<0 or s<700):print(round(dg[j],1),"short",s,"missed",k[0],"top/square/small",k[1],"small primes",k[2])
