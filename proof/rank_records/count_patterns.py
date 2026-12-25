import math,sys
src=open('omega_bound7.py',encoding='utf8').read()
exec(src[:src.index("lo,hi=int(sys.argv[1])")])
tot=0
for q in pr:
    if q>113:break
    if q<3:continue
    qq=nx[q]
    ps=[p for p in pr if p<=q]
    # per-prime ranges: lower from amin (and >=1), upper from amax and T thresholds (max over patterns)
    if q>=17:
        rs=[range(amin(p,q),amax(p,qq)+1) for p in SM]
        combos=[c for c in itertools.product(*rs) if all(c[i]>=c[i+1] for i in range(len(c)-1)) and pair_ok(c) and upper_ok(c,qq) and lower_ok(c,q)]
        amx=max(amax(SM[-1]+1,qq),1)
        Tm={a:max(T(a,c) for c in combos) for a in range(2,amx+1)}
    else:
        combos=None;Tm={}
    hi=[];lo=[]
    for p in ps:
        h=amax(p,qq)
        if q>=17 and p not in SM:
            b=1
            for a in range(2,h+1):
                if p<=Tm[a]:b=a
            h=b
        hi.append(h if p!=q else 1);lo.append(max(1,amin(p,q)) if p!=q else 1)
    # count non-increasing sequences
    from functools import lru_cache
    @lru_cache(None)
    def cnt(i,prev):
        if i==len(ps):return 1
        return sum(cnt(i+1,a) for a in range(lo[i],min(hi[i],prev)+1))
    c=cnt(0,10**9);tot+=c
    if c>0:print(q,c,'patterns (small-prime patterns surviving:',len(combos) if combos else '-',')')
print('total',tot)
