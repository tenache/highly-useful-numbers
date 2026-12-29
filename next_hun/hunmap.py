# The map: predicted misses of the best HCN at every size, from the schedule of superior HCN.
#
#   misses(D) ~ rho(D) * B(D) * sum_k  w * softplus(-c_k / w) / log q_k     (one term per level k)
#
# q_k : the next prime that would reach exponent k;  c_k : the cost of that, in units of the benefit spread B
# w_p : width of the switch from "most HCN use it" to "none do" (fitted on 0-5,200 digits)
# rho : HCN per unit of the slope eps;  B : benefit spread of the HCN at that size
# Each term is the number of smaller HCN that already use a power the superior HCN hasn't taken yet.
import os,sys,re,csv,json
import numpy as np
os.environ.setdefault('HUN_PRIMES','3000000')
ROOT=os.path.dirname(os.path.dirname(os.path.abspath(__file__)));sys.path.insert(0,ROOT)
import search as S
LP=np.array(S.LP);L10=LP/np.log(10);STE=S.STE;STI=S.STI
CUM=np.cumsum(L10[STI[:S.NST]])                      # digits of the superior HCN after each step
def width(p_idx):                                    # fitted switch widths (benefit units)
    lp=LP[p_idx];return np.where(lp<1.8,0.19,np.where(lp<3.2,0.17,0.08))
# benefit spread B(D): exact-run log up to 45,798 digits, step timings beyond
_b=[(float(m.group(1)),float(m.group(2))/1.15) for m in re.finditer(r"digits (\d+) .*benefit ([\d.]+)",open(os.path.join(ROOT,'data','run1.log')).read())]
_b=[x for x in _b if x[0]>300]+[(50000,0.0088),(100000,0.0088),(200000,0.0067)]
_lb=np.polyfit(np.log([x[0] for x in _b]),np.log([x[1] for x in _b]),1)
def B(D):return np.exp(np.polyval(_lb,np.log(D)))
# HCN per digit: exact counts to 45,798 digits, power law beyond
_d=np.array([(int(r['digits']),int(r['hcn'])) for r in csv.DictReader(open(os.path.join(ROOT,'data','run1','digits.csv')))],float)
_m=_d[:,0]>2000;_ln=np.polyfit(np.log(_d[_m,0]),np.log(_d[_m,1]),1)
def hcn_per_digit(D):return np.exp(np.polyval(_ln,np.log(D)))
def at(D):
    """Superior-HCN state at size D digits: step index, eps, exponents."""
    i=int(np.searchsorted(CUM,D));return i,float(STE[i]),np.bincount(STI[:i],minlength=S.NP)
def rho_eps(i):
    """HCN per unit eps near step i."""
    j0,j1=max(i-200,1),min(i+200,S.NST-1);D=CUM[i]
    dDde=(CUM[j1]-CUM[j0])/(STE[j0]-STE[j1]);return hcn_per_digit(D)*dDde
def pressure(D,detail=False,a=None):
    """Predicted misses at size D: one term per level k, for the next prime q_k that would reach exponent k.
    A smaller HCN is ahead of n at level k exactly when it holds q_k^k (exponents never rise along the primes)."""
    i,eps,a0=at(D);b=B(D)
    if a is None:a=a0
    K=int(a.max())+1
    lev=np.arange(1,K+1)
    q=np.array([int((a>=k).sum()) for k in lev])        # index of the next prime at level k
    c=(eps*LP[q]-np.log1p(1/lev))/b;w=width(q)
    g=w*np.logaddexp(0,-c/w)/LP[q]
    k=rho_eps(i)*b
    if not detail:return k*g.sum()
    return k,lev,q,c,k*g

GRID=np.geomspace(20,1.25e6,6000)                       # sizes for the sums over earlier HCN
_gi=np.searchsorted(CUM,GRID);GEPS=STE[_gi];GB=B(GRID)
GDN=hcn_per_digit(GRID)*np.gradient(GRID)                 # HCN per grid cell
def level_misses(D,q,k):
    """Smaller HCN (below D) holding q^k: the one curve summed over the earlier sizes."""
    m=GRID<D;c=(GEPS[m]*LP[q]-np.log1p(1/k))/GB[m];w=width(np.array([q]))[0]
    return float((GDN[m]/(1+np.exp(c/w))).sum())
def levels_state(D,a=None):
    i,eps,a0=at(D)
    if a is None:a=a0
    lev=np.arange(1,int(a.max())+2);q=np.array([int((a>=k).sum()) for k in lev]);return lev,q
def misses(D,a=None):
    """Predicted misses of the number with exponents a (default: the superior HCN at D), split by level."""
    lev,q=levels_state(D,a);return lev,q,np.array([level_misses(D,qq,k) for qq,k in zip(q,lev)])
if __name__=='__main__' and len(sys.argv)>1 and sys.argv[1]!='scan':
    lo,hi,n=float(sys.argv[1]),float(sys.argv[2]),int(sys.argv[3])
    for D in np.geomspace(lo,hi,n):print(round(D),round(pressure(D),1))

# ---------------- map v3: the best HCN spends a benefit budget on taking pending powers early ----------------
G0,GS=0.12,0.12                                           # measured on 0-5,200 digits: smaller HCN already
def Gk(c):return G0*np.exp(-np.maximum(c,0)/GS)+0.45*np.maximum(-c,0)   # holding a power of cost c (normalized)
def best_misses(D,beta=1.0,ahead=3,detail=False):
    """Fewest predicted misses at size D for an HCN that may take up to `ahead` extra primes per level,
    paying their costs (in B units) out of a budget beta. Top level: always at the front (constant term)."""
    i,eps,a=at(D);b=B(D);sc=rho_eps(i)*b
    K=int(a.max())+1;opts=[]
    for k in range(1,K+1):
        q0=int((a>=k).sum());qs=np.arange(q0,q0+ahead+1)
        c=(eps*LP[qs]-np.log1p(1/k))/b
        m=sc*Gk(c)/LP[qs]                              # misses if the first t extra primes are taken (t=0..ahead)
        cost=np.r_[0,np.cumsum(c[:-1])]
        if k==1:cost=np.r_[0,np.full(ahead,np.inf)]    # the top level can't run ahead (that is just a bigger number)
        opts.append((k,cost,m))
    NB=200;grid=np.linspace(0,beta,NB+1);best=np.zeros(NB+1);choice=[]
    for k,cost,m in opts:                              # knapsack over levels
        new=np.full(NB+1,np.inf);arg=np.zeros(NB+1,int)
        for t in range(len(cost)):
            if not np.isfinite(cost[t]) or cost[t]>beta:continue
            s=int(np.ceil(cost[t]/beta*NB)) if beta>0 else 0
            cand=np.full(NB+1,np.inf);cand[s:]=best[:NB+1-s]+m[t]
            w=cand<new;new[w]=cand[w];arg[w]=t
        best=new;choice.append(arg)
    tot=float(best[-1])
    if not detail:return tot
    # walk back the choices
    j=NB;pick=[]
    for (k,cost,m),arg in zip(reversed(opts),reversed(choice)):
        t=int(arg[j]);pick.append((k,t,round(float(m[t]),1)));j-=int(np.ceil(cost[t]/beta*NB)) if t else 0
    return tot,pick[::-1]

BETA=0.5
def score(D,beta=BETA):
    """Map v3 without the top level (roughly constant, and the map gets it wrong): predicted misses at levels >= 2."""
    t,pick=best_misses(D,beta,detail=True);return t-pick[0][2],pick
def scan(lo,hi,n=4000,beta=BETA):
    """Predicted misses on a log grid, its trend, and the quiet spots (local minima of score/trend), best first."""
    Ds=np.geomspace(lo,hi,n);s=np.array([score(D,beta)[0] for D in Ds])
    t=np.polyfit(np.log(Ds),np.log(s+1),1);rel=np.log(s+1)-np.polyval(t,np.log(Ds))
    mins=[i for i in range(1,n-1) if rel[i]<=rel[i-1] and rel[i]<=rel[i+1]]
    return Ds,s,rel,sorted(mins,key=lambda i:rel[i])
if __name__=='__main__' and len(sys.argv)>1 and sys.argv[1]=='scan':
    lo,hi=float(sys.argv[2]),float(sys.argv[3]);Ds,s,rel,mins=scan(lo,hi)
    np.savez(os.path.join(os.path.dirname(os.path.abspath(__file__)),'map_scan.npz'),Ds=Ds,s=s,rel=rel)
    for i in mins[:40]:print(round(Ds[i]),round(rel[i],2),round(s[i]))
