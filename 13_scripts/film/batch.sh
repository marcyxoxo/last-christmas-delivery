#!/usr/bin/env bash
# batch.sh mode pct spp "S02:2,30,54" "S04:5,20" ... : one queue job per shot, then a contact sheet per shot
P="$(cd "$(dirname "$0")/../.." && pwd)"; m=$1; pc=$2; sp=$3; shift 3
for q in "$@"; do s=${q%%:*}; f=${q#*:}; python "$P/13_scripts/run.py" gpu --max 420 -- -P "$P/13_scripts/film/make.py" -- $m $s $f $pc $sp 2>&1 | grep -vE "^RUN" | sed "s/^/$s: /"; if [ $m = test ]; then a=(); for i in ${f//,/ }; do a+=("$P/11_preview_renders/shots/$s/$(printf %04d $i).png"); done; python "$P/13_scripts/sheet.py" "$P/11_preview_renders/shots/$s.jpg" 2 800 "${a[@]}" 2>&1 | tail -1; fi; done
