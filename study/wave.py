# which prime exponents are "undecided" at each size, and does that track how close HCN get to the record?
import csv,sys,bisect
import numpy as np
from math import log
N=120000;sv=np.ones(N,bool);sv[:2]=False
for q in range(2,400):
    if sv[q]:sv[q*q::q]=False
P=np.flatnonzero(sv).astype(float);LP=np.log(P)
k=np.arange(1,41);e=(np.log1p(1/k)[None,:]/LP[:,None]).ravel();o=np.argsort(-e);ST=e[o];PI=o//40
dig=np.cumsum(LP[PI])/log(10)
R=[tuple(int(r[c]) for c in('digits','closest_to_record')) for r in csv.DictReader(open('data/run1/digits.csv'))]
C=dict(R);top=R[-1][0]
H=[l.rstrip('\n').split(' ') for l in open('data/run1/hnn.txt')][:-1];HD=[int(h[0]) for h in H]
def at(D):
    i=int(np.searchsorted(dig,D));a=np.bincount(PI[:i],minlength=len(P)).astype(float);eps=ST[i]
    up=eps*LP-np.log((a+2)/(a+1))
    with np.errstate(divide='ignore'):dn=np.where(a>0,-eps*LP-np.log(a/(a+1)),9)
    return a,up,dn
def loc(D):  # local best: smallest shortfall within 3%
    v=[C[d] for d in range(int(D*.97),int(D*1.03)+1) if d in C];return min(v)
G=np.unique(np.geomspace(40,top*.97,260).astype(int))
F=[];Y=[]
for D in G:
    a,up,dn=at(D);small=a>=2
    f=[]
    for t in(.002,.005,.01,.02):f+=[(up[small]<t).sum(),(dn[small]<t).sum()]
    # extra copies carried by the record holder, beyond the best-balanced number
    j=min(range(len(H)),key=lambda j:abs(HD[j]-D)) if D<200 else max(0,bisect.bisect(HD,D)-1)
    sh=[int(x) for x in H[j][5].split(',')];aa,_,_=at(HD[j]);v=np.zeros(len(P))
    for c in sh:v[:c]+=1
    d=v-aa;ex=(np.maximum(d,0)*LP)[aa>=2].sum();f+=[ex,(np.maximum(d,0)[:4]*LP[:4]).sum(),(np.maximum(d,0)*LP)[4:][aa[4:]>=2].sum()]
    f+=list(up[:6]);F.append(f);Y.append(loc(D))
F=np.array(F,float);Y=np.array(Y,float)
names=[f"{s}<{t}" for t in(.002,.005,.01,.02) for s in('up','down')]+['record extras all','extras 2,3,5,7','extras other']+[f"up cost {int(p)}" for p in P[:6]]
rk=lambda x:np.argsort(np.argsort(x)).astype(float)
def det(y):  # remove the slow trend in log size
    X=np.vander(np.log(G),3);return y-X@np.linalg.lstsq(X,y,rcond=None)[0]
ly=np.log10(Y+1)
print("correlation with shortfall (trend removed); + means more of it = further from a burst")
for n,x in zip(names,F.T):print(f"  {n:20s} {np.corrcoef(det(x),det(ly))[0,1]:+.2f}")
print("\npeaks and troughs: extra cost of one more 2,3,5,7,11,13 (small = undecided) and of one fewer")
for D in(60,150,261,500,913,1400,2000,3000,4861,7000,10213,13000,19346,22881,28000,32000):
    a,up,dn=at(D);j=bisect.bisect(HD,D)-1;sh=[int(x) for x in H[j][5].split(',')];v=np.zeros(len(P))
    for c in sh:v[:c]+=1
    print(D,"short",loc(D),"ideal",a[:7].astype(int),"record",v[:7].astype(int),"up",np.round(up[:7]*1000).astype(int),"down",np.round(dn[:7]*1000).astype(int))
