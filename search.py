import sys,time,bisect,os,zlib
import numpy as np
from math import log,log10,floor,prod
from multiprocessing import Pool
if hasattr(sys,'set_int_max_str_digits'):sys.set_int_max_str_digits(0)
N=int(os.environ.get('HUN_PRIMES',120000))  # primes below N; 120000 covers about 52,000 digits
sv=np.ones(N,bool);sv[:2]=False
for q in range(2,int(N**.5)+1):
    if sv[q]:sv[q*q::q]=False
P=[int(p) for p in np.flatnonzero(sv)];LP=np.log(np.array(P,float));NP=len(P)
_k=np.arange(1,41);_e=(np.log1p(1/_k)[None,:]/LP[:,None]).ravel();_o=np.argsort(-_e,kind='stable')
STE=_e[_o];STI=(_o//40).astype(np.int64)
NST=int(np.searchsorted(-STE,-log(2)/log(N)))  # steps for which our primes suffice
TOL=1e-11
def expo(i):return np.bincount(STI[:i],minlength=NP)
def front(eps,a,B):
    ca=a.astype(float);up=eps*LP-np.log((ca+2)/(ca+1))
    with np.errstate(divide='ignore'):dn=np.where(a>0,-eps*LP-np.log(ca/(ca+1)),np.inf)
    amb=np.flatnonzero(np.minimum(up,dn)<=B)
    x=np.zeros(1);b=np.zeros(1);hist=[]
    for i in amb:
        c=int(a[i]);o=[(0.,0.,0)];lp=float(LP[i])
        for s in(1,-1):
            k=c+s
            while k>=0:
                v=eps*(k-c)*lp-log((k+1)/(c+1))
                if v>B:break
                o.append(((k-c)*lp,v,k-c));k+=s
        xs=np.concatenate([x+y for y,_,_ in o]);bs=np.concatenate([b+z for _,z,_ in o])
        par=np.tile(np.arange(len(x)),len(o));dl=np.repeat([d for _,_,d in o],len(x))
        g=np.flatnonzero(bs<=B);g=g[np.lexsort((bs[g],xs[g]))]
        d=eps*xs[g]-bs[g];m=np.maximum.accumulate(d);keep=np.ones(len(g),bool);keep[1:]=d[1:]>m[:-1]+TOL
        g=g[keep];x=xs[g];b=bs[g];hist.append((int(i),par[g],dl[g]))
    return x,b,hist
def step(t):
    i,B=t;eps=float(STE[i]);a=expo(i);top=float(LP[STI[i]])
    while 1:
        x,b,hist=front(eps,a,B+1e-9);w=np.flatnonzero((x>=-TOL)&(x<=top+TOL))
        need=float(np.max(b[w[:-1]]+eps*np.diff(x[w])))
        if need<=B+1e-9:break
        B=need
    out=[]
    for j in w[1:]:
        ch=[];j=int(j)
        for p,par,dl in reversed(hist):
            if dl[j]:ch.append((p,int(dl[j])))
            j=int(par[j])
        out.append(ch)
    return need,out
def main(minutes,outdir,workers):
    t0=time.time();os.makedirs(outdir,exist_ok=True);KEEP=6000;BATCH=40
    ref=[int(l.split()[1]) for l in open(os.path.join(os.path.dirname(os.path.abspath(__file__)),'reference','b002182.txt')) if l.strip()]
    S=1;i=0;H=[1];W=60;E=np.zeros((1,W),np.int8);V=np.zeros(W,np.int8);dropped=0;nh=1;guess=.7
    arch=[];nback=0;rec=1;X=2;stats={1:[1,0,0,1]};nr=1;nu=1;last=0
    out=open(os.path.join(outdir,'hnn.txt'),'w');out.write("1 0.000000 1 0 1 \n")
    def restore(low):
        # bring back every archived HCN with an exponent above `low`
        nonlocal arch,H,E,V,dropped,nback
        hb=[];eb=[];rest=[]
        for h,z,w,v in arch:
            if (low[:w]>=v).all():rest.append((h,z,w,v));continue
            m=np.frombuffer(zlib.decompress(z),np.int8).reshape(len(h),w);bad=(m>low[:w]).any(1)
            hb+=[h[u] for u in np.flatnonzero(bad)];eb.append(np.pad(m[bad],((0,0),(0,W-w))));ok=np.flatnonzero(~bad)
            if len(ok):rest.append(([h[u] for u in ok],zlib.compress(m[ok].tobytes(),1),w,m[ok].max(0)))
        arch=rest;eb.append(E);H=hb+H;E=np.vstack(eb);order=sorted(range(len(H)),key=H.__getitem__)
        H=[H[u] for u in order];E=E[order];dropped-=len(hb);nback+=len(hb);V=np.zeros(W,np.int8)
        for b in arch:V[:b[2]]=np.maximum(V[:b[2]],b[3])
        assert (low>=V).all()
    with Pool(workers) as pool:
        while i<NST-BATCH and time.time()-t0<minutes*60:
            c0=time.time();res=pool.map(step,[(j,guess) for j in range(i,i+BATCH)],chunksize=1)
            c1=time.time();guess=min(.7,1.15*max(r[0] for r in res))
            nw=int(STI[:i+BATCH].max())+60
            if nw>W:
                E=np.pad(E,((0,0),(0,nw-W)));V=np.pad(V,(0,nw-W));W=nw
            rows=[]
            for j,(_,L) in zip(range(i,i+BATCH),res):
                a=expo(j)[:W].astype(np.int8)
                for ch in L:
                    n=S;D=1;r=a.copy()
                    for p,dl in ch:
                        r[p]+=dl
                        if dl>0:n*=P[p]**dl
                        else:D*=P[p]**-dl
                    n,z=divmod(n,D);assert z==0 and n>H[-1]
                    if nh<len(ref):assert n==ref[nh],"HCN differ from OEIS"
                    H.append(n);nh+=1;rows.append(r)
                S*=P[STI[j]];assert H[-1]==S
            i+=BATCH;new=np.array(rows,np.int8)
            E=np.vstack([E,new]);nodes=0;td=0;miss0=0;c2=time.time();redo=True
            while redo:
              redo=False;mn=E.min(0);mx=E.max(0);act=[int(c) for c in np.flatnonzero(mn<mx)]
              con=mn==mx;
              if (mn[con]<V[con]).any():restore(np.where(con,mn,127).astype(np.int8));redo=True;continue
              cbase=prod(P[c]**int(mn[c]) for c in np.flatnonzero(con&(mn>0)))
              G={c:[int.from_bytes(np.packbits(E[:,c]>e,bitorder='little').tobytes(),'little') for e in range(int(mn[c]),int(mx[c]))]+[0] for c in act}
              lg=E[:,:]@np.log10(np.array(P[:W],float))
              
              while 2*X<=H[-1]:
                  Q=bisect.bisect_right(H,X);full=(1<<Q)-1;miss0=Q+dropped-rec;D=miss0;assert Q>D
                  base=cbase;var=[];be={}
                  for c in act:
                      o=[]
                      for k,m in enumerate(G[c]):
                          m&=full
                          if m.bit_count()<=D:
                              o.append((k+int(mn[c]),m))
                              if m==0:break
                      be[c]=o[0][0];base*=P[c]**o[0][0]
                      if len(o)>1:var.append((c,o))
                  if any(be[c]<V[c] for c in act):
                      low=np.full(W,127,np.int8)
                      for c in act:low[c]=be[c]
                      restore(low);redo=True;break
                  var.sort(key=lambda v:-v[1][0][1].bit_count())
                  lo=-(-X//base);hi=-(-2*X//base);found=[]
                  def go(k,f,ms,ch):
                      nonlocal nodes
                      nodes+=1
                      if k==len(var):
                          if f>=lo:found.append((f,ms.bit_count(),ch))
                          return
                      c,o=var[k];p=P[c]
                      for e,m in o:
                          if f>=hi:break
                          u=ms|m
                          if u.bit_count()<=D:go(k+1,f,u,ch+((c,e),) if e>be[c] else ch)
                          f*=p
                  y=time.time()
                  if hi>1:go(0,1,0,())
                  td+=time.time()-y
                  j0=bisect.bisect_left(H,X);j1=bisect.bisect_left(H,2*X);ev={};win=H[j0:j1]
                  lv=[(c,int(mn[c]),G[c]) for c in act if G[c][0]&full]
                  for j in range(j0,j1):
                      ms=0;x=E[j]
                      for c,a,g in lv:ms|=g[int(x[c])-a]
                      q=Q+dropped-(ms&full).bit_count()+(H[j]>X);exact=(x>=V).all()
                      if q>rec and not exact:restore(np.minimum(x,E[j0:j1].min(0)));redo=True;break
                      ev[H[j]]=(q,j,None,exact)
                  if redo:break
                  for f,ms,ch in found:
                      n=base*f
                      if n not in ev:ev[n]=(Q+dropped-ms,-1,ch,True)
                  for n in sorted(ev):
                      q,j,ch,exact=ev[n];isr=q>rec
                      if isr:rec=q
                      if not isr and j<0:continue
                      if j>=0:l10=float(lg[j]);v=E[j]
                      else:
                          v=np.where(con,mn,0).astype(int)
                          for c in act:v[c]=be[c]
                          for c,e in ch:v[c]=e
                          l10=float(v@np.log10(np.array(P[:W],float)))
                      dg=len(str(n)) if l10<300 else floor(l10)+1;last=dg
                      allh=dropped+(j+1 if j>=0 else j0+bisect.bisect_right(win,n))
                      if isr:
                          assert (np.diff(v.astype(int))<=0).all()
                          sh=','.join(str(int((v>=k).sum())) for k in range(1,int(v[0])+1))
                          out.write(f"{dg} {l10:.6f} {q} {allh-q} {int(j>=0)} {sh}\n");nr+=1;nu+=j>=0
                      if j>=0:
                          s=stats.setdefault(dg,[0,10**9,10**9,1]);s[0]+=1
                          if rec-q<s[1]:s[1]=rec-q;s[3]=int(exact)
                          s[2]=min(s[2],allh-q)
                  X*=2
            out.flush()
            with open(os.path.join(outdir,'digits.csv'),'w') as g:
                g.write("digits,hcn,closest_to_record,fewest_missed,exact\n")
                for k in sorted(stats):g.write(f"{k},{stats[k][0]},{stats[k][1]},{stats[k][2]},{stats[k][3]}\n")
            if len(H)>KEEP+1000:
                k=len(H)-KEEP;lowb=mn.copy();sl=2*miss0+200
                for c in act:lowb[c]=next(e+int(mn[c]) for e,m in enumerate(G[c]) if m.bit_count()<=sl)
                safe=(E[:k]<=lowb).all(1);go_=np.flatnonzero(safe)
                for u in range(0,len(go_),2500):
                    w=go_[u:u+2500];m=E[w];arch.append(([H[t] for t in w],zlib.compress(m.tobytes(),1),W,m.max(0)))
                if len(go_):
                    V=np.maximum(V,E[go_].max(0));kp=np.concatenate([np.flatnonzero(~safe),np.arange(k,len(H))])
                    H=[H[t] for t in kp];E=E[kp];dropped+=len(go_)
            print(f"{(time.time()-t0)/60:.1f} min | digits {last} | HCN {nh} | HNN {nr} | HUN {nu} | held {len(H)} restored {nback} | sec: list {c1-c0:.1f} prep {c2-c1:.1f} search {td:.1f} rest {time.time()-c2-td:.1f} | nodes {nodes} missed {miss0} benefit {guess:.3f}",flush=True)
    print("finished")
if __name__=='__main__':main(float(sys.argv[1]),sys.argv[2],int(sys.argv[3]) if len(sys.argv)>3 else 10)
