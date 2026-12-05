cd /tmp/claude-0/-home-user-Claude/7b15c679-4c9f-5d98-8126-09ffb2b5e26d/scratchpad/th
get() { for i in 1 2 3; do curl -sS -L --retry 5 -o "$2" "https://drive.usercontent.google.com/download?id=$1&export=download&confirm=t"; ffprobe -v error -show_entries format=duration -of csv=p=0 "$2" >/dev/null 2>&1 && return 0; echo "bad download $2 ($(stat -c%s $2)) retry $i"; sleep 10; done; return 1; }
run() { t=$1; b=$3
  get $2 v/a$t.MP4 & get $4 v/b$b.MOV & wait
  ffprobe -v error v/a$t.MP4 >/dev/null 2>&1 && ffprobe -v error v/b$b.MOV >/dev/null 2>&1 || { echo "DOWNLOAD FAILED $t - STOPPING"; rm -f v/a$t.MP4 v/b$b.MOV; exit 1; }
  echo "=== $t"; python3 -I render_take.py cfg$t.json 2>&1 | grep -E "sync|kelvin|master|DONE|Error|Traceback"
  rm -f v/a$t.MP4 v/b$b.MOV v/A_$t.wav v/B_$t.wav v/sh_${t}_*.mp4; }
run 1931 1lTufRW_usNIbeLG826FqL_sSsrdhSn_A 1349 1Kj8E_u17ZoU41wjYfIY326A55ZYMSwNp
run 1932 1G237fHgSvccg9oayn0qzaocBwhy8jkMv 1350 12S_OHNSDhMonG2fNQ36dgsPrMVc9rUIW
run 1933 1ZxulM3TSGSA7FVbsDNVLvi0U4JDiytO1 1351 1T7PeCLFuiGpPv5ekxVeqMjVtRIoUiNDt
run 1934 14-Enkatn11MwI0MyOPiPrXZxJY9JzKuY 1352 1W87FmVpPVXL5TfIULDzuN2KLpOcfIIBI
run 1935 1Osn5z_Cob6K1yIM86Lehq4spgo2i6LFF 1353 1t5lET4qR62hm76--Qob8aOd-0j6giSTy
run 1937 1-OjviANeI4C7ih_ruYdh-Zlm4CeYlxcm 1355 1ICo59NwmpyK_PvJoiQe-nv22DLzMdOzr
run 1938 1R0ayCYdCn9s3fIHcCAKemrYK4o6XKPLm 1356 1J_Zk68ks2TWo_vC-nlGjinvb0I8OFXhj
run 1939 14pk1cpbNavdfllNDP57DkTW48EvhGrI0 1357 1UflvzJliR15lOTuWXf60MuPZG3XQ6ctb
runs() { t=$1; b=$3
  get $2 v/a$t.MP4 & get $4 v/b$b.MOV & wait
  ffprobe -v error v/a$t.MP4 >/dev/null 2>&1 && ffprobe -v error v/b$b.MOV >/dev/null 2>&1 || { echo "DOWNLOAD FAILED ${t}s - STOPPING"; exit 1; }
  echo "=== ${t}s"; python3 -I render_take.py cfg${t}s.json 2>&1 | grep -E "sync|kelvin|master|DONE|Error|Traceback"
  rm -f v/a$t.MP4 v/b$b.MOV v/A_$t.wav v/B_$t.wav v/sh_${t}_*.mp4; }
runs 1934 14-Enkatn11MwI0MyOPiPrXZxJY9JzKuY 1352 1W87FmVpPVXL5TfIULDzuN2KLpOcfIIBI
runs 1935 1Osn5z_Cob6K1yIM86Lehq4spgo2i6LFF 1353 1t5lET4qR62hm76--Qob8aOd-0j6giSTy
runs 1937 1-OjviANeI4C7ih_ruYdh-Zlm4CeYlxcm 1355 1ICo59NwmpyK_PvJoiQe-nv22DLzMdOzr
echo BATCH8-FINISHED
