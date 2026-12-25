# For a highly composite n with largest prime q (q' = next prime), bound Omega(n)
# using only swaps that would give a smaller number with at least as many divisors.
import math
N=60000
s=bytearray([1])*(N+1);s[0]=s[1]=0
for i in range(2,int(N**.5)+1):
    if s[i]:s[i*i::i]=bytearray(len(s[i*i::i]))
pr=[i for i in range(N+1) if s[i]]
def nxt(q):
    return pr[pr.index(q)+1]
def L(p,qq):   # largest L with p^L < qq
    k=0
    while p**(k+1)<qq:k+=1
    return k
def amax(p,qq): return 2*L(p,qq)          # from: p^floor((a+1)/2) < q'
def amin(p,q):                              # from: removing q, adding p^(a+1) must not help -> p^(a+1) > q
    a=0
    while p**(a+1)<q:a+=1
    return a
def threshold(a2,a3):
    # smallest 2^i 3^j with 2(a2+i+1)(a3+j+1) >= 3(a2+1)(a3+1): any prime p>=5 above it has exponent 1
    best=None
    for i in range(0,3*a2+4):
        for j in range(0,3*a3+4):
            if 2*(a2+i+1)*(a3+j+1)>=3*(a2+1)*(a3+1):
                v=2**i*3**j
                if best is None or v<best:best=v
                break
    return best
def omega_max(q):
    qq=nxt(q)
    A2=range(amin(2,q),amax(2,qq)+1); A3=range(amin(3,q),amax(3,qq)+1)
    T=max(threshold(a2,a3) for a2 in A2 for a3 in A3 if a3<=a2)
    om=0
    for p in pr:
        if p>q:break
        om+= amax(p,qq) if p<=T else 1
    return om,T
bad=[];first_ok=None
for q in pr:
    if q<11:continue
    if q>50461:break
    om,T=omega_max(q)
    if q<=4*om-2:bad.append(q)
print('largest q where the bound fails:',max(bad) if bad else None)
for q in (1009,2003,5003,10007,50459):
    print(q,omega_max(q),'need Omega <',(q+2)/4)
