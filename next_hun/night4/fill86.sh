#!/usr/bin/env bash
# Closes 70,000-89,000 digits: exact h for the rows from 70,000 to 86,000 digits (hcount2, reusing h to 70,000),
# joined with the window's h (from 86,000 on), so h is exact for every row to 96,000 digits. Then certify and
# estep from 69,900 to 89,100 digits, and the C3 test on every level-2 reset from 962 to 95,900. Stops at 08:55.
cd /c/nat/highly-useful-numbers/next_hun/night4 || exit 1
EXE=$(cygpath -w $PWD/bin/hun.exe); G=$(cygpath -w $PWD/guard.ps1); W=$(cygpath -w $PWD); LOG=fill86.log
g() { powershell -NoProfile -File "$G" -Exe "$EXE" -ArgLine "$1" -ErrFile "$W\\fill86.err" -StopAt 08:55; }
python -I -c "
import numpy as np
lev=np.load('data/lev96000.npy'); pre=np.load('data/h96000_pre.npy'); k=len(pre)
np.save('data/lev86.npy', lev[:k]); print('rows below 86,000 digits:', k)" >> $LOG
echo "$(date +%H:%M) hcount2 70,000-86,000: $(g "hcount2 $W\\data\\lev86.npy $W\\data\\h86.npy 22 $W\\data\\lev70000.npy $W\\data\\h70000.npy")" >> $LOG
python -I -c "
import numpy as np
h86=np.load('data/h86.npy'); hw=np.load('data/h96000w.npy'); k=len(h86)
assert (hw[:k]==-1).all() and (hw[k:]>=0).all()
np.save('data/h96000.npy', np.concatenate([h86, hw[k:]])); print('joined h:', k, '+', len(hw)-k)" >> $LOG || exit 1
echo "$(date +%H:%M) certify 69900-89100: $(g "certify $W\\data\\lev96000.npy $W\\data\\h96000.npy 69900 89100 $W\\cert_69900_89000.tsv 22")" >> $LOG
echo "$(date +%H:%M) estep 69900-89100: $(g "estep $W\\data\\lev96000.npy $W\\data\\h96000.npy 69900 89100 $W\\estep_69900_89000.tsv 22")" >> $LOG
HUN_EXHAUSTIVE=2 g "certify $W\\data\\lev96000.npy $W\\data\\h96000.npy 962 95900 $W\\cert_ex_962_96000.tsv 22" >> $LOG
python -I c3_resets.py 96000 > c3_96000.txt 2>&1
python -I verify_sample.py 96000 cert_69900_89000.tsv 60 >> $LOG 2>&1
tail -10 fill86.err | grep -E "records|steps" >> $LOG
echo "$(date +%H:%M) finished" >> $LOG
