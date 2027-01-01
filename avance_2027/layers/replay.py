"""Verify every frequent-power sale directly against support intervals."""
from math import prod,isqrt
from pathlib import Path
import numpy as np
from collections import defaultdict, Counter
import json,sys
if not __debug__: raise RuntimeError("Enable assertions")
here=Path(__file__).resolve().parent

def replay(table,record,denom=0,source='support_8000000.npz',radius='0'):
    data=np.loadtxt(table,dtype=np.int64)
    x,y,d,w=data.T
    assert x[0]==9500 and (x[1:]==y[:-1]+1).all() and (x<=y).all()
    assert d.min()>0 and w.min()>0
    rows=np.load(here/source)['rows']
    assert y[-1]<=8000000
    A,B=rows[:,:2].T
    # Sieve primes separately.
    N=max(1000,int(20*y[-1]))
    flags=np.ones(N,bool)
    flags[:2]=False
    for p in range(2,isqrt(N)+1):
        if flags[p]: flags[p*p::p]=False
    P=np.flatnonzero(flags)
    queries=defaultdict(list)
    records=json.loads(record.read_text())
    base=record.name.removesuffix('_sale.json')
    residual=here/(base+'_residual.json')
    if residual.exists():
        dat=np.load(here/(base+'.npz'))
        for a,b,n,bad in json.loads(residual.read_text()):
            assert n>0 and bad==0
            j=int(dat['X'].searchsorted(a))
            assert dat['X'][j]==a and dat['Y'][j]==b
            records.append([a,b,int(dat['M'][j]),0,dat['C'][j]])
        records.sort(key=lambda t:t[0])
    first=int(y.searchsorted(10000))
    radius=int(radius)
    seen=9999
    tally=Counter()
    for j,(a,b,m,g,sale) in enumerate(records,first):
        assert a==seen+1==max(10000,x[j]) and b==y[j]
        seen=b
        assert a-d[j]+1>=x[0]
        assert m>=d[j]*w[y.searchsorted(a-d[j]+1):j+1].max()
        if denom: assert m*denom>=b
        if g==0:
            for k,i in enumerate(sale,2):
                if i: queries[k,int(i)].append((a,m))
            tally[0]+=1
            continue
        assert 1<=g<=2 and len(P)>=b+g
        assert len({i for i,k,t in sale})==len(sale)
        ratio_num=ratio_den=value=1
        for i,k,t in sale:
            assert 1<=i<=a and 1<=t<k<rows.shape[1]
            queries[k,i].append((a,m))
            ratio_num*=k+1
            ratio_den*=k+1-t
            value*=int(P[i-1])**t
        assert ratio_num<=ratio_den*(1<<g)
        assert value>prod(map(int,P[b:b+g]))
        tally[g]+=1
    assert seen==y[-1]
    worst=None
    for (k,i),uses in queries.items():
        mask=(rows[:,k]>=i)&(A<=uses[-1][0])
        s,e=A[mask],B[mask]
        for a,m in uses:
            left=a-radius*isqrt(a)+1 if radius else 1
            count=int(np.maximum(0,np.minimum(e,a)-np.maximum(s,left)+1).sum(dtype=np.int64))
            assert count>=m,(a,k,i,m,count)
            if worst is None or count*worst[-1]<m*worst[-2]:
                worst=[a,k,i,count,m]
    print('through',seen,'sales',dict(tally),'powers',len(queries),'tightest',worst,flush=True)
if __name__=='__main__': replay(here/sys.argv[1],here/sys.argv[2],int(sys.argv[3]) if len(sys.argv)>3 else 0,*sys.argv[4:])
