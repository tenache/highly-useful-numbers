# omega_bound6's bounds with the multi-prime swap test: remove the t largest primes
# (all above T_2, so exponent 1) and put in 2^s with prod_{j=1..t}(2(Omega-j)+1) < 2^s < Q.
import math,sys
src=open('omega_bound6.py',encoding='utf8').read()
exec(src[:src.index("if __name__=='__main__':")])
def bounds7(q):
    qq=nx[q]
    rs=[range(amin(p,q),amax(p,qq)+1) for p in SM]
    combos=[c for c in itertools.product(*rs) if all(c[i]>=c[i+1] for i in range(len(c)-1))
            and pair_ok(c) and upper_ok(c,qq) and lower_ok(c,q)]
    big=[p for p in pr if p<=q and p not in SM]
    om_best=0;lg_best=0.0;T2max=0
    amx=max(amax(SM[-1]+1,qq),1)
    for c in combos:
        Ts={a:T(a,c) for a in range(2,amx+1)}
        T2max=max(T2max,Ts[2])
        om=sum(c);lg=sum(e*math.log10(p) for e,p in zip(c,SM))
        for p in big:
            b=1
            for a in range(2,amax(p,qq)+1):
                if p<=Ts[a]:b=a
            om+=b;lg+=b*math.log10(p)
        om_best=max(om_best,om);lg_best=max(lg_best,lg)
    return om_best,lg_best,T2max
def passes_multi(q,om,T2):
    top=[p for p in pr if T2<p<=q and p not in SM][::-1]
    Q=1;bound=1
    for t,p in enumerate(top,1):
        Q*=p;bound*=2*(om-t)+1
        if bound<=0:break
        s=bound.bit_length()
        if 2**s<Q:return True
    return False
lo,hi=int(sys.argv[1]),int(sys.argv[2])
fails=[];lgs={}
for q in pr:
    if q<lo or q>hi:continue
    om,lg,T2=bounds7(q);lgs[q]=lg
    if not passes_multi(q,om,T2):fails.append(q)
print('range of q:',lo,'to',hi,'| fails:',fails[-6:],'| largest fail:',max(fails) if fails else None)
if fails:
    q0=max(fails);print('max digits for q <=',q0,':',math.floor(max(v for k,v in lgs.items() if k<=q0))+1)
