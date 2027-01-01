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

