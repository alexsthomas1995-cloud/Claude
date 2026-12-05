# rget.sh <id> <size> <out>  -- chunked range download, verified size
id=$1; size=$2; out=$3; CH=209715200; : > "$out"; pos=0
while [ $pos -lt $size ]; do
  end=$((pos+CH-1)); [ $end -ge $size ] && end=$((size-1))
  for i in 1 2 3 4 5; do
    curl -sS -L -r $pos-$end -o "$out.part" "https://drive.usercontent.google.com/download?id=$id&export=download&confirm=t"
    got=$(stat -c%s "$out.part"); [ "$got" -eq $((end-pos+1)) ] && break
    echo "chunk retry $i at $pos (got $got)"; sleep 3
  done
  [ "$got" -eq $((end-pos+1)) ] || { echo "RANGE FAIL $out"; rm -f "$out.part"; exit 1; }
  cat "$out.part" >> "$out"; pos=$((end+1))
done
rm -f "$out.part"; [ $(stat -c%s "$out") -eq $size ] && echo "ok $out"
