n=$1; id=$2; d=/tmp/claude-0/-home-user-Claude/7b15c679-4c9f-5d98-8126-09ffb2b5e26d/scratchpad/th
curl -sS -L --retry 4 -o $d/a$n.MP4 "https://drive.usercontent.google.com/download?id=$id&export=download&confirm=t" && \
ffprobe -v error -show_entries format=duration:stream=codec_name,width,height,r_frame_rate,channels,sample_rate -of compact $d/a$n.MP4 > $d/aud/meta$n.txt && \
ffmpeg -v error -y -i $d/a$n.MP4 -vn -ac 1 -ar 16000 $d/aud/a$n.wav && rm $d/a$n.MP4 && echo "done $n"
