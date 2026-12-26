#!/usr/bin/env bash
# all.sh mode pct spp [shots...] : renders whole shots one job at a time, resumable (existing frames are skipped). Shot order comes from 10_audio/cues.json
P="$(cd "$(dirname "$0")/../.." && pwd)"; m=$1; pc=$2; sp=$3; shift 3; [ $# -gt 0 ] || set -- $(python -c "import json;print(' '.join(s['id'] for s in json.load(open('$P/10_audio/cues.json',encoding='utf8'))['shots']))")
for s in "$@"; do python "$P/13_scripts/run.py" gpu --max 7200 -- -P "$P/13_scripts/film/make.py" -- $m $s ${FR:-all} $pc $sp 2>&1 | grep --line-buffered -vE "^RUN|^WAIT" | sed -u "s/^/$s: /"; done
