#!/usr/bin/env bash
# Upload a podcast episode to Buzzsprout and make it public on its own, with the show cover as episode artwork.
# Usage: upload_episode.sh [--publish-at "<time>"] [--description-file desc.txt] [--dry-run] "<title>" <audio.mp3> [cover.jpg]
#   --description-file  plain-text episode description (newlines kept), set when the draft is created.
#   --publish-at  planned publish time, anything `date -d` reads, e.g. 'TZ="America/New_York" 2026-12-18 07:00'
#                 or "2026-12-18T12:00:00Z". Default: the time of upload. A future time stays scheduled:
#                 Buzzsprout holds a public episode with a future published_at until that time.
#   --dry-run     print the API calls it would make; sends nothing.
# Steps: private draft -> cover -> audio upload -> wait for encoding -> PATCH private:false + published_at.
# If encoding doesn't finish in ~20 min the episode stays a private draft and the script exits 1.
# Auth: the cloud environment's network secret for www.buzzsprout.com adds the Authorization header; no token here.
set -euo pipefail
POD=2273175; API="https://www.buzzsprout.com/api/$POD"
DRY=0; WHEN=""; DESCF=""
while [ $# -gt 0 ]; do case "$1" in
  --dry-run) DRY=1; shift;;
  --publish-at) WHEN="$2"; shift 2;;
  --publish-at=*) WHEN="${1#*=}"; shift;;
  --description-file) DESCF="$2"; shift 2;;
  --) shift; break;;
  -*) echo "unknown option $1" >&2; exit 2;;
  *) break;;
esac; done
[ $# -ge 2 ] || { sed -n 3,7p "$0" >&2; exit 2; }
TITLE="$1"; AUDIO="$2"; COVER="${3:-$(dirname "$0")/podcast_cover_2b.jpg}"
[ -f "$AUDIO" ] || { echo "no audio file: $AUDIO" >&2; exit 2; }
[ -f "$COVER" ] || { echo "no cover file: $COVER" >&2; exit 2; }
[ -z "$DESCF" ] || [ -f "$DESCF" ] || { echo "no description file: $DESCF" >&2; exit 2; }
# publish time -> ISO 8601 UTC (fails early on a time date can't read)
if [ -n "$WHEN" ]; then PUB=$(date -u -d "$WHEN" +%Y-%m-%dT%H:%M:%SZ) || { echo "can't read --publish-at '$WHEN'" >&2; exit 2; }
else PUB=""; fi   # empty = the time of upload, taken when publishing
UA=(-H "User-Agent: ConnectionLab-Uploader/1.0" -H "Accept: application/json")
J=(-H "Content-Type: application/json; charset=utf-8")
py(){ python3 -c "import json,sys;d=json.load(sys.stdin);print($1)"; }
# api METHOD URL [curl args...]: real call, or in dry-run print it and return a canned reply
api(){
  local m=$1 u=$2; shift 2
  if [ $DRY = 1 ]; then
    local body=""; [ ! -t 0 ] && body=$(cat)
    echo "DRY $m $u ${body:+body=$body}${*:+ [$*]}" >&2
    case "$m $u" in
      "POST $API/episodes.json") echo '{"id":"DRYRUN"}';;
      *"/uploads") echo '{"upload":{"id":"dry-upload","upload_url":"https://s3.example/dry"}}';;
      "GET "*) echo '{"id":"DRYRUN","duration":1234,"private":false,"published_at":"'"${PUB:-now}"'","artwork_url":"x"}';;
      *) echo '{}';;
    esac
  else curl -fsS -X "$m" "${UA[@]}" "$@" "$u"; fi
}

# 1. private draft
EP=$(python3 -c "
import json,sys
d={'title':sys.argv[1],'private':True}
if sys.argv[2]:
  t=open(sys.argv[2],encoding='utf-8').read().strip()
  # Footer rule (Alex, 17 Dec): every episode tags both Instagram accounts
  F='Follow along: Instagram @connectionlabteam and @thisisalext'
  t=t.replace('Follow along: Instagram @connectionlabteam and @thisisalext','\x00').replace('Follow along: Instagram @connectionlabteam',F).replace('\x00',F)
  if F not in t: t+='\n\n'+F
  d['description']=t
print(json.dumps(d))" "$TITLE" "$DESCF" \
  | api POST "$API/episodes.json" "${J[@]}" --data-binary @- | py "d['id']")
echo "episode $EP (private draft)"

# 2. episode artwork = show cover (default), multipart artwork_file
api PATCH "$API/episodes/$EP.json" -o /dev/null -F "artwork_file=@$COVER;type=image/jpeg" </dev/null >/dev/null
echo "artwork attached: $(basename "$COVER")"

# 3. audio: start -> PUT bytes (no Buzzsprout auth) -> complete
SZ=$(stat -c%s "$AUDIO")
UP=$(python3 -c "import json,sys;print(json.dumps({'filename':sys.argv[1],'type':'audio/mpeg','byte_size':int(sys.argv[2])}))" "$(basename "$AUDIO")" "$SZ" \
  | api POST "$API/episodes/$EP/uploads" "${J[@]}" --data-binary @-)
URL=$(printf '%s' "$UP" | py "d['upload']['upload_url']")
UID_=$(printf '%s' "$UP" | py "__import__('urllib.parse').parse.quote(d['upload']['id'],safe='')")
if [ $DRY = 1 ]; then echo "DRY PUT $URL [audio/mpeg, $SZ bytes of $(basename "$AUDIO")]" >&2
else curl -fsS -o /dev/null -X PUT -H "Content-Type: audio/mpeg" --data-binary @"$AUDIO" "$URL"; fi
api POST "$API/episodes/$EP/uploads/$UID_/complete" -o /dev/null </dev/null >/dev/null

# 4. wait for encoding; publish only once it has a duration
D=-1
for i in $(seq 1 80); do
  D=$(api GET "$API/episodes/$EP.json" </dev/null | py "d.get('duration')")
  [ "$D" != "-1" ] && [ "$D" != "None" ] && break; sleep 15
done
if [ "$D" = "-1" ] || [ "$D" = "None" ]; then echo "encoding not finished; episode $EP left as a PRIVATE draft, not published" >&2; exit 1; fi

# 5. go public: private false + published_at (planned time, or now)
[ -n "$PUB" ] || PUB=$(date -u +%Y-%m-%dT%H:%M:%SZ)
python3 -c "import json,sys;print(json.dumps({'private':False,'published_at':sys.argv[1]}))" "$PUB" \
  | api PATCH "$API/episodes/$EP.json" "${J[@]}" -o /dev/null --data-binary @- >/dev/null
api GET "$API/episodes/$EP.json" </dev/null | py "f\"episode {d['id']} private={d['private']} published_at={d.get('published_at')} duration={d['duration']}s artwork={bool(d.get('artwork_url'))}\""
[ "$(date -u +%s)" -lt "$(date -u -d "$PUB" +%s)" ] && echo "scheduled: Buzzsprout holds it until $PUB" || echo "live now"
