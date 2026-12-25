import math,itertools
N=5000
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
SM=[2,3,5]
def T(a,ex):
    e2,e3,e5=ex;base=(e2+1)*(e3+1)*(e5+1);best=None
    for i in range(0,3*e2+4):
        for j in range(0,3*e3+4):
            d=a*(e2+i+1)*(e3+j+1)
            need=-(-(a+1)*base//d)          # (e5+k+1) >= need
            k=max(0,need-(e5+1))
            v=2**i*3**j*5**k
            if best is None or v<best:best=v
    return best
cache={}
def omega_max(q):
    qq=nx[q]
    rs=[range(amin(p,q),amax(p,qq)+1) for p in SM]
    combos=[c for c in itertools.product(*rs) if c[0]>=c[1]>=c[2]]
    om=sum(amax(p,qq) for p in SM)
    amx=max(amax(7,qq),1)
    Ts={}
    for a in range(2,amx+1):
        Ts[a]=max(cache.setdefault((a,c),T(a,c)) for c in combos)
    for p in pr:
        if p>q:break
        if p in SM:continue
        b=1
        for a in range(2,amax(p,qq)+1):
            if p<=Ts[a]:b=a
        om+=b
    return om
bad=[q for q in pr if 11<=q<=3137 and q<=4*omega_max(q)-2]
print('largest q where the bound fails:',max(bad) if bad else None)
print([ (q,omega_max(q),(q+2)/4) for q in (307,503,701,1009,1061)])
