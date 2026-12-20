#!/bin/bash
# prev.sh name : PREVIEW mp4 (<9MB, 720x1280, 2-pass) + jpg 540x960
n=$1; d=$(ffprobe -v error -show_entries format=duration -of csv=p=0 $n.mp4)
vb=$(python3 -c "print(int((8.3*8*1024*1024/$d - 96000)/1000))")
cd out
ffmpeg -v error -y -i ../$n.mp4 -vf scale=720:1280 -c:v libx264 -b:v ${vb}k -pass 1 -passlogfile p_$n -an -f mp4 /dev/null
ffmpeg -v error -y -i ../$n.mp4 -vf scale=720:1280 -c:v libx264 -b:v ${vb}k -pass 2 -passlogfile p_$n -c:a aac -b:a 96k -movflags +faststart "PREVIEW $n.mp4"
ffmpeg -v error -y -ss 4 -i ../$n.mp4 -frames:v 1 -vf scale=540:960 -q:v 3 "PREVIEW $n.jpg"
python3 "$(dirname "$(readlink -f "$0")")/../../tools/cutgate.py" derive ../$n.mp4 "PREVIEW $n.mp4" >/dev/null || echo "CUTGATE: preview not registered"
rm -f p_$n*; ls -l "PREVIEW $n.mp4" "PREVIEW $n.jpg"
