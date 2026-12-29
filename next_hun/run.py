# The runner: probes sizes one at a time on 20 cores until the stop time.
#   python next_hun/run.py [--stop 05:30]
# Order of work:
#   1. confirm.txt: written by the runner itself. A probe that leaves an HCN record open (its exact part can't rule
#      it out) is probed again at the same size with a 30% exact part (rule R3), before anything else.
#   2. queue.txt: one probe per line, "D [probe options]"; # lines ignored. I rewrite it between rounds.
#   3. fallback.txt: the map's quiet spots up to 120,000 digits with one random control in four (made by make_fallback),
#      skipping sizes within 1% of one already probed.
# With nothing to do it waits and checks again; it never exits before the stop time on its own.
import os,sys,time,subprocess,argparse,datetime,json,glob
import numpy as np
HERE=os.path.dirname(os.path.abspath(__file__))
F={k:os.path.join(HERE,k+'.txt') for k in ('queue','done','confirm','fallback')};LOG=os.path.join(HERE,'runner.log')
def log(s):
    with open(LOG,'a') as f:f.write(f"{datetime.datetime.now():%H:%M:%S} {s}\n")
def lines(k):return [l.strip() for l in open(F[k],encoding='utf-8-sig')] if os.path.exists(F[k]) else []
def size(l):
    try:return float(l.split()[0])
    except Exception:return None
def make_fallback(maxd=120000):
    spots=[];seen=[]
    for l in open(os.path.join(HERE,'map_quiet_spots.txt')):
        D=size(l)
        if D and D<=maxd and all(abs(D-s)>0.01*s for s in seen):spots.append(D);seen.append(D)
    rng=np.random.default_rng(29);out=[]
    for i,D in enumerate(spots):
        out.append(f"{D:.0f}  # map")
        if i%3==2:out.append(f"{np.exp(rng.uniform(np.log(46000),np.log(maxd))):.0f}  # control")
    open(F['fallback'],'w').write('\n'.join(out)+'\n')
def timeout_for(D):return int(min(4*3600,max(1800,3*600*(D/50000)**2.2)))
def next_job():
    done=set(lines('done'));probed=[size(l) for l in done if size(l)]
    for k in ('confirm','queue'):
        for l in lines(k):
            if l and not l.startswith('#') and l not in done and size(l):return l,k
    for l in lines('fallback'):
        job=l.split('#')[0].strip();D=size(job)
        if D and job not in done and all(abs(D-s)>0.01*s for s in probed):return job,'fallback'+(' control' if 'control' in l else '')
    return None,None
def check_open(job):
    """R3: after a probe, queue a 30% exact-part confirmation for any record its exact part could not rule out."""
    D=size(job)
    if '--full 0.3' in job:return
    for f in glob.glob(os.path.join(HERE,'results',f'probe_{int(D)}_*.json')):
        d=json.load(open(f))
        if any(r['record'] and r.get('gain_exact') is not None and r['gain_exact']<0 for r in d['records']):
            c=f"{int(D)} --full 0.3 --back 0.6 --stride 25 --zone {d['summary']['args']['zone']}"
            if c not in lines('confirm'):
                with open(F['confirm'],'a') as g:g.write(c+'\n')
                log(f"open record at {D:.0f}: confirmation queued")
def main():
    ap=argparse.ArgumentParser();ap.add_argument('--stop',default='05:30');a=ap.parse_args();h,m=map(int,a.stop.split(':'))
    now=datetime.datetime.now();stop=now.replace(hour=h,minute=m,second=0)
    if stop<now:stop+=datetime.timedelta(days=1)
    if not os.path.exists(F['fallback']):make_fallback()
    log(f"runner start (pid {os.getpid()}), stop at {stop:%Y-%m-%d %H:%M}")
    while datetime.datetime.now()<stop:
        job,src=next_job()
        if job is None:time.sleep(60);continue
        D=size(job);log(f"probe {job} (from {src}), timeout {timeout_for(D)}s");t=time.time()
        p=subprocess.Popen([sys.executable,'-u',os.path.join(HERE,'probe.py')]+job.split(),stdout=subprocess.PIPE,stderr=subprocess.PIPE,text=True)
        try:
            out,err=p.communicate(timeout=timeout_for(D))
            msg=(out.strip().splitlines()[0][:400] if out.strip() else 'ERROR '+err[-600:].replace('\n',' | '))
            log(f"done {job} in {time.time()-t:.0f}s, exit {p.returncode}: {msg}")
        except subprocess.TimeoutExpired:
            subprocess.run(['taskkill','/F','/T','/PID',str(p.pid)],capture_output=True);p.communicate()
            log(f"done {job}: TIMEOUT after {time.time()-t:.0f}s, process tree killed")
        with open(F['done'],'a') as f:f.write(job+'\n')
        try:check_open(job)
        except Exception as e:log(f"check_open failed: {e}")
    log("runner stop")
if __name__=='__main__':main()
