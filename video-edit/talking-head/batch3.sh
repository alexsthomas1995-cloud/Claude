cd /tmp/claude-0/-home-user-Claude/7b15c679-4c9f-5d98-8126-09ffb2b5e26d/scratchpad/th
sz() { grep "^$1 " sizes.txt | awk '{print $2}'; }
declare -A AID=([1931]=1yLI8OzS44ZycOykUJbRgh81XxtRAcKHQ [1935]=1QZUHhgEKylpuYFRfBuaycrTam9zfsULT [1937]=1r9tMqmIviqfVbAgSM2oRwkZdNokdtlNO [1938]=11HBObtmobilfoBL3yVxZTAwS20541XVZ [1939]=1qalPIZGZpwo4KA6EF9_iF-hmmPNefBAc)
declare -A BID=([1349]=1JlMRs6wAwt-YvaVozlVtc_jFhZjOpAyC [1353]=1LfBtaoJ55Y-rmTObjK89VmYnKYWxsG2S [1355]=1qiScgiaucNl9K6IvZL1zl9qbD7mgBrmM [1356]=1xqCzf7anTtznnmN-nAM4xT6WEyvtcSNs [1357]=1rsA53xPuUMjxxDNOcF25mbrBFf_oj0oQ)
declare -A PAIR=([1931]=1349 [1935]=1353 [1937]=1355 [1938]=1356 [1939]=1357)
for t in 1935 1937 1938 1939 1931; do
  b=${PAIR[$t]}; a=${AID[$t]}; bb=${BID[$b]}
  bash rget.sh $a $(sz $a) v/a$t.MP4 && bash rget.sh $bb $(sz $bb) v/b$b.MOV || { echo "DOWNLOAD FAILED $t"; rm -f v/a$t.MP4 v/b$b.MOV; continue; }
  echo "=== $t (camB $b)"; python3 -I render_take.py cfg$t.json 2>&1 | grep -E "sync|keep|master|DONE|Error|Traceback|error"
  rm -f v/a$t.MP4 v/b$b.MOV v/A_$t.wav v/B_$t.wav v/sh_${t}_*.mp4
done
echo BATCH3-FINISHED
