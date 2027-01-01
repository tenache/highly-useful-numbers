"""Generate HCN stalks from scratch using exact integer shifted scores.

No input table is read by generate(). After it finishes, compare the overlap
with the archive. Run python -I -B generate.py. Requires NumPy and exact.py.
"""
from pathlib import Path
import importlib.util
from math import prod
from bisect import bisect_left, bisect_right
from time import monotonic
import numpy as np
if not __debug__: raise RuntimeError("Enable assertions (no -O).")
HERE=Path(__file__).resolve().parent
spec=importlib.util.spec_from_file_location('audit',HERE/'exact.py')
audit=importlib.util.module_from_spec(spec)
spec.loader.exec_module(audit)
pr=audit.pr

def generate(N,verbose=True):
    """Return {repeated factor: [first step,last step]} for 1 < HCN < N."""
    start=monotonic()
    cap=audit.bound_next(1,N)
    frontier,den=audit.shifted(2,cap)
    F,H,W=map(list,zip(*frontier))
    assert F[0]==1 and H[0]==den
    K=audit.first_over(N-1)-1
    maxima=[cap]*(K+1)
    R=prod(pr[:K])
    for r in range(K,0,-1):
        if R*cap<N: break
        maxima[r]=(N-1)//R
        R//=pr[r-1]
    neg=[-x for x in maxima]
    lower=[max(1,s) for s in W]
    upper=[bisect_right(neg,-v)-1 for v in F]
    alive=[i for i in range(len(F)) if lower[i]<=upper[i]]
    # C[j]=R_(j+d)/R_j. Each iteration extends the old window by one prime.
    C=[1]*(K+1)
    # Negative shifts with r<d need not be checked: at r they were covered
    # already by the shift -r. For r>=d the product is C[r-d].
    limit=min(K,(H[-1]//den).bit_length()+1)
    for d in range(1,limit+1):
        C.pop()
        C=[a*b for a,b in zip(C,pr[d-1:K])]
        assert len(C)==K-d+1
        keep=[]
        for i in alive:
            x,y=lower[i],upper[i]
            f,h=F[i],H[i]
            if x+d<=K and ((h-1)>>(d-1))>=den:
                # Smallest G attaining T2(F)/2^d.
                j=bisect_left(H,((h-1)>>d)+1)
                # Fails exactly when C[x] * G < F.
                if C[x]*F[j]<f:
                    x=bisect_right(C,(f-1)//F[j],x,min(y+1,len(C)))
                    if x>y: continue
                    lower[i]=x
            if y>=d and (h<<d)<=H[-1]:
                j=bisect_left(H,h<<d)
                # Fails exactly when C[y-d] * F > G.
                if C[y-d]*f>F[j]:
                    y=bisect_right(C,F[j]//f,max(0,x-d),y-d+1)+d-1
                    if y<x: continue
                    upper[i]=y
            keep.append(i)
        alive=keep
        if verbose and (d==1 or d%50==0 or d==limit):
            print("shift",d,"stalks left",len(alive),"seconds",round(monotonic()-start,1),flush=True)
    return {F[i]:(lower[i],upper[i]) for i in alive}

def compare(stalks):
    # Compare only after generation. Both files cover a few boundary steps
    # differently. Trim both to exactly n < 10^96000 by integer arithmetic.
    runs,V,_=audit.table()
    M=10**96000
    K=audit.first_over(M-1)-1
    cap=max(max(stalks),max(prod(prod(pr[:t]) for t in v) for v in V))
    R=prod(pr[:K])
    neg=[-cap]*(K+1)
    for r in range(K,0,-1):
        if R*cap<M: break
        neg[r]=-((M-1)//R)
        R//=pr[r-1]
    def trim(rows):
        result={}
        for f,(a,b) in rows.items():
            b=min(b,bisect_right(neg,-f)-1)
            if a<=b: result[f]=(a,b)
        return result
    expected=trim({prod(prod(pr[:t]) for t in v):(a,b) for (a,b,_,_),v in zip(runs,V)})
    found=trim(stalks)
    if expected!=found:
        delta=set(found.items())^set(expected.items())
        print("Mismatches",len(delta),[(v.bit_length(),a,b) for v,(a,b) in list(delta)[:8]])
        raise AssertionError("different stalks")
    print("Overlap agrees:",len(found),"stalks and",sum(b-a+1 for a,b in found.values()),"HCN excluding 1.")

if __name__=="__main__":
    result=generate(10**100000)
    print("Generated",len(result),"stalks and",sum(b-a+1 for a,b in result.values()),"HCN excluding 1.")
    compare(result)
