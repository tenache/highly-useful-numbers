"""Second check of the elimination witnesses using the scale-525 stream only."""
from pathlib import Path
import numpy as np
from math import isqrt,prod
import zlib,struct,sys,json
here=Path(__file__).resolve().parent
if not __debug__: raise RuntimeError('Assertions required')

def stream(file):
    with file.open('rb') as f:
        while header:=f.read(20):
            x,y,n,k,nb=struct.unpack('<5i',header)
            raw=zlib.decompress(f.read(nb))
            a=np.frombuffer(raw,'<i4').reshape(n,k)
            assert k<=64 and n>0 and (a[:,0]>=x).all() and (a[:,1]<=y).all()
            assert (a[:,0]<=a[:,1]).all() and (a[:,2:]>=0).all() and (a[:,2:-1]>=a[:,3:]).all()
            yield x,y,np.pad(a,((0,0),(0,64-k)))

def odd_sieve(K):
    # Entry i corresponds to 2i+1.
    a=np.ones(11*K,bool)
    a[0]=False
    for p in range(3,isqrt(22*K)+1,2):
        if a[p//2]: a[p*p//2::p]=False
    P=np.empty(K+1,np.int32)
    P[0]=2
    P[1:]=np.flatnonzero(a)[:K]*2+1
    return P

def run(tag):
    data=json.loads((here/('extension_'+tag+'.json')).read_text())
    out=data['summary']
    K=out['support']
    P=odd_sieve(K)
    assert int(P[K-1])==out['prime']
    assert 2**1000000>10**301029
    nb=sum(prod(int(q) for q in P[j:min(K+1,j+1536)]).bit_length()-1 for j in range(0,K+1,1536))
    digits=nb*301029//1000000
    assert digits>=out.get('digits',0)
    # Half bits for a tighter directed bound on each primorial.
    bound=[0]
    factor=1
    for q in P[:26000]:
        factor*=int(q)**2
        bound.append(factor.bit_length()-1)
    logs=np.array(bound,dtype=np.int64)
    old=np.load(here/'support_8000000.npz')['rows']
    total=1+int(np.sum(old[:,1].astype(np.int64)+1-old[:,0]))
    roof=np.pad(old[:,2:].max(axis=0),(0,64-old.shape[1]))
    history=np.pad(old[old[:,1]>=7900000],((0,0),(0,64-old.shape[1])))
    end=8000000
    checked=0
    minimum=None
    for start in [8000000,16000000,32000000,48000000]:
        if end>=K: break
        assert end==start
        parts=stream(here/('islands_525_%d.bin'%(start-9)))
        last=start
        for a,b,raw in parts:
            assert a<=last+1<=b
            last=b
            rows=raw[raw[:,1]>start].copy()
            rows[:,0]=np.maximum(rows[:,0],start+1)
            history=np.concatenate((history[history[:,1]>=a-100000],rows))
            while end<min(K,b):
                x,y,d,w,m,proof=data['proof'][checked]
                assert x==end+1 and y<=min(K,b) and 1<=d<1000
                A,B=history[:,:2].T
                active=history[(A<=y)&(B>=x)]
                assert len(active)>0
                roof=np.maximum(roof,active[:,2:].max(axis=0))
                # R_(r-d) times the ceiling through y is smaller than every candidate.
                gain=(prod(int(q) for q in P[x-d:x])**2).bit_length()-1
                assert int((logs[roof]+1).sum())<=gain+int(logs[active[:,2:]].sum(axis=1).min())
                total+=int((np.minimum(active[:,1],y)-np.maximum(active[:,0],x)+1).sum(dtype=np.int64))
                # Check the exact maximum number lost in the last d layers.
                begin=x-d+1
                diff=np.zeros(y-begin+2,dtype=np.int64)
                relevant=(B>=begin)&(A<=y)
                np.add.at(diff,np.maximum(A[relevant],begin)-begin,1)
                np.add.at(diff,np.minimum(B[relevant],y)-begin+1,-1)
                live=diff.cumsum()[:-1]
                assert live.min()>0 and live.max()==w
                c=np.r_[0,live.cumsum()]
                lost=int((c[d:]-c[:-d]).max())
                assert lost<=d*w<=m and 40*m>=y
                covered=np.zeros(len(active),bool)
                for k,i,count in proof:
                    assert 2<=k<64 and i>=1
                    keep=history[:,k]>=i
                    window_start=x-5*isqrt(x)+1
                    actual=int(np.maximum(0,np.minimum(B[keep],x)-np.maximum(A[keep],window_start)+1).sum(dtype=np.int64))
                    assert actual==count and count>=m
                    covered|=active[:,k]<i
                    if minimum is None or count*minimum[1]<minimum[0]*lost:
                        minimum=[count,lost,x,y,k,i]
                assert covered.all()
                checked+=1
                end=y
            if end==K or b>=start+min(start,16000000): break
    assert checked==len(data['proof'])==out['blocks'] and end==K and total==out['hcn']
    result=dict(through=end,blocks=checked,total=total,independent_digits=digits,tightest=minimum)
    print(result,flush=True)
    path=here/('checked_'+tag+'.json')
    if '--check-only' in sys.argv: assert json.loads(path.read_text())==result
    else: path.write_text(json.dumps(result,indent=2))
if __name__=='__main__': run(sys.argv[1])
