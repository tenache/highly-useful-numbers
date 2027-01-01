"""Bound the layer width and offset using only indexed primes."""
from pathlib import Path
from math import prod
from itertools import zip_longest
from bisect import bisect_left
import importlib.util
import time,sys,json
here=Path(__file__).resolve().parent
spec=importlib.util.spec_from_file_location('window',here/'window.py')
w=importlib.util.module_from_spec(spec)
spec.loader.exec_module(w)
u=w.u
np=u.np

def events(P,changes):
    count={}
    widths=[]
    for r,amount in sorted(changes.items()):
        start=0
        while amount>1:
            stop=bisect_left(P,amount,start)
            if stop<len(P) and P[stop]==amount:
                i=stop
            else:
                i=next(i for i in range(start,stop) if amount%P[i]==0)
            amount//=P[i]
            start=i
            j=count.get(i,0)
            count[i]=j+1
            if j==len(widths): widths.append(0)
            widths[j]+=1
        yield r,widths.copy()

def stream(P,changes):
    from bisect import bisect_right
    starts,v=zip(*events(P,changes))
    return lambda x:v[bisect_right(starts,x)-1]

def estimate(P,l,h,x,y,old,D):
    low,high=l(x),h(y)
    L,hi,n=w.window(P,x,y,low,high,D)
    old=[max(a,b) for a,b in zip_longest(old,hi,fillvalue=0)]
    U=prod(prod(P[:c]) for c in old)
    d=1
    while L*prod(P[x-d:x])<=U:
        d+=1
        assert d<=x
    return old,d,n

def run(K,scale,D,deadline):
    P=u.scan.support.primes_for(K+256)
    h=stream(P,u.packet.births(P,K,128))
    l=stream(P,u.forced(P,K,128))
    if scale==0:
        for x in (10000,100000,1000000,4000000,K-20000):
            t=time.monotonic()
            y=x+x//400
            old,d,n=estimate(P,l,h,x,y,h(x-1),D)
            print(x,d,n,round(time.monotonic()-t,3),flush=True)
        return
    cert=np.load(here/('cert_%d.npz'%K))['cert']
    rows=np.load(here/('support_%d.npz'%K))['rows']
    A,B=rows[:,:2].T
    live=(np.bincount(A,minlength=K+2)-np.bincount(B+1,minlength=K+2)).cumsum()
    start=9500
    old=h(start-1)
    x=start
    widths=np.zeros(K+1,np.int32)
    offsets=widths.copy()
    tag='ranges_%d_%d'%(scale,D)
    out=here/(tag+'.txt')
    with out.open('w') as f:
        while x<=K:
            if time.time()>deadline:
                print('Time limit at',x,flush=True)
                break
            y=min(K,x+max(10,x//scale)-1)
            old,d,n=estimate(P,l,h,x,y,old,D)
            assert n>=live[x:y+1].max()
            widths[x:y+1]=n
            offsets[x:y+1]=d
            print(x,y,d,n,file=f,flush=True)
            x=y+1
    if x<=10000: return
    global_cost=int(widths.max())*int(offsets.max())
    focus=cert[(cert[:,3]<global_cost)&(A[cert[:,0]]<x)]
    bad=[]
    worst=None
    for i,_,k,m,_ in focus.tolist():
        a,b=max(10000,int(A[i])),min(x-1,int(B[i]))
        d=int(offsets[a:b+1].max())
        assert a-d+1>=start
        cost=d*int(widths[a-d+1:b+1].max())
        row=[i,a,b,d,m,cost]
        if worst is None or m*worst[-1]<cost*worst[-2]: worst=row
        if cost>m: bad.append(row)
    result=dict(through=x-1,max_width=int(widths.max()),max_offset=int(offsets.max()),
                global_cost=global_cost,worst=worst,bad=bad)
    u.scan.atomic(tag+'.json',json.dumps(result,indent=2))
    print(tag,x-1,worst,len(bad),flush=True)

if __name__=='__main__':
    stop=time.time()+60*int(sys.argv[3]) if len(sys.argv)>3 else float('inf')
    run(8000000,int(sys.argv[1]),int(sys.argv[2]),stop)
