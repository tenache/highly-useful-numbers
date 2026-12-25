import re,sys
from math import comb
from collections import Counter
P=[];x=2
while len(P)<400:
    if all(x%p for p in P if p*p<=x):P.append(x)
    x+=1
def exps(n):
    e=[]
    for p in P:
        if n==1:break
        k=0
        while n%p==0:n//=p;k+=1
        e.append(k)
    return e
def H(e):  # ordered factorizations from exponent list
    e=[a for a in e if a]
    if not e:return 1
    W=sum(e);c=Counter(e)
    g=[0]*(W+1)
    for j in range(1,W+1):
        v=1
        for a,m in c.items():v*=comb(a+j-1,j-1)**m
        g[j]=v
    # f_k = sum_i (-1)^i C(k,i) g(k-i); H = sum_k f_k
    tot=0
    for k in range(1,W+1):
        tot+=sum((-1)**i*comb(k,i)*g[k-i] for i in range(k))
    return tot
def val(e):
    v=1
    for p,a in zip(P,e):v*=p**a
    return v
# sanity: H(12)=8, H(6)=3
M=3000;HS=[0]*(M+1);HS[1]=1
for d in range(1,M//2+1):
    for m in range(2*d,M+1,d):HS[m]+=HS[d]
assert all(H(exps(n))==HS[n] for n in range(1,M+1))
s=open(sys.argv[1],encoding='utf8').read()
L=[int(t) for t in re.findall(r'\d+',s.split('swap:')[1])]
left=[]
for n in L:
    e=exps(n);h=H(e);dead=False
    cands=[]
    t=len(e)
    for r in range(1,4):          # remove the r largest primes (exponent 1)
        if t-r<1 or any(e[t-i]!=1 for i in range(1,r+1)):break
        cut=1
        for i in range(1,r+1):cut*=P[t-i]
        base=e[:t-r]
        for pi_ in range(min(6,len(base))):   # add powers of a small prime
            p=P[pi_];s_=1
            while p**s_<cut:
                f=base[:];f[pi_]+=s_
                if all(f[i]>=f[i+1] for i in range(len(f)-1)):cands.append(f)
                s_+=1
    for f in cands:
        if val(f)<n and H(f)>=h:dead=True;break
    if not dead:left.append(n)
print('checked',len(L),'still standing',len(left))
print(left[:60])
print('largest digits',len(str(max(left))) if left else 0)
