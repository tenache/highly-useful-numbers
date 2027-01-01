"""Close mandatory prime powers under additional necessary exchanges."""
from pathlib import Path
import importlib.util
import numpy as np
from math import prod,gcd
import json,sys
here=Path(__file__).resolve().parent
spec=importlib.util.spec_from_file_location('sale',here/'sale.py')
sale=importlib.util.module_from_spec(spec)
spec.loader.exec_module(sale)

def extend(P,b,v):
    # Try a single additional level copy and zero or one fresh prime.
    states=[(1,1,1,())]
    for j,c in enumerate(v):
        a=j+2
        q=int(v[j+1]) if j+1<len(v) else 0
        for i in range(int(c),max(q,int(c)-3*(a+1)), -1):
            p=P[i-1]
            new=[]
            for x,y,z,factors in states:
                for t in range(a):
                    m,n=x*(a+1),y*(a+1-t)
                    if m>3*n: break
                    d=gcd(m,n)
                    value=z*p**t
                    terms=factors+((i,a,t),) if t else factors
                    new.append((m//d,n//d,value,terms))
            new.sort(key=lambda t:(t[0]/t[1],-t[2]))
            states=[]
            best=0
            for z in new:
                if z[2]>best:
                    states.append(z)
                    best=z[2]
    for m,n,z,terms in states:
        for g in (0,1):
            base=P[b] if g else 1
            if z<=base: continue
            for k,c in enumerate(v,2):
                if k>2 and v[k-3]<=c: continue
                i=int(c)+1
                if m*k<=(n<<g)*(k+1) and z>base*P[i-1] and all(h!=i for h,_,_ in terms):
                    return g,terms,k
    return None

def run(path):
    dat=np.load(path)
    X,Y,M,C=[dat[k] for k in ('X','Y','M','C')]
    P=sale.chain.support.primes_for(int(Y[-1])+64)
    skip={row[0] for row in json.loads((here/(path.stem+'_sale.json')).read_text())}
    records=[]
    failed=[]
    for a,b,m,v in zip(X,Y,M,C):
        if a in skip: continue
        steps=[]
        for _ in range(50):
            g,terms=sale.sale(P,b,v,2)
            if g:
                steps.append([g,terms,0])
                records.append([int(a),int(b),int(m),steps])
                break
            extra=extend(P,b,v)
            if extra is None: break
            steps.append(extra)
            v[extra[2]-2]+=1
        if not steps or steps[-1][-1]: failed.append(int(a))
    print(len(records),'closed, lengths',[len(t[-1]) for t in records][:30],'failed',failed[:30],flush=True)
    (here/(path.stem+'_extra.json')).write_text(json.dumps(records))
if __name__=='__main__': run(here/sys.argv[1])
