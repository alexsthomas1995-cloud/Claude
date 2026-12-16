#!/bin/bash
# batch1121.sh <workdir> — renders the 11-21 takes (cfg/a*.json): edit, music, 720p preview (<9 MB), 540x960 poster.
set -e
W=$1; H=$(cd "$(dirname "$0")" && pwd); cd "$W"
for i in ${TAKES:-3 4 5 6 7}; do
  C=$H/cfg/a$i.json
  slug=$(python3 -c "import json;print(json.load(open('$C'))['slug'])"); mus=$(python3 -c "import json;print(json.load(open('$C'))['music'])")
  python3 "$H/render_short.py" . "$C"
  off=4; [ "$mus" = m1 ] && off=8
  vb=$(python3 -c "import json;print(json.load(open('$C')).get('base_from','o$i'))")
  python3 "$H/../talking-head/add_music.py" o${i}_nomusic.mp4 ${vb}_voice.wav "$H/../talking-head/music/$mus.mp3" "${slug}_v1.mp4" $off </dev/null
  d=$(ffprobe -v error -show_entries format=duration -of csv=p=0 "${slug}_v1.mp4"); vb=$(python3 -c "print(int(8.4*8*1024/$d - 96))")
  ffmpeg -nostdin -v error -y -i "${slug}_v1.mp4" -vf scale=720:1280 -c:v libx264 -preset slow -b:v ${vb}k -pass 1 -passlogfile p$i -an -f mp4 /dev/null
  ffmpeg -nostdin -v error -y -i "${slug}_v1.mp4" -vf scale=720:1280 -c:v libx264 -preset slow -b:v ${vb}k -pass 2 -passlogfile p$i -pix_fmt yuv420p -c:a aac -b:a 96k -movflags +faststart "PREVIEW ${slug}_v1.mp4"
  ffmpeg -nostdin -v error -y -ss 1.2 -i "${slug}_v1.mp4" -frames:v 1 -vf scale=540:960 -q:v 3 "PREVIEW ${slug}_v1.jpg"
  echo "DONE a$i $slug $d"
done
