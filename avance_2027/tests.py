"""Cross-checks for the finite audit. No files are modified."""
from contextlib import redirect_stdout
import io, importlib.util
from fractions import Fraction
from math import prod
from pathlib import Path
import numpy as np
if not __debug__: raise RuntimeError("Enable assertions (no -O).")
HERE=Path(__file__).resolve().parent
spec=importlib.util.spec_from_file_location('small',HERE/'small.py')
small=importlib.util.module_from_spec(spec)
spec.loader.exec_module(small)
audit=small.audit

def brute(B=20000):
    tau=[0]*(B+1)
    for d in range(1,B+1):
        for m in range(d,B+1,d):
            tau[m]+=1
    H=[]
    best=0
    for m in range(1,B+1):
        if tau[m]>best:
            H.append(m)
            best=tau[m]
    P,C,values=small.earlier_list()
    assert H==[x for x in values if x<=B]
    counts=[0]*(B+1)
    for d in H:
        for m in range(d,B+1,d):
            counts[m]+=1
    masks=small.masks(C[:len(H)])
    for i,n in enumerate(H):
        m,_=small.rival(P,masks,n,i,counts[n])
        assert (m is None)==(max(counts[:n])<counts[n]),n
        if m is not None: assert 0<m<n and counts[m]>=counts[n]
    # Trial division and rational products, independent of the tail DP.
    for k in (1,2,3):
        best=0
        ref=[]
        for n in range(1,B+1):
            t=n
            score=Fraction(1)
            q=2
            width=0
            while q*q<=t:
                if t%q==0:
                    a=0
                    while t%q==0:
                        t//=q
                        a+=1
                    width+=1
                    score*=Fraction(k+a,k)
                q+=1
            if t>1:
                width+=1
                score*=Fraction(k+1,k)
            if score>best:
                ref.append((n,score,width))
                best=score
        with redirect_stdout(io.StringIO()):
            found,den=audit.shifted(k,B)
        assert ref==[(n,Fraction(score,den),width) for n,score,width in found]
    print("Brute-force tests passed through",B,"for T_1, T_2, T_3 and all HCN rival tests.")

def generation():
    spec=importlib.util.spec_from_file_location('gen',HERE/'generate.py')
    gen=importlib.util.module_from_spec(spec)
    spec.loader.exec_module(gen)
    # Compare against a literal count of divisors, at several cut boundaries.
    N=200000
    d=[0]*(N+1)
    for k in range(1,N+1):
        for v in range(k,N+1,k): d[v]+=1
    ref=[]
    best=0
    for v in range(1,N+1):
        if d[v]>best:
            if v>1: ref.append(v)
            best=d[v]
    limits=[3,4,5,10,12,13,35,36,37,48,60,61,720,721,2520,2521,10241,19999,N]
    for cap in limits:
        with redirect_stdout(io.StringIO()):
            found=gen.generate(cap,False)
        values=sorted(z*prod(audit.pr[:r]) for z,(a,b) in found.items() for r in range(a,b+1))
        assert values==[v for v in ref if v<cap],cap
    print("All",len(limits),"strict generation cutoffs checked through",N)

def deletion():
    # Remove a genuine interior HCN at the end of one family in memory.
    # Preserve the shape and counts of all other runs. A check of strict
    # order alone would accept the edited list.
    runs,V,ids=audit.table()
    idx=next(i for i,row in enumerate(runs) if row[0]>8000 and row[2]>50)
    row=int(np.flatnonzero(ids==idx)[-1])
    ids=np.delete(ids,row)
    runs[idx][1]-=1
    runs[idx][2]-=1
    for entry in runs:
        if entry[3]>row: entry[3]-=1
    original=audit.table
    audit.table=lambda:(runs,V,ids)
    try:
        with redirect_stdout(io.StringIO()):
            audit.audit()
    except AssertionError as exc:
        assert "no witness" in str(exc),exc
        print("The completeness audit detected the omitted HCN at source row",row)
    else:
        raise AssertionError("A missing HCN escaped detection.")
    finally:
        audit.table=original
if __name__=="__main__":
    brute()
    generation()
    deletion()
