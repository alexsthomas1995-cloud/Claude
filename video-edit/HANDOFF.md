# Handoff — Connection Lab video editing (state as of 2026-12-05)

Paths below are relative to `video-edit/`. Scripts were written for a scratchpad layout where
`th/` = `talking-head/`, `th/aud/` = `talking-head/words/`, `k05`/`k09` = `interview/k05|k09`, `rc/` = `interview/`.
Adjust paths when re-running. Source videos are NOT in git — re-download from Drive.

## Rules
- Read `playbooks/PLAYBOOK_interview.md` (street interviews) and `playbooks/PLAYBOOK_talking_head.md` (talking heads). They are different styles.
- Never use Descript for anything posted (720p, colour shift, logo).
- Never name Alex's partner. Never ask for secrets in chat. Don't schedule talking heads unless Alex says so.
- Metricool brand blogId 7310401, tz Asia/Makassar, collaborator thisisalext. Content Tracker sheet `1LJ__lNDY1rGM4KlOWU0xgEpJhTWS3IB5nRgGWIqi1fE` (tabs incl. "Talking Head").
- Drive anonymous download: `https://drive.usercontent.google.com/download?id=<ID>&export=download&confirm=t`. Google throws "Quota exceeded" after ~20 GB/day per IP; it resets within ~24 h. Copies in the 10-23 folder (`talking-head/ids.txt`, `sizes.txt`) are alternates.
- Drive connector uploads cap at 10 MB → Alex moves big files himself.

## Review page
https://claude.ai/artifact/Q9JZC2rukTKkqgadnqV5x5 — `reviews` collection in its db holds Alex's per-video notes (read with ArtifactData list).

## Street interviews (Kel 11-28)
- 0004 posted Dec 1. 0005 v2 (38 s) and 0009 v2 (41 s) recut per Alex's notes with `interview/recut.py` + `interview/k05.json` / `k09.json` (it recuts from the old per-cut segments; re-download DJI sources from `interview/kel_11-28_ids.txt` if segments are gone). Awaiting Alex's OK before booking. Spacing: 0005 ≥3 days after Dec 1 (same guest as 0004); 0009 ≥3 days from N2808 (Dec 8).

## Talking heads 10-23 (9 takes, v5 done, ALL need changes) — NEXT JOB
Renderer: `talking-head/render_take.py cfg<take>.json` (needs v/a<take>.MP4 camA + v/b<camB>.MOV, LUTs in lut/, words in aud/w<take>.json). Batch helpers: `batch8.sh`.
Apply to every take:
1. **Music** under voice (−18 to −22 LU, duck under speech). Tracks: Duet (Alex's other agent) is downloading 4 instrumental ElevenLabs library tracks into a Drive folder — get the link from Alex. ElevenLabs API key is a network secret on this environment but the account has no credits for generation.
2. **B-roll** 3–6 per minute from Pixabay (`$PIXABAY_API_KEY` env var; API `https://pixabay.com/api/videos/?key=...&q=...`; files on cdn.pixabay.com). Not over the hook line.
3. **Hook**: remove the top "KELVIN:" label box. Kelvin's question = centered caption in the middle, different colour from Alex's (e.g. yellow), Kelvin's voice audible.
4. **Audio**: only the camera with the RØDE mic is heard; other camera muted. Verify which camera/channel is the RØDE (renderer currently uses camA ch0 — check camA ch1 and camB).
5. No dead air at start (1932 had 0.5 s), no head-scratch (1931 start).
Per-take notes (from review db): 1931 — cut head-scratching at start, fix the obvious caption error, cut "continue" at ~35 s, b-roll + music. 1932 — 0.5 s pause at start, hook text makes no sense (no Kelvin label), RØDE-only audio. 1933–1940 — hook as middle caption in a different colour, not a top label.
Short trial versions exist for 1934/1935/1937 (`cfg19XXs.json`) — redo those too.
After render: send to Alex, update review page videos, update Talking Head tab rows 12–20 (I:L), report to the other session that asked for the 10-23 trials.

## Podcast
"Alex podcast 1.mp4" 16:9 cut done (`podcast/build.py`, `edl.json`), chapters in `podcast/chapters.txt`.
v1 audio was never mastered. v2 audio fix (Alex approved the 2-min test): `podcast/fix/full.sh` — skips the first 1.12 s (keyboard clacking
before speech), adeclick → DeepFilterNet3 in 60 s chunks (`podcast/fix/df_chunk.py`, avoids OOM; needs a venv with deepfilternet) blended 85/15
with dry → EQ/compress → loudnorm −16 LUFS / −1.5 dBTP. Rebuild v1 cut with build.py first, then run full.sh (fix paths).

## Drive upload (new)
`RCLONE_DRIVE_TOKEN` env var (drive.file scope, Alex's account) is on the environment. Install rclone, then e.g.
`rclone copy FILE ":drive:Claude edits" --drive-scope drive.file --drive-token "$RCLONE_DRIVE_TOKEN"`. drive.file only sees folders rclone created.
Upload: podcast v2 1080p master, all talking-head redos, interview v2 cuts. Report links to Alex.
