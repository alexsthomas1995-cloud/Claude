# Talking-head playbook (Alex teaching to camera) — separate from street interviews

> Raw selfie talking heads (Flow folder) are NOT this playbook: they follow the "Raw talking heads" section and light checklist in HANDOFF.md.

> **Living file.** Read this before every edit of this format. After Alex gives a correction, add it here as a dated line in his words before re-rendering, so the next edit already knows.


## Content Tracker rule (Alex, 17 Dec) — check before, record after
Tracker: Content Tracker sheet `1LJ__lNDY1rGM4KlOWU0xgEpJhTWS3IB5nRgGWIqi1fE`.
Alex: "It has to check the tracker to see if this video is already edited. So it knows it's not redoing something." / "every edited video should be properly recorded in the tracker. And then before doing a video, it should be checked to make sure it wasn't already done. So this is important."
1. **Before editing any raw video**, search the tracker (all tabs) for that raw's file name / source. If a row says it's already edited, don't redo it. Revisions Alex asked for are fine; note them on the same row.
2. **Every edited video gets recorded in the tracker** when its cut is delivered: the source raw file name, the cut name, the Drive link(s) and the status. Update the same row on every new version.

## Cut-off words gate — HARD RULE (Alex, 20 Dec: "words getting cut off/sentences, it's been happening often")
Why it kept happening: the cut check was a separate script the editor had to remember, nothing blocked a FAIL, it treated soft word endings (/s/, /t/, breaths) as silence, and frame rounding could move a cut end back into a word after it was checked. The talking-head renders had no cut check at all.
1. **Built into the render.** `interview/kel_cut.py`, `talking-head/render_take.py` and `flow/render_short.py` run `tools/cutgate.py` themselves. Check 1 runs on the exact frame-rounded cuts before anything renders; a FAIL stops the render (exit 3) and names the cut. Don't render any other way.
2. **Stricter check.** Sound = anything 10 dB over the noise floor (was 20). The out-point must sit at least **250 ms** after the last sound (was 150). The in-point must sit before the first sound. Since 28 Dec the sound is measured on the audio high-passed at 300 Hz, against the same full-band threshold (Alex: "Low hum: every video"), so rumble or hum under a pause counts as quiet.
3. **The finished video is checked too.** Each cut of the rendered dialogue is transcribed on its own (so Whisper can't "read through" a clipped word using the next cut) and compared with that cut's captions. A caption word at the start or end of a cut that isn't heard = FAIL: the file is renamed "… GATE-FAIL.mp4". A mismatch mid-cut = WARN: check it by ear / edge.py and note it in edit_notes. Only a PASS registers the file; `tools/up.sh` and `drive_upload.sh` refuse any video that didn't pass. `add_music.py` and the preview scripts register their outputs from a passed file. `NOGATE="reason"` is only for long-form podcast masters and raw files, never for shorts.
4. **No clean pause at the cut?** Move the cut to the next real pause, or keep the whole sentence. Never fade over a word, never dip it, never shorten the tail to make it fit. There are no waivers.
Paste the gate report (`gate.txt` / `<out>_gate.txt`) into edit_notes. Quick check while writing a spec: `python3 tools/cutgate.py edges <wav> a-b a-b …`.

## Look & audio
- Two cameras (camA Sony a7 IV S-Log3, camB Fuji X-S20 F-Log2) → LUT to Rec.709; A/B camera switch on the THOUGHT, not a timer (Alex, 17 Dec): switch at a sentence or idea change, or to land a punchline; hold one angle through an emotional or key line (no cut mid-sentence on those). Typical hold 3–8 s. Punch-in 1.15–1.18 only on punchlines/key lines.
- AUDIO: only the camera carrying the RØDE mic is ever heard. The other camera's audio is muted (used for sync only). Verify which channel/camera is the RØDE before every take.
- Music under every talking head (−18 to −22 LU under voice, ducked when speaking).
- 2026-12-20 (Alex, ayahuasca selfie v1): "keep original color of me in talking head, also wheres the music?" -> iPhone HLG selfies: no grade, no saturation boost, no tonemap on him (convert matrix bt2020->bt709 only; the tonemap made skin orange). Music must be clearly heard: about 10 dB under the voice in pauses, light ducking (ratio 2); -18 to -22 LU was too quiet on a phone. Offer 2 music options when the mood is open.
- 2026-12-21 (Alex, ayahuasca v2): "you still not using original color from my face video, its whiter. dont you see that ?" -> iPhone selfies are HDR (HEVC 10-bit, BT.2020 + HLG; check with ffprobe color_transfer=arib-std-b67). ANY conversion to SDR (matrix-only = paler/whiter, tonemap = orange) changes his skin. Keep the whole edit in the source's own HLG format: 10-bit intermediates tagged bt2020/arib-std-b67, final libx265 10-bit -tag:v hvc1 with HLG VUI; convert SDR photos INTO HLG (zscale ... t=arib-std-b67:p=2020:m=2020_ncl:npl=203); captions ~78% grey (&H00C8C8C8) so they sit at HLG reference white. Before export, compare face pixels with the source side by side (Y/U/V means must match). Preview: x265 10-bit HLG 720p, 2-pass under 9 MB. Reference build: talking-head/warrior/build.py. Source order: (1) tracks already downloaded from the ElevenLabs library / Drive music folder, (2) ElevenLabs generation only when credits allow. Reuse a small library across videos.
- 2026-12-21 (Alex, ayahuasca v3): "just make the music a bit more louder or noticeable." -> music at about 9 dB under the voice (build.py MUSIC_DB -8 after music loudnorm -16, voice -16, sidechain ratio 2). 14 dB under was too quiet. HLG videos: never use tools/preview.sh for the PREVIEW (it makes 8-bit SDR = whiter face); make the preview as x265 10-bit HLG like the master.
- 2026-12-27 (Alex, pickup artists v1): "clean up the audio, it sounds a bit weird. Also the captions seem weird, like grey instead of white." -> Captions are pure white &H00FFFFFF, even in HLG (the ~78% grey reference-white rule above read as grey). With no music under the voice, do not use arnndn mix 0.8 (its artefacts show): use highpass 80, afftdn nr=10 nf=-45 tn=1, a -2 dB dip at 250 Hz and a light 2:1 compressor. (The SDR page-copy advice that was here was wrong: see the 28 Dec line.)
- 2026-12-28 (Alex, pickup artists v2): "you changed the whole color of it, what the heck ?.? use original colors" -> The masters matched the raw exactly (face Y/U/V within 0.4); the REVIEW PAGE copy was the culprit: v1's SDR page copy (hable tonemap) was darker, v2's (linear, no tonemap) was whiter. Never put an SDR conversion of an HLG talking head on the review page: the page plays the HLG HEVC PREVIEW itself (as the approved ayahuasca v3 did). Before a card goes up, compare page-copy stills to the raw, not only the master. (Superseded in part by the v3 colour line below: matching averages was not enough.)
- 2026-12-28 (Alex, pickup artists v3): "also something wrong with the colors still , whats happening with that." -> Three real causes, all now automatic (Alex: "human out of the loop"): (1) the page copy was starved (250 kbps for 3:26 to fit 9 MB = pink/magenta blotches on the face while face AVERAGES still matched): make every page copy and HLG PREVIEW with `tools/pagecopy.py MASTER OUT --amve-from RAW --auto --raw RAW --map <notes.txt>` (bits per pixel, not a 9 MB cap; it steps 720->540->360 before starving bits; it runs `tools/colourcheck.py` and refuses on a fail: no card goes up on a CHECK-FAIL); (2) the iPhone raw carries Apple's `amve` box (ambient viewing; Apple TN3145: without it Apple devices show the video too bright) and our files dropped it: run `tools/hdrmeta.py copy-amve RAW MASTER OUT` on every final master (no re-encode; register with cutgate.derive); (3) photos into HLG were washed out (range mismatch) and the zscale-only chain loses 9-23% saturation (ffmpeg 6.1 applies the HLG OOTF per channel): every build uses `hdrlib.IMG2HLG_VF` / `IMG2HLG_VF444` (`tools/stillhlg.py selftest` must pass). An SDR copy of an HLG talking head is still never used for review (no transform matched his iPhone).
- 2026-12-28 (Alex, pickup artists v3): "second 28 theres pause, remove, there was another, make sure you are looking for visual pauses to find the pauses." -> Obvious pauses must never reach review again. Before any cut goes on the review page, the self-review scans the WHOLE video for stretches where the speaker has stopped and holds still, on the picture AND the sound: `~/.shorts-skill/bin/python tools/pausescan.py <no-music master> [--face-box auto]` (mouth motion in a face-tracked mouth box + audio above 300 Hz; scan the no-music master, because music hides pauses). Cut every PAUSE row. Don't keep a pause for gate convenience: find a legal out/in point inside it. Since 28 Dec (Alex: "Low hum: every video") cutgate measures quiet above 300 Hz for every video, so low rumble or a closed-mouth hum under a pause no longer blocks the cut. The words check and the 4 s edge re-listen are unchanged. If a cut would still clip a word, keep that pause, and the review card names its time and why.
- B-roll (Alex, 17 Dec): general stock b-roll is PAUSED until Alex's own b-roll library is ready. EXCEPTION, still allowed now: real footage/images of spiritual figures and sacred imagery (Buddha statues, Jesus, saints, meditating monks, temples) when it matches what he's saying. Held longer, gentle movement on stills, never over the hook line, never cartoon. The "B-roll taste" rules below apply.

## Hook / opening
- First frame = first word. No dead air (even 0.5 s is too long), no head-scratching, no setup.
- Kelvin's question: do NOT show a "KELVIN:" label (nobody knows Kelvin). Put the question as a centered caption in the middle, in a different color from Alex's captions (yellow vs white), with his voice audible.
- Cut cues to the operator ("continue", "again", "Grokbot…") and restarts.

## Captions — "clean" style (Alex, 17 Dec: keep the font from how-you-react v7)
- Source Serif 4, 68 px on 1080 wide, white, sentence case, soft dark glow (outline 7, blur 8, ~55% alpha), no box, no keyword highlights, no pops. Low in the frame (MarginV 520). Max ~7 words / 34 chars, wrap at 20. Config: `"captions": "clean"` (see flow/cfg/a3v7.json `CAPC` style).
- Check every caption against the audio; obvious transcription errors are unacceptable.

## Headline box (Alex, 17 Dec — modelled on Quinlan Walther, Mel Robbins, Chris Williamson)
- A box naming the topic as a hook ("Why you can't stop people-pleasing", "The #1 sign you're healing") stays on screen for the WHOLE video.
- White rounded box, black text, Source Serif 4 semibold ~56–60 px, title case, max 2 lines, centred x = 540, sitting just above the captions (around y 1150–1250), inside the safe zone, never over the face.
- Write it from the take's core idea in plain words, ≤ 8 words. Not the first spoken line, not clickbait. Put it in edit notes so Alex can change it.

## Bleeps
- Swearing gets a 1 kHz bleep; caption masked ("f***").

## Lengths
- Long full teachings are OK; also make a shortened trial version when the take runs > 90 s.

## Cuts and audio (added 17 Dec)
- Every cut lands in a pause: OUT at least 250 ms after the last sound (cut gate, 20 Dec) (count /s/ /f/ tails and exhales), IN before the next word. Check the waveform and word times at every cut, and again after frame snapping. Never patch a clipped word with audio; move the cut.
- Music goes in LAST, after the picture cut is locked, as one continuous bed ducked under the voice, so it never jumps at a cut.

## B-roll taste (Alex, Dec)
- B-roll must match what he's saying, or it looks cheap. Real footage only; never cartoon b-roll ("cringe and cheap").
- Buddha / meditator / nature shots can be held longer. Gentle movement on still images. Slow zooms only at meaningful moments, never random.

## Self-check before hand-off (added 17 Dec)
Before a cut goes on the review page, check it yourself and fix in one pass:
1. Watch stills at every cut and every b-roll in/out: no clipped word, no black or frozen frame, no b-roll over the hook line.
2. Every caption word matches the audio.
3. Only the RØDE camera's audio is heard; no operator cues ("continue", "again") left in.
4. Loudness about −14 LUFS, true peak ≤ −1.5 dBTP; music audible but under the voice.
5. First frame = first word.
If a cut fails the same check twice, stop and flag it for Alex.

## Reference accounts (17 Dec)
Quinlan Walther, Mel Robbins, Chris Williamson (headline box + small captions + long holds), Diary of a CEO (hook headline, reactions), Jay Shetty (cinematic B&W + music; reference for voiceover/lifestyle reels, not talking heads). Music stays under every talking head.

## Repeat feedback from the review page (Dec 5–16, added 17 Dec) — these came up again and again
- **Cut filler and repeats.** "I think", "like", stutters, false starts, a line said twice, and Kelvin lines that add nothing ("stimulus and reaction"). Go straight to the point; keep a pause/word only if it carries real emotion.
- **Clean the voice every time.** Alex flagged "not crispy / background noise / low voice / staticky start" 4 times. Run DeepFilterNet3 (blend ~85/15 with dry), gentle high-pass ~90 Hz, master −14 LUFS. Listen to the first 3 s for static.
- **Music must fit the mood** (playful vs peaceful vs dramatic) and be clearly audible under the voice. When unsure of the mood, give Alex 3 options on the review page.
- **Teaching videos plug the podcast:** a CTA in the post description to hear more on the podcast, and an end-screen callout to "The Connection Lab Podcast w/ Alex T".
- **Covers/thumbnails/first frame:** pick a warm, inviting frame (smile, open face), never a serious or mid-blink face.
- **Subjective look changes** (header style, colours, music, covers): show 3–5 options on the review page for Alex to pick, instead of one guess.

## Self-review — mandatory before the review page (Alex, 17 Dec)
The editor reviews its own work like a second editor would. A cut only goes to the review page after all of this passes; write the results in edit_notes.
1. **Fresh-eyes pass:** after rendering, start a separate reviewer (a sub-agent with no editing context, on the top model — never a cheaper one) and give it only this playbook, the final video, its contact sheets and the transcript. It lists every rule broken. Fix everything it finds. Re-run it only if it found something, and then only on the fixes (changed spans + neighbouring cuts), not the whole video.
2. **Look at it:** make contact sheets of stills (first frame, every cut, every caption change, headline/question text, last frame), ~12 stills tiled per image with timestamps, and actually view them; open a full-size still only where something looks off: faces not covered, text readable and inside the safe zone, no black/frozen frames, warm first frame.
3. **Measure the sound:** the cut gate PASSED (render printed `CUTGATE: PASS`), loudness −14 LUFS / ≤ −1.5 dBTP, music audible under voice, no clicks or static in the first 3 s.
4. If a cut fails the same check twice, stop and flag it for Alex instead of looping.

_Past review notes are NOT re-read per cut (usage). A weekly check suggests new rules from repeat notes; Alex approves before they are added here. Just follow the file._

_Usage rules (17 Dec): see HANDOFF.md "Usage rules" — fresh session per batch, contact sheets, reviewer second pass only on fixes, revisions re-check only changed parts + their joins + music continuity, quiet tool output. Same checks, less usage._


## Raw downloads — rule 2026-12-17 (Alex)
Raws come only through `tools/fetch_raw.sh` (signed in as Alex, downloaded once, kept in ~/raw-cache). No anonymous share links, no Drive copies. Check the tracker and `~/raw-cache/manifest.tsv` first; never pull a raw another editor owns. Details: HANDOFF.md.

## Story script pass — MANDATORY before every cut (Alex approved 19 Dec; source: "Connection Lab story scripting playbook" doc, https://claude.ai/artifact/9GbuJKsz8zvpQTMUYENNNu, built on Dicks' *Storyworthy*)
This overrides older rules where they clash: "end on the payoff, don't move a line to the end" is replaced by "end on the moment"; moving the guest's strongest line to the end is allowed when it keeps their meaning.

Core rules:
- Build each clip around ONE moment of change. That moment is the last line spoken; nothing after it (no restated moral, "yeah, so", laugh, interviewer reaction). Abrupt is good.
- Open on its opposite (the before-state) or the most surprising concrete fact. Never open on the lesson; no thesis up front.
- Hook text 3-6 words names the tension (the question, or the guest's situation in their words). Never the lesson, never "wait for it", never a fact the guest didn't say.
- Only "but" / "therefore" between kept beats. If only "and then" fits, cut one of them. Keep the guest's own "but", "so", "except".
- Cut repeats, background, side characters and abstract morals ("everything is temporary", "nobody's perfect"). Keep vivid, small concrete details (0006 "blue and red").
- One meaning per clip. A second point becomes its own clip (trial it; advice answers under-perform).
- One held pause right before the last line; cut every other pause.
- Target 20-40 s for street interviews; over 45 only if every beat earned it. No moment of change = a "romp": mark it in the tracker, keep it under 25 s around its best surprising line.
- Honesty (strangers' words): omission yes; never cut a word that flips meaning ("not", "used to"); never splice an answer under the wrong question, build a sentence they never said, imply a cause they didn't state, or compress time. Test: would the guest say "that's what I meant"?

The 8 steps (run on the full transcript before touching the timeline):
1. Name the five-second moment in one sentence: "This clip is about the moment ___." (None → romp.)
2. Pick one meaning; save a second point for its own clip.
3. Set the ending: the moment line is the last thing spoken; cut everything after it.
4. Find the opening: the opposite state or the most surprising concrete fact, as close to the end as the meaning allows. Keep the interviewer's question only if it is the Elephant (as on-screen text or a short clip).
5. Write the hook text (3-6 words): the tension, not the answer.
6. Lay out 3-6 beats as exact transcript quotes with BUT / THEREFORE between each pair; where only "and then" fits, cut a beat.
7. Cut every line that doesn't move toward the moment, raise stakes (a hope, a fear, a wrong guess) or make it concrete.
8. Check length and honesty; one held beat before the last line, every other pause cut.

Save the cut list next to the clip's caption .txt (and in the txt in Drive), in this format:
```
Moment: ___
Hook text: ___
Beat 1 (open): "exact quote"
  BUT / THEREFORE
Beat 2: "exact quote"
  BUT / THEREFORE
Beat 3 (end on moment): "exact quote"
Cut: "quote" (reason) ...
Est. length: __s
```

Checklist before a cut goes on the review page (any "no" sends it back through the script pass):
- [ ] I can name the five-second moment in one sentence (or the clip is marked as a romp).
- [ ] The clip is about one thing only.
- [ ] The last spoken line is the moment. Nothing after it.
- [ ] The first line is the opposite state or a surprising concrete fact, not background.
- [ ] Hook text names the tension, not the lesson, and adds no fact the guest didn't say.
- [ ] "But" or "therefore" fits between every pair of beats.
- [ ] No abstract summary or restated moral survives.
- [ ] Small concrete details and vivid images are kept.
- [ ] One held beat before the last line; every other pause is cut.
- [ ] Length is 20-40 s, or every beat earned the extra time.
- [ ] The guest would say "that's what I meant."

Talking heads (Alex can rewrite and re-record, so every rule applies in full):
- Alex writes step 1 (the moment) as the LAST line of the script and step 4 as the FIRST, in a place and in motion ("I'm walking into my own event, sure nobody's coming"). He memorizes those two lines word for word and keeps the middle as beats (avoids sounding performed).
- Extra checklist: first line puts Alex in a place, in motion. No "this is a story about", no rhetorical questions, no "you guys" inside the story. Lead with a flaw or a wrong belief, not a win. Viewer-facing lines (hook, CTA) sit outside the story or in the caption.
- When editing a talking head, run the same 8 steps on the take's transcript; cut lines after the moment even if they were scripted.

## Review notes: the editor checks them itself (Alex, 21 Dec: "Yes, set it up")
After every job, and at the start of each turn, read the review page's open notes yourself; don't wait for another session to pass them on.
- Read with db_query on artifact bb6af53f-2ad6-4770-84ac-e2f717b29c0a, collection `requests`, where status == "open". Notes with `flagged: true` were already handed on earlier: check the tracker/page for a newer version before redoing them. New notes have no `flagged`.
- Work the unhandled ones oldest first, through the full self-review and cut-off-word gate.
- When done, update `requests/<id>` (ifVersion) to status "done" with a short `done_note` saying what changed.
- If the note says "good to post" (or "then its good to post"), once the recut passes self-review, write `reviews/drv_<new drive id>` with status "approved" so the upkeep routine books it. This session never posts, books or schedules itself.
- Notes for work another session owns (e.g. the podcast full episode) are left for that session.
- 2026-12-31 (Alex, pickup v4): "i feel like theres still some issue with the audio and the coloring, some kind of overedditing,, the editting should have been really simple for this one" -> Causes found by comparing v4 with the raw: (1) SOUND: the voice ran through six filters (low cut, spectral denoise afftdn, EQ dip, de-esser, gate, compressor); denoise + gate + de-esser are what sound processed. (2) PICTURE: the master's pixels already matched the raw (mean diff < 0.5 code values, 96 % of the raw's detail); the REVIEW-PAGE COPY was the problem: pagecopy --auto stepped down to 540x960 because 720 missed the luma PSNR target, leaving 27 % of the raw's detail = smeared, "over-edited" look. The 300 Hz hum setting only chooses where cuts may go and never touches the audio. Rule now: a talking head starts SIMPLE: voice = low cut 70 Hz + the light 2:1 compressor needed to reach -14 LUFS + true-peak limit, nothing else; add denoise / de-ess / gate only for a named, heard problem and say so on the card. Picture = the raw's pixels, cut and scaled only. Page copy stays 720 wide (pagecopy no longer steps down for luma-only fails). Before the card: A/B the page copy and the master against the raw (detail ratio and Y/U/V means), not only the master.
