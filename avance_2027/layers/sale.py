"""One-sided exclusion of multiples of the frequent prime powers."""
from pathlib import Path
import numpy as np
from math import gcd,prod
import importlib.util,sys
import json
here=Path(__file__).resolve().parent
spec=importlib.util.spec_from_file_location('chain',here/'chain.py')
chain=importlib.util.module_from_spec(spec)
spec.loader.exec_module(chain)

def sale(P,b,v,G):
    thresholds=[prod(P[b:b+t]) for t in range(1,G+1)]
    # Once a solution is found we have a witness, even if the search is incomplete.
    states=[(1,1,1,())]
    for j,c in enumerate(v):
        a=j+2
        q=int(v[j+1]) if j+1<len(v) else 0
        for i in range(int(c),max(q,int(c)-G*(a+1)), -1):
            p=P[i-1]
            new=[]
            for x,y,z,factors in states:
                for t in range(a):
                    m,n=x*(a+1),y*(a+1-t)
                    g=((m-1)//n).bit_length()
                    if g>G: break
                    d=gcd(m,n)
                    value=z*p**t
                    terms=factors+((i,a,t),) if t else factors
                    if g and value>thresholds[g-1]:
                        return g,terms
                    new.append((m//d,n//d,value,terms))
            new.sort(key=lambda t:(t[0]/t[1],-t[2]))
            states=[]
            best=0
            for z in new:
                if z[2]>best:
                    states.append(z)
                    best=z[2]
    return 0,()

def run(path,G):
    dat=np.load(path)
    X,Y,M,C=[dat[k] for k in ('X','Y','M','C')]
    P=chain.support.primes_for(int(Y[-1])+64)
    tally={}
    fails=[]
    records=[]
    for a,b,m,v in zip(X,Y,M,C):
        p=[P[t-1] if t else 1 for t in v]
        win=next((k for k in range(2,(len(v)+2)//2+1) if prod(p[k-2:2*k-2])>P[b]),0)
        if win:
            ids=[int(v[k-2]) for k in range(win,2*win)]
            terms=tuple((i,max(k for k in range(win,2*win) if v[k-2]==i),ids.count(i)) for i in sorted(set(ids)))
            g=1
        else:
            g,terms=sale(P,b,v,1)
            if not g and G>1: g,terms=sale(P,b,v,G)
        tally[g]=tally.get(g,0)+1
        if not g: fails.append(int(a))
        else:
            assert len({i for i,k,t in terms})==len(terms)
            assert all(1<=i<=v[k-2] and 1<=t<k for i,k,t in terms)
            assert prod(k+1 for i,k,t in terms)<=2**g*prod(k+1-t for i,k,t in terms)
            assert prod(P[i-1]**t for i,k,t in terms)>prod(P[b:b+g])
            records.append([int(a),int(b),int(m),g,terms])
    (here/(path.stem+'_sale.json')).write_text(json.dumps(records))
    print(tally,'failed',fails[:8],fails[-8:],flush=True)
if __name__=='__main__': run(here/sys.argv[1],int(sys.argv[2]))
