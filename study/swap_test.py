# For HCN n with largest prime P: best over small primes q of h(q*n/P) - h(n).
# If >= 0, the smaller number q*n/P holds at least as many HCN, so n is not an HNN.
import numpy as np,sys
Z=np.load('study/hcn_table.npz');M=Z['M'].astype(np.int16);dg=Z['dg']
KMAX=int(M.max())+2
def conj(v):  # v nonincreasing -> counts of primes with exponent >= k, k=1..KMAX
    return np.array([(v>=k).sum() for k in range(1,KMAX+1)],np.int16)
Cj=np.array([conj(v) for v in M])
def h(v):  # number of HCN dividing the number with exponent vector v
    w=np.minimum.accumulate(v)            # largest nonincreasing vector below v
    c=conj(w);return int((Cj<=c).all(1).sum())
HUN=set(round(float(l.split()[1]),4) for l in open('data/run1/hnn.txt') if l.split()[4]=='1')
idx=sorted(set(list(range(0,2000))+list(np.unique(np.geomspace(2000,len(M)-1,int(sys.argv[1])).astype(int)))))
rows=[]
for j in idx:
    n=M[j].copy();s=np.flatnonzero(n);P=s[-1];hn=h(n);best=(-10**9,None)
    if n[P]!=1 or P<1:continue
    for q in range(min(P,15)):
        v=n.copy();v[q]+=1;v[P]-=1;g=h(v)-hn
        if g>best[0]:best=(g,q)
    rows.append((dg[j],round(dg[j],4) in HUN,hn,best[0],best[1]))
R=np.array([(r[0],r[1],r[2],r[3]) for r in rows])
print("tested",len(R),"HCN; HUN among them",int(R[:,1].sum()))
print("HUN with swap gain >= 0 (would contradict):",[(round(r[0]),r[3]) for r in rows if r[1] and r[3]>=0])
for a,b in((0,10),(10,100),(100,300),(300,1000),(1000,2000),(2000,2501)):
    q=[r for r in rows if a<=r[0]<b and not r[1]];u=[r for r in q if r[3]<0]
    print(f"{a}-{b} digits: non-HUN HCN tested {len(q)}, not ruled out by the swap {len(u)}",[round(r[0]) for r in u][:12])
big=[r for r in rows if r[0]>1000];print("gain over 1000 digits: min",min(r[3] for r in big),"median",int(np.median([r[3] for r in big])))
print("which q wins (over 300 digits):",np.bincount([r[4] for r in rows if r[0]>300 and r[4] is not None]))
