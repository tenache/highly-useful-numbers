"""Table of every run in results/: HUN count, last HUN, and HUN per band of the range.
usage: python -I summary.py [band width in digits, default 500]"""
import json, sys
from pathlib import Path

width = int(sys.argv[1]) if len(sys.argv) > 1 else 500
rows = []
for f in sorted((Path(__file__).resolve().parent / 'results').glob('*.json')):
    r = json.loads(f.read_text(encoding='utf-8'))
    if r.get('bound_factor', 1.6) != 1.6:
        continue
    bands = [0] * ((r['digits'] + width - 1) // width)
    for d, h, *rest in r['hun_list']:
        bands[min(d // width, len(bands) - 1)] += 1
    rows.append((r['system'], r['seed'], r['digits'], r['hcn'], r['hun'], r['last_hun_digits'],
                 r['unresolved'], bands))
rows.sort(key=lambda x: (x[0], x[2], x[1]))
print(f'system      seed  digits      HCN   HUN  last HUN  HUN per {width}-digit band')
for s, seed, d, n, h, last, unres, bands in rows:
    flag = '' if not unres else f'  ({len(unres)} unresolved)'
    print(f'{s:11s} {seed:4d} {d:7d} {n:8d} {h:5d} {last:9d}  {bands}{flag}')
