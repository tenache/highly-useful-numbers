"""Whole-stalk certificates from the HCN list, without the h scores.

Run python -I blocks.py (NumPy). By default read next_hun/night7/stalks.npz
or that same entry of Para-Thomas-2027.zip. Only the original family list
and row order are used. The order and completeness of the HCN table remain
external assumptions. This is not a Lean proof of the enumeration.
"""
from pathlib import Path
from itertools import combinations
from collections import Counter
import math, json, zipfile, io
import numpy as np

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
if not __debug__:
    raise RuntimeError("Run without -O so the certificate checks are enabled.")
def read_data():
    rel = "next_hun/night7/stalks.npz"
    src = ROOT / rel
    if not src.is_file():
        with zipfile.ZipFile(ROOT / "Para-Thomas-2027.zip") as z:
            src = io.BytesIO(z.read(rel))
    with np.load(src,allow_pickle=False) as data:
        return data["runs"].T, data["profiles"], data["inv"].astype(np.int32)
(lo,hi,count,first),V,ids = read_data()
assert np.all(hi-lo+1 == count)
assert np.array_equal(np.bincount(ids),count) and np.array_equal(ids[first],np.arange(len(V)))
assert np.unique(V,axis=0).shape == V.shape
assert np.all(V[:,1:]<=V[:,:-1]) and np.all(lo>=V[:,0])
def sieve(bound):
    ok = np.ones(bound+1,dtype=bool)
    ok[:2]=False
    for p in range(2,math.isqrt(bound)+1):
        if ok[p]:
            ok[p*p::p]=False
    return np.flatnonzero(ok).tolist()
pr = sieve(300000)
assert len(pr)>hi.max()

# Within each family the supplied order is also the prime-step order.
# Reconstruct r at a row by counting that family's earlier appearances.
def value_at(i):
    f = ids[i]
    r = int(lo[f])+np.count_nonzero(ids[:i]==f)
    return math.prod(pr[:r]) * math.prod(math.prod(pr[:t]) for t in V[f])
def cut(power):
    threshold=10**power
    a,b=0,len(ids)
    while a<b:
        mid=(a+b)//2
        if value_at(mid)<threshold: a=mid+1
        else: b=mid
    assert 0<a<len(ids) and value_at(a-1)<threshold<=value_at(a)
    return a
start,stop = cut(961),cut(96000)
A = lo + np.bincount(ids[:start],minlength=len(lo))
B = hi - np.bincount(ids[stop:],minlength=len(lo))
targets = np.flatnonzero(A<=B)
assert sum(int(B[f]-A[f]+1) for f in targets)==stop-start
def bits(b):
    return int.from_bytes(np.packbits(b,bitorder="little").tobytes(),"little")
def unpack(n):
    v=np.frombuffer(n.to_bytes((len(lo)+7)//8,"little"),dtype=np.uint8)
    return np.unpackbits(v,bitorder="little",count=len(lo)).view(bool)
def members(n):
    while n:
        x=n&-n
        yield x.bit_length()-1
        n-=x
ALL=(1<<len(lo))-1
caps=[[bits(col<=i) for i in range(int(col.max())+2)] for col in V.T]

def test(f,a,b):
    # For all targets on this stalk at steps a..b, hold the graft fixed.
    v=V[f].astype(int).tolist()
    assert a>v[0]+1
    base=[c[t] for c,t in zip(caps,v)]
    prefix=[ALL]
    for mask in base:
        prefix.append(prefix[-1]&mask)
    covered=unpack(prefix[-1])
    fit=covered & (lo<=b) & (hi>=a)
    # Loss ceiling = maximum overlap of fitting stalks over this interval.
    x=np.maximum(lo[fit],a)-a
    y=np.minimum(hi[fit],b)-a+1
    loss=int(np.cumsum(np.bincount(x,minlength=b-a+2)-
                       np.bincount(y,minlength=b-a+2)).max())
    assert loss>0
    old=bits(lo<a)
    def age(w):
        return min(a-1,int(hi[w]))-int(lo[w])+1
    def choose(mask):
        # Ordered greedily for a short certificate. All counts are integers.
        chosen=[]
        gain=0
        for w in sorted(members(mask),key=age,reverse=True):
            gain+=age(w)
            chosen.append(w)
            if gain>=loss:
                return chosen,gain
        return [],0
    best=None
    def consider(js,mask):
        nonlocal best
        if not mask: return
        ws,gain=choose(mask)
        if ws and (best is None or len(ws)<len(best[1])):
            best=(js,ws,gain)
    suffix=old
    for j in reversed(range(len(v))):
        mask=prefix[j]&suffix&caps[j][v[j]+1]&~base[j]
        consider([j],mask)
        if best and len(best[1])==1:
            break
        suffix &= base[j]
    if not best:
        js0=[j for j,t in enumerate(v) if t<(a-1 if j==0 else v[j-1])]
        for k in range(2,len(js0)+1):
            for js in combinations(js0,k):
                if math.prod(pr[v[j]] for j in js)>=pr[a-1]:
                    continue
                mask=old&~prefix[-1]
                for j,t in enumerate(v):
                    mask&=caps[j][t+(j in js)]
                consider(js,mask)
            if best: break
    if not best: return None
    js,ws,gain=best
    graft=math.prod(pr[v[j]] for j in js)
    # Verify a common winning set, independent of the target step.
    m=V[f].copy()
    m[list(js)]+=1
    assert m[0]<=a-1 and np.all(m[:-1]>=m[1:]) and 0<graft<pr[a-1]
    assert len(set(ws))==len(ws) and np.all(V[ws]<=m)
    assert np.all((V[ws]>V[f]).any(axis=1)) and np.all(lo[ws]<a)
    assert gain==sum(age(w) for w in ws) and gain>=loss
    return [f,a,b,graft,loss,gain,ws]

def solve(f,a,b,rows,failed):
    result=test(f,a,b)
    if result:
        rows.append(result)
    elif a==b:
        failed.append((f,a))
    else:
        mid=(a+b)//2
        solve(f,a,mid,rows,failed)
        solve(f,mid+1,b,rows,failed)

if __name__=="__main__":
    print("Source rows [start,stop), HCN, stalks",start,stop,stop-start,len(targets),flush=True)
    rows=[]
    failed=[]
    for f in targets:
        solve(int(f),int(A[f]),int(B[f]),rows,failed)
    print("Blocks",len(rows),"unresolved",len(failed),failed[:10])
    print("Winning stalks",sorted(Counter(len(x[-1]) for x in rows).items()))
    print("Longest certificate span",max(rows,key=lambda x:x[2]-x[1])[:6])
    print("Last multi-stalk witness by tip",max((x for x in rows if len(x[-1])>1),key=lambda x:x[2]))
    print("Splits",Counter(Counter(r[0] for r in rows).values()))
    assert sum(r[2]-r[1]+1 for r in rows)+len(failed)==stop-start
    if not failed:
        output="".join(json.dumps(x,separators=(',',':'))+'\n' for x in rows)
        dest=HERE/"blocks.jsonl"
        if dest.exists():
            assert dest.read_text(encoding="utf-8")==output
            print("All saved blocks reproduced.")
        else:
            dest.write_text(output,encoding="utf-8")
