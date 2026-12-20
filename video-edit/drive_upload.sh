# up.sh <file>... -> uploads to Drive "Claude edits" (creds decoded from RCLONE_DRIVE_TOKEN, never printed)
S=/tmp/claude-0/s/721306574645/scratchpad
eval "$(printf '%s' "$RCLONE_DRIVE_TOKEN" | base64 -d 2>/dev/null | python3 -c "
import json,sys,shlex; d=json.load(sys.stdin); t=d['token'] if isinstance(d['token'],str) else json.dumps(d['token'])
print('export RCLONE_DRIVE_CLIENT_ID='+shlex.quote(d['client_id'])); print('export RCLONE_DRIVE_CLIENT_SECRET='+shlex.quote(d['client_secret'])); print('export T='+shlex.quote(t))")"
CG="$(dirname "$(readlink -f "$0")")/tools/cutgate.py"
# cut gate (20 Dec): a video goes up only if tools/cutgate.py passed it (or it was derived from a passed file).
# NOGATE="<reason>" is only for long-form podcast masters and raw files, never for shorts; the reason is printed.
gate() { case "${1,,}" in *.mp4|*.mov|*.m4v) ;; *) return 0;; esac
  python3 "$CG" ok "$1" >/dev/null && return 0
  if [ -n "${NOGATE:-}" ]; then echo "CUTGATE: uploading $(basename "$1") WITHOUT the gate: $NOGATE"; return 0; fi
  echo "CUTGATE: REFUSED $(basename "$1"): it has not passed the cut-off-word gate. Render it with the gated scripts."; return 1; }
ok=(); for f in "$@"; do gate "$f" && ok+=("$f"); done; [ ${#ok[@]} -gt 0 ] || exit 3; set -- "${ok[@]}"
for f in "$@"; do $S/bin/rclone --config /dev/null --drive-scope drive.file --drive-token "$T" copy "$f" ":drive:Claude edits" --retries 5 2>&1 | grep -v -i notice; echo "uploaded $(basename "$f")"; done
$S/bin/rclone --config /dev/null --drive-scope drive.file --drive-token "$T" lsl ":drive:Claude edits" 2>/dev/null
