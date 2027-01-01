"""What if we check the numbers people actually chose for dividing things up (time, angles, Plato's city)?"""
import sys, math, bisect; from pathlib import Path
HERE = Path(__file__).resolve().parent; ROOT = HERE.parent.parent; sys.path.insert(0, str(HERE.parent)); import common as C
import numpy as np
d = C.load(1100); E, P, h = d['E'], d['P'], d['h']
vals = [C.value(e, P) for e in E]; pos = {v: i for i, v in enumerate(vals)}
hcn = vals; hnn = {int(l.split()[0]) for l in open(ROOT / 'reference' / 'first_search_hnn_2000_digits.txt')}
hunset = {vals[i] for i in np.nonzero(d['hun'])[0]}
def H(n): return sum(1 for m in hcn if m <= n and n % m == 0)
names = [(12, 'months, hours on a clock'), (24, 'hours a day'), (60, 'minutes, seconds'), (360, 'degrees'),
         (720, 'a Babylonian number; 6!'), (1440, 'minutes a day'), (2520, 'smallest divisible by 1..10'),
         (3600, 'seconds an hour'), (5040, "Plato's citizens in the Laws; 7!"), (10080, 'minutes a week'),
         (40320, '8!, minutes in 4 weeks'), (86400, 'seconds a day'), (604800, 'seconds a week'),
         (720720, 'smallest divisible by 1..16'), (31536000, 'seconds in 365 days')]
print(f'{"n":>9} {"HCN":>4} {"h(n)":>5} {"HNN":>4} {"HUN":>4}  note')
for n, s in names:
    print(f'{n:9d} {"yes" if n in pos else "":>4} {H(n):5d} {"yes" if n in hnn else "":>4} {"yes" if n in hunset else "":>4}  {s}')
print('\nfirst 20 HUN:', sorted(hunset)[:20])
