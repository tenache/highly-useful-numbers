#!/usr/bin/env bash
# Dense log-spaced sweep, per-step aggregates only (rustA spectrum, .agg mode), 2 threads.
cd /c/Users/thibbard/AppData/Local/Temp/claude/s/477360607333/scratchpad/plan/agentA/
for D in $(python -c "import numpy as np; print(' '.join(str(int(round(v,-1))) for v in np.geomspace(1000,260000,42)))"); do
  [ -e agg/a$D.agg ] && continue
  s=$(date +%s)
  timeout 600 ./agg/hunA.exe spectrum $D $((D+120)) 2 agg/a$D.agg 2>> agg/run.log
  echo "$D $(( $(date +%s) - s ))s $(wc -l < agg/a$D.agg)" >> agg/run.log
done
echo finished >> agg/run.log
