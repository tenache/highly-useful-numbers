#!/usr/bin/env bash
# The level-2 reset that squares 1327, where the maximal prime gap of 34 begins (1327 -> 1361), expected near
# 92,000-93,000 digits. Every HCN to 96,000 digits (hun gen), but exact h only for the rows from 86,000 digits on:
# hcount2 gets a fake "previous run" (the real levels of the earlier rows, h = -1) and counts the rest exactly.
# Record status is exact from 89,000 digits on: every true record has h above every earlier row, so once one
# true record lies in 86,000-89,000 digits the running maximum is the true one. Stops at 08:55.
cd /c/nat/highly-useful-numbers/next_hun/night4 || exit 1
EXE=$(cygpath -w $PWD/bin/hun.exe); G=$(cygpath -w $PWD/guard.ps1); W=$(cygpath -w $PWD); LOG=window96.log
g() { powershell -NoProfile -File "$G" -Exe "$EXE" -ArgLine "$1" -ErrFile "$W\\window96.err" -StopAt 08:55; }
[ -e data/lev96000.npy ] || echo "$(date +%H:%M) gen: $(g "gen 96000 375000 $W\\data\\lev96000.npy 12")" >> $LOG
python -I - <<'PY' >> $LOG
import numpy as np, math
lev = np.load('data/lev96000.npy')
npr = int(lev[:, 0].max()) + 8
lim = int(npr * (math.log(npr) + math.log(math.log(npr)))) + 100
s = np.ones(lim, bool); s[:2] = False
for q in range(2, int(lim ** .5) + 1):
    if s[q]: s[q * q::q] = False
pr = np.nonzero(s)[0][:npr]
cl = np.concatenate([[0.0], np.cumsum(np.log10(pr))])
dg = cl[lev.astype(np.int64)].sum(axis=1)
k = int(np.searchsorted(dg, 86000.0))
np.save('data/lev96000_pre.npy', lev[:k]); np.save('data/h96000_pre.npy', -np.ones(k, np.int64))
print(f'rows {len(lev)}, fake prefix {k} rows (below 86,000 digits), digits at the end {dg[-1]:.1f}')
PY
echo "$(date +%H:%M) hcount2 from 86,000: $(g "hcount2 $W\\data\\lev96000.npy $W\\data\\h96000w.npy 12 $W\\data\\lev96000_pre.npy $W\\data\\h96000_pre.npy")" >> $LOG
echo "$(date +%H:%M) certify 89000-95900: $(g "certify $W\\data\\lev96000.npy $W\\data\\h96000w.npy 89000 95900 $W\\cert_89000_96000.tsv 12")" >> $LOG
echo "$(date +%H:%M) estep 89000-95900: $(g "estep $W\\data\\lev96000.npy $W\\data\\h96000w.npy 89000 95900 $W\\estep_89000_96000.tsv 12")" >> $LOG
HUN_EXHAUSTIVE=2 g "certify $W\\data\\lev96000.npy $W\\data\\h96000w.npy 89000 95900 $W\\cert_ex_89000_96000.tsv 12" >> $LOG
tail -8 window96.err | grep -E "records|steps" >> $LOG
echo "$(date +%H:%M) finished" >> $LOG
