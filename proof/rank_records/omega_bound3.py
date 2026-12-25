# Same bounds as omega_bound2, with swaps using 2,3,5,7,11. For each prime q (largest prime
# of an HCN), Omega_max(q) and a size bound. Fails only if no power of 2 lies in (2*Omega_max-1, q).
import math,itertools,sys
SM=[2,3,5,7,11]
N=3000
s=bytearray([1])*(N+1);s[0]=s[1]=0
for i in range(2,int(N**.5)+1):
    if s[i]:s[i*i::i]=bytearray(len(s[i*i::i]))
pr=[i for i in range(N+1) if s[i]]
nx={pr[i]:pr[i+1] for i in range(len(pr)-1)}
def L(p,qq):
    k=0
    while p**(k+1)<qq:k+=1
    return k
amax=lambda p,qq:2*L(p,qq)
def amin(p,q):
    a=0
    while p**(a+1)<q:a+=1
    return a
def T(a,ex):
    # smallest prod SM[i]^t_i with a*prod(e_i+t_i+1) >= (a+1)*prod(e_i+1)
    base=1
    for e in ex:base*=e+1
    target=(a+1)*base
    best=[None]
    def rec(idx,num,v):
        if best[0] is not None and v>=best[0]:return
        if idx==len(SM)-1:
            e=ex[idx]
            need=-(-target//num)            # need (e+t+1) >= need
            t=max(0,need-(e+1))
            w=v*SM[idx]**t
            if best[0] is None or w<best[0]:best[0]=w
            return
        e=ex[idx];t=0
        while True:
            w=v*SM[idx]**t
            if best[0] is not None and w>=best[0]:break
            rec(idx+1,num*(e+t+1),w)
            if num*(e+t+1)*1>=target and False:break
            t+=1
            if t>4*e+8:break
    rec(0,a,1)
    return best[0]
cache={}
def bounds(q):
    qq=nx[q]
    rs=[range(amin(p,q),amax(p,qq)+1) for p in SM if p<=q]
    combos=[c for c in itertools.product(*rs) if all(c[i]>=c[i+1] for i in range(len(c)-1))]
    if len(combos[0])<len(SM):return None
    amx=max(amax(13,qq),1)
    Ts={a:max(cache.setdefault((a,c),T(a,c)) for c in combos) for a in range(2,amx+1)}
    om=0;lg=0.0
    for p in pr:
        if p>q:break
        if p in SM:b=amax(p,qq)
        else:
            b=1
            for a in range(2,amax(p,qq)+1):
                if p<=Ts[a]:b=a
        om+=b;lg+=b*math.log10(p)
    return om,lg
def passes(q,om):
    s=1
    while 2**s<q:
        if 2**s>2*om-1:return True
        s+=1
    return False
fails=[];lgmax=0.0
for q in pr:
    if q<13 or q>1733:continue
    r=bounds(q)
    if not passes(q,r[0]):fails.append(q)
q0=max(fails)
lgmax=max(bounds(q)[1] for q in pr if 13<=q<=q0)
print('swap test proved for every HCN with largest prime above',q0)
print('an HCN with largest prime <=',q0,'has at most',math.floor(lgmax)+1,'digits')
