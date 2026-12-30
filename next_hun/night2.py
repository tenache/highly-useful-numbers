"""Overnight queue for PLAN2.md: probe.py at each size, narrow-swap check after each, neighbours of any failure first."""
import os, sys, json, glob, subprocess, datetime as dt
HERE = os.path.dirname(os.path.abspath(__file__)); OUT = os.path.join(HERE, 'results_sq'); J = os.path.join(OUT, 'journal.md')
STOP_START = dt.time(6, 30)
queue = [23537, 23735, 22979, 25500, 65801, 9103, 10512, 12645, 19425, 20315, 21036, 21127, 28209, 36766,
         45500, 48650, 50700, 51400, 52518, 53579, 53712, 64291, 81880, 104265]
done = {7202} | ({int(json.loads(l)['D']) for l in open(os.path.join(OUT, 'probes.jsonl'))} if os.path.exists(os.path.join(OUT, 'probes.jsonl')) else set())
WORKERS = os.environ.get('NIGHT_WORKERS', '20')
quiet = [int(l.split()[0]) for l in open(os.path.join(HERE, 'map_quiet_spots.txt')) if l.strip()]
quiet = [d for d in quiet if 46000 < d <= 120000]
def log(s):
    with open(J, 'a', encoding='utf-8') as f: f.write(s + '\n')
def near(d): return any(abs(d - x) / x < 0.003 for x in done)
log(f"\n## Run started {dt.datetime.now():%Y-%m-%d %H:%M}")
while True:
    now = dt.datetime.now()
    if dt.time(5, 0) < now.time() < dt.time(12, 0) and now.time() > STOP_START: log(f"- {now:%H:%M} stop: no new probe after 06:30"); break
    if not queue:
        nxt = [d for d in quiet if not near(d)]
        if not nxt: log(f"- {now:%H:%M} queue empty"); break
        queue.append(nxt[0])
    D = queue.pop(0)
    if near(D): continue
    if dt.time(4, 30) < dt.datetime.now().time() < dt.time(12, 0) and D > 60000: log(f"- skipped {D}: too big to finish by 07:00"); continue
    t0 = dt.datetime.now()
    r = subprocess.run([sys.executable, os.path.join(HERE, 'probe.py'), str(D), '--out', OUT, '--workers', WORKERS], capture_output=True, text=True)
    done.add(D)
    f = sorted(glob.glob(os.path.join(OUT, f'probe_{int(D)}_*.json')), key=os.path.getmtime)
    if r.returncode or not f: log(f"- {t0:%H:%M} {D} FAILED: {r.stderr[-300:]!r}"); continue
    recs = [x for x in json.load(open(f[-1]))['records'] if x['record'] and x.get('gain_exact') is not None]
    if not recs: log(f"- {t0:%H:%M} {D}: no records tested"); continue
    worst = min(recs, key=lambda x: x['gain_exact'])
    nar = [x for x in recs if x.get('gain_exact_narrow') is not None]
    wn = min(nar, key=lambda x: x['gain_exact_narrow']) if nar else None
    bad = [x for x in recs if x['certain'] and (x.get('gain_exact_narrow') is None or x['gain_exact_narrow'] < 0)]
    sqneg = sum(1 for x in recs if x.get('gain_exact_sq') is not None and x['gain_exact_sq'] < 0)
    log(f"- {t0:%H:%M} {D} digits, {len(recs)} records, {(dt.datetime.now()-t0).seconds//60} min | worst full gain {worst['gain_exact']} {worst['swap_exact']} (lost {worst.get('lost_exact')})"
        f" | worst narrow gain {wn['gain_exact_narrow'] if wn else None} {wn['swap_exact_narrow'] if wn else ''} | narrow fails {len(bad)} | squares-only < 0: {sqneg}")
    if bad:
        for x in sorted(bad, key=lambda x: x['gain_exact_narrow'] if x.get('gain_exact_narrow') is not None else -1e9)[:1]:
            for d in (int(x['digits'] * 0.995), int(x['digits'] * 1.005)):
                if not near(d): queue.insert(0, d)
        log(f"  - narrow swap fails here: probing 0.5% either side next")
log(f"## Run ended {dt.datetime.now():%Y-%m-%d %H:%M}")
