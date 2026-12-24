import csv,numpy as np
from math import log,exp
N=3000000;sv=np.ones(N,bool);sv[:2]=False
for q in range(2,1733):
    if sv[q]:sv[q*q::q]=False
P=np.flatnonzero(sv).astype(float);LP=np.log(P);TH=np.cumsum(LP)
C={int(r['digits']):int(r['closest_to_record']) for r in csv.DictReader(open('data/run1/digits.csv'))};top=max(C)
def state(x):  # x = size of the largest prime; exact balanced exponents at that point
    eps=log(2)/log(x);m=int(np.searchsorted(P,x**.62));lp=LP[:m];a=np.floor(1/np.expm1(eps*lp)+1e-12)
    D=TH[np.searchsorted(P,x,side='right')-1];D=(D+((np.maximum(a,1)-1)*lp).sum())/log(10)
    return D,a,eps*lp-np.log((a+2)/(a+1)),-eps*lp-np.log(a/(a+1))
def loc(D):
    v=[C[d] for d in range(int(D*.97),int(D*1.03)+1) if d in C];return min(v)
XS=np.geomspace(90,2.9e6,2600);S=[state(x) for x in XS];DS=np.array([s[0] for s in S])
ok=(DS>40)&(DS<top*.97);Y=np.full(len(S),np.nan);Y[ok]=[np.log10(1+loc(d)) for d in DS[ok]]
tr=ok&(DS<=3000);te=ok&(DS>3000)
def feat(t,g):
    o=[]
    for D,a,up,dn in S:
        tt=t*D**-g;u=np.exp(-up/tt);s=a>=2
        o.append((u[s].sum(),u[~s].sum()))
    return np.array(o)
best=None
for t in(.004,.006,.01,.015,.025,.04,.08):
    for g in(0,.15,.3):
        f=feat(t,g)
        for nm,X in(('settled',f[:,:1]),('settled+mid',f),('total',f.sum(1,keepdims=True))):
            A=np.c_[X,np.ones(len(X))];w=np.linalg.lstsq(A[tr],Y[tr],rcond=None)[0];p=A@w
            c1=np.corrcoef(p[tr],Y[tr])[0,1];c2=np.corrcoef(p[te],Y[te])[0,1]
            if best is None or c1>best[0]:best=(c1,c2,t,g,nm,w,p,f)
c1,c2,t,g,nm,w,p,f=best
print(f"chosen on <=3000 digits only: {nm} t={t} g={g} fit {c1:.2f}; on unseen 3000-{top}: {c2:.2f}")
lt=np.log(DS);b=np.polyfit(lt[te],Y[te],1);b2=np.polyfit(lt[te],p[te],1)
print("unseen, trend removed: %.2f"%np.corrcoef(Y[te]-np.polyval(b,lt[te]),p[te]-np.polyval(b2,lt[te]))[0,1])
T=f.sum(1) if nm=='total' else f@np.abs(w[:2]) if nm=='settled+mid' else f[:,0]
print("deepest dips of the 'undecided' score (low = burst-like)")
W=45
for i in range(len(T)):
    if T[i]==T[max(0,i-W):i+W+1].min() and DS[i]>40:print(f"  digits {DS[i]:>10.0f} score {T[i]:.2f} (small {f[i,0]:.2f} mid {f[i,1]:.2f})","actual shortfall %d"%round(10**Y[i]-1) if ok[i] else "beyond search")
bi=[(T[(DS>a)&(DS<b)].min()) for a,b in((224,298),(866,961))];print("score inside bursts 2,3 (min):",np.round(bi,2))
