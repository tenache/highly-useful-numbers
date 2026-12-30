#!/usr/bin/env bash
# Certificate past Team B's 22,001 digits: every HCN to N digits (hun gen), exact h (hcount2), then a level
# swap with gain >= 0 for every h-record between LO and N digits (hun certify). Each step under guard.ps1.
# usage: certify.sh N [LO] [TH] [PREV]   (PREV: an earlier N whose levels and h are reused)
cd /c/nat/highly-useful-numbers/next_hun/night4 || exit 1
N=$1; LO=${2:-962}; TH=${3:-4}; PREV=${4:-}; LOG=certify.log
EXE=$(cygpath -w $PWD/bin/hun.exe); G=$(cygpath -w $PWD/guard.ps1); W=$(cygpath -w $PWD)
LIM=$(python -c "print(int($N*3.684)+20000)")
g() { powershell -NoProfile -File "$G" -Exe "$EXE" -ArgLine "$1" -ErrFile "$W\\certify.err" -StopAt 08:40; }
[ -e data/lev$N.npy ] || { echo "$(date +%H:%M) gen $N (limit $LIM): $(g "gen $N $LIM $W\\data\\lev$N.npy $TH")" >> $LOG; }
P=""; [ -n "$PREV" ] && P=" $W\\data\\lev$PREV.npy $W\\data\\h$PREV.npy"
[ -e data/h$N.npy ] || { echo "$(date +%H:%M) hcount2 $N${PREV:+ (reusing $PREV)}: $(g "hcount2 $W\\data\\lev$N.npy $W\\data\\h$N.npy $TH$P")" >> $LOG; }
echo "$(date +%H:%M) certify $LO-$N: $(g "certify $W\\data\\lev$N.npy $W\\data\\h$N.npy $LO $N $W\\cert_${LO}_$N.tsv $TH")" >> $LOG
HI=$(python -c "print($N-10)")
echo "$(date +%H:%M) estep $LO-$HI: $(g "estep $W\\data\\lev$N.npy $W\\data\\h$N.npy $LO $HI $W\\estep_${LO}_$N.tsv $TH")" >> $LOG
tail -6 certify.err >> $LOG
