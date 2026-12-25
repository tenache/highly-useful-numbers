import math,sys
src=open('count_patterns.py',encoding='utf8').read()
exec(src[:src.index("tot=0")])
sm=open('small.py',encoding='utf8').read()
Hsrc=sm[sm.index('def H(e):'):sm.index('def val(e):')]
from math import comb
from collections import Counter
exec(Hsrc)
def multi_ok(e,ps):
    Om=sum(e);Q=1;bound=1;t=0
    for i in range(len(e)-1,0,-1):
        if e[i]!=1:break
        t+=1;Q*=ps[i];bound*=2*(Om-t)+1
        s=bound.bit_length()
        if 2**s<Q:return True
    return False
def val(e,ps):
    v=1
    for p,a in zip(ps,e):v*=p**a
    return v
def exact_swap(e,ps):
    h=H(e);n=val(e,ps);t=len(e)
    for r in range(1,4):
        if t-r<1 or any(e[t-i]!=1 for i in range(1,r+1)):break
        cut=1
        for i in range(1,r+1):cut*=ps[t-i]
        base=e[:t-r]
        for j in range(min(6,len(base))):
            s_=1
            while ps[j]**s_<cut:
                f=base[:];f[j]+=s_
                if val(f,ps)<n and H(f)>=h:return True
                s_+=1
    return False
eleven={1,4,6,12,24,36,48,120,240,360,720}
left=[];total=0
for q in pr:
    if q>113:break
    if q<3:continue
    qq=nx[q];ps=[p for p in pr if p<=q]
    if q>=17:
        rs=[range(amin(p,q),amax(p,qq)+1) for p in SM]
        combos=[c for c in itertools.product(*rs) if all(c[i]>=c[i+1] for i in range(len(c)-1)) and pair_ok(c) and upper_ok(c,qq) and lower_ok(c,q)]
        amx=max(amax(SM[-1]+1,qq),1)
        Tm={a:max(T(a,c) for c in combos) for a in range(2,amx+1)}
    hi=[];lo=[]
    for p in ps:
        h=amax(p,qq)
        if q>=17 and p not in SM:
            b=1
            for a in range(2,h+1):
                if p<=Tm[a]:b=a
            h=b
        hi.append(h if p!=q else 1);lo.append(max(1,amin(p,q)) if p!=q else 1)
    def gen(i,prev,cur):
        if i==len(ps):yield list(cur);return
        for a in range(lo[i],min(hi[i],prev)+1):
            cur.append(a);yield from gen(i+1,a,cur);cur.pop()
    for e in gen(0,10**9,[]):
        total+=1
        n=val(e,ps)
        if n in eleven:continue
        if multi_ok(e,ps):continue
        if exact_swap(e,ps):continue
        left.append(n)
print('patterns',total,'not settled by a rank swap:',len(left))
print(sorted(left)[:40])
