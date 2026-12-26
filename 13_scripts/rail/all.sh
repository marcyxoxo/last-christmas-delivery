#!/bin/bash
# build + shoot in one go: all.sh "<build scripts>" "<shot script>" <prefix> <samples> <pct> <views...>
P="$(cd "$(dirname "$0")/../.." && pwd)"; R=$P/11_preview_renders/rail; B=$1; S=$2; pre=$3; smp=$4; pct=$5; shift 5
for b in $B; do python $P/13_scripts/run.py cpu --max 290 -- -P $P/13_scripts/rail/$b.py | tail -2; done
python $P/13_scripts/run.py gpu --max 295 -- -P $P/13_scripts/rail/$S.py -- $pre $smp $pct "$@"
f=""; for v in "$@"; do case $v in *=*) ;; *) f="$f $R/${pre}_$v.png";; esac; done; python $P/13_scripts/rail/sheet.py $R/_s.png 760 $f; echo ALLDONE
