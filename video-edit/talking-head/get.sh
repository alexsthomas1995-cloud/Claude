# get.sh <id> <out> -- chunked range download (works when Drive says "Quota exceeded" for full downloads)
id=$1; out=$2; U="https://drive.usercontent.google.com/download?id=$id&export=download&confirm=t"
size=$(curl -sSL -r 0-0 -D - -o /dev/null "$U" | tr -d '\r' | awk -F/ 'tolower($0)~/^content-range/{print $2}' | tail -1)
[ -n "$size" ] || { echo "bad $out nosize"; exit 1; }
[ -f "$out" ] && [ $(stat -c%s "$out") -eq $size ] && { echo "ok $out $size (cached)"; exit 0; }
CH=104857600; : > "$out"; pos=0
while [ $pos -lt $size ]; do
  end=$((pos+CH-1)); [ $end -ge $size ] && end=$((size-1))
  for i in 1 2 3 4 5 6 7 8; do
    curl -sS -L -r $pos-$end -o "$out.part" "$U"; got=$(stat -c%s "$out.part" 2>/dev/null || echo 0)
    [ "$got" -eq $((end-pos+1)) ] && break; sleep 20
  done
  [ "$got" -eq $((end-pos+1)) ] || { echo "bad $out range-fail at $pos"; rm -f "$out.part"; exit 1; }
  cat "$out.part" >> "$out"; pos=$((end+1))
done
rm -f "$out.part"; echo "ok $out $size"
