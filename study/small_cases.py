# Reproduce the small cases: HCN, HNN and HUN up to LIMIT (plain Python + numpy)
import numpy as np
LIMIT = 2_000_000
d = np.zeros(LIMIT + 1, np.int32)
for k in range(1, LIMIT + 1):
    d[k::k] += 1                       # d[n] = number of divisors of n
hcn, best = [], 0
for n in range(1, LIMIT + 1):
    if d[n] > best: best = d[n]; hcn.append(n)
c = np.zeros(LIMIT + 1, np.int32)      # c[n] = number of HCN dividing n
for h in hcn: c[h::h] += 1
hnn, best = [], 0
for n in range(1, LIMIT + 1):
    if c[n] > best: best = c[n]; hnn.append(n)
S = set(hcn)
print("HCN:", hcn)
print("HNN:", hnn)
print("HUN:", [n for n in hnn if n in S])
