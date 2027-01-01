"""An alternative frontier using blocks of prime copies and a third score.
Only the Python standard library is needed for the frontier.
"""
from bisect import bisect_left
if not __debug__: raise RuntimeError('Assertions required')
from heapq import merge
from math import prod, isqrt

def primes_up_to(n):
    flags=bytearray(n+1)
    for p in range(2,isqrt(n)+1):
        if not flags[p]:
            flags[p*p::p]=b'\1'*((n-p*p)//p+1)
    return [p for p in range(2,n+1) if not flags[p]]
def crossing(P,cap):
    # First prime just beyond the support of a sorted shape.
    x=1
    for start in range(0,len(P),1024):
        y=x*prod(P[start:start+1024])
        if y>cap:
            for i in range(start,min(start+1024,len(P))):
                x*=P[i]
                if x>cap: return i
        x=y
    raise ArithmeticError("Increase prime table")

def strip_bound(P,k,cap):
    """For any strict T_k record n <= cap, bound n/rad(n)."""
    r=crossing(P,cap)
    Q=P[r]
    height=(k+1)*(Q.bit_length()-1)
    widths=[]
    size=1
    for level in range(2,height+1):
        u=k+level-1
        width=widths[-1] if widths else r
        a=b=1
        g=h=1
        budget=1
        for j in range(1,65):
            if j>width: break
            a*=u+1
            b*=u
            while a*h>b*g:
                g*=k+1
                h*=k
                budget*=Q
            # At any s>=j on this level the last j primes must fit.
            if prod(P[width-j:width])<=budget: continue
            low,high=j-1,width
            while low+1<high:
                mid=(low+high)//2
                if prod(P[mid-j:mid])>budget: high=mid
                else: low=mid
            width=low
        widths.append(width)
        size*=prod(P[:width])
    return min(size,cap),widths

def layer(prev,R,k,r):
    # prev items (cost, scaled T_(k+1), support, raw numerator)
    # A row with width r has numerator product(k+a_i) over the r primes.
    multiplier=R[r]
    for v,_,width,num in prev:
        if width<=r:
            yield v*multiplier,num*(k+1)**(r-width),r

def frontier(P,widths):
    # Only the envelopes of tails that can occur in an HCN are needed.
    R=[1]
    for p in P[:widths[0]]: R.append(R[-1]*p)
    prev=[(1,1,0,1)]
    for k in range(len(widths)+1,1,-1):
        m=widths[k-2]
        powers=[k**(m-s) for s in range(m+1)]
        out=[]
        best=0
        for v,num,s in merge(*(layer(prev,R,k,r) for r in range(m+1))):
            score=num*powers[s]
            if score>best:
                best=score
                out.append((v,score,s,num))
        prev=out
    return [(v,h,w) for v,h,w,_ in prev],1<<widths[0]

def check_small():
    for limit in (4,9,36,100,999,7200,200000):
        P=primes_up_to(1000)
        _,ws=strip_bound(P,1,limit)
        assert all(w>=v for w,v in zip(ws,ws[1:]))
        pat,den=frontier(P,ws)
        table={z:(s,w) for z,s,w in pat}
        d=[0]*(limit+1)
        for i in range(1,limit+1):
            for j in range(i,limit+1,i): d[j]+=1
        best=0
        truth={}
        for n in range(1,limit+1):
            if d[n]<=best: continue
            best=d[n]
            F=n
            r=0
            for p in P:
                if n%p: break
                F//=p
                r+=1
            if n>1:
                truth[F]=(truth.get(F,(r,r))[0],r)
            assert (table[F][0]<<r)==d[n]*den,(n,F)
        assert truth==reconstruct(P,limit),limit
    print("All brute-force HCN through 200000 have a surviving pattern and the expected score.")


def reconstruct(P,upper_limit,progress=False):
    """Return all HCN with 1 < n <= upper_limit as (F,first,last).
    Use the two sides of one family at a time; no saved table.
    """
    cap,widths=strip_bound(P,1,upper_limit)
    states,unit=frontier(P,widths)
    if progress:
        print("Rectangular cap bits",cap.bit_length(),"widths",widths,flush=True)
        print("Potential families",len(states),flush=True)
    F,H,S=zip(*states)
    K=crossing(P,upper_limit)
    # Discard steps where R_r*F would be above the cutoff.
    # Only the last few primorials can matter here.
    base=1
    for pos in range(0,K,1024): base*=prod(P[pos:min(pos+1024,K)])
    tail=[]
    while base*cap>upper_limit:
        tail.append(upper_limit//base)
        base//=P[K-len(tail)]
    def up_bad(r,d,f,g):
        return g*prod(P[r:r+d])<f
    def down_bad(r,d,f,g):
        return g<f*prod(P[r-d:r])
    result={}
    for i,(f,h,s) in enumerate(states):
        x=max(s,1)
        y=K-bisect_left(tail,f)
        if x>y: continue
        # First consider a single fresh prime in either direction, then two, ...
        # The products are accumulated along the CURRENT endpoints, redoing
        # them only when an endpoint has actually moved.
        cost_up=cost_down=1
        up=down=h
        d=0
        while x<=y:
            d+=1
            if up<=unit or x+d>K:
                up=0
            else:
                up=(up+1)//2
                g=F[bisect_left(H,up)]
                cost_up*=P[x+d-1]
                if g*cost_up<f:
                    l=x
                    r=min(y,K-d)+1
                    while r-l>1:
                        mid=(l+r)//2
                        if up_bad(mid,d,f,g): l=mid
                        else: r=mid
                    x=r
                    if x>y: break
                    cost_up=prod(P[x:x+d])
            down*=2
            if d<=y and down<=H[-1]:
                g=F[bisect_left(H,down)]
                cost_down*=P[y-d]
                if g<f*cost_down:
                    l=max(d,x)-1
                    r=y
                    while r-l>1:
                        mid=(l+r)//2
                        if down_bad(mid,d,f,g): r=mid
                        else: l=mid
                    y=l
                    if x>y: break
                    cost_down=prod(P[max(0,y-d):y])
            elif not up:
                break
        if x<=y: result[f]=(x,y)
        if progress and (i+1)%10000==0:
            print("Processed",i+1,"kept",len(result),flush=True)
    return result

if __name__=="__main__":
    check_small()
    P=primes_up_to(300000)
    got=reconstruct(P,10**100000-1,True)
    print("Stalks",len(got),"HCN including 1",1+sum(b-a+1 for a,b in got.values()),flush=True)
    from pathlib import Path
    saved=Path(__file__).with_name("generated.tsv")
    if saved.is_file():
        older={f:(a,b) for f,a,b in (map(int,line.split()) for line in saved.read_text().splitlines())}
        assert older==got
        print("All intervals match the original generator.")
