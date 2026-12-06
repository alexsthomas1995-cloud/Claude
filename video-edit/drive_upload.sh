# up.sh <file>... -> uploads to Drive "Claude edits" (creds decoded from RCLONE_DRIVE_TOKEN, never printed)
S=/tmp/claude-0/s/721306574645/scratchpad
eval "$(printf '%s' "$RCLONE_DRIVE_TOKEN" | base64 -d 2>/dev/null | python3 -c "
import json,sys,shlex; d=json.load(sys.stdin); t=d['token'] if isinstance(d['token'],str) else json.dumps(d['token'])
print('export RCLONE_DRIVE_CLIENT_ID='+shlex.quote(d['client_id'])); print('export RCLONE_DRIVE_CLIENT_SECRET='+shlex.quote(d['client_secret'])); print('export T='+shlex.quote(t))")"
for f in "$@"; do $S/bin/rclone --config /dev/null --drive-scope drive.file --drive-token "$T" copy "$f" ":drive:Claude edits" --retries 5 2>&1 | grep -v -i notice; echo "uploaded $(basename "$f")"; done
$S/bin/rclone --config /dev/null --drive-scope drive.file --drive-token "$T" lsl ":drive:Claude edits" 2>/dev/null
