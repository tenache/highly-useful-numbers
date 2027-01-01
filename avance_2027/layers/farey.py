"""One universal support offset from rational brackets. No HCN inputs."""
from functools import lru_cache

def root(n,j):
    a=1
    b=1<<((n.bit_length()+j-1)//j)
    while b-a>1:
        c=(a+b)//2
        if c**j<=n: a=c
        else: b=c
    return a

def brackets(k,J):
    # The two endpoints have determinant 1. Take mediants until the order limit.
    a,b,c,d=0,1,1,1
    while b+d<=J:
        p,q=a+c,b+d
        if (k+1)**q>k**q<<p: a,b=p,q
        else: c,d=p,q
        yield a,b,c,d

def offset(P,J=None):
    if J is None: J=max(256,root(P**11,40)+1)
    @lru_cache(None)
    def floor(p,q): return root(P**p,q)
    total=0
    costs=[]
    for k in range(2,2*P.bit_length()-1):
        # Delete floor((k+1)/2) copies. At least half the contribution remains.
        v=root(P,(k+1)//2)
        best=v-1
        for a,b,c,d in brackets(k,J):
            if b+d-1>=best: break
            gap=floor(c,d)-floor(a,b)+1
            best=min(best,b+d-1+gap)
        total+=best
        costs.append(best)
    return total,costs
if __name__=='__main__':
    import sys
    for p in sys.argv[1:]:
        d,parts=offset(int(p))
        print(p,d,parts)
