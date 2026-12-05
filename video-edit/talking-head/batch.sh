cd /tmp/claude-0/-home-user-Claude/7b15c679-4c9f-5d98-8126-09ffb2b5e26d/scratchpad/th
declare -A AID=([1931]=1yLI8OzS44ZycOykUJbRgh81XxtRAcKHQ [1932]=1mXcVzefwHwfw0cgNpXomXcbmsZ5LLHRF [1933]=1r17bZ9CZ9DdVkpeIg8AElhJ7TgDdQW_4 [1934]=139RhitVTxxOQBYMqhYJAIC_Q7L34GJH5 [1935]=1QZUHhgEKylpuYFRfBuaycrTam9zfsULT [1937]=1r9tMqmIviqfVbAgSM2oRwkZdNokdtlNO [1938]=11HBObtmobilfoBL3yVxZTAwS20541XVZ [1939]=1qalPIZGZpwo4KA6EF9_iF-hmmPNefBAc)
declare -A BID=([1349]=1JlMRs6wAwt-YvaVozlVtc_jFhZjOpAyC [1350]=1vN7ZGpMh1Jbc6wWtDrQpVNJyF5jUUd8f [1351]=1-eE_hsrfgWuBySwTuoOFxKJ7xRC76afi [1352]=1LWAv2Fcfpmea9gON-PWwr938xPumPpAw [1353]=1LfBtaoJ55Y-rmTObjK89VmYnKYWxsG2S [1355]=1qiScgiaucNl9K6IvZL1zl9qbD7mgBrmM [1356]=1xqCzf7anTtznnmN-nAM4xT6WEyvtcSNs [1357]=1rsA53xPuUMjxxDNOcF25mbrBFf_oj0oQ)
declare -A PAIR=([1931]=1349 [1932]=1350 [1933]=1351 [1934]=1352 [1935]=1353 [1937]=1355 [1938]=1356 [1939]=1357)
for t in 1931 1932 1933 1934 1935 1937 1938 1939; do
  b=${PAIR[$t]}
  curl -sS -L --retry 4 -o v/a$t.MP4 "https://drive.usercontent.google.com/download?id=${AID[$t]}&export=download&confirm=t" &
  curl -sS -L --retry 4 -o v/b$b.MOV "https://drive.usercontent.google.com/download?id=${BID[$b]}&export=download&confirm=t" &
  wait
  echo "=== $t (camB $b)"; python3 -I render_take.py cfg$t.json 2>&1 | grep -E "sync|keep|master|DONE|Error|Traceback|error" 
  rm -f v/a$t.MP4 v/b$b.MOV v/A_$t.wav v/B_$t.wav v/sh_${t}_*.mp4
done
echo BATCH-FINISHED
