"""Find and independently check all double records below 10^961.
Depends on exact.py's verified HCN list, not on any precomputed h/HNN/HUN results.
Run python -I small.py.
"""
import json, importlib.util
from pathlib import Path
from math import prod
import numpy as np
if not __debug__: raise RuntimeError("Enable assertions (no -O).")
HERE=Path(__file__).resolve().parent
spec=importlib.util.spec_from_file_location('audit',HERE/'exact.py')
audit=importlib.util.module_from_spec(spec)
spec.loader.exec_module(audit)

def earlier_list():
    runs,V,ids=audit.table()
    next_tip=[r[0] for r in runs]
    P=[1]
    for p in audit.pr[:500]:
        P.append(P[-1]*p)
    cols=[[0]*(len(V[0])+1)]
    values=[1]
    for f in ids:
        c=[next_tip[f]]+V[f]
        n=prod(P[t] for t in c)
        if n>=10**961: break
        assert n>values[-1]
        cols.append(c)
        values.append(n)
        next_tip[f]+=1
    return P,np.array(cols),values

def masks(C):
    def bits(x):
        return int.from_bytes(np.packbits(x,bitorder="little").tobytes(),"little")
    return [[bits(col>t) for t in range(int(col.max())+1)] for col in C.T]

def rival(P,high,n,i,H):
    # There are i smaller HCN. A rival may miss at most i-H of them.
    D=i-H
    if D<0: return None,0
    prefix=(1<<i)-1
    base=1
    changes=[]
    for col in high:
        opts=[]
        prev=None
        for t,mask in enumerate(col):
            bad=mask&prefix
            if bad==prev: continue
            prev=bad
            if bad.bit_count()<=D:
                opts.append((P[t],bad))
                if not bad: break
        minimum=opts[0][0]
        base*=minimum
        if base>=n: return None,0
        if len(opts)>1:
            changes.append([(p//minimum,bad) for p,bad in opts])
    changes.sort(key=lambda col:-col[0][1].bit_count())
    nodes=0
    def visit(k,m,missed):
        nonlocal nodes
        nodes+=1
        if k==len(changes):
            return m
        for q,bad in changes[k]:
            if m*q>=n: break
            nxt=missed|bad
            if nxt.bit_count()>D: continue
            rr=visit(k+1,m*q,nxt)
            if rr is not None: return rr
        return None
    r=visit(0,base,0)
    return r,nodes

def main():
    P,C,values=earlier_list()
    high=masks(C)
    best=0
    double=[]
    cases=[]
    nodes=0
    for i,c in enumerate(C):
        miss=0
        for col,t in zip(high,c):
            miss|=col[t]
        H=i+1-(miss&((1<<(i+1))-1)).bit_count()
        if H<=best: continue
        best=H
        n=values[i]
        # Independent check of every record's score via direct level comparisons.
        assert H==int((C[:i+1]<=c).all(axis=1).sum())
        m,count=rival(P,high,n,i,H)
        nodes+=count
        if m is None:
            double.append((n,H))
        else:
            assert 0<m<n
            # Recover the rival's actual exponents without the search masks.
            # Group the repeated work by taking prime exponents of m.
            rest=m
            ex=[]
            for p in audit.pr[:len(P)-1]:
                a=0
                while rest%p==0:
                    a+=1
                    rest//=p
                ex.append(a)
                if rest==1: break
            assert rest==1
            shape=np.array([sum(x>=k for x in ex) for k in range(1,C.shape[1]+1)])
            assert all(x>=y for x,y in zip(ex,ex[1:]))
            assert int((C[:i]<=shape).all(axis=1).sum())>=H
        cases.append([i,H,str(m) if m is not None else None,count])
    print("HCN incl. 1",len(values),"h records",len(cases),"search nodes",nodes)
    print("Double records",len(double),"largest digits",len(str(double[-1][0])),"last score",double[-1][1])
    print("First 16:",[n for n,_ in double[:16]])
    source=HERE.parent/"data"/"run1"/"hnn.txt"
    if source.is_file():
        prior=[]
        for line in source.read_text(encoding="utf-8").splitlines():
            row=line.split()
            if row[4]=='1' and int(row[0])<=961:
                prior.append((prod(P[int(x)] for x in row[5].split(',')) if len(row)>5 else 1,int(row[2])))
        assert prior==double
        print("All entries and scores agree with the original project.")
    for name,data in [("double_records.tsv","index\tdigits\th\tn\n"+''.join(
        f"{i}\t{len(str(n))}\t{h}\t{n}\n" for i,(n,h) in enumerate(double,1))),
        ("early_cases.jsonl","".join(json.dumps(row)+"\n" for row in cases))]:
        dest=HERE/name
        if dest.exists(): assert dest.read_text(encoding="utf-8")==data
        else: dest.write_text(data,encoding="utf-8")
if __name__=="__main__":
    main()
