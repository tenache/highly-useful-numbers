cd /c/nat/highly-useful-numbers
echo "$(date +%H:%M:%S) probe 65801 (direct, no time limit, 10 workers)" >> next_hun/runner.log
python -u next_hun/probe.py 65801 --zone 0.0015 --full 0.05 --back 0.6 --stride 25 --workers 10 > next_hun/probe_65801.out 2>&1
echo "$(date +%H:%M:%S) done 65801 (direct), exit $?: $(head -c 400 next_hun/probe_65801.out)" >> next_hun/runner.log
