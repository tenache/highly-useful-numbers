"""Check remaining blocks against all surviving profiles."""
from pathlib import Path
import importlib.util
import numpy as np
import json,sys
here=Path(__file__).resolve().parent
spec=importlib.util.spec_from_file_location('ranges',here/'ranges.py')
r=importlib.util.module_from_spec(spec)
spec.loader.exec_module(r)
def run(path,D):
    dat=np.load(path)
    X,Y,M,C=[dat[k] for k in ('X','Y','M','C')]
    K=int(Y[-1])
    P=r.u.scan.support.primes_for(K+256)
    h=r.stream(P,r.u.packet.births(P,K,128))
    l=r.stream(P,r.u.forced(P,K,128))
    skip={row[0] for row in json.loads((here/(path.stem+'_sale.json')).read_text())}
    results=[]
    for a,b,m,v in zip(X,Y,M,C):
        if a in skip: continue
        x,y=int(a),int(b)
        candidates=r.w.window(P,x,y,l(x),h(y),D,True)
        gap=[max(int(c)-t for c,t in r.zip_longest(v,w,fillvalue=0)) for w in candidates]
        bad=sum(t<=0 for t in gap)
        results.append([x,y,len(gap),bad])
        print(results[-1],flush=True)
    (here/(path.stem+'_residual.json')).write_text(json.dumps(results))
if __name__=='__main__': run(here/sys.argv[1],int(sys.argv[2]))
