"""Among all HCN through the 107th HUN, look for a contrast to the pair property."""
from pathlib import Path
import numpy as np
from math import prod
from collections import Counter
import importlib.util
here=Path(__file__).resolve().parent
spec=importlib.util.spec_from_file_location('generate',here.parent/'generate.py')
gen=importlib.util.module_from_spec(spec)
spec.loader.exec_module(gen)
if not __debug__: raise RuntimeError('Assertions required')
H=[int(t.split()[-1]) for t in (here.parent/'double_records.tsv').read_text().splitlines()[1:]]
N=H[-1]
R=[1]
for p in gen.pr:
    if R[-1]>N: break
    R.append(R[-1]*p)
D=[(1,[])]
for f,(a,b) in gen.generate(N+1,verbose=False).items():
    e=[]
    for p in gen.pr:
        if f==1: break
        t=0
        while f%p==0:
            f//=p
            t+=1
        e.append(t)
    v=[sum(t>=k for t in e) for k in range(1,1+max(e,default=0))]
    F=prod(R[t] for t in v)
    for r in range(a,b+1): D.append((R[r]*F,[r]+v))
D.sort()
assert len(D)==25342 and D[-1][0]==N
w=max(len(v) for _,v in D)+1
V=np.array([v+[0]*(w-len(v)) for _,v in D],np.int16)
hits=[[int.from_bytes(np.packbits(col>=i,bitorder='little'),'little') for i in range(int(col.max())+2)] for col in V.T]
def test(t):
    x,v=D[t]
    eligible=(1<<t)-1
    for j,c in enumerate(v+[0]): eligible&=~hits[j][c+1]
    requirements=[eligible&hits[j][c] for j,c in enumerate(v) if j+1==len(v) or c>v[j+1]]
    if not all(requirements): return 0
    left=min(requirements,key=int.bit_count)
    while left:
        bit=left&-left
        left^=bit
        second=eligible
        for group in requirements:
            if not group&bit:
                second&=group
                if not second: break
        if second: return 2
    return 3
counts=Counter()
for t in range(1,len(D)):
    c=test(t)
    counts[c]+=1
    if c==3 and counts[c]<=3:
        n=D[t][0]
        print('requires at least three',t+1,n,flush=True)
        from math import lcm
        A=[d for d,_ in D[:t] if n%d==0]
        assert lcm(*A)==n
        if len(A)<1000: assert all(lcm(a,b)<n for a in A for b in A)
print('totals',counts)
assert counts==Counter({2:23223,0:2118})
