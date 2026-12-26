#!/usr/bin/env bash
# waits for the finished film, then makes a copy small enough to post and puts it in the repo folder
P="$(cd "$(dirname "$0")/../.." && pwd)"; cd "$P"; O=12_final_renders/THE_LAST_CHRISTMAS_DELIVERY.mp4; t0=$(stat -c %Y $O)
for i in $(seq 200); do n=$(find 12_final_renders/frames -name '[0-9][0-9][0-9][0-9].jpg' | wc -l); [ "$(stat -c %Y $O)" != "$t0" ] && [ "$n" -ge 2702 ] && ffprobe -v error -show_entries format=duration -of csv=p=0 $O > /dev/null 2>&1 && break; sleep 15; done; sleep 5
ffmpeg -v error -y -i $O -c:v libx264 -preset slow -crf 23 -maxrate 6M -bufsize 12M -pix_fmt yuv420p -c:a aac -b:a 192k -movflags +faststart github/media/the_last_christmas_delivery.mp4; ls -la $O github/media/the_last_christmas_delivery.mp4 | awk '{print $5,$9}'; ffprobe -v error -show_entries stream=width,height,duration -of csv=p=0 github/media/the_last_christmas_delivery.mp4
