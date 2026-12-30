# Probe one size D (digits): how close do the HCN there come to being highly useful?
#
#   python next_hun/probe.py D [--zone 0.002] [--full 0.05] [--back 0.6] [--stride 25] [--workers 20] [--out next_hun/results]
#
# Lists every HCN in the zone D(1 +- zone) and in the stretch D(1-full) .. D(1+zone) (exact part),
# and one superior-HCN step in `stride` from D(1-back) to D(1-full) (sampled part, each row weighted by stride).
# Pass 1, every HCN in the zone and in an equal stretch before it: estimated misses, h_est = rows up to n - misses.
# Local records: h_est above every earlier h_est (starting from the stretch before the zone).
# Pass 2, records and HCN within 2 sampling errors of the running record: the level swap
#   (drop the largest prime, raise up to 4 levels). gain >= 0 rules the HCN out.
#   gain_exact uses only the exact part. E only grows as more rows are counted, so gain_exact >= 0 is a
#   certain rule-out when `certain` is true (no HCN using the largest prime in the sampled part or at the
#   oldest edge of the exact part).
import os,sys,time,json,argparse,itertools
import numpy as np
from collections import Counter,defaultdict
from multiprocessing import Pool
os.environ.setdefault('HUN_PRIMES','3000000')
sys.dont_write_bytecode=True;HERE='C:/nat/highly-useful-numbers/next_hun';ROOT='C:/nat/highly-useful-numbers';sys.path.insert(0,ROOT);sys.path.insert(0,HERE)
import search as S
KM=48;LP=np.array(S.LP);L10=LP/np.log(10)
CUM=np.cumsum(L10[S.STI[:S.NST]])
def levels(a):return np.array([(a>=k).sum() for k in range(1,KM+1)],np.int32)
def build(args):
    i,guess=args;need,ch=S.step((i,guess));a=S.expo(i);c0=levels(a);base=float(a@L10[:len(a)]);out=[]
    for chg in ch:
        c=c0.copy();x=base
        for p,d in chg:
            e=int(a[p])
            if d>0:c[e:e+d]+=1
            else:c[e+d:e]-=1
            x+=d*L10[p]
        out.append((x,c))
    return i,need,out
G={}
def init(C,X,W,EXA,STEP,edge):G.update(C=C,X=X,W=W,EXA=EXA,STEP=STEP,edge=edge)
def var_by_step(mask):
    """Sampling variance of a weighted count: whole steps are sampled, so sum r(r-1)*hits_in_step^2 over sampled steps."""
    W,EXA,STEP=G['W'],G['EXA'],G['STEP'];m=mask&~EXA[:len(mask)]
    if not m.any():return 0.
    st,cnt=np.unique(STEP[:len(mask)][m],return_counts=True);r=W[:len(mask)][m][0]
    return float((r*(r-1)*cnt.astype(float)**2).sum())
def pass1(j):
    C,W=G['C'],G['W'];c=C[j];rows=C[:j];d=rows-c
    nd=~(d<=0).all(1)
    K=int((c>0).sum())
    over={k:float((W[:j]*(d[:,k-1]>0)).sum()) for k in range(1,min(K+1,KM)+1)}   # smaller HCN holding q_k^k (overlapping)
    first=np.argmax(d>0,1);part=Counter()
    for k,ww in zip(first[nd],W[:j][nd]):part[int(k)+1]+=float(ww)
    return dict(j=j,digits=float(G['X'][j]),misses=float((W[:j]*nd).sum()),misses_sd=var_by_step(nd)**.5,
                ahead_at_level=over,first_level_ahead=dict(part))
def pass2(j):
    C,W,EXA,STEP=G['C'],G['W'],G['EXA'],G['STEP'];c=C[j];rows=C[:j];w=W[:j];ex=EXA[:j];d=rows-c
    ok=(d<=1).all(1)&(d[:,0]<=0)
    usesP=ok&(rows[:,0]==c[0])&(d[:,1:]<=0).all(1)
    L_exact=int((usesP&ex).sum())+1;L_est=float((w*usesP).sum())+1               # +1: n itself
    P_in_sample=bool((usesP&~ex).any());P_at_edge=bool((usesP[:G['edge']]&ex[:G['edge']]).any()) if G['edge']<=j else False
    bits=((d[:,1:]==1)&ok[:,None])@(1<<np.arange(KM-1,dtype=np.int64))
    sel=ok&(rows[:,0]<c[0])&(bits>0)
    cnt_e=Counter(bits[sel&ex].tolist());cnt_s=Counter()
    for b,ww in zip(bits[sel&~ex].tolist(),w[sel&~ex]):cnt_s[b]+=float(ww)
    out=dict(j=j,L=L_exact,L_est=L_est,P_in_sample=P_in_sample,P_at_edge=P_at_edge,shape=[int(v) for v in c[c>0]])
    if c[1]>=c[0]:return out|dict(gain_est=None,gain_exact=None)
    budget=LP[c[0]-1];K=int((c>0).sum());cost={k:LP[c[k-1]] for k in range(2,min(K+1,KM)+1)}   # levels up to one above the top
    cand=sorted([k for k in cost if cost[k]<budget],key=lambda k:cost[k])[:40]
    best=None;bestx=None;bestn=None;sq=None
    small={k for k in cost if c[k-1]<=2}      # levels whose next prime in line is 2, 3 or 5
    for r in range(1,5):
        for Ss in itertools.combinations(cand,r):
            if sum(cost[k] for k in Ss)>=budget:continue
            m=sum(1<<(k-2) for k in Ss)
            ge=sum(v for b,v in cnt_e.items() if b&m==b)-L_exact
            gs=ge+sum(v for b,v in cnt_s.items() if b&m==b)-(L_est-L_exact)
            if best is None or gs>best[1]:best=(ge,gs,Ss,m)
            if bestx is None or ge>bestx[0]:bestx=(ge,Ss)
            if 2 in Ss and set(Ss)<=small|{2} and (bestn is None or ge>bestn[0]):bestn=(ge,Ss)   # narrow: square the next prime in line, plus 2, 3, 5
            if Ss==(2,):sq=ge
    singles={int(k):int(cnt_e.get(1<<(k-2),0)) for k in cost};singles_w={int(k):float(cnt_e.get(1<<(k-2),0)+cnt_s.get(1<<(k-2),0)) for k in cost}
    multi_e=int(sum(v for b,v in cnt_e.items() if b&(b-1)));nextp={int(k):int(S.P[c[k-1]]) for k in cost};Pp=int(S.P[c[0]-1])
    out=out|dict(singles=singles,singles_w=singles_w,multi_e=multi_e,nextp=nextp,Ptop=Pp)
    m=best[3];contrib=sel&((bits&m)==bits)|(usesP&~ex)
    return out|dict(gain_est=round(best[1],1),gain_sd=round(var_by_step(contrib)**.5,1),swap=list(best[2]),
                    gain_exact=int(bestx[0]),swap_exact=list(bestx[1]),certain=not(P_in_sample or P_at_edge),lost_exact=L_exact,
                    gain_exact_narrow=None if bestn is None else int(bestn[0]),swap_exact_narrow=None if bestn is None else list(bestn[1]),
                    gain_exact_sq=None if sq is None else int(sq))
def main():
    ap=argparse.ArgumentParser();ap.add_argument('D',type=float)
    ap.add_argument('--zone',type=float,default=.0015);ap.add_argument('--full',type=float,default=.05)
    ap.add_argument('--back',type=float,default=.6);ap.add_argument('--stride',type=int,default=25)
    ap.add_argument('--workers',type=int,default=20);ap.add_argument('--out',default='C:/Users/thibbard/AppData/Local/Temp/claude/s/477360607333/scratchpad/plan/agentB/probes')
    ap.add_argument('--guess',type=float,default=0);ap.add_argument('--max-pass2',type=int,default=400)
    a=ap.parse_args();D=a.D;t0=time.time();os.makedirs(a.out,exist_ok=True)
    idx=lambda x:int(np.searchsorted(CUM,x))
    i_s,i_f,i_z1=idx(D*(1-a.back)),idx(D*(1-a.full)),idx(D*(1+a.zone))+1
    off=int(np.random.default_rng(int(D)).integers(a.stride))
    full=list(range(i_f-1,i_z1));samp=list(range(i_s+off,i_f-1,a.stride))     # disjoint: no step counted twice
    import hunmap;g=a.guess or float(hunmap.B(D))*1.2
    with Pool(a.workers,maxtasksperchild=4) as p:res=p.map(build,[(i,g) for i in samp+full],chunksize=1)
    rows=[];needs=[]
    for i,need,out in res:
        needs.append(need);exact=i>=i_f-1
        for x,c in out:rows.append((x,c,1 if exact else a.stride,exact,i))
    rows.sort(key=lambda r:r[0])
    X=np.array([r[0] for r in rows]);C=np.array([r[1] for r in rows],np.int32);W=np.array([r[2] for r in rows],float)
    EXA=np.array([r[3] for r in rows]);STEP=np.array([r[4] for r in rows])
    assert C.max()<2**31-1 and (np.diff(C,axis=1)<=0).all(),"levels must be non-increasing"
    ex_idx=np.flatnonzero(EXA);edge=int(ex_idx[0]+max(1,len(ex_idx)//10)) if len(ex_idx) else 0
    t1=time.time()
    zlo,zhi=D*(1-a.zone),D*(1+a.zone);pre=D*(1-3*a.zone)                       # pre-zone: twice the zone's half-width
    js=[int(j) for j in np.flatnonzero((X>=pre)&(X<=zhi)&EXA)]
    with Pool(a.workers,initializer=init,initargs=(C,X,W,EXA,STEP,edge),maxtasksperchild=200) as p:
        R1=p.map(pass1,js,chunksize=16)
        cw=np.cumsum(W);run=-1e18;todo=[];recs=0
        for r in R1:
            h=cw[r['j']]-r['misses'];r['h_est']=float(h)
            inzone=r['digits']>=zlo
            r['record']=bool(h>run and inzone);recs+=r['record']
            r['near']=bool(inzone and h>run-2*max(r['misses_sd'],1))
            if r['near']:todo.append(r)
            run=max(run,h)
        todo=sorted(todo,key=lambda r:(not r['record'],-r['h_est']))[:a.max_pass2]
        R2={r['j']:r for r in p.map(pass2,[t['j'] for t in todo],chunksize=2)}
    out=[]
    for r in R1:
        if r['j'] in R2:r.update(R2[r['j']])
        if r['digits']>=zlo:out.append(r)
    tested=[r for r in out if r.get('gain_est') is not None]
    old=C[:max(1,len(C)//50)];zc=C[[r['j'] for r in tested[::max(1,len(tested)//20)]]] if tested else C[-1:]
    complete=float(np.mean([(old<=c).all(1).mean() for c in zc]))
    rec=[r for r in tested if r['record']]
    tag=f"{int(D)}_f{a.full}_s{a.stride}_b{a.back}_z{a.zone}"
    summ=dict(D=D,tag=tag,args=vars(a),rows=len(X),zone_hcn=len(out),records=recs,tested=len(tested),
        min_gain_est_records=min([r['gain_est'] for r in rec],default=None),
        min_gain_est_tested=min([r['gain_est'] for r in tested],default=None),
        min_gain_exact_records=min([r['gain_exact'] for r in rec],default=None),
        oldest_rows_dividing=complete,benefit_max=max(needs),sec_build=round(t1-t0),sec_total=round(time.time()-t0),
        best=sorted(tested,key=lambda r:r['gain_est'])[:5])
    with open(os.path.join(a.out,f'probe_{tag}.json'),'w') as f:json.dump(dict(summary=summ,records=tested),f)
    if 0:f.write(json.dumps({k:v for k,v in summ.items() if k!='best'}|{'best':summ['best'][:1]})+'\n')
    print(json.dumps({k:v for k,v in summ.items() if k!='best'}),flush=True)
    for r in summ['best'][:3]:print(' ',round(r['digits'],2),'record' if r['record'] else 'near','gain',r['gain_est'],'+-',r['gain_sd'],'exact part',r['gain_exact'],'certain',r['certain'],'L',r['L'],'misses',round(r['misses']),'+-',round(r['misses_sd']),r['first_level_ahead'],flush=True)
if __name__=='__main__':main()
