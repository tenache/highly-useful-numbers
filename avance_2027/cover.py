"""Search for and verify a single fixed graft per stalk above 961 digits.
Run after million.py. The optional saved witness list is not used for selection.
"""
from pathlib import Path
from bisect import bisect_left
from math import prod
from collections import Counter
from itertools import combinations
from time import monotonic
import importlib.util
import numpy as np
if not __debug__: raise RuntimeError("Enable assertions (no -O).")
HERE=Path(__file__).resolve().parent
def load(module):
    spec=importlib.util.spec_from_file_location(module,HERE/(module+'.py'))
    obj=importlib.util.module_from_spec(spec)
    spec.loader.exec_module(obj)
    return obj

def bits(v):
    return int.from_bytes(np.packbits(v,bitorder="little").tobytes(),"little")

def slice_ids(mask,lo,hi):
    if hi<=lo: return np.empty(0,dtype=np.int64)
    sub=(mask>>lo)&((1<<(hi-lo))-1)
    if not sub: return np.empty(0,dtype=np.int64)
    arr=np.frombuffer(sub.to_bytes((sub.bit_length()+7)//8,'little'),dtype=np.uint8)
    return np.flatnonzero(np.unpackbits(arr,bitorder='little'))+lo

def solve(digits=1000000):
    t0=monotonic()
    P=load("alternate").primes_up_to(3000000)
    with np.load(HERE/("intervals_%d.npz"%digits),allow_pickle=False) as data:
        raw=data["rows"]
    ix=np.argsort(raw[:,0],kind="stable")
    mat=raw[ix,:]
    lo,hi=mat[:,:2].T
    V=mat[:,2:]
    assert np.all(0<lo) and np.all(lo<=hi) and np.all(hi<=len(P))
    assert np.all(lo>=V[:,0]) and np.all(V[:,:-1]>=V[:,1:]) and np.all(V>=0)
    assert len(np.unique(V,axis=0))==len(V)
    # Expand only the first 961 decimal digits; each step is exact.
    cut=10**961
    R=[1]
    for p in P:
        R.append(R[-1]*p)
        if R[-1]>=cut and len(R)>int(V[:,0].max()): break
    F=[prod(R[t] for t in v) for v in V]
    assert len(set(F))==len(V)
    end_small=bisect_left(R,cut)
    starts=lo.copy()
    small=[(1,[])]
    for i in range(int(np.searchsorted(lo,end_small))):
        x=int(lo[i])
        while x<=hi[i] and x<end_small and R[x]*F[i]<cut:
            small.append((R[x]*F[i],[x]+V[i].tolist()))
            x+=1
        starts[i]=x
    found=load("from_scratch").early(small)
    print("Small range:",len(small),"HCN,",len(found),"double records",flush=True)
    total=len(small)
    counts=Counter()
    span=int((hi-lo+1).max())
    caps=[[bits(col<=i) for i in range(int(col.max())+2)] for col in V.T]
    output=[]
    lower=lo.tolist()
    for f in range(len(V)):
        a,b=int(starts[f]),int(hi[f])
        if a>b: continue
        v=V[f].tolist()
        assert a>v[0]+1
        # The old part of any winning stalk must end below a.
        first=bisect_left(lower,a)
        old=(1<<first)-1
        base=[c[t] for c,t in zip(caps,v)]
        pref=[-1]
        for c in base: pref.append(pref[-1]&c)
        # Intersect the divisibility box with stalks that can possibly overlap.
        fit=slice_ids(pref[-1],bisect_left(lower,a-span+1),bisect_left(lower,b+1))
        fit=fit[hi[fit]>=a]
        x=np.maximum(lo[fit],a)-a
        y=np.minimum(hi[fit],b)-a+1
        L=int(np.cumsum(np.bincount(x,minlength=b-a+2)-np.bincount(y,minlength=b-a+2)).max())
        assert L>=1
        def choose(mask):
            if not mask: return []
            start=(mask&-mask).bit_length()-1
            g=slice_ids(mask,start,mask.bit_length())
            ages=np.minimum(hi[g]+1,a)-lo[g]
            j=int(ages.argmax())
            if ages[j]>=L: return [int(g[j])]
            if int(ages.sum())<L: return []
            order=np.argsort(-ages,kind="stable")
            used=int(np.searchsorted(np.cumsum(ages[order]),L))+1
            return g[order[:used]].tolist()
        winner=None
        suffix=old
        for j in reversed(range(len(v))):
            if v[j]<(a-1 if j==0 else v[j-1]):
                w=choose(pref[j]&suffix&caps[j][v[j]+1]&~base[j])
                if w and (winner is None or len(w)<len(winner[0])):
                    winner=(w,(j,))
                    if len(w)==1: break
            suffix &= base[j]
        if winner is None:
            allowed=[j for j,t in enumerate(v) if t<(a-1 if j==0 else v[j-1])]
            for js in combinations(allowed,2):
                if prod(P[v[j]] for j in js)>=P[a-1]: continue
                mask=old&~pref[-1]
                for j,t in enumerate(v): mask &= caps[j][t+(j in js)]
                w=choose(mask)
                if w:
                    winner=(w,js)
                    break
        if not winner:
            raise AssertionError(("No common graft",f,a,b,L))
        ws,js=winner
        u=prod(P[v[j]] for j in js)
        assert 0<u<P[a-1] and len(ws)==len(set(ws))
        gain=0
        for g in ws:
            assert lo[g]<a and F[f]%F[g]!=0 and (F[f]*u)%F[g]==0
            gain+=min(int(hi[g])+1,a)-int(lo[g])
        assert gain>=L
        counts[len(ws),len(js)]+=1
        total+=b-a+1
        output.append([int(ix[f]),a,b,u,L,gain]+[int(ix[w]) for w in ws])
        if len(output)%10000==0:
            print("Checked",len(output),"stalks",total,"nodes so far",round(monotonic()-t0,1),"seconds",flush=True)
    assert total==1+int(np.sum(hi-lo+1))
    print("Verified",len(output),"stalks. Counts by (winners,levels)",sorted(counts.items()))
    print("HCN incl. 1:",total,"HUN:",len(found),"last digits",len(str(found[-1][0])),"score",found[-1][1])
    print("Longest span",max(output,key=lambda row:row[2]-row[1]))
    print("Largest birth needing multiple winners",max((r for r in output if len(r)>7),key=lambda r:r[1]))
    other=HERE/'double_records.tsv'
    if other.exists():
        rows=[row.split() for row in other.read_text().splitlines()[1:]]
        assert found==[(int(n),int(h)) for _,_,h,n in rows]
        print("All double records agree with the archived list.")
    text="".join(" ".join(map(str,row))+"\n" for row in output)
    path=HERE/("witness_%d.txt"%digits)
    if path.exists(): assert text==path.read_text()
    else: path.write_text(text,encoding="ascii")
    print("Done",round(monotonic()-t0,1),"seconds",flush=True)
if __name__=="__main__": solve()
