# "Level swap": write n by levels c_k = number of primes with exponent >= k.
# Drop the largest prime P (c_1 - 1) and raise any set of levels k>=2 by one
# (multiply by the prime p_{c_k+1}), as long as the result stays below n.
# n is ruled out as an HNN if some such m has h(m) >= h(n).
import numpy as np,itertools,sys
sys.path.insert(0,'.');import search as S
src=open('study/swap_test.py').read();exec(src[:src.index("HUN=set")])
LOGP=np.log(np.array(S.P[:M.shape[1]+5],float))
def level_best(j):
    n=M[j];c=conj(n);c=c[c>0];K=len(c);P=c[0]-1;hn=h(n)
    cost=[LOGP[c[k]] for k in range(1,K)]+[LOGP[0]]   # raise level k (k=2..K), or open a new top level with a 2
    opts=list(range(len(cost)));budget=LOGP[P];best=(-10**9,None)
    cand=[o for o in opts if cost[o]<budget]
    for r in range(1,4):
        for sset in itertools.combinations(cand,r):
            if sum(cost[o] for o in sset)>=budget:continue
            v=n.copy();v[P]-=1
            for o in sset:v[c[o+1] if o<K-1 else 0]+=1
            g=h(v)-hn
            if g>best[0]:best=(g,sset)
    return hn,best
if __name__=='__main__':
    lo,hi=map(float,sys.argv[1:3]);js=np.flatnonzero((dg>lo)&(dg<hi))
    if len(sys.argv)>3:js=js[::int(sys.argv[3])]
    out=[(round(dg[j],1),)+level_best(j) for j in js]
    bad=[o for o in out if o[2][0]<0]
    print(f"{lo}-{hi}: tested {len(out)}, not ruled out {len(bad)}");print(bad[:30])
    print("smallest gains:",sorted(out,key=lambda o:o[2][0])[:5])
