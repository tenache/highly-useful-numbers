"""Build r1_explained.html from r1_template.html and r1_data.json. usage: python -I build.py"""
import json
d = json.load(open('r1_data.json'))
A = sorted(d['arches'])
seen, Z = set(), []
for r in d['sizes']:
    if r[0] in seen: continue
    seen.add(r[0]); Z.append(r[:4])
D = dict(x=[round((a[0] - 1430) * 100) for a in A], v=[max(0, round(a[1] * 1e5)) for a in A], e=''.join(str(a[2]) for a in A),
         s=[[s['a'], s['b'], s['q'], s['price'], s['B'], s['lev']] for s in d['steps']], z=Z)
t = open('r1_template.html', encoding='utf-8').read()
assert t.count('__DATA__') == 1
open('r1_explained.html', 'w', encoding='utf-8', newline='\n').write(t.replace('__DATA__', json.dumps(D, separators=(',', ':'))))
