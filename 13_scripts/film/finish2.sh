#!/usr/bin/env bash
P="$(cd "$(dirname "$0")/../.." && pwd)"; cd "$P"; F=12_final_renders/frames; cnt(){ find $F -name '[0-9][0-9][0-9][0-9].jpg' | wc -l; }; last=-1; idle=0
while [ "$(cnt)" -lt 2702 ] && [ $idle -lt 30 ]; do n=$(cnt); [ "$n" = "$last" ] && idle=$((idle+1)) || idle=0; last=$n; sleep 30; done
[ "$(cnt)" -lt 2702 ] && bash 13_scripts/film/all.sh final 100 16 > 11_preview_renders/_fill2.txt 2>&1
echo "frames $(cnt)"; python 13_scripts/film/cut.py final | cut -c1-220; python 13_scripts/film/cut.py sheet final 1 | tail -1; cp 11_preview_renders/final_contact.jpg 12_final_renders/contact_sheet.jpg
for q in S01:80 S02:13 S04:24 S06:24 K1:12 K2:9 K3:56 K3:92; do s=${q%%:*}; cp "$F/$s/$(printf %04d ${q#*:}).jpg" "12_final_renders/stills/${s}_${q#*:}.jpg"; done
