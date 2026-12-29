# From the fronts scan (every 3rd step, levels of every HCN listed), for each HCN and level k >= 2:
#   F_k = number of smaller listed HCN ahead of it at level k (holding more primes at exponent >= k), times the stride.
# Score = sum over k >= 2 of F_k: an upper bound on the misses at levels >= 2 (an HCN ahead on two levels counts twice).
# Validation against the exact search's dips (5,300-45,700 digits), then the quietest spots beyond 46,000.
#   python next_hun/ahead.py [fronts_all.npz] [stride]
import sys,os,numpy as np
HERE=os.path.dirname(os.path.abspath(__file__))
# arguments: pairs FILE STRIDE (several scans join; each row weighs its scan's stride)
args=sys.argv[1:] or [os.path.join(HERE,'fronts_all.npz'),'3'];parts=[(np.load(a),int(b)) for a,b in zip(args[::2],args[1::2])]
x=np.concatenate([Z['R'][:,0] for Z,_ in parts]);LV=np.vstack([Z['LV'] for Z,_ in parts]);WT=np.concatenate([np.full(len(Z['R']),b) for Z,b in parts])
N=len(x);o=np.argsort(x,kind='stable');x=x[o];LV=LV[o];WT=WT[o];st=1
F=np.zeros((N,LV.shape[1]),np.int32)
for k in range(1,LV.shape[1]):                       # column k is level k+1
    col=LV[:,k];vmax=int(col.max())
    for v in range(vmax):
        sel=col==v
        if not sel.any():continue
        cum=np.cumsum((col>v)*WT);F[sel,k]=np.concatenate([[0],cum[:-1]])[sel]
score=F[:,1:].sum(1)*st
np.savez(os.path.join(HERE,'ahead_scores.npz'),x=x,score=score,F=F[:,1:12]*st)
D=np.load(os.path.join(HERE,'closeness_dips.npz'));grid,res=D['grid'],D['res'];lx=np.log(x)
def wmin(g,h=0.0075):
    i0=np.searchsorted(lx,g-h);i1=np.searchsorted(lx,g+h);return np.array([score[a:b].min() if b>a else np.nan for a,b in zip(i0,i1)])
w=(np.exp(grid)>5300)&(np.exp(grid)<45700);m=wmin(grid[w]);y=res[w];ok=~np.isnan(m)
print(f"r(log window-min score, exact dip) on 5,300-45,700: {np.corrcoef(np.log(m[ok]+1),y[ok])[0,1]:.2f}")
q=np.quantile(m[ok],[.1,.5,.9]);print("dip by score tercile:",[round(float(y[ok][(m[ok]>=a)&(m[ok]<b)].mean()),2) for a,b in ((0,q[0]),(q[0],q[1]),(q[1],q[2]),(q[2],1e18))])
G=np.arange(np.log(46000),np.log(x.max()*0.998),0.001);mm=wmin(G,0.001)
order=np.argsort(mm);pick=[]
for i in order:
    if np.isnan(mm[i]):continue
    if all(abs(G[i]-G[j])>0.01 for j in pick):pick.append(i)
    if len(pick)==10:break
print("quietest spots beyond 46,000 (digits, window-min score):",[(round(float(np.exp(G[i]))),int(mm[i])) for i in pick])
for D0 in (48650,50700,52518):
    i=np.argmin(abs(G-np.log(D0)))
    if not np.isnan(mm[i]):print(f"  at probed {D0}: score {int(mm[i])}")
