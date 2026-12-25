# Step 1 of the size bound: for an HCN with largest prime q,
# Omega <= 2*pi(q) + pi(sqrt(2q)) * (2*log2(2q) + 1).
# The swap test needs q > 4*Omega - 2. Checked here for every prime q up to 10^6;
# above 10^6, pi(x) < 1.25506 x / ln x (Rosser-Schoenfeld) makes it hold for good.
import math
N=10**6
s=bytearray([1])*(N+1);s[0]=s[1]=0
for i in range(2,int(N**.5)+1):
    if s[i]:s[i*i::i]=bytearray(len(s[i*i::i]))
pr=[i for i in range(N+1) if s[i]]
pi=[0]*(N+1);c=0
for i in range(N+1):
    c+=s[i];pi[i]=c
last=None
for q in pr[1:]:
    Ob=2*pi[q]+pi[math.isqrt(2*q)]*(2*math.log2(2*q)+1)
    if q<=4*Ob-2:last=q
print('largest prime q where this bound still allows both:',last)
