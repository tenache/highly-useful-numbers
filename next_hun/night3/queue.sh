#!/usr/bin/env bash
# Night 3 (2026-12-30): Rust probes at growing sizes. For each size: every HCN in a zone, the best level swap of
# three families (full, active = levels 2-4 only, narrow), and how often 2, 3, 5, 7, 11 deviate from the SHCN.
# Question: does the share of HCN that no active-level swap rules out fall with size (Team A's Lemma F says the
# small-prime swaps must die out, so levels 1-4 have to carry the proof)?
# Stops before 07:30, or if the laptop is on battery below 30%.
cd /c/nat/highly-useful-numbers || exit 1
OUT=next_hun/night3; TH=${TH:-18}
battery_ok() {
  powershell -NoProfile -Command '$b=Get-CimInstance Win32_Battery; if ($b.BatteryStatus -eq 2 -or $b.EstimatedChargeRemaining -ge 30) { exit 0 } else { exit 1 }'
}
while read -r D BACK ZONE; do
  [ -z "$D" ] && continue
  if [ -e "$OUT/p$D.json" ]; then continue; fi
  now=$(date +%H%M); if [ "$now" -ge 0730 ] && [ "$now" -lt 1200 ]; then echo "$(date +%H:%M) stop: past 07:30" >> $OUT/queue.log; break; fi
  if ! battery_ok; then echo "$(date +%H:%M) stop: battery low" >> $OUT/queue.log; break; fi
  echo "$(date +%H:%M) start D=$D back=$BACK zone=$ZONE" >> $OUT/queue.log
  ./rust/target/release/hun.exe probe "$D" "$BACK" "$ZONE" "$TH" "$OUT/p$D" > /dev/null 2>> $OUT/queue.log
  echo "$(date +%H:%M) done D=$D: $(grep -o '"active_pass[^}]*"narrow_min_gain": -*[0-9]*' $OUT/p$D.json 2>/dev/null)" >> $OUT/queue.log
done <<'JOBS'
10000 600 300
30000 1000 150
40000 1200 120
60000 1500 80
80000 1800 60
100000 2000 40
130000 2500 30
160000 3000 25
200000 3500 20
JOBS
echo "$(date +%H:%M) queue finished" >> $OUT/queue.log
