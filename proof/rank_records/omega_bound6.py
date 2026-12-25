# Ramanujan-style bounds: the exponents of the small primes are limited jointly, by swaps that
# remove several small prime powers at once for the next prime q' (upper side), or remove q and
# add several small prime powers (lower side). Then Omega_max(q) = max over the exponent patterns
# that survive of [their sum + the primes allowed twice, three times... by the T thresholds].
import math,itertools,sys
SM=[2,3,5,7,11,13]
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
def upper_ok(c,qq):
    # no removal of prod p_i^k_i > q' (minimal) with 2*prod(c_i-k_i+1) >= prod(c_i+1)
    base=1
    for e in c:base*=e+1
    def rec(i,v,num):
        if v>qq:return 2*num<base*1 and True or (2*num<base)   # True means this swap fails to beat n
        if i==len(c):return True
        k=0;w=v
        while k<=c[i]:
            r=rec(i+1,w,num*(c[i]-k+1)//1 if False else num*(c[i]-k+1))
            if not r:return False
            if w>qq:break
            k+=1;w*=SM[i]
        return True
    # rec returns False if some swap beats n
    suf=[1]*(len(c)+1)
    for t in range(len(c)-1,-1,-1):suf[t]=suf[t+1]*(c[t]+1)
    def go(i,v,num):
        if v>qq:return 2*num*suf[i]>=base   # found a beating swap? (untouched primes keep c+1)
        if i==len(c):return False
        k=0;w=v;cur=num
        while k<=c[i]:
            if go(i+1,w,num*(c[i]-k+1)):return True
            k+=1;w*=SM[i]
            if k>c[i]:break
        return False
    return not go(0,1,1)
def lower_ok(c,q):
    # no addition of prod p_i^k_i < q (removing q) with prod(c_i+k_i+1) >= 2*prod(c_i+1)
    base=1
    for e in c:base*=e+1
    suf=[1]*(len(c)+1)
    for t in range(len(c)-1,-1,-1):suf[t]=suf[t+1]*(c[t]+1)
    def go(i,v,num):
        if num*suf[i]>=2*base:return True
        if i==len(c):return False
        k=0;w=v
        while w<q:
            if go(i+1,w,num*(c[i]+k+1)):return True
            k+=1;w*=SM[i]
        return False
    return not go(0,1,1)
def pair_ok(c):
    for i in range(len(c)):
        for j in range(len(c)):
            if i==j:continue
            for y in range(1,c[j]+1):
                for x in range(1,10):
                    if SM[i]**x>=SM[j]**y:break
                    if (c[i]+x+1)*(c[j]-y+1)>=(c[i]+1)*(c[j]+1):return False
    return True
def T(a,ex):
    base=1
    for e in ex:base*=e+1
    target=(a+1)*base;best=[None]
    def rec(idx,num,v):
        if best[0] is not None and v>=best[0]:return
        if idx==len(SM)-1:
            need=-(-target//num);t=max(0,need-(ex[idx]+1));w=v*SM[idx]**t
            if best[0] is None or w<best[0]:best[0]=w
            return
        t=0
        while t<=4*ex[idx]+8:
            w=v*SM[idx]**t
            if best[0] is not None and w>=best[0]:break
            rec(idx+1,num*(ex[idx]+t+1),w);t+=1
    rec(0,a,1);return best[0]
def bounds(q):
    qq=nx[q]
    rs=[range(amin(p,q),amax(p,qq)+1) for p in SM]
    combos=[c for c in itertools.product(*rs) if all(c[i]>=c[i+1] for i in range(len(c)-1))
            and pair_ok(c) and upper_ok(c,qq) and lower_ok(c,q)]
    best=(0,0.0,None)
    big=[p for p in pr if p<=q and p not in SM]
    for c in combos:
        amx=max(amax(SM[-1]+1,qq),1)
        Ts={a:T(a,c) for a in range(2,amx+1)}
        om=sum(c);lg=sum(e*math.log10(p) for e,p in zip(c,SM))
        for p in big:
            b=1
            for a in range(2,amax(p,qq)+1):
                if p<=Ts[a]:b=a
            om+=b;lg+=b*math.log10(p)
        if om>best[0]:best=(om,max(lg,best[1]),c)
        else:best=(best[0],max(lg,best[1]),best[2])
    return best,len(combos)
def passes(q,om):
    s=1
    while 2**s<q:
        if 2**s>2*om-1:return True
        s+=1
    return False
if __name__=='__main__':
    lo,hi=int(sys.argv[1]),int(sys.argv[2])
    fails=[];lg=0.0
    for q in pr:
        if q<lo or q>hi:continue
        (om,l,c),n=bounds(q);lg=max(lg,l)
        if not passes(q,om):fails.append(q)
        if q in (307,521,701,1009,1019):print(q,'Omega_max',om,'worst pattern',c,'patterns',n,flush=True)
    print('range of q:',lo,'to',hi)
    print('fails at:',fails[-5:],'largest',max(fails) if fails else None)
    print('max digits for q in range:',math.floor(lg)+1)
