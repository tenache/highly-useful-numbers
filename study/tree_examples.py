"""Examples for tree_language.md: HCN, h and HUN up to 10^8, then, for each HUN, the nodes on its path to the
root (drop the last prime one at a time) that are not HUN, and whether a swap rules them out (cut the largest
prime P, graft up to 3 smaller primes with product < P, and the result has at least as many HCN dividing it).
A node "swapped out" with a HUN below it shows that the swap rules out one node, never its subtree.
usage: python -I tree_examples.py   (about a minute)
"""
import itertools
N = 10**8
PR = [2,3,5,7,11,13,17,19,23,29,31]
def fac(n):
    f=[]
    for p in PR:
        while n%p==0: f.append(p); n//=p
    return f if n==1 else None
def ndiv(n):
    from collections import Counter
    r=1
    for e in Counter(fac(n)).values(): r*=e+1
    return r
# all numbers with non-increasing exponents (HCN candidates) up to N
cands=[]
def gen(i,n,emax):
    cands.append(n)
    if i==len(PR): return
    m=n
    for e in range(1,emax+1):
        m*=PR[i]
        if m>N: break
        gen(i+1,m,e)
gen(0,1,40); cands.sort()
hcn=[];b=0
for n in cands:
    d=ndiv(n)
    if d>b: b=d; hcn.append(n)
h=lambda n: sum(1 for c in hcn if n%c==0)
# HUN: HCN with h above every smaller number. The max of h below n is reached on candidates (non-increasing exponents) -- check on cands.
hun=[];best=0
for n in cands:
    v=h(n)
    if v>best:
        best=v
        if n in hcn: hun.append(n)
print('HUN', hun)
hs=set(hun)
def swap(n):
    f=fac(n); P=f[-1]; base=n//P; out=[]
    for r in range(1,4):
        for g in itertools.combinations_with_replacement([p for p in PR if p<P],r):
            q=1
            for x in g: q*=x
            if q<P and h(base*q)>=h(n): out.append((g,base*q,h(base*q)))
    return out
for x in hun:
    f=fac(x)
    for k in range(1,len(f)):
        a=1
        for p in f[:k]: a*=p
        if a not in hs:
            s=swap(a)
            print(f'HUN {x}={"*".join(map(str,f))} h={h(x)}  ancestor {a}={"*".join(map(str,f[:k]))} h={h(a)} not HUN; swap: {s[:2] if s else "none works"}')
