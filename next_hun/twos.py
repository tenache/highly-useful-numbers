# Profile of the exponents of 2 and 3 in HCN against size: for each superior-HCN step (every `stride`-th),
# the smallest and largest exponent of 2 and 3 among its HCN, and the SHCN's own.
#   python next_hun/twos.py LO HI STRIDE OUT.npz
import os,sys,numpy as np
from multiprocessing import Pool
os.environ.setdefault('HUN_PRIMES','3000000')
HERE=os.path.dirname(os.path.abspath(__file__));sys.path.insert(0,os.path.dirname(HERE));sys.path.insert(0,HERE)
import search as S,hunmap as H
L10=np.array(S.LP)/np.log(10);CUM=np.cumsum(L10[S.STI[:S.NST]])
def one(i):
    D=float(CUM[i]);need,ch=S.step((i,float(H.B(D))*1.2));a=S.expo(i)
    e2=[int(a[0])+sum(d for p,d in c if p==0) for c in ch];e3=[int(a[1])+sum(d for p,d in c if p==1) for c in ch]
    return i,D,int(a[0]),min(e2),max(e2),int(a[1]),min(e3),max(e3),len(ch)
if __name__=='__main__':
    lo,hi,st,out=float(sys.argv[1]),float(sys.argv[2]),int(sys.argv[3]),sys.argv[4]
    I=list(range(int(np.searchsorted(CUM,lo)),int(np.searchsorted(CUM,hi)),st))
    R=[]
    with Pool(int(os.environ.get('W','20')),maxtasksperchild=4) as p:
        for r in p.imap(one,I,chunksize=1):
            R.append(r)
            if len(R)%100==0:np.savez(out,R=np.array(R,float));print(len(R),'of',len(I),flush=True)   # partial results survive a kill
    np.savez(out,R=np.array(R,float));print(len(R),'steps')
