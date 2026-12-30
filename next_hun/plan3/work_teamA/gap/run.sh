#!/usr/bin/env bash
# Synthetic prime gaps after 271 (R1b jump test). Window 5200-13500 digits, where y = x^0.585 crosses 250-420.
cd /c/Users/thibbard/AppData/Local/Temp/claude/s/477360607333/scratchpad/plan/agentA/
for G in none 272,306 272,330 272,366 272,400; do
  s=$(date +%s)
  if [ $G = none ]; then ./agg/hunG.exe spectrum 5200 13500 2 gap/g_none.agg 2>> gap/run.log
  else HUN_GAP=$G ./agg/hunG.exe spectrum 5200 13500 2 gap/g_${G/,/_}.agg 2>> gap/run.log; fi
  echo "$G $(( $(date +%s) - s ))s" >> gap/run.log
done
echo finished >> gap/run.log
