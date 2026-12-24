# Build every HCN up to about TARGET digits as exponent vectors -> study/hcn_table.npz
import sys;sys.path.insert(0,'.')
import numpy as np,search as S
TARGET=float(sys.argv[1]) if len(sys.argv)>1 else 2500
L=np.array(S.LP)/np.log(10);out=[];guess=.7;i=0
while True:
    need,ch=S.step((i,guess));guess=min(.7,1.15*need);a=S.expo(i)
    top=float(a@L)
    for c in ch:
        v=a.copy()
        for p,d in c:v[p]+=d
        out.append(v)
    i+=1
    if top>TARGET:break
W=max(int(np.flatnonzero(v).max()) for v in out)+2
M=np.array([v[:W] for v in out],np.int16);dg=M@L[:W];o=np.argsort(dg);M=M[o];dg=dg[o]
keep=dg<=TARGET;np.savez_compressed('study/hcn_table.npz',M=M[keep],dg=dg[keep])
print("HCN",keep.sum(),"width",W,"up to",dg[keep][-1])
