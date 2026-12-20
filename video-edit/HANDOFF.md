# Handoff — Connection Lab video editing (active rules, rewritten 2026-12-17)

Read this file + the playbook for the format you're editing. That's all you need before an edit.
Old history (10-23 renders, podcast ep 1 build, past recut details) moved to `HANDOFF_archive.md` — open it only if you
must rebuild an old cut or look up a past detail. Paths are relative to `video-edit/`. Source videos are NOT in git — re-download from Drive.

## Which playbook
- Street interviews → `playbooks/PLAYBOOK_interview.md` (Dose of Society-inspired, music, no card-game bubble, no name ending).
- Talking heads (polished, 2-camera) → `playbooks/PLAYBOOK_talking_head.md` (headline box all video, camera switch on the thought, clean serif captions, music, b-roll only spiritual/sacred imagery).
- Raw talking heads (Flow folder, selfie takes) → the "Raw talking heads" section below.
- `playbooks/PLAYBOOK.md` is retired. Playbooks are living files: add every Alex correction there right away (dated, his words).
- Every cut passes the playbook's Self-review before the review page.

## Content Tracker rule (Alex, 17 Dec) — check before, record after
Tracker: Content Tracker sheet `1LJ__lNDY1rGM4KlOWU0xgEpJhTWS3IB5nRgGWIqi1fE`.
Alex: "It has to check the tracker to see if this video is already edited. So it knows it's not redoing something." / "every edited video should be properly recorded in the tracker. And then before doing a video, it should be checked to make sure it wasn't already done. So this is important."
1. **Before editing any raw video**, search the tracker (all tabs) for that raw's file name / source. If a row says it's already edited, don't redo it. Revisions Alex asked for are fine; note them on the same row.
2. **Every edited video gets recorded in the tracker** when its cut is delivered: the source raw file name, the cut name, the Drive link(s) and the status. Update the same row on every new version.

## Usage rules (Alex, 17 Dec) — same quality, less usage
1. **One fresh session per batch** (a day's footage or one revision round), not one endless chat. Memory lives in this file and the playbooks; write any correction into the playbook immediately so nothing lives only in chat.
2. **Look at stills as contact sheets**: tile ~12 stills per image (e.g. ffmpeg `tile=4x3`, each still ~270 px wide, with timestamps). Open a full-size still only where something looks off or a caption must be read exactly. Captions are still verified word by word against the audio separately.
3. **Fresh-eyes reviewer stays on the top model.** Run it once. Run a second pass only if the first found something, and then only on those fixes (the changed spans and their neighbouring cuts).
4. **Revisions: re-check what changed.** Re-render and re-check only the changed parts, plus the joins on both sides of each change and the music continuity across them. Full self-review only if the structure changed (new hook, reordered beats, new music).
5. **Quiet tools**: run ffmpeg with `-hide_banner -loglevel error` (`-nostats`), pipe long tool output through `tail`/grep, and have scripts print one OK/FAIL line per check plus details only for failures. Never print full transcripts, ffprobe JSON or render logs into the chat.

## Raw talking heads (Flow folder: Content/Talking head/Flow) — light checklist
Minimal edits, raw and authentic: only cut pauses + simple clean captions (white sentence case, 2-4 words, no colour/size/pop).
NO b-roll, NO hook text, no zooms, no music unless Alex asks. Config pattern: `flow/cfg/img9474_v2.json` (`"captions": "clean"`, no broll/hook, zoom 1, push 0).
Render: `flow/render_short.py <workdir> flow/cfg/<take>.json`, batch `flow/batch1121.sh`.
Self-review for this format is the light version (no fresh-eyes sub-agent needed):
1. Every caption word matches the audio. 2. Cut gate PASSED (render_short.py runs it; no clipped word, ≥250 ms tail, see playbook 20 Dec). 3. No operator cues left in.
4. −14 LUFS / ≤ −1.5 dBTP, no static in the first 3 s. 5. First frame = first word, warm/open face. 6. One contact sheet viewed.
If a cut fails the same check twice, stop and flag it for Alex.

## Rules
- Never use Descript for anything posted (720p, colour shift, logo).
- Never name Alex's partner. Never ask for secrets in chat.
- NO CARTOON B-ROLL in any cut (flow/cartoon/* banned — "cringe and cheap"). Real footage only (Pixabay `type == "film"`, 1080p+; avoid `type == "animation"`). B-roll must match the words. Still/near-static b-roll gets gentle Ken Burns (`broll_kb: 0.08`). Zooms/push-ins only at meaningful lines (cfg `pushes: [[t0, t1, extra_zoom]]`).
- Metricool brand blogId 7310401 (Connection Lab), 8619460 (This is Alex T), tz Asia/Makassar, collaborator thisisalext. Content Tracker sheet `1LJ__lNDY1rGM4KlOWU0xgEpJhTWS3IB5nRgGWIqi1fE` (tabs incl. "Talking Head").
- **Drive downloads (Alex, 17 Dec): signed in, downloaded once, kept.** Get every raw with `tools/fetch_raw.sh <drive_id> [link]`. It downloads through the Drive API as Alex (read-only sign-in in env `RCLONE_DRIVE_READ_TOKEN`), checks the md5, keeps the file in `~/raw-cache` and logs it in `~/raw-cache/manifest.tsv`; a raw already there is never pulled again. Never use anonymous share links (`drive.usercontent.google.com`) or Drive copies to get around quota. The two editors never pull the same raw: each editor fetches only the raws of its own batch (tracker row = owner; 11-21 talking heads = second editor), and checks the tracker before fetching. If those variables are missing, stop and ask for Alex's one sign-in step (below) — do not fall back to share links.
  - Alex's one-time sign-in (his own Google sign-in app, Desktop OAuth client, consent screen published): run `rclone authorize "drive" "$(printf '{"client_id":"CLIENT_ID","client_secret":"CLIENT_SECRET","scope":"drive.readonly"}' | base64 | tr -d '=\n')"`, click Allow, copy the line printed between the arrows. Saved as environment variables on "Claude video editing": `RCLONE_DRIVE_READ_TOKEN` (that line), `DRIVE_READ_CLIENT_ID`, `DRIVE_READ_CLIENT_SECRET`. New sessions pick them up.
  - Stuck download > 1 h: tell the main session right away.
- Drive upload: rclone with `$RCLONE_DRIVE_TOKEN` (base64 JSON: client_id, client_secret, token) → `drive_upload.sh` (DEST env var picks the subfolder). Get rclone from its GitHub release (downloads.rclone.org is blocked). drive.file scope only sees folders rclone created. Folders: "Claude edits" (id 1KkgYDAvSs9Jf1RyF1MAdgSX6uAVvKGMK), inside it "Ready to post" (id 10nnoJT0cvPPwch06me2OYs_dmrIAZA5j). Drive connector uploads cap at 10 MB.

## Every finished cut uploaded to Drive "Claude edits" (or a folder inside it) also gets, in the same folder
- `PREVIEW <same name without extension>.mp4` (< 9 MB, 540p–720p, H.264+AAC, faststart) and `PREVIEW <same name>.jpg` (poster ~540x960). The review page matches previews on this exact naming.
- `<same name without extension>.txt` (Alex, 16 Dec — booking reads it, never skip): TRANSCRIPT (whisper large-v3 of the final cut, punctuated) and IG CAPTION in Connection Lab style (talking heads: 1-3 short first-person lines + a question/CTA, 3-5 hashtags incl. #connectionlab; podcast clips add "🎙 Full conversations on The Connection Lab Podcast w/ Alex T. Link in bio. / Follow @connectionlabteam for more.").

## Review page
https://claude.ai/artifact/Q9JZC2rukTKkqgadnqV5x5 — `reviews` collection holds Alex's per-video notes (read with ArtifactData list). `progress/<id>` {wip, note} = mark an item in progress (dashed blue card).

## Tool notes (details in the archive)
- Talking-head render: `REUSE=1 python3 talking-head/render_take.py cfg<take>.json`, then `talking-head/add_music.py <out>.mp4 <out>_voice.wav music/mX.mp3 <out>_music.mp4 [offset]`. RØDE = camA (cfg "mic":"A0"). Starts snap to real speech onset. Caption fixes: cfg "wfix". Music bed ≈ −34 LUFS, sidechain-ducked. Music library: talking-head/music/ (README).
- Street-interview recut: `interview/recut.py` + `interview/<id>.json`.
- **Cut gate (20 Dec, hard rule):** `tools/cutgate.py` runs inside kel_cut.py, render_take.py and render_short.py: stops the render if a cut is < 250 ms after the last sound, then transcribes each finished cut on its own vs its captions. Only passed files upload (up.sh / drive_upload.sh refuse others; `NOGATE="reason"` only for podcast masters and raws). Registry: `~/.cutgate/passed.tsv` (per session: render and upload in the same session). Needs faster-whisper large-v3; without it the gate fails, never passes.
- Podcast promo Reels: Alex wants hook text on them (shown only at the start, long enough to read).
- Podcast: episode master `podcast/fix/render_v4_square_blurfill.sh`; audio DF3 + EQ/comp, −16 LUFS; promos in `podcast/promo/`.
- Podcast descriptions (Buzzsprout + YouTube) always end with "Follow along: Instagram @connectionlabteam and @thisisalext" (Alex, 17 Dec); upload_episode.sh and yt_description.py add it.
- Buzzsprout (podcast 2273175): `podcast/buzzsprout/upload_episode.sh [--publish-at "<time>"] [--dry-run] [--description-file f] "<title>" <audio.mp3> [cover.jpg]` — no human step. Needs www.buzzsprout.com allowed + its Authorization secret.
- YouTube podcast playlist: every episode description starts with `#ConnectionLabPodcast` (build with `podcast/youtube/yt_description.py body.txt chapters.txt`); ~4 h after an episode goes public run `podcast/youtube/check_playlist.py <video_id>` (schedule with send_later); missing = tell Alex Make's YouTube step may have failed.
