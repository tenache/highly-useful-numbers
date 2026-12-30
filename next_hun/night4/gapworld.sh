#!/usr/bin/env bash
# Does a highly useful number appear in a world with a prime gap? (Team A tested the gap-60 world after 271 to
# 9,300 digits with squares.) Here: the real world, gap 60 (primes 272-330 removed) and gap 130 (272-400), every
# HCN to 13,500 digits, exact h, then hun certify on every record from 5,000 digits (normal: is each ruled out?
# exhaustive without the full family: each record's best active gain, the small-prime-free test of C3).
cd /c/nat/highly-useful-numbers/next_hun/night4 || exit 1
EXE=$(cygpath -w $PWD/bin/hun_w.exe); G=$(cygpath -w $PWD/guard.ps1); W=$(cygpath -w $PWD)
g() { powershell -NoProfile -File "$G" -Exe "$EXE" -ArgLine "$1" -ErrFile "$W\\gapworld\\run.err" -StopAt 08:40; }
for GP in none 272,330 272,400; do
  N=${GP/,/_}
  if [ $GP = none ]; then unset HUN_GAP; else export HUN_GAP=$GP; fi
  echo "$(date +%H:%M) $GP gen: $(g "gen 13500 70000 $W\\gapworld\\lev_$N.npy 4")" >> gapworld/run.log
  echo "$(date +%H:%M) $GP hcount2: $(g "hcount2 $W\\gapworld\\lev_$N.npy $W\\gapworld\\h_$N.npy 4")" >> gapworld/run.log
  echo "$(date +%H:%M) $GP certify: $(g "certify $W\\gapworld\\lev_$N.npy $W\\gapworld\\h_$N.npy 5000 13400 $W\\gapworld\\cert_$N.tsv 4")" >> gapworld/run.log
  HUN_EXHAUSTIVE=2 g "certify $W\\gapworld\\lev_$N.npy $W\\gapworld\\h_$N.npy 5000 13400 $W\\gapworld\\certex_$N.tsv 4" > /dev/null
  tail -3 gapworld/run.err | grep -E "records" >> gapworld/run.log
done
echo "$(date +%H:%M) finished" >> gapworld/run.log
