"""Reconstruct local HCN rows from first principles, with no global HCN input."""
from pathlib import Path
import importlib.util
from math import prod
from bisect import bisect_left
import numpy as np
import time,sys,zlib
here=Path(__file__).resolve().parent
spec=importlib.util.spec_from_file_location('ranges',here/'ranges.py')
r=importlib.util.module_from_spec(spec)
spec.loader.exec_module(r)

def block(P,l,h,x,y,pad=128,depth=12):
    # Outside the padded region, use the actual outer boundaries.
    left,right=x-pad,y+pad
    low,high=l(left),h(right)
    low=low+[0]*(len(high)-len(low))
    states=r.w.window(P,left,right,low,high,depth,'states')
    F,H,V=zip(*states)
    # The shifted gain H has common factors which cancel in comparisons.
    earlier=h(left)
    later=l(right)
    assert all(a<=c<=b for a,b,c in zip(low,high,earlier+[0]*(len(high)-len(earlier))))
    assert all(a<=c<=b for a,b,c in zip(low,high,later+[0]*(len(high)-len(later))))
    top=prod((k+1)**(t-a)*k**(b-t) for k,(a,b,t) in enumerate(zip(low,high,earlier+[0]*len(high)),2))
    base=prod(prod(P[a:t]) for a,t in zip(low,later+[0]*len(low)))
    # Any HCN before left has too little gain. Beyond right it is too large.
    assert H[0]<<(pad+1)>top
    assert F[-1]<base*prod(P[y:right+1])
    out=[]
    for f,h0,v in states:
        a,b=x,y
        # Competitor of smaller support. The sold tail grows with support.
        for t in range(1,(H[-1]//h0).bit_length()):
            if y-t<left: break
            assert x-t>=high[0]
            j=bisect_left(H,h0<<t)
            g=F[j]
            if f*prod(P[b-t:b])<=g: continue
            if f*prod(P[a-t:a])>g:
                b=a-1
                break
            lo,hi=a,b
            while hi-lo>1:
                mid=(lo+hi)//2
                if f*prod(P[mid-t:mid])>g: hi=mid
                else: lo=mid
            b=lo
        if b<a: continue
        # Competitor of greater support.
        cost=1
        for t in range(1,right-x+1):
            assert y+t<=len(P)
            cost*=P[a+t-1]
            if cost*F[0]>=f: break
            j=bisect_left(H,(h0+(1<<t)-1)>>t)
            g=F[j]
            if cost*g>=f: continue
            if g*prod(P[b:b+t])<f:
                a=b+1
                break
            lo,hi=a,b
            while hi-lo>1:
                mid=(lo+hi)//2
                if g*prod(P[mid:mid+t])<f: lo=mid
                else: hi=mid
            a=hi
            cost=prod(P[a:a+t])
        if a<=b: out.append((a,b,*v))
    return out

def compact(K):
    """Keep 32-bit entries but do all arithmetic in Python integers."""
    from array import array
    from math import isqrt
    primes=array('I')
    assert primes.itemsize==4
    base=r.u.scan.support.primes_for(4000)
    span=1<<23
    start=0
    while len(primes)<K:
        end=start+span
        assert base[-1]>isqrt(end)
        mask=np.ones(span,dtype=bool)
        if not start: mask[:2]=False
        for p in base:
            if p*p>=end: break
            mask[max(p*p-start,(-start)%p)::p]=False
        primes.frombytes((np.flatnonzero(mask)+start).astype(np.uint32).tobytes())
        start=end
    assert primes[7999999]==141650939
    return primes

def run(scale,first,last,deadline):
    K=max(8000000,last)+256
    P=compact(K+256) if K>16000256 else r.u.scan.support.primes_for(K+256)
    high=r.stream(P,r.u.packet.births(P,K,128))
    low=r.stream(P,r.u.forced(P,K,128))
    if not scale:
        for x in (10000,100000,1000000,4000000,7980000):
            t=time.monotonic()
            rows=block(P,low,high,x,x+max(150,x//400)-1)
            print(x,len(rows),sum(t[1]-t[0]+1 for t in rows),round(time.monotonic()-t,2),flush=True)
        return
    x=first
    with (here/('islands_%d_%d.bin'%(scale,first))).open('wb') as f:
        while x<=last and time.time()<deadline:
            y=min(last,x+max(150,x//scale)-1)
            parts=block(P,low,high,x,y,160,17) if scale==525 else block(P,low,high,x,y)
            assert parts
            a=np.asarray(parts,dtype='<i4')
            # Only store through the last nonzero column.
            a=np.ascontiguousarray(a[:,:np.flatnonzero(a.max(axis=0))[-1]+1])
            payload=zlib.compress(a.tobytes(),2)
            f.write(np.asarray([x,y,*a.shape,len(payload)],dtype='<i4').tobytes())
            f.write(payload)
            f.flush()
            x=y+1
            if x%500000<y-int(a[:,0].min())+1:
                print('through',y,flush=True)
    print('through',x-1,flush=True)
if __name__=='__main__':
    stop=time.time()+60*int(sys.argv[4]) if len(sys.argv)>4 else float('inf')
    run(int(sys.argv[1]),int(sys.argv[2]),int(sys.argv[3]),stop)
