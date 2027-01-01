"""Reproduce the two public examples with exact integer operations."""
from pathlib import Path
import math,json,importlib.util
from collections import Counter
from itertools import combinations
here=Path(__file__).resolve().parent
if not __debug__: raise RuntimeError('Assertions required')
spec=importlib.util.spec_from_file_location('generate',here.parent/'generate.py')
gen=importlib.util.module_from_spec(spec)
spec.loader.exec_module(gen)
H=[int(t.split()[-1]) for t in (here.parent/'double_records.tsv').read_text().splitlines()[1:]]
assert len(H)==107
N=H[-1]
assert len(str(N))==961 and N.bit_length()==3191
def factors(n):
    k=[]
    for p in gen.pr:
        if n==1: break
        a=0
        while n%p==0:
            a+=1
            n//=p
        assert a>0
        k.append((p,a))
    assert n==1 and all(a>=b for (_,a),(_,b) in zip(k,k[1:]))
    return k
def records(limit):
    R=[1]
    for p in gen.pr:
        R.append(R[-1]*p)
        if R[-1]>limit: break
    return sorted([1]+[R[r]*f for f,(a,b) in gen.generate(limit+1,verbose=False).items() for r in range(a,b+1)])
D=records(N)
assert len(D)==25342 and D[-1]==N
A=[d for d in D if d<N and N%d==0]
assert len(A)==25208
fac=factors(N)
assert len(fac)==322
corners=[(p,a) for j,(p,a) in enumerate(fac) if j==len(fac)-1 or a>fac[j+1][1]]
assert len(corners)==8
# For an HCN divisor it suffices to attain the final prime of each equal-exponent run.
def analyse(num,divisors):
    f=factors(num)
    ends=[(p,a) for j,(p,a) in enumerate(f) if j==len(f)-1 or a>f[j+1][1]]
    masks=[sum((1<<j) for j,(p,a) in enumerate(ends) if d%(p**a)==0) for d in divisors]
    full=(1<<len(ends))-1
    assert full not in masks
    classes=Counter(masks)
    hits=[sum(n for code,n in classes.items() if code>>j&1) for j in range(len(ends))]
    pairs=sum(count*classes[other] for code,count in classes.items() for other in classes if code<other and code|other==full)
    p,a=ends[hits.index(min(hits))]
    survivors=[d for d in divisors if d%(p**a)]
    best=math.lcm(*survivors)
    return masks,hits,pairs,best
masks,hits,pairs,best=analyse(N,A)
assert hits==[66,2651,10452,7524,6741,3188,915,88] and best==N//2
assert pairs==9978 and math.lcm(*A)==N
# Independent count. Any pair must have a member divisible by 2137.
# lcm(a,b)=N iff gcd(N/a,N/b)=1.
q=[N//a for a in A]
last=[i for i,a in enumerate(A) if a%2137==0]
assert len(last)==88
last_set=set(last)
direct=sum(1 for i in last for j,b in enumerate(q)
           if (j not in last_set or i<j) and math.gcd(q[i],b)==1)
assert direct==pairs
assert N//2 in A and N//3 in A and N//2137 in A
assert math.lcm(N//2,N//3)==N
print('Prime power endpoints and counts',list(zip(corners,hits)))
print('Proper HCN divisors',len(A),'classes',len(set(masks)),'pairs',pairs,'of',math.comb(len(A),2))
def success(k):
    # Inclusion-exclusion over missing endpoints.
    total=math.comb(len(A),k)
    ways=0
    for s in range(1<<len(corners)):
        n=sum(t for b,t in freq.items() if not b&s)
        ways+=(-1)**s.bit_count()*math.comb(n,k)
    return ways,total
freq=Counter(masks)
assert success(2)[0]==pairs
assert min(hits)==66 and hits.count(66)==1
for k in range(1,1000):
    a,b=success(k)
    if 2*a>=b: break
assert 2*success(k-1)[0]<success(k-1)[1] and 2*a>=b
print('First majority',k,*(round(success(j)[0]/success(j)[1],7) for j in [k-1,k]))
assert next(i for i in range(1,2142) if N%i)==2141
assert N%705600000==0 and N%10**9!=0
assert all(N%i==0 for i in H)
assert len(str(math.lcm(*range(1,2141))))==930
print('flick-compatible HUN', [i for i,n in enumerate(H,1) if n%705600000==0])
assert [i for i,n in enumerate(H,1) if n%705600000==0]==list(range(71,108))
assert math.lcm(44100,48000)==7056000
assert N%2137==0 and H[-2]==N//2137
stats=[]
for i,h in enumerate(H[1:],2):
    divs=[a for a in A if a<h and h%a==0]
    codes,totals,n_pairs,_=analyse(h,divs)
    assert (math.lcm(*divs)==h)==(min(totals)>0)
    stats.append([i,len(divs),min(totals),n_pairs])
print('reconstructible',sum(a>0 for _,_,a,b in stats),'via pairs',sum(b>0 for _,_,a,b in stats))
print('exceptions',[i for i,n,a,b in stats if a>0 and b==0], 'most robust',sorted(stats,key=lambda t:-t[2])[:6])
assert sum(a>0 for _,_,a,b in stats)==sum(b>0 for _,_,a,b in stats)==99
assert k==402 and len(freq)==78
for h in (24,120,240,360,720,5040,10080):
    small=[d for d in A if h%d==0 and d<h]
    print(h,len(small),analyse(h,small)[1:])
result=dict(n=str(N),ends=corners,hits=hits,pairs=pairs,majority=k,classes=sorted(freq.items()),stats=stats,
            tau=str(math.prod(a+1 for _,a in fac)),scores=[[j,round(100*success(j)[0]/success(j)[1],6)] for j in [2,10,50,100,k-1,k,500,1000,2000]])
(here/'rebuild.json').write_text(json.dumps(result,indent=2))
