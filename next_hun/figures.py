# Figures for the morning report: next_hun/report/fig_*.png
import os,sys,json,glob
import numpy as np
import matplotlib;matplotlib.use('Agg');import matplotlib.pyplot as plt
HERE=os.path.dirname(os.path.abspath(__file__));ROOT=os.path.dirname(HERE);OUT=os.path.join(HERE,'report');os.makedirs(OUT,exist_ok=True)
INK,INK2,GRID,AX='#191919','#666666','#e7e7e7','#c2c2c2';SER=['#257de0','#f47230','#00b894','#f2a600','#ee7fac','#008a17','#6a4ce2','#ec4647']
plt.rcParams.update({'font.size':10,'axes.edgecolor':AX,'axes.labelcolor':INK2,'xtick.color':INK2,'ytick.color':INK2,'axes.grid':True,
    'grid.color':GRID,'grid.linewidth':.6,'axes.spines.top':False,'axes.spines.right':False,'text.color':INK})
probes=[]
for f in glob.glob(os.path.join(HERE,'results','probe_*.json')):
    d=json.load(open(f));R=[r for r in d['records'] if r['gain_est'] is not None]
    if R:b=min(R,key=lambda r:r['gain_est']);probes.append((d['summary']['D'],b['gain_est'],b.get('gain_exact'),b['misses_sd'],d['summary']['args']))
probes.sort()
# exact gains below 5,200 digits: smallest gain among HCN records in 3% bins
R=np.load(os.path.join(ROOT,'study','hcn_records.npz'));dg=np.load(os.path.join(ROOT,'study','hcn_table.npz'))['dg'][R['rec']];g=R['gain']
ed=np.geomspace(100,5200,110);ex=[(np.sqrt(a*b),g[(dg>=a)&(dg<b)].min()) for a,b in zip(ed,ed[1:]) if ((dg>=a)&(dg<b)).any()]
# ---- 1: best swap gain against size
fig,ax=plt.subplots(figsize=(10,4.6))
x,y=np.array(ex).T;ax.plot(x,np.where(y>0,y,np.nan),color=SER[0],lw=1.2,label='exact table: closest HCN record in each 3% stretch')
ax.scatter(x[y<=0],np.full((y<=0).sum(),1),marker='v',color=SER[1],s=24,zorder=5,label='HUN stretches (gain below 0)')
if probes:
    P=np.array([(p[0],p[1],p[3]) for p in probes])
    ax.errorbar(P[:,0],np.maximum(P[:,1],1),yerr=2*P[:,2],fmt='o',color=SER[1],ms=5,lw=1,capsize=2,label='overnight probes (estimate, 2 sampling errors)')
ax.axvline(45798,color=INK2,lw=.8,ls='--');ax.text(45798*1.03,2,'exact search ends\n45,798 digits',fontsize=8,color=INK2)
ax.set_xscale('log');ax.set_yscale('log');ax.set_xlabel('size (digits)');ax.set_ylabel('best swap gain\n(how far from being a HUN)')
ax.set_title('How close the best HCN of each size comes to being a HUN',loc='left',fontsize=12);ax.legend(frameon=False,fontsize=8.5,loc='upper left')
fig.tight_layout();fig.savefig(os.path.join(OUT,'fig_gain.png'),dpi=150);plt.close()
# ---- 2: the map and where the probes went
Z=np.load(os.path.join(HERE,'map_scan.npz'));fig,ax=plt.subplots(figsize=(10,3.8))
ax.plot(Z['Ds'],Z['rel'],color=SER[0],lw=.9,label='map: predicted misses against their trend (lower = quieter)')
for p in probes:
    if p[0]>=Z['Ds'][0]:ax.axvline(p[0],color=SER[1],lw=1,alpha=.7)
ax.plot([],[],color=SER[1],label='probed sizes');ax.set_xscale('log');ax.set_xlabel('size (digits)');ax.set_ylabel('log of predicted / trend')
ax.set_title('Where the map expects quiet spots',loc='left',fontsize=12);ax.legend(frameon=False,fontsize=8.5,loc='lower left')
fig.tight_layout();fig.savefig(os.path.join(OUT,'fig_map.png'),dpi=150);plt.close()
print("figures:",len(probes),"probes")
# ---- 3: the exact search's closeness profile, with the first appearances of new powers of 2 and 3
Z=np.load(os.path.join(HERE,'closeness_dips.npz'));T=np.vstack([np.load(os.path.join(HERE,f))['R'] for f in ('twos_low.npz','twos_mid.npz','twos_hi.npz')]);T=T[np.argsort(T[:,1])]
fig,ax=plt.subplots(figsize=(10,4.2));ax.plot(np.exp(Z['grid']),Z['res'],color=SER[0],lw=1,label='exact search: best closeness in a 1.5% window, against its trend (lower = closer)')
for col,name,c in ((4,'2',SER[1]),(7,'3',SER[2])):
    run=np.maximum.accumulate(T[:,col]);new=np.flatnonzero(np.diff(run)>0)+1
    for j in new:
        if T[j,1]>150:ax.axvline(T[j,1],color=c,lw=1,ls='--' if name=='3' else '-',alpha=.8);ax.text(T[j,1],ax.get_ylim()[1] if False else 2.2 if name=='2' else 1.7,f'{name}^{int(T[j,col])}',fontsize=7,color=INK2,ha='center')
ax.plot([],[],color=SER[1],label='first HCN holding a new power of 2');ax.plot([],[],color=SER[2],ls='--',label='first HCN holding a new power of 3')
ax.set_xscale('log');ax.set_xlabel('size (digits)');ax.set_ylabel('log closeness − trend');ax.set_ylim(-6.5,2.6)
ax.set_title('Near misses come in bursts, right after new record powers of 2 and 3',loc='left',fontsize=12);ax.legend(frameon=False,fontsize=8,loc='lower left')
fig.tight_layout();fig.savefig(os.path.join(OUT,'fig_bursts.png'),dpi=150);plt.close()
# ---- 4: the ahead-count score up to 60,000 digits and the probes
A=np.load(os.path.join(HERE,'ahead_scores.npz'));x,s=A['x'],A['score'];lx=np.log(x);G=np.arange(np.log(5300),np.log(x.max()*0.997),0.003)
i0=np.searchsorted(lx,G-0.003);i1=np.searchsorted(lx,G+0.003);m=np.array([s[a:b].min() if b>a else np.nan for a,b in zip(i0,i1)])
fig,ax=plt.subplots(figsize=(10,4.2));ax.plot(np.exp(G),m,color=SER[0],lw=1,label='ahead-count score: fewest smaller HCN ahead, best HCN in a 0.6% window')
P=[(p[0],p[1]) for p in probes if p[0]>5000]
if P:P=np.array(P);ax.scatter(P[:,0],np.maximum(P[:,1],1),color=SER[1],s=22,zorder=5,label='probes: best swap gain')
ax.axvline(45798,color=INK2,lw=.8,ls='--');ax.text(45798*1.01,ax.get_ylim()[0]*1.5 if False else 800,'exact search ends',fontsize=8,color=INK2)
ax.set_xscale('log');ax.set_yscale('log');ax.set_xlabel('size (digits)');ax.set_ylabel('count');ax.set_title(f'The cheap score and the probes, 5,300–{x.max():,.0f} digits',loc='left',fontsize=12)
ax.legend(frameon=False,fontsize=8,loc='upper left');fig.tight_layout();fig.savefig(os.path.join(OUT,'fig_score.png'),dpi=150);plt.close()
print("figures 3-4 done")
