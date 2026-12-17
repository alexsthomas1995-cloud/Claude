# Talking-head playbook (Alex teaching to camera) — separate from street interviews

> Raw selfie talking heads (Flow folder) are NOT this playbook: they follow the "Raw talking heads" section and light checklist in HANDOFF.md.

> **Living file.** Read this before every edit of this format. After Alex gives a correction, add it here as a dated line in his words before re-rendering, so the next edit already knows.


## Content Tracker rule (Alex, 17 Dec) — check before, record after
Tracker: Content Tracker sheet `1LJ__lNDY1rGM4KlOWU0xgEpJhTWS3IB5nRgGWIqi1fE`.
Alex: "It has to check the tracker to see if this video is already edited. So it knows it's not redoing something." / "every edited video should be properly recorded in the tracker. And then before doing a video, it should be checked to make sure it wasn't already done. So this is important."
1. **Before editing any raw video**, search the tracker (all tabs) for that raw's file name / source. If a row says it's already edited, don't redo it. Revisions Alex asked for are fine; note them on the same row.
2. **Every edited video gets recorded in the tracker** when its cut is delivered: the source raw file name, the cut name, the Drive link(s) and the status. Update the same row on every new version.

## Look & audio
- Two cameras (camA Sony a7 IV S-Log3, camB Fuji X-S20 F-Log2) → LUT to Rec.709; A/B camera switch on the THOUGHT, not a timer (Alex, 17 Dec): switch at a sentence or idea change, or to land a punchline; hold one angle through an emotional or key line (no cut mid-sentence on those). Typical hold 3–8 s. Punch-in 1.15–1.18 only on punchlines/key lines.
- AUDIO: only the camera carrying the RØDE mic is ever heard. The other camera's audio is muted (used for sync only). Verify which channel/camera is the RØDE before every take.
- Music under every talking head (−18 to −22 LU under voice, ducked when speaking). Source order: (1) tracks already downloaded from the ElevenLabs library / Drive music folder, (2) ElevenLabs generation only when credits allow. Reuse a small library across videos.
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
- Every cut lands in a pause: OUT at least 150 ms after the last sound (count /s/ /f/ tails and exhales), IN before the next word. Check the waveform and word times at every cut, and again after frame snapping. Never patch a clipped word with audio; move the cut.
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
3. **Measure the sound:** chk.py on every cut (all OK), loudness −14 LUFS / ≤ −1.5 dBTP, music audible under voice, no clicks or static in the first 3 s.
4. If a cut fails the same check twice, stop and flag it for Alex instead of looping.

_Past review notes are NOT re-read per cut (usage). A weekly check suggests new rules from repeat notes; Alex approves before they are added here. Just follow the file._

_Usage rules (17 Dec): see HANDOFF.md "Usage rules" — fresh session per batch, contact sheets, reviewer second pass only on fixes, revisions re-check only changed parts + their joins + music continuity, quiet tool output. Same checks, less usage._


## Raw downloads — rule 2026-12-17 (Alex)
Raws come only through `tools/fetch_raw.sh` (signed in as Alex, downloaded once, kept in ~/raw-cache). No anonymous share links, no Drive copies. Check the tracker and `~/raw-cache/manifest.tsv` first; never pull a raw another editor owns. Details: HANDOFF.md.
