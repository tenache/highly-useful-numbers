#!/usr/bin/env bash
# Harsher worlds: shuffled and stretched gaps (lognormal weights, sigma), memory guard as in stress_all.sh.
cd /c/nat/highly-useful-numbers/next_hun/night5
for S in 0.5 1 2; do for X in 1305.5 3000; do
  HUN_SIGMA=$S python -I price_stress.py 30000 $X 100 0.05 8 >> stress_sigma.txt 2>&1 &
  P=$!
  while kill -0 $P 2>/dev/null; do
    sleep 10
    powershell -NoProfile -Command "\$f=(Get-CimInstance Win32_OperatingSystem).FreePhysicalMemory/1MB; if(\$f -lt 15){Get-CimInstance Win32_Process -Filter \"Name='python.exe'\" | Where-Object {\$_.CommandLine -like '*price_stress*' -or \$_.CommandLine -like '*multiprocessing*'} | ForEach-Object {Stop-Process -Id \$_.ProcessId -Force}; 'KILLED low memory'}" >> stress_sigma.txt
  done
done; done
echo done >> stress_sigma.txt
