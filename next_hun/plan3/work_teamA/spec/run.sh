#!/usr/bin/env bash
cd /c/Users/thibbard/AppData/Local/Temp/claude/s/477360607333/scratchpad/plan/agentA/
for D in 1000 1500 2000 3000 5000 7000 10000 15000 20000 30000 50000 70000 100000 150000 200000 300000 500000; do
  [ -e spec/s$D.txt ] && [ $D != 2000 ] && continue
  s=$(date +%s)
  timeout 900 ./rustA/target/release/hun.exe spectrum $D $((D+300)) 2 spec/s$D.txt 2>> spec/run.log
  echo "$D $(( $(date +%s) - s ))s $(wc -l < spec/s$D.txt)" >> spec/run.log
done
echo finished >> spec/run.log
