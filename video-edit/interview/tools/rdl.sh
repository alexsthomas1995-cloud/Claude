# rdl.sh ID OUT : 4 MB-range download with resume and back-off
id=$1; out=$2; U="https://drive.usercontent.google.com/download?id=$id&export=download&confirm=t"; C=4194304
tot=$(curl -s -D - -o /dev/null -r 0-0 "$U" | tr -d '\r' | grep -i '^content-range:' | awk -F/ '{print $2}')
[ -z "$tot" ] && { echo "NOSIZE"; exit 2; }
touch "$out"; fails=0
while :; do s=$(stat -c%s "$out"); [ "$s" -ge "$tot" ] && break
  e=$((s+C-1)); [ $e -ge $tot ] && e=$((tot-1))
  if curl -s -f -o part.$$ -r $s-$e "$U" && [ "$(stat -c%s part.$$)" -eq $((e-s+1)) ] && [ "$(head -c 15 part.$$)" != "<!DOCTYPE html>" ]; then cat part.$$ >> "$out"; fails=0; sleep 2
  else fails=$((fails+1)); echo "fail at $s ($fails) $(date -u +%H:%M)"; [ $fails -ge 40 ] && { echo GIVEUP; exit 3; }; t=$((fails*90)); [ $t -gt 600 ] && t=600; sleep $t; fi
done; rm -f part.$$; echo "OK $out $tot"
