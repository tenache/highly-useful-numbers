"""Audit selected windows using a reverse traversal of the level rectangle."""
from pathlib import Path
import numpy as np
from bisect import bisect_left
from math import prod,isqrt
from heapq import merge
import json,time,sys,importlib.util
here=Path(__file__).resolve().parent
def load(name):
    spec=importlib.util.spec_from_file_location(name,here/(name+'.py'))
    out=importlib.util.module_from_spec(spec)
    spec.loader.exec_module(out)
    return out
islands=load('islands')
reader=load('islands_check')
if not __debug__: raise RuntimeError('Assertions required')

def tails(P,lo,hi):
    # Only same-support dominance. Process high exponents first.
    lo=lo+[0]*(len(hi)-len(lo))
    states=[(1,1,())]
    def layer(prev,c,f,h):
        for a,b,v in prev:
            if not v or c>=v[0]:
                yield f*a,h*b,(c,)+v
    for j in reversed(range(len(hi))):
        k=j+2
        a,b=lo[j],hi[j]
        prev=states
        states=[]
        best=0
        parts=[layer(prev,c,prod(P[a:c]),(k+1)**(c-a)*k**(b-c)) for c in range(a,b+1)]
        for t in merge(*parts):
            if t[1]>best:
                states.append(t)
                best=t[1]
    return states

def calculate(P,l,h,x,y):
    # Use lo and hi throughout the full padded region.
    pad=384
    lo,hi=l(x-pad),h(y+pad)
    states=tails(P,lo,hi)
    F,H,V=zip(*states)
    assert x-pad>hi[0]
    # The complete rectangle controls both outer regions.
    assert prod((k+1)**(b-a) for k,(a,b) in enumerate(zip(lo+[0]*len(hi),hi),2))<H[0]<<(pad+1)
    assert F[-1]<prod(P[y:y+pad+1])
    out=[]
    # Intersect the two monotone comparisons independently at the target.
    def threshold(f,h0,t,up):
        goal=(h0+(1<<t)-1)>>t if up else h0<<t
        j=bisect_left(H,goal)
        if j==len(H): return y+1
        g=F[j]
        def ok(r):
            if up: return g*prod(P[r:r+t])>=f
            return f*prod(P[r-t:r])>g
        if ok(x): return x
        if not ok(y): return y+1
        a,b=x,y
        while b>a+1:
            mid=(a+b)//2
            if ok(mid): b=mid
            else: a=mid
        return b
    for f,h0,v in states:
        a,b=x,y
        t=0
        while a<=b:
            t+=1
            if h0<<t>H[-1] and F[0]*prod(P[x:x+t])>=f: break
            assert t<=pad
            a=max(a,threshold(f,h0,t,True))
            b=min(b,threshold(f,h0,t,False)-1)
        if a<=b: out.append((a,b,*v))
    return np.array(out,dtype=np.int32),len(states)

def pilot():
    P=islands.compact(64001000)
    K=64000256
    r=islands.r
    h=r.stream(P,r.u.packet.births(P,K,128))
    l=r.stream(P,r.u.forced(P,K,128))
    for x in [13728,5000000,16000000,51800000,63990000]:
        t=time.monotonic()
        v,n=calculate(P,l,h,x,x+1000)
        print(x,len(v),n,round(time.monotonic()-t,3),flush=True)
def audit(seconds):
    stop=time.monotonic()+seconds
    K=64001000
    P=islands.compact(K+256)
    r=islands.r
    h=r.stream(P,r.u.packet.births(P,K,128))
    l=r.stream(P,r.u.forced(P,K,128))
    old=np.load(here/'support_8000000.npz')['rows']
    first=json.loads((here/'fine.json').read_text())
    extra=json.loads((here/'extension_64000000.json').read_text())['proof']
    targets=[(x,y,m,terms) for x,y,d,m,terms in first if len(terms)==3]
    targets.extend((x,y,m,terms) for x,y,d,w,m,terms in extra if len(terms)==3)
    targets.append((64000000,64000000,0,[]))
    with (here/'reverse_check.txt').open('w') as log:
        for x,y,m,terms in targets:
            if time.monotonic()>stop: break
            z=x-5*isqrt(x)+1 if terms else x
            data,n=calculate(P,l,h,z,y)
            a,b=data[:,:2].T
            if y<=8000000:
                ref=old[(old[:,0]<=y)&(old[:,1]>=z)]
                ref[:,0]=np.maximum(ref[:,0],z)
                ref[:,1]=np.minimum(ref[:,1],y)
            else:
                start=max(t for t in (8000000,16000000,32000000,48000000) if t<z)
                for left,right,piece in reader.read(here/('islands_400_%d.bin'%(start-9999))):
                    if left<=x<=right:
                        assert y<=right
                        ref=piece[(piece[:,0]<=y)&(piece[:,1]>=x)]
                        ref[:,0]=np.maximum(ref[:,0],x)
                        ref[:,1]=np.minimum(ref[:,1],y)
                        break
                else: raise ValueError(x)
            obs=data.copy()
            if y>8000000:
                obs=obs[obs[:,1]>=x]
                obs[:,0]=np.maximum(obs[:,0],x)
            def normal(mat):
                p=np.pad(mat,((0,0),(0,64-mat.shape[1])))
                return p[np.lexsort(p.T[::-1])]
            assert np.array_equal(normal(ref),normal(obs)),(x,y)
            weights=np.maximum(0,np.minimum(b,x)-a+1)
            missing=np.zeros(len(data),bool)
            for k,i,*recorded in terms:
                count=int(weights[data[:,k]>=i].sum(dtype=np.int64))
                assert count>=m and (not recorded or count==recorded[0])
                missing|=data[:,k]<i
            if terms: assert missing[b>=x].all()
            print(x,y,z,n,len(data),len(obs),file=log,flush=True)
    print('audited',len((here/'reverse_check.txt').read_text().splitlines()),'of',len(targets),flush=True)
if __name__=='__main__': audit(int(sys.argv[1]) if len(sys.argv)>1 else float('inf'))
