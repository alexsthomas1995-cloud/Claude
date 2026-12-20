#!/usr/bin/env bash
# preview.sh <video.mp4> [jpg_time]  -> "PREVIEW <name>.mp4" (<9 MB, 720p, 2-pass) + "PREVIEW <name>.jpg" next to it.
# Works for 9:16 (720x1280) and 16:9 (1280x720); names may contain spaces.
set -euo pipefail
V=$1; T=${2:-4}; D=$(dirname "$V"); N=$(basename "$V" .mp4)
d=$(ffprobe -v error -show_entries format=duration -of csv=p=0 "$V")
w=$(ffprobe -v error -select_streams v:0 -show_entries stream=width,height -of csv=p=0 "$V")
case $(python3 -c "w,h=map(int,'$w'.split(','));print('v' if h>w else 'h')") in v) S=720:1280; J=540:960;; *) S=1280:720; J=1280:720;; esac
ab=96; [ "${d%.*}" -gt 300 ] && ab=64
vb=$(python3 -c "print(max(60,int((8.4*8*1024*1024/$d - ${ab}000)/1000)))")
L=$(mktemp -d)
ffmpeg -nostdin -v error -y -i "$V" -vf scale=$S -c:v libx264 -b:v ${vb}k -pass 1 -passlogfile "$L/p" -an -f mp4 /dev/null
ffmpeg -nostdin -v error -y -i "$V" -vf scale=$S -c:v libx264 -b:v ${vb}k -pass 2 -passlogfile "$L/p" -c:a aac -b:a ${ab}k -movflags +faststart "$D/PREVIEW $N.mp4"
ffmpeg -nostdin -v error -y -ss "$T" -i "$V" -frames:v 1 -vf scale=$J -q:v 3 "$D/PREVIEW $N.jpg"
python3 "$(dirname "$0")/cutgate.py" derive "$V" "$D/PREVIEW $N.mp4" >/dev/null || echo "CUTGATE: preview not registered (source not passed)"
rm -rf "$L"; ls -l "$D/PREVIEW $N.mp4" "$D/PREVIEW $N.jpg" | awk '{print $5, $9, $10, $11, $12, $13}'
