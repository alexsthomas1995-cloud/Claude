# ARCHIVE — old handoff history (do NOT read before edits; open only to rebuild an old cut or look up a past detail). Active rules are in HANDOFF.md.

Paths below are relative to `video-edit/`. Scripts were written for a scratchpad layout where
`th/` = `talking-head/`, `th/aud/` = `talking-head/words/`, `k05`/`k09` = `interview/k05|k09`, `rc/` = `interview/`.
Adjust paths when re-running. Source videos are NOT in git — re-download from Drive.

## READ FIRST — style update 2026-12-17 (Alex)
The playbooks were rewritten today and OVERRIDE any older style notes further down this file (b-roll, caption styles, hook text, CTA bubble).
- Street interviews → `playbooks/PLAYBOOK_interview.md`: Dose of Society-inspired. Big centered question at the start (Alex yellow) over the guest's reacting face, small low answer captions above the mic, keep top-left wordmark + punch-ins, NO card-game bubble, no name ending, slower only around strong emotion.
- Talking heads → `playbooks/PLAYBOOK_talking_head.md`: headline box naming the topic for the whole video, camera switches on the thought (not a timer), clean serif captions (a3v7 `CAPC`), music always. B-roll: only spiritual figures/sacred imagery (Buddha, Jesus, monks, temples) that match what he's saying; other stock b-roll paused until Alex's own library is ready.
- Both playbooks are living files: add every Alex correction there (dated, his words) before re-rendering.
- `playbooks/PLAYBOOK.md` is retired.
- Street interviews now get music (reuse ElevenLabs library first). Talking-head headline box stays the whole video.
- Every cut goes through the mandatory Self-review section (fresh-eyes sub-agent + contact sheet + sound checks) before the review page.

## Rules
- Read `playbooks/PLAYBOOK_interview.md` (street interviews) and `playbooks/PLAYBOOK_talking_head.md` (talking heads). They are different styles.
- Never use Descript for anything posted (720p, colour shift, logo).
- Never name Alex's partner. Never ask for secrets in chat. Don't schedule talking heads unless Alex says so.
- Metricool brand blogId 7310401, tz Asia/Makassar, collaborator thisisalext. Content Tracker sheet `1LJ__lNDY1rGM4KlOWU0xgEpJhTWS3IB5nRgGWIqi1fE` (tabs incl. "Talking Head").
- Drive anonymous download: `https://drive.usercontent.google.com/download?id=<ID>&export=download&confirm=t`. Google throws "Quota exceeded" after ~20 GB/day per IP; it resets within ~24 h. Copies in the 10-23 folder (`talking-head/ids.txt`, `sizes.txt`) are alternates.
- Drive connector uploads cap at 10 MB → Alex moves big files himself.
- **Every finished cut uploaded to Drive "Claude edits" (or a folder inside it) also gets, in the same folder:
  `PREVIEW <same name without extension>.mp4` (< 9 MB, 540p–720p, H.264+AAC, faststart) and `PREVIEW <same name>.jpg`
  (poster ~540x960).** The Review page finds cuts there by itself and matches previews on this exact naming.
  Uploads: rclone with `$RCLONE_DRIVE_TOKEN` (see `drive_upload.sh`; get rclone from its GitHub release, downloads.rclone.org is blocked).
- **Flow folder (raw selfie talking heads, Content/Talking head/Flow): minimal edits, raw and authentic.** Only cut pauses +
  simple clean captions (white sentence case, 2-4 words, no colour/size/pop). NO b-roll, NO hook text, no zooms, no music
  unless Alex asks. Config pattern: `flow/cfg/img9474_v2.json` (`"captions": "clean"`, no broll/hook, zoom 1, push 0).
- Single-camera vertical takes (11-21, flow selfies): `flow/render_short.py <workdir> flow/cfg/<take>.json`, batch `flow/batch1121.sh`.

## Review page
https://claude.ai/artifact/Q9JZC2rukTKkqgadnqV5x5 — `reviews` collection in its db holds Alex's per-video notes (read with ArtifactData list).

## Street interviews (Kel 11-28)
- 0004 posted Dec 1. 0005 v2 (38 s) and 0009 v2 (41 s) recut per Alex's notes with `interview/recut.py` + `interview/k05.json` / `k09.json` (it recuts from the old per-cut segments; re-download DJI sources from `interview/kel_11-28_ids.txt` if segments are gone). Awaiting Alex's OK before booking. Spacing: 0005 ≥3 days after Dec 1 (same guest as 0004); 0009 ≥3 days from N2808 (Dec 8).

## Talking heads 10-23 — v6 DONE 2026-12-05, awaiting Alex's review
All 9 takes + 3 short trials re-rendered (v6) and on the review page (new card ids t19XXv6 — v5 notes stay in the db under the old ids).
Tracker Talking Head rows 12–20 (I:L) updated. Masters were in the session scratchpad only (th/out6/*_v6_music.mp4) — NOT durable, NOT on Drive
(RCLONE_DRIVE_TOKEN was not in this session's env). Re-render with the steps below if needed.
How v6 is made (`talking-head/`): `REUSE=1 python3 render_take.py cfg<take>.json` then `python3 add_music.py <out>.mp4 <out>_voice.wav music/mX.mp3 <out>_music.mp4 [offset]`
(see batch11*.sh for take→track mapping; qa.py makes a hook + b-roll contact strip per take; preview.sh makes ~12 MB review copies).
- Audio: RØDE = camA (dual-mono, ~31 dB SNR); camB is the Fuji's internal stereo mic. cfg "mic":"A0".
- Starts snap to real speech onset (transcript times are early) — every video speaks within 0.1 s.
- Hook: Kelvin's question = centred yellow caption (style HOOK) while his voice plays; no KELVIN label. 1931/1932 have no Kelvin question.
- B-roll: Pixabay (curl works, python urllib gets 403). cfg "broll": [src_word_time, file, dur, (crop_x 0-1), (clip_start)].
  Hard cuts only (fades dipped to black = "glitch"), scene-detect skips stray head frames, 3–3.5 s each (Alex: 2 s felt too short).
  Clips live in scratch th/broll/px<id>.mp4 — re-download by id from the Pixabay API.
- Music: ElevenLabs Music API works on the Creator plan (credit counter showed 0 after 4 tracks). Tracks in talking-head/music/ (README).
  Bed ≈ −34 LUFS (~20 LU under −14 LUFS voice), sidechain-ducked.
- Caption fixes: cfg "wfix" [orig_start, text|null, new_start|null]; first caption auto-capitalised; "self -love" tokens joined.
Not done: report to "the other session that asked for the 10-23 trials" (which session wasn't identifiable) — ask Alex.

## Podcast
"Alex podcast 1.mp4" 16:9 cut done (`podcast/build.py`, `edl.json`), chapters in `podcast/chapters.txt`.
v1 audio was never mastered. v2 audio fix (Alex approved the 2-min test): `podcast/fix/full.sh` — skips the first 1.12 s (keyboard clacking
before speech), adeclick → DeepFilterNet3 in 60 s chunks (`podcast/fix/df_chunk.py`, avoids OOM; needs a venv with deepfilternet) blended 85/15
with dry → EQ/compress → loudnorm −16 LUFS / −1.5 dBTP. Rebuild v1 cut with build.py first, then run full.sh (fix paths).

## Drive upload (new)
`RCLONE_DRIVE_TOKEN` env var (drive.file scope, Alex's account) is on the environment. Install rclone, then e.g.
`rclone copy FILE ":drive:Claude edits" --drive-scope drive.file --drive-token "$RCLONE_DRIVE_TOKEN"`. drive.file only sees folders rclone created.
Upload: podcast v2 1080p master, all talking-head redos, interview v2 cuts. Report links to Alex.

## Podcast ep1 + promos + street interview v2 (session 2026-12-05 → 12-10)
- Drive: rclone works with `$RCLONE_DRIVE_TOKEN` (base64 JSON: client_id, client_secret, token) → see `drive_upload.sh` (DEST env var picks the subfolder). Folders: "Claude edits", and inside it "Ready to post" (id 10nnoJT0cvPPwch06me2OYs_dmrIAZA5j). Making files public was blocked; Alex shares himself.
- Episode master: v4 (near-square crop 1080x1215 @ y=340 of the 9:16 source over a blurred fill) = `podcast/fix/render_v4_square_blurfill.sh`. Audio: DF3 + EQ/comp, -16 LUFS. Buzzsprout MP3 128 kbps in "Claude edits".
- Promos (`podcast/promo/`): reel.py (master→source EDL mapping, word-bounded cuts), endcard.py ("The Connection Lab Podcast w/ Alex T", Link in bio), r1v2/r2v2/s3 specs, story1v3.py, endimg.sh (clip + 3 s Story 1). Reel 1 v2 APPROVED. Alex wants hook text on future Reels.
- Cover: Alex picked cover_smile_12.jpg (camera 45:18.68). Smile scan = `podcast/cover_stills/lm.py` (MediaPipe blendshapes).
- Street interviews: kel 0005 v2 APPROVED; 0009 v3 removes "the … in it" from the question (k09.json), awaiting OK. Rebuild notes in `interview/v2_rebuild/`.
- Review page https://claude.ai/artifact/Q9JZC2rukTKkqgadnqV5x5: `reviews` = Alex's verdicts; `progress/<id>` {wip, note} = Claude marks items in progress (dashed blue card).

## Buzzsprout (podcast 2273175)
- Ep 1 = episode 20258417, published 2026-12-11 01:35 EST, artwork = podcast_cover_2b; show cover set to the same image via API (PATCH /api/podcasts/:id artwork_url).
- New episodes publish with no human step: `video-edit/podcast/buzzsprout/upload_episode.sh [--publish-at "<time>"] [--dry-run] "<title>" <audio.mp3> [cover.jpg]`. Creates a private draft, attaches `podcast_cover_2b.jpg` as episode artwork by default, uploads the audio, waits for encoding, then PATCHes `private:false` + `published_at`.
  - `--publish-at` = planned publish time, any `date -d` string, e.g. `'TZ="America/New_York" 2026-12-18 07:00'` or `2026-12-18T12:00:00Z`; sent as UTC ISO 8601. Omitted = time of upload (goes live at once). A future time is held by Buzzsprout as a scheduled public episode.
  - If encoding doesn't finish in ~20 min it stays a private draft and exits 1. `--dry-run` prints every API call and sends nothing.
  - `--description-file desc.txt` sets the plain-text description (newlines kept) on the draft.
  - First live run 2026-12-15: ep 2 = episode 20277206, scheduled public for 2026-12-16 08:00 UTC with the STOP RUNNING art.
- Needs www.buzzsprout.com allowed + its Authorization network secret. storage.buzzsprout.com is not allowed (can't download artwork back to check it).

## YouTube podcast playlist (Make)
- Make adds videos whose description contains `#ConnectionLabPodcast` to playlist PLXOFAM7n_237zLkOU_weUS-Sy2scgujBT every 2 h. Every podcast episode's YouTube description starts with that line; no other long videos get it. Build it with `video-edit/podcast/youtube/yt_description.py body.txt chapters.txt`.
- About 4 h after an episode goes public on YouTube: `python3 video-edit/podcast/youtube/check_playlist.py <video_id>` (public feed, read-only). Missing = report to Alex that Make's YouTube step may have failed. When publishing, schedule that check with a one-shot send_later into the session for public time + 4 h.
- Tested 2026-12-11: the playlist lists only ep 1 (yP7J0PcyyHI). Ep 1's description has no tag, but it's in the playlist anyway.

## Booking text rule (Alex, 2026-12-16)
Every finished cut uploaded to Claude edits also gets `<same name without extension>.txt` in the same folder, containing:
TRANSCRIPT (whisper large-v3 of the final cut, punctuated) and IG CAPTION in Connection Lab style
(talking heads: 1-3 short first-person lines + a question/CTA, 3-5 hashtags incl. #connectionlab; podcast clips add
"🎙 Full conversations on The Connection Lab Podcast w/ Alex T. Link in bio. / Follow @connectionlabteam for more.").
Booking (content channel) reads it, so never skip it.

## B-roll motion rules (Alex, 2026-12-16)
- NO CARTOON B-ROLL IN ANY CUT (Alex, 2026-12-16): none of flow/cartoon/* (angry, phone/scrolling, any). "cringe and cheap".
- Use high-quality REAL stock footage (Pixabay `type == "film"`, 4K/1080p+) that matches the words. Avoid Pixabay
  `type == "animation"` (AI/CGI renders, e.g. px183735 waterfall, px167506 lake meditator). Check framing of 16:9 crops.
- Zooms/push-ins only at meaningful lines (hook, key insight, emotional beat), never random. render_short.py cfg
  `pushes: [[orig_t0, orig_t1, extra_zoom]]` ramps a slow push-in over that window.
- Still or near-static b-roll (e.g. meditation shots) always gets gentle motion: cfg `broll_kb: 0.08` = slow Ken Burns zoom.
