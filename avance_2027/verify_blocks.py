"""Integer-only independent verifier of blocks.jsonl, Python 3 + NumPy.

No imports from the search. No h scores or precomputed digit counts.
Checks sortedness and strict increase of divisor counts, which are necessary,
not sufficient, for a correct HCN list. The HCN enumeration remains an input.
"""
from pathlib import Path
from math import isqrt, prod
import io, json, zipfile
import numpy as np

if not __debug__:
    raise RuntimeError("Run with assertions enabled.")
HERE=Path(__file__).resolve().parent
ROOT=HERE.parent
rel="next_hun/night7/stalks.npz"
path=ROOT/rel
if not path.exists():
    with zipfile.ZipFile(ROOT/"Para-Thomas-2027.zip") as z:
        path=io.BytesIO(z.read(rel))
with np.load(path,allow_pickle=False) as data:
    profiles=data["profiles"].astype(np.int32)
    runs=data["runs"].tolist()
    ids=data["inv"].tolist()
assert len(profiles)==len(runs)==len(set(map(tuple,profiles)))
lo,hi,num,first=np.array(runs,dtype=np.int64).T
assert np.all(lo>=1) and np.all(lo<=hi) and np.all(hi-lo+1==num)
assert np.all(profiles>=0) and np.all(profiles[:,:-1]>=profiles[:,1:])
assert np.all(profiles[:,0]<=lo)
pr=[]
max_tip=int(hi.max())
for n in range(2,300000):
    for p in pr:
        if p>isqrt(n): break
        if n%p==0: break
    if not pr or p>isqrt(n):
        pr.append(n)
    if len(pr)==max_tip: break
# Check all adjacent pairs using the small repeated parts and cancelling
# their common primorial. No conversion to a logarithm or float.
repeat=[]
label=[]
M=int(profiles[:,0].max())
pref=[1]
for p in pr[:M]:
    pref.append(pref[-1]*p)
for row in profiles.tolist():
    repeat.append(prod(pref[t] for t in row))
    # tau(R_r F) = label * 2^(r-M), even when r < M.
    label.append((1<<(M-row[0]))*prod((k+2)**(t-s) for k,(t,s) in
                 enumerate(zip(row,row[1:]+[0]),1)))
assert len(set(repeat))==len(runs)
assert len(pr)>=hi.max()
cert=[json.loads(line) for line in (HERE/"blocks.jsonl").read_text().splitlines()]
assert len(cert)==len(set(row[0] for row in cert))
start=[None]*len(runs)
end=[None]*len(runs)
for f,a,b,*rest in cert:
    assert 0<=f<len(runs) and lo[f]<=a<=b<=hi[f]
    start[f],end[f]=a,b

def order():
    after=lo.tolist()
    prevR=0
    prevF=prevL=1
    prevStatus=-1
    changes=[]
    totals=[0,0,0]
    prev=(0,1)
    for i,f in enumerate(ids):
        r=after[f]
        after[f]+=1
        if r==runs[f][0]: assert i==runs[f][3]
        F,L=repeat[f],label[f]
        if prevR<=r:
            assert prevF<F*prod(pr[prevR:r]) and prevL<(L<<(r-prevR)),i
        else:
            assert prevF*prod(pr[r:prevR])<F and (prevL<<(prevR-r))<L,i
        prevF,prevL,prevR=F,L,r
        if start[f] is None:
            # A family omitted by the certificates must be wholly outside.
            # Only the very first or last rows can be adjacent to a cut.
            status=0 if prevStatus<=0 else 2
        else:
            status=0 if r<start[f] else 2 if r>end[f] else 1
        if status!=prevStatus:
            assert status==prevStatus+1
            if status>0:
                cut=10**(961 if status==1 else 96000)
                assert prod(pr[:prev[0]])*prev[1]<cut<=prod(pr[:r])*F
            changes.append(i)
        prev=(r,F)
        totals[status]+=1
        prevStatus=status
    assert after==(hi+1).tolist() and prevStatus==2
    assert totals[1]==sum(b-a+1 for _,a,b,*_ in cert)
    print("Exact n and tau order:",len(ids),"rows; interval changes:",changes,flush=True)
    return totals[1]

def verify():
    by_start=np.argsort(lo)
    births=lo[by_start]
    # Check losses directly on overlapping runs, independent of cap bitsets.
    # Check gains by integer divisibility of repeated parts, no level masks.
    total=0
    single=0
    for f,a,b,graft,loss,gain,winners in cert:
        assert 0<graft<pr[a-1] and profiles[f,0]<a
        ongoing=by_start[:int(births.searchsorted(b,side="right"))]
        overlap=ongoing[hi[ongoing]>=a]
        fitting=overlap[np.all(profiles[overlap]<=profiles[f],axis=1)]
        begins=np.sort(lo[fitting])
        ends=np.sort(hi[fitting])
        # Only births can increase the active count.
        at=np.unique(np.maximum(begins,a))
        active=begins.searchsorted(at,side="right")-ends.searchsorted(at,side="left")
        assert int(active.max())==loss,(f,loss)
        assert len(winners)==len(set(winners)) and len(winners)>0
        count=0
        for w in winners:
            assert 0<=w<len(runs) and lo[w]<a
            assert repeat[f]%repeat[w]!=0
            assert (repeat[f]*graft)%repeat[w]==0
            count+=min(a,runs[w][1]+1)-runs[w][0]
        assert count==gain and gain>=loss
        if len(winners)==1: single+=b-a+1
        total+=b-a+1
    print("Verified",len(cert),"whole stalks,",total,"targets,",single,"targets with a single winning stalk.")
    return total

if __name__=="__main__":
    assert order()==verify()
