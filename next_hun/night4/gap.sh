#!/usr/bin/env bash
# Team A's synthetic-gap test (R1b, jump form) four times further out: remove the primes after 997 up to
# 1030, 1060 or 1090 (next prime 1031, 1061, 1091: gaps 34, 64, 94; natural gaps near 1000 are about 7),
# plus a control run, over 57,000-70,500 digits, where y = x^0.585 crosses 985-1,100.
# Waits for the gamma sweep to free its 4 threads. Each run under guard.ps1 (stops at 08:40).
cd /c/nat/highly-useful-numbers/next_hun/night4 || exit 1
until grep -q finished gamma/run.log 2>/dev/null; do sleep 20; done
EXE=$(cygpath -w $PWD/bin/hun_gap.exe); G=$(cygpath -w $PWD/guard.ps1); W=$(cygpath -w $PWD)
for GP in none 998,1030 998,1060 998,1090; do
  [ "$(date +%H%M)" -ge 0830 ] && { echo "$(date +%H:%M) stop: past 08:30" >> gap/run.log; break; }
  NAME=${GP/,/_}
  [ -e gap/g_$NAME.agg ] && continue
  if [ $GP = none ]; then unset HUN_GAP; else export HUN_GAP=$GP; fi
  echo "$(date +%H:%M) $GP: $(powershell -NoProfile -File "$G" -Exe "$EXE" -ArgLine "spectrum 57000 70500 4 $W\\gap\\g_$NAME.agg" -ErrFile "$W\\gap\\run.err" -StopAt 08:40)" >> gap/run.log
done
python -I gap/analyse_gap.py gap > gap/result.txt 2>&1
echo "$(date +%H:%M) finished" >> gap/run.log
