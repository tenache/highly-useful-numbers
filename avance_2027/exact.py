"""An integer-only HCN table audit using shifted divisor records."""
from pathlib import Path
from math import prod, isqrt
from fractions import Fraction
import time, io, zipfile
import numpy as np
if not __debug__: raise RuntimeError("Enable assertions (no -O).")
ROOT=Path(__file__).resolve().parent.parent
N=10**96000
def sieve(n):
    ok=bytearray(b'\x01')*(n+1)
    for p in range(2,isqrt(n)+1):
        if ok[p]:
            ok[p*p::p]=bytes((n-p*p)//p+1)
    return [p for p in range(2,n+1) if ok[p]]
pr=sieve(300000)
def first_over(bound):
    x=1
    for i,p in enumerate(pr):
        x*=p
        if x>bound: return i+1
    raise AssertionError("need more primes")

def ideal(k,m):
    # Maximize T_k(z)^m/z one prime at a time.
    f=1
    num=1
    den=1
    for p in pr:
        l=k
        while (l+1)**m>p*l**m:
            f*=p
            l+=1
        if l==k: return f,Fraction(num,den)
        num*=l
        den*=k
    raise AssertionError("increase sieve")

def bound_next(k,limit):
    # For T_k record n <= limit, bound the repeated part n/rad(n).
    z=pr[first_over(limit)-1]
    m=1
    while (k+1)**m < z*k**m: m+=1
    f0,g0=ideal(k+1,m)
    A=Fraction(k+1,k)**m*f0/g0**m
    d=1
    f1,g1=ideal(k+1,m+d)
    # Strict upper bound F < A^(m+1)*(T_{k+1}(f1)^(m+1)/f1)^m.
    result=A**(m+1)*(g1**(m+1)/f1)**m
    return min(limit//2,max(f0,result.numerator//result.denominator))
def shifted(k,limit):
    """Return all T_k records up to limit as (value, scaled score, width).
    Construct nonincreasing exponent tails, deleting any dominated tail.
    """
    rmax=first_over(limit)-1
    prefix=[1]
    for p in pr[:rmax]:
        prefix.append(prefix[-1]*p)
    front=[(1,1,0,0)]
    peak=0
    for i in reversed(range(rmax)):
        p=pr[i]
        b=1
        while p**b <= pr[rmax]: b+=1
        max_exp=(k+1)*(b-1)
        candidates=[]
        power=1
        weight=1
        for e in range(max_exp+1):
            bound=limit//weight
            if bound==0: break
            for z,h,a,s in front:
                if z>bound: break
                if a<=e:
                    candidates.append((z*power,h*(k+e),e,s+(e>0)))
            power*=p
            weight*=prefix[i+1]
        peak=max(peak,len(candidates))
        candidates.sort()
        best=0
        front=[]
        for c in candidates:
            if c[1]>best:
                best=c[1]
                front.append(c)
        if i%25==0 or i<4:
            print("level",k,"remaining primes",i,"tail frontier",len(front),"peak",peak,flush=True)
    return [(v,h,s) for v,h,_,s in front], k**rmax

def table():
    path="next_hun/night7/stalks.npz"
    src=ROOT/path
    if not src.is_file():
        with zipfile.ZipFile(ROOT/"Para-Thomas-2027.zip") as z:
            src=io.BytesIO(z.read(path))
    with np.load(src,allow_pickle=False) as data:
        return data["runs"].tolist(),data["profiles"].tolist(),data["inv"].astype(np.int32)

def audit(N=N):
    t0=time.monotonic()
    B=bound_next(1,N)
    print("B bits",B.bit_length(),flush=True)
    records,den=shifted(2,B)
    potential={z:(h,s) for z,h,s in records}
    print("Possible repeat patterns",len(records),flush=True)
    K=first_over(N-1)-1
    # max_F[r] = min(B, floor((N-1)/R_r)), R_r the r-th primorial.
    max_F=[]
    R=prod(pr[:K])
    while R*B>=N:
        max_F.append((N-1)//R)
        R//=pr[K-len(max_F)]
    max_F.reverse()
    max_F=[B]*(K+1-len(max_F))+max_F
    assert len(max_F)==K+1 and max_F[-1]>=1
    from bisect import bisect_left,bisect_right
    negmax=[-x for x in max_F]
    runs,profiles,ids=table()
    assert len(runs)==len(profiles)
    assert np.array_equal(np.bincount(ids),[x[2] for x in runs])
    F=[]
    raw=[]
    for row,(a,b,c,first) in zip(profiles,runs):
        assert a>=1 and a<=b and b-a+1==c
        assert a>=row[0] and all(x>=y for x,y in zip(row,row[1:]+[0]))
        z=prod(prod(pr[:t]) for t in row)
        score=prod((j+3)**(t-s) for j,(t,s) in enumerate(zip(row,row[1:]+[0])))
        h,rem=divmod(score*den,1<<row[0])
        assert rem==0 and potential[z]==(h,row[0]),(len(F),z.bit_length())
        F.append(z)
        raw.append(h)
    assert len(F)==len(set(F))
    # Rebuild r for each appearance; the bands may include a few extra rows at the end.
    steps=np.empty(len(ids),dtype=np.int32)
    counts=np.bincount(ids)
    steps[np.argsort(ids,kind="stable")]=np.arange(len(ids))+np.repeat(
        np.array([x[0] for x in runs])-(counts.cumsum()-counts),counts)
    # Use exact comparisons everywhere, cancelling common primorial and 2-powers.
    bit=[h.bit_length() for h in raw]
    maxbits=max(h.bit_length() for _,h,_ in records)
    mant=[h<<(maxbits-h.bit_length()) for h in raw]
    lengths=(steps+np.array(bit,dtype=np.int32)[ids]).tolist()
    rid=ids.tolist()
    rstep=steps.tolist()
    def smaller(r,z,s,w):
        return z<w*prod(pr[r:s]) if r<=s else z*prod(pr[s:r])<w
    j=0
    prevR,prevF,prevLen,prevMant=0,1,0,0
    for i,(r,f,l) in enumerate(zip(rstep,rid,lengths)):
        assert smaller(prevR,prevF,r,F[f]),i
        assert prevLen<l or (prevLen==l and prevMant<mant[f]),i
        prevR,prevF,prevLen,prevMant=r,F[f],l,mant[f]
        if r<=K and F[f]<=max_F[r]:
            assert j==i
            j+=1
    end=j
    print("Rows strictly increasing in n and tau. Below cutoff, excluding 1:",end,flush=True)
    # For each possible score bit-length, delimit the equal-length bucket.
    edges=[bisect_left(lengths,k,0,end) for k in range(lengths[end-1]+2)]
    known={z:(a,b) for z,(a,b,_,_) in zip(F,runs)}
    queries=0
    def cover(z,h,left,right):
        # Rule out the complete interval [left,right] using earlier witnesses.
        nonlocal queries
        bit=h.bit_length()
        scaled=h<<(maxbits-bit)
        while left<=right:
            r=(left+right)//2
            key=r+bit
            assert key+1<len(edges),(left,right,key,"larger score than final row")
            a,b=edges[key:key+2]
            while a<b:
                mid=(a+b)//2
                if mant[rid[mid]]<scaled: a=mid+1
                else: b=mid
            assert a<end
            g=rid[a]
            s=rstep[a]
            # Directly verify both inequalities, independently of the lookup.
            assert (raw[g]<<s)>=(h<<r)
            assert smaller(s,F[g],r,z),(s,r,z.bit_length(),a,"no witness")
            queries+=1
            if s==r: return
            if s>r: left=r+1
            else: right=r-1
    tested=0
    for z,h,width in records:
        low=max(1,width)
        high=bisect_right(negmax,-z)-1
        if high<low: continue
        tested+=high-low+1
        if z in known:
            a,b=known[z]
            cover(z,h,low,min(a-1,high))
            cover(z,h,max(low,b+1),high)
        else:
            cover(z,h,low,high)
    print("Admissible (r,F) pairs",tested,"outside the table",tested-end)
    print("Earlier witnesses checked",queries,"elapsed seconds",round(time.monotonic()-t0,1))
    print("Integer audit passed for 1 < n < 10^96000.")
if __name__=="__main__":
    audit()
