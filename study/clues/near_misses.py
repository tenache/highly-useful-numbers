# Near misses: HCN that come closest to being HUN, what beats them, and why.
# Uses the full HCN table to 5,200 digits (study/hcn_table.npz, study/hcn_records.npz)
# and the HNN records of the exact search (data/run1/hnn.txt).
import numpy as np,collections,json,sys
sys.path.insert(0,'.');import search as S
Z=np.load('study/hcn_table.npz');dg=Z['dg'];M=Z['M']
H=np.load('study/hcn_records.npz')['H']+1                # table has no 1; count it
KM=int(M.max())+2
C=np.stack([(M>=k).sum(1) for k in range(1,KM+1)],1).astype(np.int32)
hn=[l.split() for l in open('data/run1/hnn.txt')]
X=np.array([float(r[1]) for r in hn]);Hh=np.array([int(r[2]) for r in hn]);U=np.array([r[4]=='1' for r in hn])
SH=[[int(v) for v in r[5].split(',')] if len(r)>5 else [] for r in hn]
idx=np.searchsorted(X,dg-1e-6);rec=idx-1                 # the HNN record just below each HCN
sf=Hh[rec]-H                                            # shortfall: <0 means HUN
assert (sf<0).sum()+1==107
P=S.P
def lv(shape):c=np.zeros(KM,np.int32);c[:len(shape)]=shape[:KM];return c
def expo(c):return np.array([(c>i).sum() for i in range(M.shape[1])],np.int32)
def fact(a,small=12):
    nz=np.flatnonzero(a);t=[f"{P[i]}^{a[i]}" if a[i]>1 else f"{P[i]}" for i in nz if a[i]>1]
    ones=[i for i in nz if a[i]==1];return " x ".join(t)+f" x (every prime from {P[ones[0]]} to {P[ones[-1]]})"
# lower envelope: smallest shortfall in 3% bins, then the bins that beat their neighbours
ed=[1.0];
while ed[-1]<dg[-1]:ed.append(ed[-1]*1.03)
B=[]
for a,b in zip(ed,ed[1:]):
    w=np.flatnonzero((dg>=a)&(dg<b))
    if len(w):j=w[np.argmin(sf[w])];B.append(j)
mins=[B[i] for i in range(1,len(B)-1) if sf[B[i]]<=sf[B[i-1]] and sf[B[i]]<=sf[B[i+1]] and dg[B[i]]>961]
out=[]
for j in mins:
    a=M[j].astype(np.int32);r=rec[j];c=C[j];cm=lv(SH[r]);am=expo(cm)
    isH=bool(np.any(np.abs(dg-X[r])<1e-6))
    divn=(C<=c).all(1);divm=(C<=cm).all(1)
    below=dg<dg[j]-1e-9
    onlym=np.flatnonzero(divm&~divn);onlyn=np.flatnonzero(divn&~divm)
    def why(rows,big,small):   # for HCN dividing big but not small: which primes small lacks
        cnt=collections.Counter()
        for i in rows:
            ex=np.flatnonzero(M[i,:len(small)]>small[:M.shape[1]]);cnt[" ".join(f"{P[e]}^{M[i,e]}" for e in ex[:4])]+=1
        return cnt.most_common(6)
    missed=np.flatnonzero(below&~divn)
    d=am-a;up=[(P[i],int(d[i])) for i in np.flatnonzero(d) if d[i]>0];dn=[(P[i],int(d[i])) for i in np.flatnonzero(d) if d[i]<0]
    out.append(dict(digits=round(dg[j],1),shortfall=int(sf[j]),h=int(H[j]),record_h=int(Hh[r]),record_digits=round(X[r],1),
        record_is_hcn=isH,missed=len(missed),winner_has_more=up,winner_has_less=dn,
        n_fact=fact(a),m_fact=fact(am),
        why_m_wins=why(onlym,cm,a),why_n_has=why(onlyn,c,am),n_missed_by_prime=why(missed,None,a)))
    o=out[-1]
    print(f"\n== {o['digits']} digits: short by {o['shortfall']} (divides {o['h']} HCN, record {o['record_h']} at {o['record_digits']} digits, record is HCN: {isH})")
    print("  n =",o['n_fact'][:200]);print("  winner has more:",up[:8],"less:",dn[:8])
    print("  HCN only the winner divides:",len(onlym),o['why_m_wins'][:4]);print("  HCN only n divides:",len(onlyn),o['why_n_has'][:4])
    print("  all HCN n misses:",len(missed),o['n_missed_by_prime'][:5])
json.dump(out,open('study/clues/near_misses.json','w'),indent=1,default=int)
np.savez('study/clues/shortfall.npz',dg=dg,sf=sf,rec=rec)
