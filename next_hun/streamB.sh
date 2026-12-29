# stream B (round 6): the other three quietest spots, one after another, on 10 cores, beside the runner
cd /c/nat/highly-useful-numbers
for D in 53712 54579 56636; do
  echo "$(date +%H:%M:%S) probe $D (stream B)" >> next_hun/runner.log
  python -u next_hun/probe.py $D --zone 0.0015 --full 0.05 --back 0.6 --stride 25 --workers 10 > next_hun/streamB_$D.out 2>&1
  echo "$(date +%H:%M:%S) done $D (stream B), exit $?: $(head -c 400 next_hun/streamB_$D.out)" >> next_hun/runner.log
done
