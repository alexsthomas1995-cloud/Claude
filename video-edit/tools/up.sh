#!/usr/bin/env bash
# SUBDIR="<folder>" (optional): upload into that subfolder of Claude edits (created if missing).
# up.sh <file>... : upload to Drive "Claude edits" (drive.file sign-in in RCLONE_DRIVE_TOKEN; never printed), then print name<TAB>id
set -euo pipefail; set +x
RC=${RCLONE:-$(command -v rclone || echo /tmp/claude-0/s/462456470915/scratchpad/bin/rclone)}
eval "$(printf '%s' "$RCLONE_DRIVE_TOKEN" | base64 -d 2>/dev/null | python3 -I -c "
import json,sys,shlex; d=json.load(sys.stdin); t=d['token'] if isinstance(d['token'],str) else json.dumps(d['token'])
print('export RCLONE_DRIVE_CLIENT_ID='+shlex.quote(d['client_id'])); print('export RCLONE_DRIVE_CLIENT_SECRET='+shlex.quote(d['client_secret'])); print('T='+shlex.quote(t))")"
R=(--config /dev/null --drive-scope drive.file --drive-token "$T" --drive-root-folder-id 1KkgYDAvSs9Jf1RyF1MAdgSX6uAVvKGMK)
CG="$(dirname "$(readlink -f "$0")")/cutgate.py"
# cut gate (20 Dec): a video goes up only if tools/cutgate.py passed it (or it was derived from a passed file).
# NOGATE="<reason>" is only for long-form podcast masters and raw files, never for shorts; the reason is printed.
gate() { case "${1,,}" in *.mp4|*.mov|*.m4v) ;; *) return 0;; esac
  python3 "$CG" ok "$1" >/dev/null && return 0
  if [ -n "${NOGATE:-}" ]; then echo "CUTGATE: uploading $(basename "$1") WITHOUT the gate: $NOGATE"; return 0; fi
  echo "CUTGATE: REFUSED $(basename "$1"): it has not passed the cut-off-word gate. Render it with the gated scripts."; return 1; }
ok=(); for f in "$@"; do gate "$f" && ok+=("$f"); done; [ ${#ok[@]} -gt 0 ] || exit 3; set -- "${ok[@]}"
for f in "$@"; do "$RC" "${R[@]}" copyto "$f" ":drive:${SUBDIR:+$SUBDIR/}$(basename "$f")" --retries 5 2>&1 | grep -iv "notice\|token" || true; done
"$RC" "${R[@]}" lsjson ":drive:${SUBDIR:-}" --files-only 2>/dev/null | python3 -I -c "
import json,sys,os
want={os.path.basename(a) for a in sys.argv[1:]}
for e in json.load(sys.stdin):
    if e['Name'] in want: print(e['Name']+'\t'+e['ID']+'\t'+str(e['Size']))" "$@"
