"""Intersect two partitions, verify local frequency witnesses and a digit cutoff."""
from pathlib import Path
import numpy as np
from math import isqrt,prod
import importlib.util
import sys,json,time
here=Path(__file__).resolve().parent
spec=importlib.util.spec_from_file_location('reader',here/'islands_check.py')
reader=importlib.util.module_from_spec(spec)
spec.loader.exec_module(reader)
spec2=importlib.util.spec_from_file_location('degree',here/'cover_degree.py')
degree=importlib.util.module_from_spec(spec2)
spec2.loader.exec_module(degree)
if not __debug__: raise RuntimeError('Assertions required')
K0=8000000
KMAX=64000000 if '--large' in sys.argv else 32000000 if '--full' in sys.argv else 16000000

def sieve():
    N=21*KMAX
    mask=np.ones(N,bool)
    mask[:2]=False
    for p in range(2,isqrt(N)+1):
        if mask[p]: mask[p*p::p]=False
    P=np.flatnonzero(mask)[:KMAX+1].astype(np.int32)
    assert len(P)>KMAX and P[K0-1]==141650939
    return P

def clip(rows,x,y):
    mask=(rows[:,0]<=y)&(rows[:,1]>=x)
    block=rows[mask]
    block[:,0]=np.maximum(x,block[:,0])
    block[:,1]=np.minimum(y,block[:,1])
    assert block.shape[1]<=64 and block.shape[0]
    block=np.pad(block,((0,0),(0,64-block.shape[1])))
    return block[np.lexsort(block.T[::-1])]

def joined(data):
    seen={}
    for row in data:
        key=row[2:].tobytes()
        if key in seen:
            assert seen[key][1]+1==row[0]
            seen[key][1]=row[1]
        else:
            seen[key]=row.copy()
    assert len(seen)>0
    result=np.stack(list(seen.values()))
    return result[np.lexsort(result.T[::-1])]

def paired(old,start=K0):
    jobs=[reader.read(here/('islands_%d_%d.bin'%(scale,start-overlap+1)))
          for scale,overlap in [(400,10000),(525,10)]]
    blocks=[next(g) for g in jobs]
    for x,y,t in blocks:
        assert x<=start<=y and np.array_equal(clip(t,x,start),joined(clip(old,x,start)))
    x=start+1
    limit=start+min(start,16000000)
    while x<=limit:
        for i,(l,r,t) in enumerate(blocks):
            if r<x:
                v=next(jobs[i],None)
                if v is None: return
                assert v[0]==x
                blocks[i]=v
        y=min(v[1] for v in blocks)
        assert x<=y<=limit
        a,b=[clip(t,x,y) for _,_,t in blocks]
        assert np.array_equal(a,b),(x,y,a.shape,b.shape)
        yield x,y,a
        x=y+1

def certify(P,bits,history,peak,x,y,current,result):
    v=current[:,2:]
    # The repeated part of T(r-d) divides the running maximum through y.
    top=np.maximum(peak,v.max(axis=0))
    lower=int((bits[v]-1).sum(axis=1).min())
    upper=int(bits[top].sum())
    d=1
    while lower+d*(int(P[x-d]).bit_length()-1)<upper: d+=1
    z=x-5*isqrt(x)+1
    assert 1<=d<x and z<=x-d+1
    past=history[history[:,1]>=z]
    pool=np.vstack([past,current])
    a,b=pool[:,:2].T
    # Max number of HCN at any support in [x-d+1,y].
    origin=x-d+1
    mask=b>=origin
    events=np.bincount(np.maximum(origin,a[mask])-origin,minlength=y-origin+2)
    events-=np.bincount(b[mask]+1-origin,minlength=len(events))
    live=events.cumsum()[:-1]
    assert live.min()>0 and live.size==y-origin+1
    w=int(live.max())
    m=max(d*w,(y+39)//40)
    # No conditioning on which HCN we test: one list for all of them.
    weights=np.maximum(0,np.minimum(b,x)-np.maximum(a,z)+1).astype(np.int64)
    assert weights.sum()>=m
    choices=[]
    for k in range(2,pool.shape[1]):
        values=pool[:,k]
        hist=np.zeros(int(values.max())+1,np.int64)
        np.add.at(hist,values,weights)
        freq=hist[::-1].cumsum()
        i=int(len(hist)-1-freq.searchsorted(m))
        if i and i>current[:,k].min(): choices.append((k,i))
    profile=np.zeros(v.shape[1],dtype=np.int32)
    for k,i in choices: profile[k-2]=i
    terms=[] if np.any(np.all(v>=profile,axis=1)) else degree.smallest(v,profile)
    if not terms or (len(terms)>3 and y-x>=1000):
        assert x<y,(x,d,w,len(remain))
        mid=(x+y)//2
        left=clip(current,x,mid)
        t=certify(P,bits,history,peak,x,mid,left,result)
        return certify(P,bits,np.vstack([history,left]),t,mid+1,y,clip(current,mid+1,y),result)
    proof=[[k,i,int(weights[pool[:,k]>=i].sum())] for k,i in terms]
    assert proof and all(count>=m for k,i,count in proof)
    result.append([x,y,d,w,m,proof])
    return top

def digits(P,K):
    assert 2**100000>10**30102
    bits=sum(prod(map(int,P[i:min(K+1,i+512)])).bit_length()-1 for i in range(0,K+1,512))
    return bits*30102//100000

def main():
    P=sieve()
    bits=[1]
    p=1
    for q in P[:30000]:
        p*=int(q)
        bits.append(p.bit_length())
    bits=np.array(bits,np.int32)
    old=np.load(here/'support_8000000.npz')['rows']
    count=int((old[:,1]-old[:,0]+1).sum(dtype=np.int64))+1
    assert count==10594415423
    peak=old[:,2:].max(axis=0)
    peak=np.pad(peak,(0,62-len(peak)))
    hist=clip(old,K0-50000,K0)
    proof=[]
    end=K0
    for start in [K0,2*K0,4*K0,6*K0]:
        if end!=start or end>=KMAX: break
        for x,y,rows in paired(old if start==K0 else hist,start):
            assert end+1==x and (rows[:,1]>=rows[:,0]).all()
            assert (rows[:,2:-1]>=rows[:,3:]).all() and rows[:,2:].min()>=0
            count+=int((rows[:,1]-rows[:,0]+1).sum(dtype=np.int64))
            peak=certify(P,bits,hist,peak,x,y,rows,proof)
            hist=np.vstack([hist[hist[:,1]>=y-50000],rows])
            end=y
    assert end>K0
    info=dict(support=end,prime=int(P[end-1]),hcn=count,blocks=len(proof),max_offset=max(t[2] for t in proof),
              max_width=max(t[3] for t in proof),max_powers=max(len(t[-1]) for t in proof))
    if end==KMAX or '--digits' in sys.argv: info['digits']=digits(P,end)
    print(info,flush=True)
    tag='extension_%d'%end if end==KMAX else 'extension_partial'
    result=dict(summary=info,proof=proof)
    if '--check-only' in sys.argv:
        assert end==KMAX and json.loads((here/(tag+'.json')).read_text())==result
    else:
        (here/(tag+'.json')).write_text(json.dumps(result))
if __name__=='__main__': main()
