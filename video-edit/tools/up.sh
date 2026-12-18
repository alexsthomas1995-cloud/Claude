#!/usr/bin/env bash
# up.sh <file>... : upload to Drive "Claude edits" (drive.file sign-in in RCLONE_DRIVE_TOKEN; never printed), then print name<TAB>id
set -euo pipefail; set +x
RC=${RCLONE:-$(command -v rclone || echo /tmp/claude-0/s/462456470915/scratchpad/bin/rclone)}
eval "$(printf '%s' "$RCLONE_DRIVE_TOKEN" | base64 -d 2>/dev/null | python3 -I -c "
import json,sys,shlex; d=json.load(sys.stdin); t=d['token'] if isinstance(d['token'],str) else json.dumps(d['token'])
print('export RCLONE_DRIVE_CLIENT_ID='+shlex.quote(d['client_id'])); print('export RCLONE_DRIVE_CLIENT_SECRET='+shlex.quote(d['client_secret'])); print('T='+shlex.quote(t))")"
R=(--config /dev/null --drive-scope drive.file --drive-token "$T" --drive-root-folder-id 1KkgYDAvSs9Jf1RyF1MAdgSX6uAVvKGMK)
for f in "$@"; do "$RC" "${R[@]}" copyto "$f" ":drive:$(basename "$f")" --retries 5 2>&1 | grep -iv "notice\|token" || true; done
"$RC" "${R[@]}" lsjson ":drive:" --files-only 2>/dev/null | python3 -I -c "
import json,sys,os
want={os.path.basename(a) for a in sys.argv[1:]}
for e in json.load(sys.stdin):
    if e['Name'] in want: print(e['Name']+'\t'+e['ID']+'\t'+str(e['Size']))" "$@"
