# Short route to the classification (sketch, 2026-12-25; NOT yet reviewed or in Lean).
#
# Lemma C: for a prime q not dividing m and any prime r, H(qm) <= (v_r(m)+1) H(rm).
#   Take an ordered factorization of m with k factors. A new prime can join it in 2k+1 ways: multiply
#   one of the k factors, or stand alone in one of the k+1 gaps. For q this counts H(qm) exactly.
#   For r it gives factorizations of rm, each hit at most once per factor divisible by r, so at most
#   v_r(m)+1 times.
# With Lemma A (H(pm) >= 2H(m)): if w < q and 2^(Omega(w)-1) >= v_r(m)+1 for some prime r | w,
#   then H(wm) >= H(qm) with wm < qm, so qm is not a rank record.
# Large q, w = 2^s with 2^s < q < 2^(s+1), a = v_2(n): the next prime is < 2^(s+2) (Bertrand), and
#   swapping 2^(s+2) for it forces a+1 <= 2s+3 in a highly composite n. That is <= 2^(s-1) once
#   s >= 5, so every q > 32 is done. q from 17 to 31 is a finite check, still to be written out.
#   Still to be written out too: the largest prime appears once (except n = 4, 36).
# Usage: python -I short_route.py reference/b002182.txt
# Check: H(qm) <= (v_r(m)+1) H(rm) for q a new prime; then see which HCN it rules out.
import sys
from math import comb
from functools import lru_cache
pr=[p for p in range(2,1100) if all(p%d for d in range(2,int(p**.5)+1))]
def fac(n):
    e=[]; ps=[]
    for p in pr:
        if n==1: break
        k=0
        while n%p==0: n//=p; k+=1
        if k: ps.append(p); e.append(k)
    assert n==1
    return dict(zip(ps,e))
@lru_cache(None)
def Hs(sig):
    N=sum(sig)
    if N==0: return 1
    T=[0]*(N+1)
    for j in range(N+1):
        t=1
        for a in sig: t*=comb(a+j-1,a) if j else 0
        T[j]=t
    return sum(sum((-1)**(k-i)*comb(k,i)*T[i] for i in range(k+1)) for k in range(1,N+1))
def H(f): return Hs(tuple(sorted(f.values(),reverse=True)))
assert H(fac(720))==1888 and H(fac(5040))==20128
bad=0;cnt=0
for m in range(1,20001):
    try: f=fac(m)
    except AssertionError: continue
    if 1093 in f: continue
    hq=H({**f,1093:1})
    for r in (2,3,5,7):
        g=dict(f); g[r]=g.get(r,0)+1; cnt+=1
        if hq>(f.get(r,0)+1)*H(g): bad+=1
print("lemma checks",cnt,"failures",bad)
left=[];q2=[];tot=0;maxq=0
for line in open(sys.argv[1]):
    s=line.split()
    if len(s)<2 or not s[0].isdigit(): continue
    n=int(s[1])
    if n==1: left.append(1); continue
    try: f=fac(n)
    except AssertionError: break
    tot+=1; q=max(f); maxq=max(maxq,q)
    if f[q]!=1: q2.append(n); left.append(n); continue
    m=dict(f); del m[q]
    ok=False
    for w in range(2,q):
        fw=fac(w)
        if n==q: break
        if 2**(sum(fw.values())-1)>=min(m.get(r,0)+1 for r in fw): ok=True;break
    if not ok: left.append(n)
print("HCN tested",tot,"largest prime up to",maxq)
print("top prime squared:",q2)
print("not ruled out:",len(left)); 
for n in left: print(n,fac(n) if n>1 else {},end='; ')
