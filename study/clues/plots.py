# Plots for the "where would the next HUN be" talk. Writes study/clues/*.png
import numpy as np,sys,csv,json
from multiprocessing import Pool
import matplotlib;matplotlib.use('Agg');import matplotlib.pyplot as plt
sys.path.insert(0,'.');import search as S
Z=np.load('study/hcn_table.npz');dg=Z['dg'];M=Z['M']
rec=np.load('study/hcn_records.npz')['rec'];sf=np.load('study/clues/shortfall.npz')['sf']
NM=json.load(open('study/clues/near_misses.json'))
SMALLP=15                                   # primes 2..47 get their own row
def per_prime(j):
    a=M[j];rows=M[:j];ex=rows>a;miss=ex.any(1)
    first=np.argmax(ex[miss],1);val=rows[miss][np.arange(miss.sum()),first]
    out=np.zeros(SMALLP+3,int)
    for p,v in zip(first,val):
        if v==1:out[SMALLP+2]+=1             # bigger largest prime
        elif v==2:out[SMALLP+1]+=1           # next prime squared
        elif p<SMALLP:out[p]+=1
        else:out[SMALLP]+=1
    return out
INK,INK2,GRID,AX='#191919','#666666','#e7e7e7','#c2c2c2'
SER=['#257de0','#f47230','#00b894','#f2a600','#ee7fac','#008a17','#6a4ce2','#ec4647']
plt.rcParams.update({'font.size':10,'axes.edgecolor':AX,'axes.labelcolor':INK2,'xtick.color':INK2,'ytick.color':INK2,
    'axes.grid':True,'grid.color':GRID,'grid.linewidth':.6,'axes.spines.top':False,'axes.spines.right':False,'text.color':INK})
if __name__=='__main__':
    with Pool(12) as p:PP=np.array(p.map(per_prime,[int(j) for j in rec],chunksize=20))
    np.save('study/clues/per_prime.npy',PP)
    x=dg[rec];s=sf[rec];hun=s<0
    # ---------- 1. how close each size comes
    fig,ax=plt.subplots(figsize=(10,4.6))
    D=[(int(r['digits']),int(r['closest_to_record']),int(r['exact'])) for r in csv.DictReader(open('data/run1/digits.csv'))]
    ed=np.geomspace(5200,45800,70);bx,by=[],[]
    for a,b in zip(ed,ed[1:]):
        v=[q for q in D if a<=q[0]<b]
        if v:m=min(v,key=lambda q:q[1]);bx.append(m[0]);by.append(m[1])
    ax.scatter(x[~hun],s[~hun],s=9,color=SER[0],alpha=.45,lw=0,label='best number of its size, exact (all checked to 5,200 digits)')
    ax.scatter(bx,by,s=22,facecolors='none',edgecolors=SER[0],lw=1,label='beyond 5,200 digits: at least this far (search kept only a bound)')
    ax.scatter(x[hun],np.full(hun.sum(),.6),s=26,color=SER[1],marker='v',lw=0,label='a HUN (beats the record)')
    for r in NM:ax.annotate(f"{r['shortfall']}",(r['digits'],r['shortfall']),xytext=(0,-12),textcoords='offset points',ha='center',fontsize=8,color=INK2)
    ax.annotate('last HUN\n961 digits',(961,.6),xytext=(500,4000),fontsize=9,arrowprops=dict(arrowstyle='-',color=INK2,lw=.8))
    ax.annotate('closest miss since:\n4,861 digits, 28 short',(4861,28),xytext=(9000,8),fontsize=9,arrowprops=dict(arrowstyle='-',color=INK2,lw=.8))
    ax.set_xscale('log');ax.set_yscale('log');ax.set_ylim(.4,3e4);ax.set_xlim(40,46000)
    ax.set_xlabel('size of the number (digits)');ax.set_ylabel('highly composite numbers it would\nneed to divide to beat the record')
    ax.set_title('How close the best number of each size comes to being highly useful',loc='left',fontsize=12)
    ax.legend(frameon=False,fontsize=8.5,loc='upper left');fig.tight_layout();fig.savefig('study/clues/1_how_close.png',dpi=150);plt.close()
    # ---------- 2. the heat map of what causes the misses
    keep=(x>250)
    names=[str(p) for p in S.P[:SMALLP]]+['53 and up, repeated','next prime squared','bigger largest prime']
    order=[SMALLP+2,SMALLP+1]+list(range(SMALLP))+[SMALLP];lab=[names[i] for i in order]
    fig,axs=plt.subplots(1,2,figsize=(12,5.2),sharey=True,gridspec_kw=dict(width_ratios=[1,1]))
    for ax,(lo,hi) in zip(axs,((840,1100),(4700,5200))):
        w=(x>=lo)&(x<=hi);A=PP[w][:,order].T
        ax.pcolormesh(np.r_[x[w],x[w][-1]+.5],np.arange(len(order)+1),np.log10(1+A),cmap='Blues',vmin=0,vmax=3,shading='flat')
        for xx in x[w&hun]:ax.axvline(xx,color=SER[1],lw=1.2,ymin=0,ymax=1)
        ax.set_yticks(np.arange(len(order))+.5);ax.set_yticklabels(lab,fontsize=8);ax.invert_yaxis();ax.grid(False)
        ax.set_xlabel('size (digits)')
    axs[0].set_title('Last burst of HUN (orange lines)',loc='left',fontsize=11);axs[1].set_title('Closest miss since (4,861 digits)',loc='left',fontsize=11)
    sm=plt.cm.ScalarMappable(cmap='Blues',norm=matplotlib.colors.Normalize(0,3));cb=fig.colorbar(sm,ax=axs,fraction=.025,pad=.01)
    cb.set_ticks([0,1,2,3]);cb.set_ticklabels(['0','9','99','999']);cb.set_label('smaller highly composite numbers it fails to divide, by cause')
    fig.suptitle('Why the best number of each size misses: which prime the missed ones have more of',x=.01,ha='left',fontsize=12)
    fig.savefig('study/clues/2_why_missed.png',dpi=150,bbox_inches='tight');plt.close()
    # ---------- 3. the three fronts over the whole range
    fig,ax=plt.subplots(figsize=(10,4.4))
    w=x>100;sm=PP[:,:SMALLP+1].sum(1)
    for v,c,l in((PP[:,SMALLP+2],SER[0],'bigger largest prime'),(PP[:,SMALLP+1],SER[1],'next prime squared'),(sm,SER[2],'a small prime one step higher')):
        ax.plot(x[w],v[w]+1,color=c,lw=1.2,label=l)
    ax.scatter(x[w&hun],np.full((w&hun).sum(),1.2),marker='v',color=SER[1],s=22,zorder=5,label='HUN')
    ax.set_xscale('log');ax.set_yscale('log');ax.set_xlabel('size (digits)');ax.set_ylabel('missed highly composite numbers (+1)')
    ax.set_title('Three sources of misses: HUN appear only where all three are low at the same time',loc='left',fontsize=11)
    ax.legend(frameon=False,fontsize=9,loc='upper left');fig.tight_layout();fig.savefig('study/clues/3_three_fronts.png',dpi=150);plt.close()
    # ---------- 4. share of the digits per prime
    L=np.log10(np.array(S.P[:M.shape[1]],float))
    def shares(j):
        a=M[j].astype(float);c=a*L;tot=c.sum();i=np.arange(len(a));ones=(a==1)&(i>=4)
        return np.array([c[0],c[1],c[2]+c[3],c[(a>=2)&(i>=4)].sum(),c[ones].sum()])/tot
    U=rec[hun];NMj=[int(np.argmin(abs(dg-r['digits']))) for r in NM]
    fig,axs=plt.subplots(1,2,figsize=(12,4.6),sharey=True,gridspec_kw=dict(width_ratios=[3,1]))
    for ax,js,t in((axs[0],U,'the 107 HUN'),(axs[1],NMj,'the 10 closest misses after 961 digits')):
        Sh=np.array([shares(j) for j in js]);b=np.zeros(len(js));xs=np.arange(len(js))
        for k,(l,c) in enumerate(zip(['2','3','5 and 7','other repeated primes','primes used once'],SER)):
            ax.bar(xs,Sh[:,k],bottom=b,color=c,width=1 if len(js)>20 else .8,lw=0,label=l);b+=Sh[:,k]
        ax.set_title(t,loc='left',fontsize=11);ax.grid(False)
        st=max(1,len(js)//8);ax.set_xticks(xs[::st]);ax.set_xticklabels([f"{int(dg[j])+1}" for j in js][::st],fontsize=8,rotation=0 if st>1 else 45);ax.set_xlabel('size (digits)' if st==1 else 'size (digits), in order; not to scale')
    axs[0].set_ylabel('share of the digits');axs[0].legend(frameon=False,fontsize=8.5,loc='lower left',ncol=5,bbox_to_anchor=(0,1.07))
    fig.tight_layout();fig.savefig('study/clues/4_prime_shares.png',dpi=150);plt.close()
    print("done")
