# Fronts scan: for every HCN in every `stride`-th superior-HCN step, how many levels it trails the most any earlier HCN reached there.
# A smaller HCN ahead at level k holds q_k^k. An HCN at the running maximum on every level has no smaller HCN ahead, so it misses nothing.
#   python next_hun/fronts.py LO HI STRIDE OUT.npz   (W=workers)
import os,sys,numpy as np
from multiprocessing import Pool
os.environ.setdefault('HUN_PRIMES','3000000')
HERE=os.path.dirname(os.path.abspath(__file__));sys.path.insert(0,os.path.dirname(HERE));sys.path.insert(0,HERE)
import probe as PR,hunmap as H
def one(i):
    D=float(PR.CUM[i]);i,need,out=PR.build((i,float(H.B(D))*1.2));out.sort(key=lambda r:r[0]);return i,out
if __name__=='__main__':
    lo,hi,st,dst=float(sys.argv[1]),float(sys.argv[2]),int(sys.argv[3]),sys.argv[4]
    I=list(range(int(np.searchsorted(PR.CUM,lo)),int(np.searchsorted(PR.CUM,hi)),st))
    M=np.load(os.environ['M0'])['M'].astype(np.int32) if os.environ.get('M0') else np.zeros(PR.KM,np.int32);rows=[];LV=[]   # M0: carry the running maxima over from a scan of smaller sizes
    with Pool(int(os.environ.get('W','16')),maxtasksperchild=4) as p:
        for n,(i,out) in enumerate(p.imap(one,I,chunksize=1)):
            for x,c in out:
                beh=c<M;rows.append((x,int(beh.sum()),int(beh[1:].sum()),int(np.flatnonzero(beh)[0]+1) if beh.any() else 0,int(c[0]),int((c>0).sum())))
                M=np.maximum(M,c);LV.append(c)
            if n%300==0:np.savez(dst,R=np.array(rows,float),M=M,LV=np.array(LV,np.int32));print(n,'of',len(I),flush=True)
    np.savez(dst,R=np.array(rows,float),M=M,LV=np.array(LV,np.int32));print(len(I),'steps')
