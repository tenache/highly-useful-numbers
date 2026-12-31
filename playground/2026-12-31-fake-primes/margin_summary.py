"""Summarise results/margin_*.json (from layer_margin.py): where the layer test fails, next to where the HUN are.
usage: python -I margin_summary.py [digits, default 12000]"""
import sys, json, glob, math
from pathlib import Path
import numpy as np

HERE = Path(__file__).resolve().parent
digits = int(sys.argv[1]) if len(sys.argv) > 1 else 12000
BANDS = [1, 50, 100, 200, 400, 800, 1600, 3200]
for f in sorted(glob.glob(str(HERE / 'results' / f'margin_*_{digits}.json'))):
    m = json.load(open(f)); R = np.array(m['rows'], dtype=float)
    r, d, need, miss, single = R[:, 0], R[:, 1], R[:, 2], R[:, 3], R[:, 4]
    u, s = miss / need, single / need
    hun_file = HERE / 'results' / f"{m['system']}_{m['seed']}_10000.json"
    hun = json.load(open(hun_file))['hun_list'] if hun_file.exists() else []
    hun_r = sorted({t[2] for t in hun if len(t) > 2 and t[2]})
    fail = np.unique(r[u < 1]).astype(int); sfail = np.unique(r[s < 1]).astype(int)
    late = [w for w in hun_r if w > 400]
    print(f"\n{m['system']} {m['seed']}: {m['hcn']:,} HCN, {m['analysed']:,} analysed (r <= {m['rmax']}); "
          f"HUN to 10,000 digits: {len(hun)}, last at r = {hun_r[-1] if hun_r else '-'}"
          + (f", late ones at r = {late[0]}..{late[-1]}" if late else ''))
    print(f"   layer test fails at {len(fail)} supports, the last {list(fail[-6:])}; one prime power fails at "
          f"{len(sfail)} supports, the last {list(sfail[-6:])}")
    print('   r band        HCN   fail  min union  min single  1% single  median single  max d')
    for lo, hi in zip(BANDS, BANDS[1:]):
        b = (r >= lo) & (r < hi)
        if not b.any(): continue
        print(f'   {lo:>4}-{hi:<5} {b.sum():>7} {int((u[b] < 1).sum()):>6} {u[b].min():>10.2f} {s[b].min():>11.2f} '
              f'{np.quantile(s[b], 0.01):>10.2f} {np.median(s[b]):>14.1f} {int(d[b].max()):>6}')
