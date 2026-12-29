# After the two running probes, stop stream B and extend the ahead-count scan to 60,000-140,000 digits (every 8th step, 18 cores)
cd /c/nat/highly-useful-numbers/next_hun
until grep -q "done 53712 (stream B)" runner.log && grep -q "done 53579" runner.log; do sleep 20; done
taskkill //F //T //PID 11628 > /dev/null 2>&1
echo "$(date +%H:%M:%S) stream B stopped; far scan 60,000-140,000 starts" >> runner.log
M0=fronts_all.npz W=18 python -u fronts.py 60000 140000 8 fronts_far.npz > fronts_far.log 2>&1
echo "$(date +%H:%M:%S) far scan finished" >> runner.log
