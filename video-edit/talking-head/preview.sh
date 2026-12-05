# preview.sh: review-page copies (~12 MB, 720x1280) + posters from the *_v6_music.mp4 masters
cd /tmp/claude-0/s/462456470915/scratchpad/th
for f in out6/*_v6_music.mp4; do
  n=$(basename $f _v6_music.mp4); d=$(ffprobe -v error -show_entries format=duration -of csv=p=0 $f)
  vb=$(python3 -c "print(int(11.5*8192/$d-128))")
  ffmpeg -v error -y -i $f -vf scale=720:1280 -c:v libx264 -preset medium -b:v ${vb}k -maxrate $((vb*2))k -bufsize $((vb*2))k -c:a aac -b:a 128k -movflags +faststart ../review/v/$n.mp4 </dev/null
  ffmpeg -v error -y -ss 1.2 -i $f -frames:v 1 -vf scale=360:640 -q:v 4 ../review/p/$n.jpg </dev/null
  echo "$n $(stat -c%s ../review/v/$n.mp4)"
done
