"""Exact HCN windows far beyond the HCN tables (far_window.window), at level-1 steps near x = largest prime.
Per window: HCN count, budget B (largest benefit), price of the next square (level 2) and its carriers,
level move ranges J_k, states, time.  Appends to far_run.tsv (flushes each line).
usage: python -I far_run.py X1 X2 ... (each: 2 consecutive windows from the first prime >= X)"""
import sys, os, math, time
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np, far_window as fw
out = open('far_run.tsv', 'a')
if out.tell() == 0:
    out.write('x\tdigits\tnhcn\tB\tprice2\tcarry2\tcarry_any\tK\tJ2\tJ3\tJ4\tJ5\tJ6\tstates\tseconds\n'); out.flush()
for X in map(float, sys.argv[1:]):
    ps = fw.primes_in(X, X + 5000)[:int(os.environ.get("FAR_PER_X", "2"))]
    for q in ps:
        eps = math.log(2) / math.log(float(q))
        t = time.time()
        try:
            r = fw.window(eps, 1, B=0.12 * float(q) ** -0.2, cap=25_000_000)
        except MemoryError as m:
            out.write(f'{q}\tstopped: {m}\n'); out.flush(); print('stopped', q, m, flush=True); break
        x2 = r['xk'][1]
        nxt = fw.primes_in(x2, x2 + 10000) if x2 > 4e6 else fw.SP[fw.SP > x2]
        nxt = nxt[nxt > x2][0]
        price2 = math.log(2) / math.log(float(q)) * math.log(float(nxt)) - math.log(1.5)
        j = r['j']; carry2 = int((j[:, 0] >= 1).sum()); carry_any = int((j >= 1).any(axis=1).sum())
        # digits of N: log N ~ theta(x) ~ x
        J = r['J']
        line = (f'{q}\t{float(q)/math.log(10):.4e}\t{r["nhcn"]}\t{r["B"]:.6g}\t{price2:.6g}\t{carry2}\t{carry_any}\t{r["K"]}\t' +
                '\t'.join(f'{J[k][0]}+{J[k][1]}' for k in range(1, 6)) + f'\t{r["peak"]}\t{time.time()-t:.1f}\n')
        out.write(line); out.flush(); print(line, end='', flush=True)
