"""What if we look at HUN through convex geometry? Plot every HCN as the point (ln n, h(n)) and take the upper convex hull:
the points no straight line can "see over". Are the HUN the corners of that hull?"""
import sys, math; from pathlib import Path
HERE = Path(__file__).resolve().parent; sys.path.insert(0, str(HERE.parent)); import common as C
import numpy as np
d = C.load(1100); h, hun, rec, lnn = d['h'].astype(float), d['hun'], d['rec'], d['lnn']
def upper_hull(x, y):
    o = np.lexsort((y, x)); st = []
    for i in o:
        while len(st) >= 2:
            a, b = st[-2], st[-1]
            if (x[b] - x[a]) * (y[i] - y[a]) - (y[b] - y[a]) * (x[i] - x[a]) >= 0: st.pop()
            else: break
        st.append(i)
    return np.array(st)
for name, y in [('h', h), ('ln h', np.log(h))]:
    v = upper_hull(lnn, y); V = np.zeros(len(h), bool); V[v] = True
    print(f'(ln n, {name}): hull corners {V.sum()}; of them HUN {(V & hun).sum()}, h-records {(V & rec).sum()}; '
          f'HUN that are corners {(V & hun).sum()} of {hun.sum()}; last corner at {lnn[v].max()/math.log(10):.0f} digits')
# the same hull in (ln n, ln h) restricted to the HUN
