#!/usr/bin/env bash
# Upload a podcast episode to Buzzsprout as a PRIVATE draft, with the show cover attached as episode artwork.
# Usage: upload_episode.sh "<title>" <audio.mp3> [cover.jpg]
# Auth: the cloud environment's network secret for www.buzzsprout.com adds the Authorization header; no token here.
# Publishing is a separate, deliberate step (PATCH private:false + published_at), never done by this script.
set -euo pipefail
POD=2273175; API="https://www.buzzsprout.com/api/$POD"
TITLE="$1"; AUDIO="$2"; COVER="${3:-$(dirname "$0")/podcast_cover_2b.jpg}"
UA=(-H "User-Agent: ConnectionLab-Uploader/1.0" -H "Accept: application/json")
J=(-H "Content-Type: application/json; charset=utf-8")
py(){ python3 -c "import json,sys;d=json.load(sys.stdin);print($1)"; }

# 1. private draft
EP=$(python3 -c "import json,sys;print(json.dumps({'title':sys.argv[1],'private':True}))" "$TITLE" \
  | curl -fsS -X POST "${UA[@]}" "${J[@]}" --data-binary @- "$API/episodes.json" | py "d['id']")
echo "episode $EP (private draft)"

# 2. episode artwork = show cover (default), multipart artwork_file
curl -fsS -o /dev/null -X PATCH "${UA[@]}" -F "artwork_file=@$COVER;type=image/jpeg" "$API/episodes/$EP.json"
echo "artwork attached: $(basename "$COVER")"

# 3. audio: start -> PUT bytes (no Buzzsprout auth) -> complete
SZ=$(stat -c%s "$AUDIO")
UP=$(python3 -c "import json,sys;print(json.dumps({'filename':sys.argv[1],'type':'audio/mpeg','byte_size':int(sys.argv[2])}))" "$(basename "$AUDIO")" "$SZ" \
  | curl -fsS -X POST "${UA[@]}" "${J[@]}" --data-binary @- "$API/episodes/$EP/uploads")
URL=$(printf '%s' "$UP" | py "d['upload']['upload_url']")
UID_=$(printf '%s' "$UP" | py "__import__('urllib.parse').parse.quote(d['upload']['id'],safe='')")
curl -fsS -o /dev/null -X PUT -H "Content-Type: audio/mpeg" --data-binary @"$AUDIO" "$URL"
curl -fsS -o /dev/null -X POST "${UA[@]}" "$API/episodes/$EP/uploads/$UID_/complete"

# 4. wait for encoding
for i in $(seq 1 80); do
  D=$(curl -fsS "${UA[@]}" "$API/episodes/$EP.json" | py "d.get('duration')")
  [ "$D" != "-1" ] && [ "$D" != "None" ] && break; sleep 15
done
curl -fsS "${UA[@]}" "$API/episodes/$EP.json" | py "f\"episode {d['id']} private={d['private']} duration={d['duration']}s artwork={bool(d.get('artwork_url'))}\""
