"""Run one stage at a time in this folder. Publish only verified bounds."""
from pathlib import Path
from datetime import datetime
import subprocess as sub
import json,sys,os,time,shutil
if not __debug__: raise RuntimeError("Run without -O.")
HERE=Path(__file__).resolve().parent
G=1024**3

def available():
    if os.name!="nt": return None
    import ctypes as c
    class Memory(c.Structure):
        _fields_=[('size',c.c_uint32),('load',c.c_uint32)]+[(s,c.c_uint64) for s in
                  ['physical','free','page','pagefree','virtual','virtualfree','other']]
    mem=Memory()
    mem.size=c.sizeof(mem)
    if c.windll.kernel32.GlobalMemoryStatusEx(c.byref(mem)): return mem.free
    return None

def publish(message):
    checks=[]
    for f in HERE.glob("audit_*.json"):
        if '.partial' in f.name: continue
        checked=json.loads(f.read_text())
        K=checked['checked']
        stats=json.loads((HERE/("scan_%d.json"%K)).read_text())
        assert stats['K']==K and checked['hcn']==stats['hcn']
        assert checked['covered']+len(checked['uncovered'])==stats['targets']
        if not checked['uncovered']: checks.append((K,stats))
    lines=["# Complete layer checks","",message,""]
    if checks:
        checks.sort()
        K,top=checks[-1]
        lines.extend([f"Latest complete result covers every positive integer through **{top['guaranteed_digits']:,} decimal digits**.",
            f"The HCN table is complete by support through {K:,} distinct primes and can include larger numbers.",
            "The 107 double records through 961 digits are unchanged. Finiteness remains open.",
            "", "| Support limit | Safe decimal digits | HCN including 1 | Certified stalks from 10,000 | Largest chosen offset |",
            "| ---: | ---: | ---: | ---: | ---: |"])
        for K,row in checks:
            lines.append(f"| {K:,} | {row['guaranteed_digits']:,} | {row['hcn']:,} | {row['targets']:,} | {row['max_offset']:,} |")
        lines+=["","The first 9,999 support sizes agree with the original million-digit table.",
                "The remaining stalks have individual witnesses. See README.md for assumptions and reproduction."]
    path=HERE/'RESULTS.md'
    tmp=HERE/'RESULTS.partial.md'
    tmp.write_text('\n'.join(lines)+'\n',encoding="utf-8")
    os.replace(tmp,path)
    print(datetime.now().isoformat(timespec='seconds'),message,flush=True)

def stage(K,step,limit):
    if time.time()>limit-30: raise TimeoutError("Reached the time limit.")
    ram=available()
    if ram is not None and ram<8*G: raise RuntimeError('Less than 8 GiB available.')
    if shutil.disk_usage(HERE).free<2*G: raise RuntimeError('Less than 2 GiB available on disk.')
    log=HERE/("%s_%d.log"%(step,K))
    publish("Checking support limit %s with %s.py."%(f"{K:,}",step))
    flags=sub.BELOW_NORMAL_PRIORITY_CLASS|sub.CREATE_NO_WINDOW if os.name=='nt' else 0
    with log.open("a",encoding="utf-8") as out:
        proc=sub.Popen([sys.executable,'-I','-B',str(HERE/(step+'.py')),str(K)],
                       cwd=HERE,stdout=out,stderr=sub.STDOUT,creationflags=flags)
        try:
            while True:
                left=limit-time.time()
                if left<=0: raise TimeoutError("Reached the time limit.")
                remaining=available()
                if remaining is not None and remaining<6*G:
                    raise RuntimeError("Stopped to leave memory available.")
                try:
                    code=proc.wait(timeout=min(8,left))
                    break
                except sub.TimeoutExpired: pass
        finally:
            if proc.poll() is None:
                proc.terminate()
                proc.wait()
    if code: raise RuntimeError("Check %s, exit %s."%(log.name,code))

def execute(K,step,limit):
    for attempt in range(3):
        while True:
            if time.time()>limit-60: raise TimeoutError("Reached the time limit.")
            free=available()
            if free is None or free>=(12 if K<=4000000 else 20)*G: break
            time.sleep(min(60,limit-time.time()))
        try: return stage(K,step,limit)
        except RuntimeError as err:
            if "memory" not in str(err) or attempt==2: raise
            publish("Waiting for memory before retrying %s for %s."%(step,K))
            time.sleep(max(0,min(180,limit-time.time())))
def run(args):
    until=datetime.fromisoformat(args[0])
    if until.tzinfo is None: raise ValueError('Specify a UTC offset')
    for s in args[1:]:
        K=int(s)
        if not (HERE/("support_%d.npz"%K)).exists(): execute(K,"fast",until.timestamp())
        if not (HERE/("scan_%d.json"%K)).exists(): execute(K,"scan",until.timestamp())
        if not (HERE/("audit_%d.json"%K)).exists(): execute(K,"verify",until.timestamp())
        checks=json.loads((HERE/("audit_%d.json"%K)).read_text())
        if checks['uncovered']:
            publish("The simple test has unresolved stalks at support limit %s. See audit_%d.json."%(f"{K:,}",K))
            return
        publish("Completed the checks through support %s."%f"{K:,}")
    publish("All requested stages finished.")
if __name__=="__main__":
    try: run(sys.argv[1:])
    except Exception as exc:
        publish("Paused. "+str(exc))
        raise
