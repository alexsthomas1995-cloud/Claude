# v6 batch: render + music for the remaining talking heads (run from the scratch th/ dir)
set -u
while read c m off; do
  echo "=== $c $(date +%T)"
  REUSE=1 python3 render_take.py cfg$c.json > r$c.log 2>&1 </dev/null || { echo "RENDER FAILED $c"; tail -5 r$c.log; continue; }
  grep -E "mic|keep|broll|WARN|DONE" r$c.log
  out=$(python3 -c "import json;print(json.load(open('cfg$c.json'))['out'].rsplit('.',1)[0])")
  python3 add_music.py $out.mp4 ${out}_voice.wav music/$m.mp3 ${out}_music.mp4 $off </dev/null || echo "MUSIC FAILED $c"
done <<L
1931 m1 8
1934 m3 4
1934s m3 4
1935 m4 4
1935s m4 4
1937 m3 4
1937s m3 4
1938 m1 8
1939 m2 4
1940 m2 4
L
echo BATCH11-FINISHED
