"""Try shorter uniform windows, verifying witnesses in the other partition."""
from pathlib import Path
from math import isqrt
import numpy as np
import json,sys,importlib.util,time
here=Path(__file__).resolve().parent
spec=importlib.util.spec_from_file_location('simple',here/'simple.py')
s=importlib.util.module_from_spec(spec)
spec.loader.exec_module(s)
if not __debug__: raise RuntimeError('Assertions required')
def pieces(scale):
    # Clip each stream at its designated boundary, retaining history.
    prior=np.load(here/'support_8000000.npz')['rows']
    prior=prior[prior[:,1]>7750000]
    prior=np.pad(prior,((0,0),(0,64-prior.shape[1])))
    end=8000000
    for start in [8000000,16000000,32000000,48000000]:
        assert end==start
        for a,b,raw in s.reader.read(here/('islands_%d_%d.bin'%(scale,start-(9999 if scale==400 else 9)))):
            part=raw[raw[:,1]>start].copy()
            part[:,0]=np.maximum(part[:,0],start+1)
            assert max(a,start+1)==end+1
            pool=np.vstack([prior,np.pad(part,((0,0),(0,64-part.shape[1])))])
            yield end+1,b,pool
            end=b
            prior=pool[pool[:,1]>=b-250000]
    assert end==64000000

def check(data,radius):
    assert 1<=radius<=21
    j=0
    types={}
    last=8000000
    for a,b,rows in pieces(400):
        while j<len(data) and data[j][1]<=b:
            x,y,powers=data[j]
            assert x==last+1 and y>=x and y>=a
            z=y-int(radius*isqrt(x))+1
            assert 0<z<=x and z>=a-250000
            A,B=rows[:,:2].T
            use=(A<=y)&(B>=x)
            test=np.zeros(len(rows),bool)
            weights=np.maximum(0,np.minimum(B,x)-np.maximum(A,z)+1)
            assert 1<=len(powers)<=2
            for k,i,*_ in powers:
                assert k>=2 and i>=1
                eligible=rows[:,k]>=i
                assert int(weights[eligible].sum(dtype=np.int64))*40>=y,(x,y,k,i)
                test|=~eligible
            assert test[use].all() and use.any()
            key=tuple(t[0] for t in powers)
            types[key]=types.get(key,0)+1
            last=y
            j+=1
    assert j==len(data) and last==64000000
    print('verified',radius,len(data),'common pairs',sorted(types.items(),key=lambda p:-p[1])[:4],flush=True)

def run(radius,stop):
    data=[]
    if radius==21:
        original=json.loads((here/'extension_64000000.json').read_text())['proof']
        data=[[x,y,terms] for x,y,d,w,m,terms in original if len(terms)<=2]
        data.extend(json.loads((here/'simple.json').read_text()))
        data.sort()
    else:
        for x,y,pool in pieces(525):
            if time.monotonic()>stop: return
            if not s.probe(pool,x,y,data,radius):
                print('no pair for radius',radius,flush=True)
                return
    check(data,radius)
    (here/('radius_%d.json'%radius)).write_text(json.dumps(data))
if __name__=='__main__':
    end=time.monotonic()+float(sys.argv[2]) if len(sys.argv)>2 else float('inf')
    run(int(sys.argv[1]),end)
