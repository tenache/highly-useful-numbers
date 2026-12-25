# Can the finite check (largest prime P <= 31, appearing once) be done by hand?
# Use only: non-increasing exponents; next-prime bound p^k > P' => e_p <= 2k-2;
# Lemma C: 2^j r < P => e_r >= 2^j; and a few named swaps "divide by w, multiply by P'".
from fractions import Fraction as F
from itertools import product
pr=[2,3,5,7,11,13,17,19,23,29,31,37]
sw={23:[{5:1,11:1}],19:[{2:2,7:1}],17:[{2:2,7:1}],13:[{2:1,3:2},{3:1,7:1}],
    11:[{2:1,7:1},{3:1,5:1}],7:[{3:1,5:1}]}
hc=lambda n: None
def d(n):
    c=1;p=2
    while n>1:
        k=0
        while n%p==0: n//=p;k+=1
        c*=k+1;p+=1
    return c
allleft=[]
for L in range(10,-1,-1):
    P=pr[L];N=pr[L+1];R=[]
    for i in range(L):
        p=pr[i];k=1
        while p**k<=N:k+=1
        hi=max(2*k-2,k-1);lo=1;j=0
        while 2**j*p<P: lo=max(lo,2**j);j+=1
        R.append(range(lo,hi+1))
    c1=[v for v in product(*R) if all(v[i]>=v[i+1] for i in range(L-1))]
    left=[]
    for v in c1:
        e=dict(zip(pr,v));kill=False
        for w in sw.get(P,[]):
            x=1;r=F(2)
            for p,t in w.items():
                x*=p**t
                r*=F(e[p]-t+1,e[p]+1) if e[p]>=t else 0
            assert x>N
            if r>=1: kill=True
        if not kill: left.append(v)
    ns=[]
    for v in left:
        n=P
        for p,a in zip(pr,v): n*=p**a
        ns.append(n)
    allleft+=ns
    print('P',P,'ranges',[(r.start,r.stop-1) for r in R],'after bounds',len(c1),'after swaps',len(left),sorted(ns))
el={1,4,6,12,24,36,48,120,240,360,720}
print('total',len(allleft),'answers among them',len(el&set(allleft)),'not answers',sorted(set(allleft)-el))
