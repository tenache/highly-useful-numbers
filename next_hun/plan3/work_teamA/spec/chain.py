"""Round 4: test the chain lemma's ingredients on the full spectrum files spec/s<D>.txt.
Per SHCN interval i: HCN A_0=S_i < A_1 < ... < A_M = S_{i+1}. For consecutive HCN:
  dv_j = log d(A_{j+1})/d(A_j),  eps*du_j = eps*log(A_{j+1}/A_j).
Report per size: median over steps of M_i*B_i, max_j dv_j / B_i, max_j eps*du_j / B_i,
and the number of distinct d-values with benefit <= B_i is at least M_i (checked trivially: d strictly increases).
"""
import sys, glob, re, math
import numpy as np

LN10 = math.log(10)


def load(path):
    steps, H = {}, {}
    with open(path) as f:
        for line in f:
            t = line.rstrip('\n').split('\t')
            if t[0] == 'S':
                steps[int(t[1])] = (float(t[2]), float(t[3]), int(t[4]), int(t[5]))
            else:
                i = int(t[1]); dg = float(t[2]); b = float(t[3])
                v = 0.0
                for c in t[4].split(';'):
                    if c:
                        p, a, d = (int(z) for z in c.split(':'))
                        v += math.log((a + d + 1) / (a + 1))
                H.setdefault(i, []).append((dg, b, v))
    return steps, H


print(f"{'D':>7} {'steps':>5} {'M*B med':>8} {'M*B min':>8} {'max dv/B med':>12} {'max dv/B max':>12} {'max eps*du/B med':>16} {'max eps*du/B max':>16}")
for f in sorted(glob.glob(sys.argv[1] + '/s*.txt'), key=lambda p: int(re.findall(r's(\d+)\.txt', p)[0])):
    D = int(re.findall(r's(\d+)\.txt', f)[0])
    steps, H = load(f)
    MB, DV, DU = [], [], []
    for i, (dg0, eps, p, a) in steps.items():
        if i not in H:
            continue
        L = sorted(H[i], key=lambda t: t[2])
        # include S_i itself (u=0, v=0, b=0)
        pts = [(dg0, 0.0, 0.0)] + L
        B = max(b for _, b, _ in L)
        if B <= 0:
            continue
        u = np.array([(d - dg0) * LN10 for d, _, _ in pts]); v = np.array([w for _, _, w in pts])
        if np.any(np.diff(v) <= 0):
            print('warning: d not increasing at step', i)
        MB.append(len(L) * B)
        DV.append(np.max(np.diff(v)) / B)
        DU.append(eps * np.max(np.diff(u)) / B)
    MB, DV, DU = map(np.array, (MB, DV, DU))
    print(f"{D:>7} {len(MB):>5} {np.median(MB):>8.2f} {MB.min():>8.2f} {np.median(DV):>12.2f} {DV.max():>12.2f} {np.median(DU):>16.2f} {DU.max():>16.2f}")
