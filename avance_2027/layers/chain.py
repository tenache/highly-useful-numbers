"""Test consecutive forced levels against a single new prime."""
from pathlib import Path
import numpy as np
from math import prod,isqrt
import sys,importlib.util
here=Path(__file__).resolve().parent
spec=importlib.util.spec_from_file_location('support',here/'support.py')
support=importlib.util.module_from_spec(spec)
spec.loader.exec_module(support)

def prefixes(A,B,C,D,X,order,start,finish,n):
    hist=np.zeros(n,np.int64)
    live=hist.copy()
    s=e=last=0
    for x,u,v in zip(X,start,finish):
        hist+=live*(x-last)
        if u>s:
            hist+=np.bincount(C[s:u],weights=x+1-A[s:u],minlength=n).astype(np.int64)
            live+=np.bincount(C[s:u],minlength=n)
        if v>e:
            hist-=np.bincount(D[e:v],weights=x-B[order[e:v]],minlength=n).astype(np.int64)
            live-=np.bincount(D[e:v],minlength=n)
        s,e,last=u,v,x
        yield hist

def quantiles(A,B,V,X,M,Z):
    # For every t, count the individual tips through X with c_k=t.
    start=A.searchsorted(X,side='right')
    order=np.argsort(B)
    finish=B[order].searchsorted(X,side='right')
    early=A.searchsorted(Z,side='right')
    done=B[order].searchsorted(Z,side='right')
    assert (Z<X).all() and (Z[1:]>=Z[:-1]).all()
    result=np.zeros((len(X),V.shape[1]),np.int32)
    for k,C in enumerate(V.T):
        D=C[order]
        n=int(C.max())+1
        end=prefixes(A,B,C,D,X,order,start,finish,n)
        begin=prefixes(A,B,C,D,Z,order,early,done,n)
        for i,(m,right,left) in enumerate(zip(M,end,begin)):
            hist=right-left
            tail=hist[::-1].cumsum()
            assert tail[-1]>=m and hist.min()>=0
            result[i,k]=n-1-tail.searchsorted(m)
    assert (result[:,:-1]>=result[:,1:]).all()
    return result

def run(path,denom=0,source='support_8000000.npz',fraction='0'):
    data=np.loadtxt(path,dtype=np.int64)
    x,y,d,w=data.T
    valid=x>=10000
    M=np.array([t*w[np.searchsorted(y,a-t+1):i+1].max() for i,(a,t) in enumerate(zip(x,d))])
    assert x[0]==9500 and x[valid][0]-d.max()>=x[0]
    X=np.maximum(10000,x[y>=10000])
    Y=y[y>=10000]
    M=M[y>=10000]
    if denom: M=np.maximum(M,(Y+denom-1)//denom)
    P=support.primes_for(int(Y[-1])+64)
    rows=np.load(here/source)['rows']
    rows=rows[rows[:,0]<=X[-1]]
    rows=rows[np.argsort(rows[:,0])]
    A,B=rows[:,:2].T
    V=rows[:,2:]
    assert int(B.max())*len(B)<2**53
    fraction=int(fraction)
    if fraction<0: Z=X+fraction*np.array([isqrt(int(t)) for t in X])
    else: Z=X-X//fraction if fraction else np.zeros_like(X)
    C=quantiles(A,B,V,X,M,Z)
    tag='chain_'+path.stem+('_%d'%denom if denom else '')+('_w%d'%fraction if fraction else '')
    np.savez(here/(tag+'.npz'),X=X,Y=Y,M=M,C=C,Z=Z)
    tally={}
    fails=[]
    for a,b,m,v in zip(X,Y,M,C):
        p=[P[t-1] if t else 1 for t in v]
        win=next((k for k in range(2,(len(v)+2)//2+1) if prod(p[k-2:2*k-2])>P[b]),0)
        tally[win]=tally.get(win,0)+1
        if not win: fails.append(int(a))
    print('through',Y[-1],'wins by k',tally,'failures',fails[:5],fails[-5:])
if __name__=='__main__': run(here/sys.argv[1],int(sys.argv[2]) if len(sys.argv)>2 else 0,*sys.argv[3:])
