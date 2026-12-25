import sys,math,itertools
import numpy as np
src=open('omega_bound2.py',encoding='utf8').read()
exec(src[:src.index('bad=')])          # reuse pr, nx, amax, T, cache ...
# 1) size bound: an HCN with largest prime q has log10(n) <= sum of (max exponent of p) * log10 p
def logmax(q):
    qq=nx[q]
    rs=[range(amin(p,q),amax(p,qq)+1) for p in SM]
    combos=[c for c in itertools.product(*rs) if c[0]>=c[1]>=c[2]]
    tot=sum(amax(p,qq)*math.log10(p) for p in SM)
    Ts={a:max(cache.setdefault((a,c),T(a,c)) for c in combos) for a in range(2,max(amax(7,qq),1)+1)}
    for p in pr:
        if p>q:break
        if p in SM:continue
        b=1
        for a in range(2,amax(p,qq)+1):
            if p<=Ts[a]:b=a
        tot+=b*math.log10(p)
    return tot
B=max(logmax(q) for q in pr if 2<=q<=1733)
print('any HCN with largest prime <= 1733 has at most',math.floor(B)+1,'digits')
# 2) the swap test on every HCN in the repo table
z=np.load(sys.argv[1]);M=z['M'];dg=z['dg']
P=[];x=2
while len(P)<M.shape[1]:
    if all(x%p for p in P if p*p<=x):P.append(x)
    x+=1
print('table:',len(M),'HCN up to',round(dg[-1]),'digits')
left=[];maxq_unproved=0
for row,d in zip(M,dg):
    nz=np.flatnonzero(row);t=nz[-1];q=P[t];Om=int(row.sum())
    ok=False
    if row[t]==1 and Om>1:
        s=1
        while 2**s<q:
            if 2**s>2*Om-1:ok=True;break
            s+=1
    if not ok:left.append(d)
print('HCN not ruled out by the swap test:',len(left),'largest has',math.floor(max(left))+1,'digits')
