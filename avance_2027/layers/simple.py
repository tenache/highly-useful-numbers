"""Check a short-window, support-only sufficient condition in the extension."""
from math import isqrt
from pathlib import Path
import numpy as np
from itertools import combinations
import importlib.util,json
here=Path(__file__).resolve().parent
def load(name):
    spec=importlib.util.spec_from_file_location(name,here/(name+'.py'))
    out=importlib.util.module_from_spec(spec)
    spec.loader.exec_module(out)
    return out
reader=load('islands_check')
smallest=load('cover_degree').smallest
if not __debug__: raise RuntimeError('Assertions required')
def probe(rows,x,y,out,radius=21):
    a,b=rows[:,:2].T
    v=rows[(a<=y)&(b>=x),2:]
    length=int(radius*isqrt(x))
    z=y-length+1
    if x-z+1<length//2:
        mid=(x+y)//2
        return probe(rows,x,mid,out,radius) and probe(rows,mid+1,y,out,radius)
    m=(y+39)//40
    idx=(a<=x)&(b>=z)
    w=(np.minimum(b[idx],x)-np.maximum(a[idx],z)+1).astype(np.int64)
    sample=rows[idx,2:]
    q=[]
    for col in sample.T:
        hist=np.zeros(int(col.max())+1,np.int64)
        np.add.at(hist,col,w)
        q.append(len(hist)-1-hist[::-1].cumsum().searchsorted(m))
    powers=[] if np.any(np.all(v>=q,axis=1)) else smallest(v,np.array(q))
    if (not powers or len(powers)>2) and x<y:
        mid=(x+y)//2
        if not probe(rows,x,mid,out,radius): return False
        return probe(rows,mid+1,y,out,radius)
    if not powers or len(powers)>2:
        print('no pair at',x,powers,flush=True)
        return False
    witnesses=[]
    for k,i in powers:
        count=int(w[sample[:,k-2]>=i].sum())
        assert count>=m
        witnesses.append([k,i,count])
    out.append([x,y,witnesses])
    return True

def run():
    data=json.loads((here/'extension_64000000.json').read_text())['proof']
    out=[]
    last=8000000
    for x,y,d,w,m,terms in data:
        assert x==last+1 and (d**40<=x**11) and 9*w*w<=4*(x-d+1)
        assert (y-x+5*isqrt(x))<=21*isqrt(x)
        assert m*40>=y and len(terms)<=3
        last=y
    assert last==64000000 and 8000000**9>27**40
    for start in [8000000,16000000,32000000,48000000]:
        prior=np.empty((0,64),np.int32)
        for a,b,raw in reader.read(here/('islands_525_%d.bin'%(start-9))):
            pool=np.vstack([prior,np.pad(raw,((0,0),(0,64-raw.shape[1])))])
            for x,y,d,w,m,terms in data:
                if not a<=x<=b or len(terms)<=2: continue
                assert y<=b and y-21*isqrt(x)+1>start
                buf=[]
                paired=probe(pool,x,y,buf)
                if paired: out.extend(buf)
                else: out.append([x,y,terms])
            prior=pool[pool[:,1]>=b-250000]
    print('replacement blocks',len(out),'with triples',sum(len(t[-1])>2 for t in out))
    (here/'simple.json').write_text(json.dumps(out))
if __name__=='__main__': run()
