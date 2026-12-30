import csv, sys, collections
for f in sys.argv[1:]:
    rows = list(csv.DictReader(open(f), delimiter='\t'))
    w = {(r['world'], r['m']): r for r in rows}
    real = w.get(('real', '0'))
    if not real or real['B'] in ('cap', ''): print(f, 'real capped'); continue
    RB, RP = float(real['B']), float(real['price2'])
    print(f'--- {f}: real B {RB:.4g}, price/B {RP/RB:.2f}, B/limit {real["B_over_limit"]}')
    for k in sorted(w):
        if k == ('real', '0'): continue
        r = w[k]
        if r['B'] in ('cap', ''): print(f'   {k[0]:10s} m={k[1]:2s} cap'); continue
        B, P = float(r['B']), float(r['price2'])
        print(f'   {k[0]:10s} m={k[1]:2s} B {B/RB:.2f}x real   price/B {P/B:.2f}   B/limit {r["B_over_limit"]}')
