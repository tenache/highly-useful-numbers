#!/usr/bin/env bash
# Night 3, second queue (starts when queue.sh has finished). Two parts:
#  A. Benefit sweep: small windows at log-spaced sizes; *_steps.tsv gives the largest benefit per superior step,
#     to fit gamma in  max benefit ~ x^-gamma  (Team A, round 3: RH settles C3 if gamma < theta/2 = 0.29).
#  B. Big zones (about two level-2 spacings each) for the share of HCN that no active-level swap rules out.
# Stops before 07:30, or if the laptop is on battery below 30%.
cd /c/nat/highly-useful-numbers || exit 1
OUT=next_hun/night3; TH=${TH:-18}
until grep -q "queue finished\|stop:" $OUT/queue.log 2>/dev/null; do sleep 30; done
battery_ok() {
  powershell -NoProfile -Command '$b=Get-CimInstance Win32_Battery; if ($b.BatteryStatus -eq 2 -or $b.EstimatedChargeRemaining -ge 30) { exit 0 } else { exit 1 }'
}
run() { # name D back zone
  local NAME=$1 D=$2 BACK=$3 ZONE=$4
  [ -e "$OUT/$NAME.json" ] && return 0
  now=$(date +%H%M); if [ "$now" -ge 0730 ] && [ "$now" -lt 1200 ]; then echo "$(date +%H:%M) stop: past 07:30" >> $OUT/queue2.log; exit 0; fi
  if ! battery_ok; then echo "$(date +%H:%M) stop: battery low" >> $OUT/queue2.log; exit 0; fi
  echo "$(date +%H:%M) start $NAME D=$D back=$BACK zone=$ZONE" >> $OUT/queue2.log
  ./rust/target/release/hun.exe probe "$D" "$BACK" "$ZONE" "$TH" "$OUT/$NAME" > /dev/null 2>> $OUT/queue2.log
  echo "$(date +%H:%M) done $NAME: $(grep -o '"zone_hcn[^,]*\|"active_fail[^,]*\|"narrow_fail[^,]*\|"full_fail[^,]*' $OUT/$NAME.json 2>/dev/null | tr '\n' ' ')" >> $OUT/queue2.log
}
mkdir -p $OUT/sweep
for D in 2000 3000 5000 7000 10000 15000 20000 30000 50000 70000 100000 150000 200000 300000 500000 700000 1000000; do
  run sweep/b$D $D 150 2
done
while read -r D BACK ZONE; do run z$D $D $BACK $ZONE; done <<'JOBS'
100000 2000 1800
150000 2400 2200
250000 3000 2800
400000 3600 3500
700000 4800 4700
1000000 5600 5600
JOBS
echo "$(date +%H:%M) queue2 finished" >> $OUT/queue2.log
