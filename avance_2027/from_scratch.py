"""Recompute the finite HUN result without reading any list of HCN or HUN.

Run python -I -B from_scratch.py. Requires only NumPy, exact.py, generate.py,
and small.py. The optional archived list is compared only after computation.
"""
from pathlib import Path
import importlib.util
from math import prod
from itertools import combinations
from collections import Counter
import numpy as np
if not __debug__: raise RuntimeError("Enable assertions (no -O).")
HERE=Path(__file__).resolve().parent
def load(name):
    spec=importlib.util.spec_from_file_location(name,HERE/(name+'.py'))
    mod=importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod
gen=load('generate')
small=load('small')
pr=gen.pr

def levels(f):
    exps=[]
    for p in pr:
        if f==1: break
        assert f%p==0
        e=0
        while f%p==0:
            e+=1
            f//=p
        assert not exps or exps[-1]>=e
        exps.append(e)
    assert f==1
    return [sum(x>=e for x in exps) for e in range(1,1+max(exps,default=0))]

def early(early_rows):
    early_rows.sort()
    width=max(len(row) for n,row in early_rows)
    C=np.asarray([row+[0]*(width-len(row)) for _,row in early_rows],dtype=np.int32)
    P=[1]
    for p in pr[:int(C.max())]:
        P.append(P[-1]*p)
    high=small.masks(C)
    best=0
    before=0
    result=[]
    for i,(n,_) in enumerate(early_rows):
        assert n>before
        before=n
        missed=0
        for col,t in zip(high,C[i]):
            missed|=col[t]
        H=i+1-(missed&((1<<(i+1))-1)).bit_count()
        if H<=best: continue
        best=H
        assert H==int((C[:i+1]<=C[i]).all(axis=1).sum())
        m,_=small.rival(P,high,n,i,H)
        if m is None:
            result.append((n,H))
        else:
            assert 0<m<n
            # Verify by ordinary integer division, independent of the masks.
            total=0
            for value,_ in early_rows[:i]:
                if m%value==0: total+=1
            assert total>=H
    return result

def bits(a):
    return int.from_bytes(np.packbits(a,bitorder="little").tobytes(),"little")

def large(factors,runs,shapes,starts):
    lo,hi=np.asarray(runs,dtype=np.int64).T
    maxwidth=max(map(len,shapes))
    V=np.asarray([v+[0]*(maxwidth-len(v)) for v in shapes],dtype=np.int32)
    caps=[[bits(col<=i) for i in range(int(col.max())+2)] for col in V.T]
    full=(1<<len(runs))-1
    freq=Counter()
    by_level=Counter()
    checked=0
    max_span=0
    for i,(f,a) in enumerate(zip(factors,starts)):
        b=runs[i][1]
        if a>b: continue
        assert a>int(V[i,0])+1
        # Direct integer divisibility among overlapping stalks suffices for loss.
        # F is in increasing order. Larger repeated factors cannot divide f.
        live=np.flatnonzero((lo[:i+1]<=b)&(hi[:i+1]>=a))
        starts_here=[0]*(b-a+2)
        for g in live:
            if f%factors[g]==0:
                x,y=runs[g]
                starts_here[max(x,a)-a]+=1
                starts_here[min(y,b)+1-a]-=1
        L=cur=0
        for delta in starts_here:
            cur+=delta
            L=max(cur,L)
        assert cur==0 and L>0
        v=V[i].tolist()
        # Search heuristic only. Recheck the witnesses using actual integers.
        ids=[j for j,t in enumerate(v) if t<(a-1 if j==0 else v[j-1])]
        ids.reverse()
        base=[col[t] for col,t in zip(caps,v)]
        possible=bits(lo<a)
        winners=None
        for size in (1,2):
            for js in combinations(ids,size):
                u=prod(pr[v[j]] for j in js)
                if u>=pr[a-1]: continue
                mask=possible
                for j,t in enumerate(v):
                    mask&=(caps[j][t+1]&~base[j]) if j in js and len(js)==1 else caps[j][t+(j in js)]
                if size>1:
                    divisible=full
                    for c in base: divisible&=c
                    mask&=~divisible
                gained=0
                ws=[]
                while mask:
                    bit=mask&-mask
                    g=bit.bit_length()-1
                    mask-=bit
                    x,y=runs[g]
                    # Require each selected node to divide every rival and no target.
                    assert x<a and f%factors[g] and (f*u)%factors[g]==0
                    Lg=min(y+1,a)-x
                    if Lg>=L:
                        gained=Lg
                        ws=[g]
                    else:
                        gained+=Lg
                        ws.append(g)
                    if gained>=L:
                        assert len(ws)==len(set(ws))
                        winners=ws
                        break
                if winners: break
            if winners: break
        if winners is None:
            raise AssertionError(("unresolved stalk",i,a,b,L))
        checked+=b-a+1
        freq[len(winners)]+=1
        by_level[len(js)]+=1
        max_span=max(max_span,b-a+1)
    print("All large HCN excluded:",checked,"in",sum(freq.values()),"stalks")
    print("Levels used",dict(by_level),"longest target span",max_span)
    return checked

def compute(digits=100000):
    assert digits>961
    table=gen.generate(10**digits)
    factors=list(table)
    runs=list(table.values())
    assert all(f<g for f,g in zip(factors,factors[1:]))
    shapes=list(map(levels,factors))
    assert all((v[0] if v else 0)<=a<=b for v,(a,b) in zip(shapes,runs))
    # Small rows alone are expanded, without a log or an approximate cutoff.
    cut=10**961
    primorial=[1]
    for p in pr:
        if primorial[-1]>=cut: break
        primorial.append(primorial[-1]*p)
    early_rows=[(1,[])]
    starts=[]
    for f,(a,b),v in zip(factors,runs,shapes):
        r=a
        while r<=b and r<len(primorial) and primorial[r]*f<cut:
            early_rows.append((primorial[r]*f,[r]+v))
            r+=1
        starts.append(r)
    result=early(early_rows)
    print("Below 10^961:",len(early_rows),"HCN,",len(result),"double records",flush=True)
    total=large(factors,runs,shapes,starts)+len(early_rows)
    assert total==1+sum(b-a+1 for a,b in runs)
    print("Through",digits,"digits:",total,"HCN including 1,",len(result),"HUN.")
    print("Largest known HUN digits",len(str(result[-1][0])),"score",result[-1][1])
    return result

if __name__=="__main__":
    result=compute()
    saved=HERE/"double_records.tsv"
    if saved.is_file():
        listed=[line.split() for line in saved.read_text().splitlines()[1:]]
        assert [(int(n),int(h)) for _,_,h,n in listed]==result
        print("All double records and scores match the separate audit.")
