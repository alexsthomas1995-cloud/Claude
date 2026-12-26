#!/usr/bin/env bash
# fetch_raw.sh <drive_file_id> [link_path]
# Signed-in Drive download as Alex (read-only scope). Each raw is downloaded ONCE and kept.
# - Needs env RCLONE_DRIVE_READ_TOKEN (the JSON line `rclone authorize` printed) plus DRIVE_READ_CLIENT_ID and
#   DRIVE_READ_CLIENT_SECRET (Alex's own Google sign-in app, so the token can refresh). Never print them.
# - Cache: $RAW_CACHE (default ~/raw-cache). rclone skips a file whose size and md5 already match Drive,
#   and checks the md5 after each download.
# - manifest.tsv in the cache: id, file, bytes, when, session. Check it before fetching anything.
# - Never use anonymous share links (drive.usercontent) or Drive copies to get around quota.
set -euo pipefail; set +x  # never trace: the sign-in values must not be printed
ID=$1; LINK=${2:-}
C=${RAW_CACHE:-$HOME/raw-cache}; mkdir -p "$C/.p"
RC=${RCLONE:-$(command -v rclone || echo /tmp/claude-0/s/462456470915/scratchpad/bin/rclone)}
for v in RCLONE_DRIVE_READ_TOKEN DRIVE_READ_CLIENT_ID DRIVE_READ_CLIENT_SECRET; do
  [ -n "${!v:-}" ] || { echo "$v is not set: Alex's read sign-in is missing (HANDOFF.md, Drive downloads)."; exit 2; }; done
# newer rclone prints the token wrapped in base64 ({"token": "..."}); accept both forms
TOKJ=$(python3 -I -c '
import os,json,base64
t=os.environ["RCLONE_DRIVE_READ_TOKEN"].strip()
try: json.loads(t); print(t)
except Exception:
    d=json.loads(base64.b64decode(t+"=="))["token"]; print(d if isinstance(d,str) else json.dumps(d))')
hit=$(awk -F'\t' -v i="$ID" '$1==i{print $2}' "$C/manifest.tsv" 2>/dev/null | tail -1 || true)
want=$(awk -F'\t' -v i="$ID" '$1==i{print $3}' "$C/manifest.tsv" 2>/dev/null | tail -1 || true)
# 26 Dec: Drive names repeat across shoot days (1.mp4, 6.mp4 ...): files live in $C/<id>/<name>, and a cached file
# only counts if its size matches the manifest (an old bare-name entry may now hold another day's raw)
if [ -n "$hit" ] && [ -s "$C/$hit" ] && [ "$(stat -c%s "$C/$hit")" != "$want" ]; then hit=""; fi
if [ -z "$hit" ] || [ ! -s "$C/$hit" ]; then
  # download into a per-id folder so the Drive name is kept, then move into the cache
  "$RC" --config /dev/null --drive-scope drive.readonly --drive-token "$TOKJ" \
    --drive-client-id "$DRIVE_READ_CLIENT_ID" --drive-client-secret "$DRIVE_READ_CLIENT_SECRET" \
    backend copyid :drive: "$ID" "$C/.p/$ID/" --retries 10 --low-level-retries 20 \
    --multi-thread-streams 4 -q 2>&1 | grep -v -i token || true
  f=$(ls "$C/.p/$ID" 2>/dev/null | head -1)
  [ -n "$f" ] || { echo "FAILED $ID"; exit 1; }
  mkdir -p "$C/$ID"; mv "$C/.p/$ID/$f" "$C/$ID/$f"; rmdir "$C/.p/$ID"; hit="$ID/$f"
  printf '%s\t%s\t%s\t%s\t%s\n' "$ID" "$hit" "$(stat -c%s "$C/$hit")" "$(date -u +%FT%TZ)" "${CLAUDE_SESSION:-?}" >> "$C/manifest.tsv"
  echo "downloaded $hit ($(stat -c%s "$C/$hit") bytes)"
else
  echo "kept $hit (already downloaded)"
fi
[ -n "$LINK" ] && ln -sf "$C/$hit" "$LINK"
echo "$C/$hit"
