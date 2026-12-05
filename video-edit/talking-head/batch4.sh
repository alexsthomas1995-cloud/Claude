cd /tmp/claude-0/-home-user-Claude/7b15c679-4c9f-5d98-8126-09ffb2b5e26d/scratchpad/th
get() { # id size out
  for i in 1 2 3; do
    curl -sS -L --retry 5 -o "$3" "https://drive.usercontent.google.com/download?id=$1&export=download&confirm=t"
    [ "$(stat -c%s $3)" = "$2" ] && return 0; echo "size mismatch $3 ($(stat -c%s $3) vs $2) retry $i"; sleep 10
  done; return 1; }
run() { t=$1 aid=$2 asz=$3 b=$4 bid=$5 bsz=$6
  get $aid $asz v/a$t.MP4 && get $bid $bsz v/b$b.MOV || { echo "DOWNLOAD FAILED $t"; rm -f v/a$t.MP4 v/b$b.MOV; return; }
  echo "=== $t (camB $b)"; python3 -I render_take.py cfg$t.json 2>&1 | grep -E "sync|keep|master|DONE|Error|Traceback|error"
  rm -f v/a$t.MP4 v/b$b.MOV v/A_$t.wav v/B_$t.wav v/sh_${t}_*.mp4; }
run 1935 1Osn5z_Cob6K1yIM86Lehq4spgo2i6LFF 3489994123 1353 1t5lET4qR62hm76--Qob8aOd-0j6giSTy 1803584512
run 1937 1-OjviANeI4C7ih_ruYdh-Zlm4CeYlxcm 5469748733 1355 1ICo59NwmpyK_PvJoiQe-nv22DLzMdOzr 2735089664
run 1938 1R0ayCYdCn9s3fIHcCAKemrYK4o6XKPLm 2852447539 1356 1J_Zk68ks2TWo_vC-nlGjinvb0I8OFXhj 1355390976
run 1939 14pk1cpbNavdfllNDP57DkTW48EvhGrI0 2684672523 1357 1UflvzJliR15lOTuWXf60MuPZG3XQ6ctb 1492432896
run 1931 1lTufRW_usNIbeLG826FqL_sSsrdhSn_A 3187998283 1349 1Kj8E_u17ZoU41wjYfIY326A55ZYMSwNp 1654948864
echo BATCH4-FINISHED
