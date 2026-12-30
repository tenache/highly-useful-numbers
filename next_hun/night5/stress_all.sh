#!/usr/bin/env bash
# Price-model stress test at several sizes; memory guard kills the workers if free RAM < 15 GB.
cd /c/nat/highly-useful-numbers/next_hun/night5
for X in 1305.5 3000 6000 12000; do
  python -I price_stress.py 30000 $X 200 0.05 8 >> stress_all.txt 2>&1 &
  P=$!
  while kill -0 $P 2>/dev/null; do
    sleep 15
    powershell -NoProfile -Command "\$f=(Get-CimInstance Win32_OperatingSystem).FreePhysicalMemory/1MB; if(\$f -lt 15){Get-CimInstance Win32_Process -Filter \"Name='python.exe'\" | Where-Object {\$_.CommandLine -like '*price_stress*' -or \$_.CommandLine -like '*multiprocessing*'} | ForEach-Object {Stop-Process -Id \$_.ProcessId -Force}; 'KILLED low memory at $X'}" >> stress_all.txt
  done
done
echo done >> stress_all.txt
