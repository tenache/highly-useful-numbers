"""Read local block certificates, coalescing adjacent identical shapes."""
from pathlib import Path
import numpy as np
import sys,zlib
here=Path(__file__).resolve().parent

def read(path):
    with path.open('rb') as f:
        while True:
            header=f.read(20)
            if len(header)<20: break
            x,y,n,k,size=map(int,np.frombuffer(header,'<i4'))
            payload=f.read(size)
            if len(payload)<size: break
            part=np.frombuffer(zlib.decompress(payload),'<i4').reshape(n,k)
            yield x,y,part

def check(path,compare=True):
    if not __debug__: raise RuntimeError('Assertions required')
    pieces=[]
    last=0
    count=0
    for x,y,rows in read(path):
        if not last: first=x
        else: assert last+1==x
        assert rows[:,0].min()==x and rows[:,1].max()==y and (rows[:,1]>=rows[:,0]).all()
        assert rows.shape[1]<=56
        # All computations are local. Only common boundary rows need joining.
        full=np.zeros((len(rows),56),np.int32)
        full[:,:rows.shape[1]]=rows
        if last:
            old=pieces[-1]
            link={old[i,2:].tobytes():i for i in np.flatnonzero(old[:,1]==last)}
            drop=[]
            for j in np.flatnonzero(full[:,0]==x):
                i=link.get(full[j,2:].tobytes())
                if i is not None:
                    full[j,0]=old[i,0]
                    drop.append(i)
            pieces[-1]=np.delete(old,drop,axis=0)
        pieces.append(full)
        last=y
        count+=1
    data=np.concatenate(pieces)
    def sort(rows):
        return rows[np.lexsort(rows.T[::-1])]
    data=sort(data)
    print(first,last,count,len(data),int((data[:,1]-data[:,0]+1).sum(dtype=np.int64)),flush=True)
    if last==8000000:
        compact=data[:,:np.flatnonzero(data.max(axis=0))[-1]+1]
        if '--check-only' in sys.argv:
            assert np.array_equal(compact,np.load(here/(path.stem+'.npz'))['rows'])
        else:
            np.savez_compressed(here/(path.stem+'.npz'),rows=compact)
    if compare:
        main=np.load(here/'support_8000000.npz')['rows']
        main=main[(main[:,0]<=last)&(main[:,1]>=first)]
        main[:,0]=np.maximum(first,main[:,0])
        main[:,1]=np.minimum(last,main[:,1])
        assert main.shape[1]<=56
        ref=sort(np.pad(main,((0,0),(0,56-main.shape[1]))))
        assert np.array_equal(ref,data),(ref.shape,data.shape)
        print('all endpoints and powers agree',flush=True)
if __name__=='__main__': check(here/sys.argv[1],len(sys.argv)<3 or '--check-only' in sys.argv)
