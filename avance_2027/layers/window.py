"""Local necessary bounds via restricted divisor-count comparisons."""
import importlib.util
from pathlib import Path
from math import prod
from bisect import bisect_left
from itertools import groupby
here=Path(__file__).resolve().parent
spec=importlib.util.spec_from_file_location('uniform',here/'uniform.py')
u=importlib.util.module_from_spec(spec)
spec.loader.exec_module(u)
np=u.np

def limits(P,K,J):
    upper=u.packet.births(P,K,J)
    lower=u.forced(P,K,J)
    def widths(events,t):
        C=u.curve(events)(t)
        powers=[]
        for p in P:
            if C==1: break
            a=0
            while C%p==0:
                a+=1
                C//=p
            powers.append(a)
        return [sum(a>=i for a in powers) for i in range(1,max(powers)+1)]
    return lambda x,y:(widths(lower,x),widths(upper,y))

def prune(states,P,x,y,D):
    # Equal gain: keep cheapest. Equal cost: keep largest gain.
    states.sort(key=lambda t:(t[0],-t[1]))
    front=[]
    H=[]
    for f,h,v in states:
        if not H or h>H[-1]:
            front.append((f,h,v))
            H.append(h)
    more=[prod(P[y:y+d]) for d in range(1,D+1)]
    less=[prod(P[x-d:x]) for d in range(1,D+1)]
    def possible(f,h,v):
        for d,(a,b) in enumerate(zip(more,less),1):
            if a*front[bisect_left(H,(h+(1<<d)-1)>>d)][0]<f: return False
            j=bisect_left(H,h<<d)
            if j<len(H) and front[j][0]<b*f: return False
        return True
    return [t for t in front if possible(*t)]

def window(P,x,y,lo,hi,D=12,profiles=False):
    assert x-D>=hi[0] and len(P)>=y+D
    lo=lo+[0]*(len(hi)-len(lo))
    states=[(1,1,())]
    for k,(a,b) in enumerate(zip(lo,hi),2):
        options=[(prod(P[a:c]),(k+1)**(c-a)*k**(b-c),c) for c in range(a,b+1)]
        states=prune([(f*g,h*l,v+(c,)) for f,h,v in states for g,l,c in options
                      if not v or v[-1]>=c],P,x,y,D)
    if profiles=='states': return states
    if profiles: return [t[2] for t in states]
    base=prod(prod(P[:c]) for c in lo)
    upper=[max(t[2][j] for t in states) for j in range(len(hi))]
    return base*states[0][0],upper,len(states)

def band(start,K,step):
    P=u.scan.support.primes_for(K+256)
    bounds=limits(P,K,128)
    old=bounds(start,start)[1]
    result=[]
    for x in range(start+1,K+1,step):
        y=min(x+step-1,K)
        L,hi,n=window(P,x,y,*bounds(x,y))
        from itertools import zip_longest
        old=[max(a,b) for a,b in zip_longest(old,hi,fillvalue=0)]
        U=prod(prod(P[:c]) for c in old)
        d=1
        while L*prod(P[x-d:x])<=U: d+=1
        result.append((x,y,d,n))
    return result
def check():
    return band(10000,16000,100)+band(27000,34000,250)+band(100000,120000,500)
if __name__=='__main__': print(check())
