cd /tmp/claude-0/-home-user-Claude/7b15c679-4c9f-5d98-8126-09ffb2b5e26d/scratchpad/th
declare -A AID=([1931]=1yLI8OzS44ZycOykUJbRgh81XxtRAcKHQ [1935]=1QZUHhgEKylpuYFRfBuaycrTam9zfsULT [1937]=1r9tMqmIviqfVbAgSM2oRwkZdNokdtlNO [1938]=11HBObtmobilfoBL3yVxZTAwS20541XVZ [1939]=1qalPIZGZpwo4KA6EF9_iF-hmmPNefBAc)
declare -A BID=([1349]=1JlMRs6wAwt-YvaVozlVtc_jFhZjOpAyC [1353]=1LfBtaoJ55Y-rmTObjK89VmYnKYWxsG2S [1355]=1qiScgiaucNl9K6IvZL1zl9qbD7mgBrmM [1356]=1xqCzf7anTtznnmN-nAM4xT6WEyvtcSNs [1357]=1rsA53xPuUMjxxDNOcF25mbrBFf_oj0oQ)
declare -A PAIR=([1931]=1349 [1935]=1353 [1937]=1355 [1938]=1356 [1939]=1357)
get() { # id out
  for i in 1 2 3 4 5 6; do
    curl -sS -L --retry 5 -C - -o "$2" "https://drive.usercontent.google.com/download?id=$1&export=download&confirm=t"
    ffprobe -v error -show_entries format=duration -of csv=p=0 "$2" >/dev/null 2>&1 && return 0
    echo "retry $i for $2 (size $(stat -c%s $2 2>/dev/null))"; sleep 5
  done; return 1
}
for t in 1935 1937 1938 1939 1931; do
  b=${PAIR[$t]}
  get ${AID[$t]} v/a$t.MP4 && get ${BID[$b]} v/b$b.MOV || { echo "DOWNLOAD FAILED $t"; continue; }
  echo "=== $t (camB $b)"; python3 -I render_take.py cfg$t.json 2>&1 | grep -E "sync|keep|master|DONE|Error|Traceback|error"
  rm -f v/a$t.MP4 v/b$b.MOV v/A_$t.wav v/B_$t.wav v/sh_${t}_*.mp4
done
echo BATCH2-FINISHED
