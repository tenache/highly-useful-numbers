# exact HCN generation (Pareto merge between consecutive superior HCN, with a proved bound), then exact HNN search
import sys,time,bisect
from math import log
import numpy as np
TD=int(sys.argv[1]);LIM=float(sys.argv[2]);t0=time.time()
P=[p for p in range(2,12000) if all(p%q for q in range(2,int(p**.5)+1))];LP=[log(p) for p in P]
st=sorted(((log((k+1)/k)/LP[i],i) for i in range(len(P)) for k in range(1,40)),reverse=True)
def front(eps,a,B):
    F=[(0.0,0.0,())]
    for i in range(len(P)):
        c=a[i];o=[(0.0,0.0,0)]
        for s in(1,-1):
            k=c+s
            while k>=0:
                b=eps*(k-c)*LP[i]-log((k+1)/(c+1))
                if b>B:break
                o.append(((k-c)*LP[i],b,k-c));k+=s
        if len(o)==1:
            if c==0:break
            continue
        T=[(x+y,b+z,ch+((i,dl),) if dl else ch) for x,b,ch in F for y,z,dl in o if b+z<=B]
        T.sort(key=lambda t:(t[0],t[1]));F=[];best=-1e9
        for t in T:
            d=eps*t[0]-t[1]
            if d>best+1e-11:F.append(t);best=d
    return F
a=[0]*len(P);S=1;H=[1];EX=[{}];base=[];B=.7
ST=[]
for eps,i in st:
    top=LP[i]
    while 1:
        F=[t for t in front(eps,a,B+1e-9) if -1e-11<=t[0]<=top+1e-11]
        need=max(u[1]+eps*(v[0]-u[0]) for u,v in zip(F,F[1:]))
        if need<=B+1e-9:break
        B=need
    B=min(.7,need*1.15)
    sid=len(ST);ST.append(list(a[:next(j for j in range(len(a)) if a[j]==0)+1]))
    for x,b,ch in F[1:]:
        n=S;D=1
        for j,dl in ch:
            if dl>0:n*=P[j]**dl
            else:D*=P[j]**-dl
        n//=D
        H.append(n);EX.append((sid,ch))
    a[i]+=1;S*=P[i]
    if S>10**TD or time.time()-t0>LIM:break
assert all(x<y for x,y in zip(H,H[1:]))
O=[int(l.split()[1]) for l in open('b002182.txt') if l.strip()];k=min(len(O),len(H))
print("HCN",len(H),"digits",len(str(H[-1])),"match OEIS",k,H[:k]==O[:k],"sec",round(time.time()-t0),flush=True)
npm=max(len(s) for s in ST)+40
E=np.zeros((len(H),npm),dtype=np.int8)
for r in range(1,len(H)):
    sid,ch=EX[r];s=ST[sid];E[r,:len(s)]=s
    for j,dl in ch:E[r,j]+=dl
HS=set(H);G=[]
for i in range(npm):
    c=E[:,i];G.append([int.from_bytes(np.packbits(c>e,bitorder='little').tobytes(),'little') for e in range(int(c.max()))]+[0])
R=[(1,1)];X=2;out=open('hnn_big.txt','w');out.write("1 1 1\n");mar=open('margin.txt','w');nodes=0;t1=time.time()
while 2*X<=H[-1] and time.time()-t0<LIM*2:
    M0=R[-1][1];Q=bisect.bisect_right(H,X);full=(1<<Q)-1;D=Q-M0;base=1;var=[]
    for i in range(npm):
        row=G[i]
        if row[0]&full==0:break
        o=[]
        for e,m in enumerate(row):
            m&=full
            if m.bit_count()<=D:
                o.append((e,m))
                if m==0:break
        base*=P[i]**o[0][0]
        if len(o)>1:var.append((P[i],o))
    var.sort(key=lambda v:-v[1][0][1].bit_count());found=[];top=2*X
    def go(k,n,miss):
        global nodes
        nodes+=1
        if k==len(var):
            if n>=X:
                q=Q-miss.bit_count()+(n>X and n in HS)
                if q>M0:found.append((n,q))
            return
        p,o=var[k]
        for e,m in o:
            if n>=top:break
            mm=miss|m
            if mm.bit_count()<=D:go(k+1,n,mm)
            n*=p
    if base<top:go(0,base,0)
    hc=[]
    for j in range(bisect.bisect_left(H,X),bisect.bisect_left(H,top)):
        miss=0;x=E[j]
        for i in range(npm):
            if G[i][0]&full==0:break
            if x[i]<len(G[i]):miss|=G[i][x[i]]&full
        hc.append((H[j],Q-miss.bit_count()+(H[j]>X)))
    for n,q in sorted(set(found+hc)):
        if q>R[-1][1]:R.append((n,q));out.write(f"{n} {q} {int(n in HS)}\n")
    rv=[r[0] for r in R[-60:]]
    for h,q in hc:
        z=bisect.bisect_right(rv,h)-1
        if z>=0:mar.write(f"{len(str(h))} {R[-60:][z][1]-q} {bisect.bisect_right(H,h)-q}\n")
    out.flush();X*=2
print("HNN",len(R),"HUN",sum(n in HS for n,_ in R),"digits",len(str(X)),"nodes",nodes,"sec",round(time.time()-t0))
