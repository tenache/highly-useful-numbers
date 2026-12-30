import sys, json, glob, itertools, math
for f in sorted(glob.glob('probes/probe_*.json')):
    d = json.load(open(f)); recs = [r for r in d['records'] if r.get('record') and r.get('singles') is not None]
    ok1 = ok2 = 0; worst = None
    for r in recs:
        L = r['lost_exact']; P = r['Ptop']; sg = {int(k): v for k, v in r['singles'].items()}; np_ = {int(k): v for k, v in r['nextp'].items()}
        b1 = max([v for k, v in sg.items() if np_[k] < P] + [0])
        b2 = max([sg[a] + sg[b] for a, b in itertools.combinations(sg, 2) if math.log(np_[a]) + math.log(np_[b]) < math.log(P)] + [b1])
        ok1 += b1 >= L; ok2 += b2 >= L
        top = sorted(((v, k, np_[k]) for k, v in sg.items()), reverse=True)[:4]
        if worst is None or b2 - L < worst[0]: worst = (b2 - L, r['digits'], L, top, r['multi_e'], r['certain'], r['gain_exact'])
    print('%s: records %d | 1 level ok %d | 2 levels ok %d | worst 2-level margin %s' % (d['summary']['D'], len(recs), ok1, ok2, worst))
