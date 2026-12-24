# builds study/page_data.json for bursts.html
import csv,json,numpy as np,re
from math import log
src=open('study/predict.py').read();ns={}
exec(src[:src.index("def loc(D)")],ns);state,P=ns['state'],ns['P']
R=[tuple(int(r[k]) for k in('digits','closest_to_record','exact')) for r in csv.DictReader(open('data/run1/digits.csv'))][:-1]
top=R[-1][0]
# nearest miss in log-spaced bins (a HUN goes before a mere tie); single sizes below ~40 digits
ed=[1];r=1.028
while ed[-1]<=top:ed.append(max(ed[-1]+1,int(ed[-1]*r)))
S=[];UD={int(l.split(' ')[0]) for l in open('data/run1/hnn.txt') if l.split(' ')[4]=='1'}
for a,b in zip(ed,ed[1:]):
    x=[q for q in R if a<=q[0]<b]
    if x:m=min(x,key=lambda q:(q[1],q[0] not in UD));S.append([m[0],m[1],m[2]])
U=[int(l.split(' ')[0]) for l in open('data/run1/hnn.txt') if l.split(' ')[4]=='1']
xs=np.geomspace(92,2.9e6,520);W=[]
for x in xs:
    D,a,up,dn=state(x);tt=.04*D**-.15;u=np.exp(-up/tt)
    W.append([round(float(D),1),[round(float(v),3) for v in u[:12]],[int(v) for v in a[:12]],round(float(1.07*u[a>=2].sum()+.244*u[a<2].sum()),2)])
H=[int(l.split()[1]) for l in open('reference/b002182.txt') if l.strip()];H=[h for h in H if h<=110880]
print("bins",len(S),"HUN",len(U),"to",top,"score at",W[0][0],W[-1][0],"HCN",len(H))
json.dump(dict(S=S,U=U,W=W,P=[int(p) for p in P[:12]],H=H,top=top),open('study/page_data.json','w'),separators=(',',':'))
for d in(73,261,500,913,2000,4861,10213,22881,68906,300000):
    w=min(W,key=lambda w:abs(np.log(w[0]/d)));print(d,"score",w[3],"undecided(>.5) first 12:",sum(v>.5 for v in w[1]),w[1][:8])
