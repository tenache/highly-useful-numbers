"""Independent check of ranges output using the original stalk arrays."""
from pathlib import Path
import numpy as np
import sys
here=Path(__file__).resolve().parent
def check(path):
    raw=path.read_text().splitlines()
    table=np.array([list(map(int,t.split())) for t in raw if len(t.split())==4])
    a,b,d,w=table.T
    assert a[0]==9500 and (a[1:]==b[:-1]+1).all() and (d>0).all() and (w>0).all()
    K=b[-1]
    widths=np.r_[np.zeros(a[0],np.int64),np.repeat(w,b-a+1)]
    offsets=np.r_[np.zeros(a[0],np.int64),np.repeat(d,b-a+1)]
    rows=np.load(here/'support_8000000.npz')['rows']
    A,B=rows[:,:2].T
    live=(np.bincount(A,minlength=8000002)-np.bincount(B+1,minlength=8000002)).cumsum()
    assert np.all(live[9500:K+1]<=widths[9500:])
    cert=np.load(here/'cert_8000000.npz')['cert']
    idx=cert[:,0]
    assert np.array_equal(idx,np.flatnonzero(B>=10000))
    cutoff=3*w.max()*d.max()
    focus=cert[(A[idx]<=K)&(cert[:,3]<cutoff)]
    results=[]
    for i,_,k,m,_ in focus:
        x=max(A[i],10000)
        y=min(B[i],K)
        delta=offsets[x:y+1].max()
        span=widths[x-delta+1:y+1].max()
        results.append([i,x,y,m,delta,span,delta*span])
    results.sort(key=lambda t:t[3]/t[-1])
    print('through',K,'blocks',len(a),'max d',d.max(),'max width',w.max(),'fail',sum(t[3]<t[-1] for t in results))
    for t in results[:5]: print(*t)
if __name__=='__main__': check(here/sys.argv[1])
