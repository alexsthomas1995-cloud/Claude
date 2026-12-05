cd /tmp/claude-0/-home-user-Claude/7b15c679-4c9f-5d98-8126-09ffb2b5e26d/scratchpad/th
get() { for i in 1 2 3; do curl -sS -L --retry 5 -o "$2" "https://drive.usercontent.google.com/download?id=$1&export=download&confirm=t"; ffprobe -v error -show_entries format=duration -of csv=p=0 "$2" >/dev/null 2>&1 && return 0; echo "bad download $2 ($(stat -c%s $2)) retry $i"; sleep 10; done; return 1; }
runs() { t=$1; b=$3
  get $2 v/a$t.MP4 & get $4 v/b$b.MOV & wait
  ffprobe -v error v/a$t.MP4 >/dev/null 2>&1 && ffprobe -v error v/b$b.MOV >/dev/null 2>&1 || { echo "DOWNLOAD FAILED ${t}s - STOPPING"; exit 1; }
  echo "=== ${t}s"; python3 -I render_take.py cfg${t}s.json 2>&1 | grep -E "sync|kelvin|master|DONE|Error|Traceback"
  rm -f v/a$t.MP4 v/b$b.MOV v/A_$t.wav v/B_$t.wav v/sh_${t}_*.mp4; }
runs 1935 1QZUHhgEKylpuYFRfBuaycrTam9zfsULT 1353 1LfBtaoJ55Y-rmTObjK89VmYnKYWxsG2S
runs 1937 1r9tMqmIviqfVbAgSM2oRwkZdNokdtlNO 1355 1qiScgiaucNl9K6IvZL1zl9qbD7mgBrmM
