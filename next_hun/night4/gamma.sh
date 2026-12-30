#!/usr/bin/env bash
# Extends Team A's gamma fit (42 sizes, 1,000-260,000 digits, plan3/work_teamA/agg) to 2,000,000 digits:
# the same spectrum .agg runs (window D to D+120 digits) at 10 log-spaced sizes from 300,000 digits, then
# Team A's own analyse_agg.py on all of them. 4 threads, each run under guard.ps1 (stops at 08:40).
cd /c/nat/highly-useful-numbers/next_hun/night4 || exit 1
EXE=$(cygpath -w $PWD/bin/hun_g.exe); G=$(cygpath -w $PWD/guard.ps1); W=$(cygpath -w $PWD)
for D in $(python -c "import numpy as np; print(' '.join(str(int(round(v,-1))) for v in np.geomspace(300000,2000000,10)))"); do
  [ -e gamma/a$D.agg ] && continue
  [ "$(date +%H%M)" -ge 0835 ] && { echo "$(date +%H:%M) stop: past 08:35" >> gamma/run.log; break; }
  echo "$(date +%H:%M) $D: $(powershell -NoProfile -File "$G" -Exe "$EXE" -ArgLine "spectrum $D $((D+120)) 4 $W\\gamma\\a$D.agg" -ErrFile "$W\\gamma\\run.err" -StopAt 08:40)" >> gamma/run.log
done
python -I ../plan3/work_teamA/agg/analyse_agg.py gamma > gamma/fit.txt 2>&1
echo "$(date +%H:%M) finished" >> gamma/run.log
