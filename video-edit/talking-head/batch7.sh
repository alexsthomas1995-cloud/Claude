cd /tmp/claude-0/-home-user-Claude/7b15c679-4c9f-5d98-8126-09ffb2b5e26d/scratchpad/th
get() { for i in 1 2 3; do curl -sS -L --retry 5 -o "$2" "https://drive.usercontent.google.com/download?id=$1&export=download&confirm=t"; ffprobe -v error -show_entries format=duration -of csv=p=0 "$2" >/dev/null 2>&1 && return 0; echo "bad download $2 retry $i"; sleep 10; done; return 1; }
run() { t=$1; b=$3
  get $2 v/a$t.MP4 & get $4 v/b$b.MOV & wait
  echo "=== ${t}s"; sed "s/\"take\": \"${t}s\"/\"take\": \"$t\"/" cfg${t}s.json > cfg_tmp.json; python3 -I render_take.py cfg${t}s.json 2>&1 | grep -E "sync|kelvin|master|DONE|Error|Traceback"
  rm -f v/a$t.MP4 v/b$b.MOV v/A_$t.wav v/B_$t.wav v/sh_${t}_*.mp4; }
run 1934 14-Enkatn11MwI0MyOPiPrXZxJY9JzKuY 1352 1W87FmVpPVXL5TfIULDzuN2KLpOcfIIBI
run 1935 1Osn5z_Cob6K1yIM86Lehq4spgo2i6LFF 1353 1t5lET4qR62hm76--Qob8aOd-0j6giSTy
run 1937 1-OjviANeI4C7ih_ruYdh-Zlm4CeYlxcm 1355 1ICo59NwmpyK_PvJoiQe-nv22DLzMdOzr
get 1vRC9ntoJZssiUbUZyyWcnFqPBT1ecTF0 v/a1931.MP4 & get 1k7kXENi0f6pc2Tku88baoyO7YcKGuHf6 v/b1349.MOV & wait
echo "=== 1931 (retry)"; python3 -I render_take.py cfg1931.json 2>&1 | grep -E "sync|kelvin|master|DONE|Error|Traceback"
rm -f v/a1931.MP4 v/b1349.MOV v/A_1931.wav v/B_1931.wav v/sh_1931_*.mp4
echo BATCH7-FINISHED
