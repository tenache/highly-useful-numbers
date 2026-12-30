#!/usr/bin/env bash
# Night 4 queue: the jobs night 3 lost in the crash, plus larger sweep sizes, with the lean generator (99f2b99).
# Every job runs under guard.ps1 (killed if free memory < 6 GB, or at 08:40). 12 threads, leaving 4 cores free.
cd /c/nat/highly-useful-numbers || exit 1
OUT=next_hun/night4; TH=${TH:-12}; LOG=$OUT/queue.log
EXE=$(cygpath -w $PWD/rust/target/release/hun.exe); G=$(cygpath -w $PWD/$OUT/guard.ps1)
run() { # name D back zone
  local NAME=$1 D=$2 BACK=$3 ZONE=$4
  [ -e "$OUT/$NAME.json" ] && return 0
  if [ "$(date +%H%M)" -ge 0835 ]; then echo "$(date +%H:%M) stop: past 08:35" >> $LOG; exit 0; fi
  echo "$(date +%H:%M) start $NAME D=$D back=$BACK zone=$ZONE TH=$TH" >> $LOG
  r=$(powershell -NoProfile -File "$G" -Exe "$EXE" -ArgLine "probe $D $BACK $ZONE $TH $(cygpath -w $PWD/$OUT/$NAME)" -ErrFile "$(cygpath -w $PWD/$OUT/$NAME.err)" -StopAt 08:40)
  echo "$(date +%H:%M) done $NAME: $r $(grep -o '"zone_hcn[^,]*\|"active_fail[^,]*\|"narrow_fail[^,]*\|"full_fail[^,]*\|"full_unsure[^,]*\|"active_unsure[^,]*\|"lost_edge[^,]*' $OUT/$NAME.json 2>/dev/null | tr '\n' ' ')" >> $LOG
}
mkdir -p $OUT/sweep
run sweep/b1000000 1000000 150 2
run z100000 100000 2000 1800
run sweep/b1500000 1500000 150 2
run sweep/b2000000 2000000 150 2
run z150000 150000 2400 2200
run z250000 250000 3000 2800
run z400000 400000 3600 3500
run z700000 700000 4800 4700
run z1000000 1000000 5600 5600
echo "$(date +%H:%M) queue finished" >> $LOG
