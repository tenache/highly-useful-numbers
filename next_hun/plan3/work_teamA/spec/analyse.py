"""Round 4: benefit spectrum far out (files spec/s<D>.txt from rustA `spectrum`).
Per size D: per SHCN step i (eps_i, x = 2^(1/eps), y = 1.5^(1/eps)):
  B_i      = largest benefit among the HCN of the step
  L2_i     = largest level-2 'ahead' spend (sum of eps*ln p - ln 3/2 over primes squared beyond S_i)
  reach_i  = largest prime squared beyond S_i, minus y
Fits log B against log x (envelope = max per size, median over steps per size).
"""
import sys, glob, math, re
import numpy as np

LN15, LN2 = math.log(1.5), math.log(2.0)


def parse(path):
    steps = {}
    hs = []
    with open(path) as f:
        for line in f:
            t = line.rstrip('\n').split('\t')
            if t[0] == 'S':
                i = int(t[1]); steps[i] = dict(dg=float(t[2]), eps=float(t[3]), p=int(t[4]), a=int(t[5]), n=int(t[6]))
            else:
                i = int(t[1]); b = float(t[3])
                ch = [tuple(int(z) for z in c.split(':')) for c in t[4].split(';') if c]
                hs.append((i, float(t[2]), b, ch))
    return steps, hs


def per_step(steps, hs):
    out = {}
    for i, s in steps.items():
        out[i] = dict(B=0.0, L2=0.0, reach=0.0, n=0, n_ahead2=0, lev=np.zeros(8), share2_at_max=0.0, Bmed=[])
    for (i, dg, b, ch) in hs:
        s = steps[i]; e = s['eps']; y = 1.5 ** (1 / e)
        o = out[i]
        o['n'] += 1
        o['Bmed'].append(b)
        l2 = 0.0; reach = 0.0; levs = np.zeros(8)
        for (p, a, d) in ch:
            term = e * d * math.log(p) - math.log((a + d + 1) / (a + 1))
            if d > 0:
                k = a + 1
            else:
                k = a
            levs[min(k, 8) - 1] += term
            if a == 1 and d >= 1:
                l2 += e * math.log(p) - LN15
                reach = max(reach, p - y)
        if l2 > 0:
            o['n_ahead2'] += 1
        o['L2'] = max(o['L2'], l2)
        o['reach'] = max(o['reach'], reach)
        if b > o['B']:
            o['B'] = b; o['lev'] = levs; o['share2_at_max'] = levs[1] / b if b > 0 else 0
    rows = []
    for i in sorted(out):
        s = steps[i]; o = out[i]; e = s['eps']
        x = 2 ** (1 / e); y = 1.5 ** (1 / e)
        rows.append(dict(i=i, dg=s['dg'], eps=e, x=x, y=y, k=s['a'] + 1, **{k: o[k] for k in ('B', 'L2', 'reach', 'n', 'n_ahead2', 'share2_at_max')},
                         lev=o['lev'], Bmed=float(np.median(o['Bmed'])) if o['Bmed'] else 0.0))
    return rows


def main():
    files = sorted(glob.glob(sys.argv[1] + '/s*.txt'), key=lambda p: int(re.findall(r's(\d+)\.txt', p)[0]))
    summ = []
    print('D        x        nstep  maxB      medB_step  medHCNb   maxL2/maxB  medL2/B  reach/Rjump  reach/Rrun  share_ahead2  lev-share-at-max(1..6)')
    for f in files:
        D = int(re.findall(r's(\d+)\.txt', f)[0])
        steps, hs = parse(f)
        if not hs:
            continue
        rows = per_step(steps, hs)
        rows = [r for r in rows if r['n'] > 0]
        B = np.array([r['B'] for r in rows]); L2 = np.array([r['L2'] for r in rows])
        x = np.array([r['x'] for r in rows]); y = np.array([r['y'] for r in rows]); e = np.array([r['eps'] for r in rows])
        reach = np.array([r['reach'] for r in rows])
        Bmax = B.max()
        Rjump = Bmax * np.median(y) / np.median(e)
        Rrun = math.sqrt(2 * Bmax * np.median(y) * math.log(np.median(y)) / np.median(e))
        nah = sum(r['n_ahead2'] for r in rows); nn = sum(r['n'] for r in rows)
        levsh = np.mean([r['lev'] / r['B'] for r in rows if r['B'] > 0], axis=0)
        medhcn = np.median(np.concatenate([[r['Bmed']] for r in rows]))
        print(f"{D:<8d} {np.median(x):<8.0f} {len(rows):<6d} {Bmax:.3e} {np.median(B):.3e}  {medhcn:.3e}  {L2.max()/Bmax:.2f}        {np.median(L2/np.maximum(B,1e-300)):.2f}     {reach.max()/Rjump:.2f}         {reach.max()/Rrun:.2f}        {nah/nn:.3f}        " + ' '.join(f'{v:.2f}' for v in levsh[:6]))
        summ.append((D, np.median(x), Bmax, np.median(B), L2.max(), np.median(L2), reach.max(), Rjump, Rrun, np.quantile(B, 0.9)))
    S = np.array(summ)
    if len(S) >= 3:
        lx = np.log(S[:, 1])
        for name, col in (('envelope (max B per size)', 2), ('median over steps of B_i', 3), ('90% quantile of B_i', 9), ('max level-2 spend', 4)):
            sl, ic = np.polyfit(lx, np.log(S[:, col]), 1)
            print(f'gamma fit, {name}: {-sl:.3f}  (B ~ {math.exp(ic):.3g} x^{sl:.3f})')
        # local slopes between consecutive sizes (median)
        loc = -np.diff(np.log(S[:, 3])) / np.diff(lx)
        print('local gamma (median B_i), consecutive sizes:', ' '.join(f'{v:.3f}' for v in loc))
        loc = -np.diff(np.log(S[:, 2])) / np.diff(lx)
        print('local gamma (max B), consecutive sizes:', ' '.join(f'{v:.3f}' for v in loc))
        for lo in (2, 4, 6):
            if len(S) > lo + 2:
                sl = np.polyfit(lx[lo:], np.log(S[lo:, 3]), 1)[0]
                sl2 = np.polyfit(lx[lo:], np.log(S[lo:, 2]), 1)[0]
                print(f'from D={int(S[lo,0])}: gamma median {-sl:.3f}, envelope {-sl2:.3f}')
    np.save(sys.argv[1] + '/summary.npy', S)


if __name__ == '__main__':
    main()
