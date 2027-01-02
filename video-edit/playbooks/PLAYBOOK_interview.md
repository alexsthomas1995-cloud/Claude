# The Connection Lab: Street Interview Playbook

> **Living file.** Read this before every edit of this format. After Alex gives a correction, add it here as a dated line in his words before re-rendering, so the next edit already knows.


Simplified draft (17 Nov 2026). This is a working rulebook, not a research paper. Evidence lives in `research.md`. Tool commands live in the appendix.

One editor at a time. No parallel editors and no rush batches. Quality comes first: fewer than 5 mains a day is fine. QA approves every cut and every booking before it goes out.

---

## Content Tracker rule (Alex, 17 Dec) — check before, record after
Tracker: Content Tracker sheet `1LJ__lNDY1rGM4KlOWU0xgEpJhTWS3IB5nRgGWIqi1fE`.
Alex: "It has to check the tracker to see if this video is already edited. So it knows it's not redoing something." / "every edited video should be properly recorded in the tracker. And then before doing a video, it should be checked to make sure it wasn't already done. So this is important."
1. **Before editing any raw video**, search the tracker (all tabs) for that raw's file name / source. If a row says it's already edited, don't redo it. Revisions Alex asked for are fine; note them on the same row.
2. **Every edited video gets recorded in the tracker** when its cut is delivered: the source raw file name, the cut name, the Drive link(s) and the status. Update the same row on every new version.

## Cut-off words gate — HARD RULE (Alex, 20 Dec: "words getting cut off/sentences, it's been happening often")
Why it kept happening: the cut check was a separate script the editor had to remember, nothing blocked a FAIL, it treated soft word endings (/s/, /t/, breaths) as silence, and frame rounding could move a cut end back into a word after it was checked. The talking-head renders had no cut check at all.
1. **Built into the render.** `interview/kel_cut.py`, `talking-head/render_take.py` and `flow/render_short.py` run `tools/cutgate.py` themselves. Check 1 runs on the exact frame-rounded cuts before anything renders; a FAIL stops the render (exit 3) and names the cut. Don't render any other way.
2. **Stricter check.** Sound = anything 10 dB over the noise floor (was 20). The out-point must sit at least **250 ms** after the last sound (was 150). The in-point must sit before the first sound.
3. **The finished video is checked too.** Each cut of the rendered dialogue is transcribed on its own (so Whisper can't "read through" a clipped word using the next cut) and compared with that cut's captions. A caption word at the start or end of a cut that isn't heard = FAIL: the file is renamed "… GATE-FAIL.mp4". A mismatch mid-cut = WARN: check it by ear / edge.py and note it in edit_notes. Only a PASS registers the file; `tools/up.sh` and `drive_upload.sh` refuse any video that didn't pass. `add_music.py` and the preview scripts register their outputs from a passed file. `NOGATE="reason"` is only for long-form podcast masters and raw files, never for shorts.
4. **No clean pause at the cut?** Move the cut to the next real pause, or keep the whole sentence. Never fade over a word, never dip it, never shorten the tail to make it fit. There are no waivers.
Paste the gate report (`gate.txt` / `<out>_gate.txt`) into edit_notes. Quick check while writing a spec: `python3 tools/cutgate.py edges <wav> a-b a-b …`.

## A. Automatic fails

These fail QA. Fix them before handover.

**Cuts**

- Every cut lands in a pause. The out-point is at least 250 ms after the last sound on the voice track (cut gate, 20 Dec) — fricative tails (/s/, /f/) and exhales count, not just the vowel. The in-point is before the next word starts.
- Check the waveform and word times at every cut before rendering, and again after 24 fps frame snapping. If snapping moved a cut into a word, move it to the next silent frame.
- Never patch a clipped word with audio only. Move the cut.
- Never use a gain dip to hide a clipped word, syllable, laugh or other sound at a segment edge. Move the edge: either out before the sound, with a 250 ms tail from the previous last sound, or out after the whole sound, and caption it if it is a word. Dips are only for clicks or non-speech bumps fully inside kept pauses.
- Scan the dialog stem for pause clicks, not only the music mix.

**Hook and meaning**

- No filler (um, uh, like, so, you know, I mean, false starts) in the first ~3 seconds. The hook opens on the guest's actual point.
- Close dead air so the question lands within about 2 seconds. Stricter since 27 Dec: see "Opening check" below (zero dead air, no stutter).
- Never change the guest's meaning, and never splice words from different sentences into a new one. Never cut "don't", "not" or "never".

**Captions**

- Check every caption word against the audio. Words are verbatim, including swearing and broken English. Never caption Alex's paraphrase of a guest line.
- Unclear words: go by the acoustics first, then CTC on the raw and on DF3, plus one Whisper model. If the evidence is split and both readings are harmless, use the best-supported one. If a wrong word would change the meaning, cut the line. Hook and question lines can't be cut, so caption the best-supported reading. SIM and QA settle these from the evidence. Do not send ear checks to Alex.

---

## B. Story

**Emotion (Alex, 17 Nov).** Keep strong emotion that fits the story. Not every small emotion, but a strong one that serves the storyline always stays in:
- **Hook:** if the guest has a strong emotional reaction to the question (a laugh, a sigh, a pause, tears, a look, a "wow"), it goes right after the question. The 3-second rule only bans filler words, not a real reaction.
- **Body:** keep strong moments that fit the story: a voice crack, tears, a laugh, the pause before a hard answer, and Alex's reaction to a strong answer. Don't trim them as dead air.
- Never drop a strong emotional line just because there's no clean pause. Find another edge or keep the whole run.
- Let the payoff breathe on live frames only: end inside the real quiet after the last line (no frozen or silent-talking hold; see "Ending check", 26 Dec).
- In edit_notes, list the strong emotional moments kept or cut, with reasons.

- Read the whole transcript first. Map the setup, low point, turn and payoff. Keep every beat the guest said, plus the bridges between them, so no jump lacks setup. A stranger has to be able to follow it: no "he" or "that" pointing at something that was cut.
- Hook order: Alex's full question, then the guest's emotional reaction if there is one (a blank thinking pause is not a reaction — trim it), then straight into the answer on real words. The first frame is a face. Cut leading setups, the guest repeating the question back, and weak scene-setting openers.
- **Restated question (Alex, 29 Nov).** Cut the guest restating the question as the start of their answer ("The hardest thing I overcame was…", "What changed me was…"), along with any filler around it. Start on the content ("Something that happened to my family…"). Keep the restatement only if there's real emotion in it (a voice crack, a laugh, a heavy pause). This applies to the bare echo ("Overcome?") and to the full-sentence restatement. A caption must not open on a restated question.
- Natural opening is the default. Pull a later line to the front only if it (1) hits hard, (2) answers the question on its own, and (3) the story still flows. Any kind of line can qualify. `edit_notes` must say "natural opening" or "pulled hook" with a one-line reason. A pulled line may come from a follow-up answer if it still answers the main question without changing the meaning. A pulled line may replay in its natural place.
- End on the payoff (where they landed or what changed), never the low point. Cut everything after that last payoff line. Don't move a line to the end to make this work.
- **Hold the payoff until the end (Alex, 29 Nov).** If the guest gives away the outcome early ("but thankfully he was found"), cut that early reveal so the tension holds through the story, and let the payoff land only at the end, where they said it in context. After the payoff lands, cut repeat confirmations (Alex asking again "so he's fine?", or the guest restating it). End on the first clear payoff line plus about a 1 s hold.
- Length follows the story. Trim only filler, lectures and repeats, never a beat. Over 60 seconds is fine.
- Keep Alex's short follow-ups that cause a turn. Cut his long setups, not those short questions. Stay true to what they meant, and keep broken English as spoken. Confessions, tears or surprising admissions can stay even off-thread, if a stranger can still follow.

Guidance, not auto-fails: the turn often lands around 25–50% of the runtime; about 2–4 cuts per 10 seconds is typical, but don't chop a strong flowing moment just to make it feel faster.

---

## C. Look and sound

**Colour.** Check `ColorGammaSxS` on the source, not the filename or stream tags (Osmo Pocket `bt709` tags can be wrong). DJI D-Log gets only the `P4P_DLog_709_V2.cube` LUT — no creative grade, curves or `grade_override`. Rec.709 passes through, no LUT and no grade. iPhone HLG gets a hable tonemap to BT.709 only, with no grade.

**Captions (17 Dec style, Dose of Society-inspired, our own look).**
- **Opening question:** while Alex asks the question, show it as BIG centered text (Arimo Bold ~110-120 px on 1080 wide), 1-2 words at a time, timed to his words, Alex yellow `#FAFA3A`, faint soft shadow, centred around mid-frame (y ~ 900-1000). Never over the face.
- **Guest answer captions:** small and low, sitting just above the mic: Arimo Bold ~55-60 px, white `#FFFFFF`, sentence case, 2-4 words per caption as whole phrases, faint soft shadow, no outline/box, centred x = 540, baseline around y ~ 1300-1400 (inside the safe zone). Short follow-ups from Alex mid-video use the same small size in yellow.
- Not a copy of Dose of Society: keep our font, yellow/white colours and the top-left wordmark.
- Unchanged: no keyword highlights, emoji or karaoke; one caption at a time; a line must not span a cut; check every word against the audio.

**Overlays (current practice).** The "THE CONNECTION LAB" wordmark sits top-left for the whole video. No card-game CTA bubble (dropped by Alex, 17 Dec). The yellow pointer line and dot show only when a card is in shot. No location tag overlay. Summit posts get the caption line "📍 We Are Creation Summit" just before the hashtags, and the Summit collaborators. Everything stays in the safe zone (see the appendix). No other stickers, emoji or watermarks.

**Audio.** Clean the guest voice. Leave Alex's questions as raw audio, with only a gentle high-pass and level (about 1.5 dB under the guest). The current working chain is DeepFilterNet3, or an ElevenLabs isolator blended 80/20 with raw; use a gentle high-pass around 90 Hz, and no 3 kHz boost. If a cleaned segment still sounds bad, use raw for that span. Soften a loud or static-y interviewer question. Music is optional and must fit the mood. If used, it should stay clearly audible under the dialogue, duck under speech, and run to the end. Don't repeat the same bed within 14 days — check by md5 or xcorr against posted and scheduled posts, not the log. The reuse scan must cover posted and scheduled Metricool media (the actual audio in those posts), not only local recut packages or the booking log. A package-only scan is not enough. Master at −14 LUFS integrated, true peak ≤ −1.5 dBTP, with linmaster.

**Room-tone fills.** A fill needs a donor of at least 150 ms, or phase-randomised noise taken from the profile. Do not loop a short (~50 ms) donor.

Guidance, not auto-fails: punch-ins only on real reactions; a slow zoom toward a realisation or the final line; don't park a punch next to a slow zoom.

---

## D. Posting and spacing

- **Mains:** at most 5 a day, counting carousels and Facebook-only posts, at least 2 hours apart. Each main goes to Instagram, TikTok, YouTube Shorts and Facebook in the same Metricool post, with collaborator `@thisisalext`. At most 3 collaborators. Summit posts also add `@wearecreationsummit` and `@iamcreationretreat`, plus the guest only if their handle is confirmed. None of those collaborators go on YouTube.
- **Trials:** normally up to 5 a day (once in a while more is OK, but that is not a new target). Instagram-only, no collaborator, no Facebook.
- **Spacing:** the same source at least 48 hours apart. A trial of the same clip sits at least 48 hours after its main; hook-test pairs are exempt and post the same day, a few hours apart. The same guest at least 3 days apart. The same music bed at least 14 days apart. The 14-day bed check is against posted and scheduled Metricool media as well as our packages, not the log alone.
- **Timing:** no fixed timetable. Any slot that fits the spacing rules above is fine.
- **Before picking a clip:** check the batch LEDGER, check Metricool for both scheduled and published posts, and skip anything already in the Drive "Scheduled" folder. After booking, add it to the LEDGER. Put the expected score in the Content Tracker before the post goes out. When the footage is from a freelancer, fill the freelancer columns.
- **Skipping:** crude language, swearing or a repeat guest is never on its own a reason to skip. Automatic skips: do-not-post guests, and guests who refuse on camera. If unsure, ask Alex.
- **Post copy:** line 1 is the exact question; an optional line 2 can be a number or quote that isn't the final line; line 3 is a genuine send prompt. Use 3–5 relevant hashtags. The YouTube title is a short first-person quote or premise from the guest — not the question, and not the final line. Put the question in the description. No promo or "full video on my page" lines in the title or in the video.

---

## E. Trial Reel plan

1. Normally up to 5 trials a day; an occasional extra is fine, not a new target. Mains stay capped at 5, including carousels.
2. A second-chance trial 2–3 days after a clip posts may make one real tweak (a different hook, tighter cut, slight zoom, small speed change, or different music or text). No mirroring. Keep the meaning, intelligibility and caption timing.
3. Clips over 10k views get new trial cuts with different openings.
4. Finish the natural-vs-pulled hook tests (12 pairs) with the existing setup unchanged.
5. Strong clips can be reposted as mains at 90 and 180 days; check dates and prior scheduling so nothing is duplicated. QA checks every cut. If a trial clearly beats its main or reaches about 10k views, it can be reused as a main or on TikTok after QA, within the main cap. Send Performance Analyst the new or changed trial IDs and times; they read trials at 72 hours.

---

## QA

**Two tiers.** A fail is anything in section A, the wrong colour pipeline, loudness or true peak out of range, an audible click, a broken story (a missing beat, an ending on the low point, or a cut a stranger can't follow), or a spacing break (source, guest, bed, platforms or collaborator). Everything else is a non-blocking note.

**Targeted re-cuts.** Caption-only or dip-only re-cuts get a targeted check: srt diff, audio null or md5, and frame count.

**Booking check.** The Metricool CDN md5 matches the phone file; the networks and collaborator are right; quotes and titles appear in the srt; spacing holds; and the old draft media is gone.

**Package.** Send QA the files, short `edit_notes` (hook type plus reason, the four beats with output times, a cut list, unclear words and rulings) and the self-check results.

**Clicks.** Compare the high-frequency peak to the local median. Fail at about −27 dBFS or louder in a pause.

---

## Appendix: tools and SOP

- **Machine load.** One heavy job (render or face-track) at a time. Clear scratch after each clip. Keep the disk under about 80%. Never skip a check because the disk is full; free space and run it.
- **Before rendering.** Inspect actual source frames and colour metadata, not filenames. For a new or changed batch config, preview one clip before rendering the rest.
- **Render and master** with the standard tools (`render_fc`, frametrim v2, pts-aware framecheck, linmaster). Never remux with `-shortest`.
- **Click scans.** Run pausescan, alexscan and clickscan on the dialog stem, and clickshape any remaining pause hits. Flags and exact thresholds live with the tools.
- **Dialogue and music tool details** (API calls, cfg keys, credit tracking, trimming a quiet music intro) live with the audio scripts, not here.
- **Safe zone** for overlays and captions is about x 60–900, y 220–1450 on a 1080×1920 frame. Zoom maths and caption pixel sampling live with the overlay tools.
- **Post metrics.** Pulling Metricool performance numbers after a post is Performance Analyst's job.

## Usage-saving rules (Alex via Optimus, 2026-11-18)
- Fine audio-level metrics (LU under the guest, as-heard SNR vs floor+bed, join floors, per-band tails) pass within ~1 dB of target. Never rebuild over fractions of a dB.
- Hard rules are unchanged: no cut-off words (OUT in a pause >= 250 ms after the last sound; the cut gate enforces it), no filler in the first 3 s, captions word-for-word against the audio, strong emotional beats kept.
- Self-QA the hard rules before hand-off and fix everything in one pass, so QA is a single final check.
- If a clip fails QA twice, stop and flag it for Alex; no third loop.
- Run the 14-day bed scan once per session, not once per clip.

## Alex feedback 2026-12-05 (street interviews, Kel 0005/0009) — "short form = straight to the point"
- Cut every word that doesn't carry meaning or emotion. Default is CUT; keep only if there is visible/audible high emotion.
- Interviewer stutters/repeats ("how, how, how does it…", "what is masculine, what is masculine…"): keep ONE clean phrasing.
- Guest restating the question ("I would say masculinity would probably be…"): cut, start on the answer itself ("a man that…").
- Filler connectors: "yeah and", "I guess", "you know", "like", "I think there is also", "but actually because you know": cut.
- Trailing confirmations at the end ("that's the one I'm talking about", "I would say"): cut; end on the strongest line + ~1 s silent hold (freeze if they keep talking).
- Long thinking pauses mid-answer: trim to a breath unless the pause itself shows emotion.
- Lists the guest stumbles through ("the dad or the partner or the husband or the boyfriend"): keep one item.
- Jump cuts are fine; alternate 1.00/1.10 punch-in on consecutive guest cuts to hide them.
- Expect ~30–40% shorter than a "natural" cut (0005: 54→38 s, 0009: 63→41 s).
- ~~No music on street interviews~~ → superseded 17 Dec: street interviews DO get music (see below).

## Alex feedback 2026-12-17 (Dose of Society reference)
- Drop the card-game CTA bubble ("This question came from our card game.") from all street interviews. Do not add it.
- No "what's your name?" ending.
- KEEP the top-left "THE CONNECTION LAB" wordmark.
- KEEP punch-ins (1.00/1.10 alternating); they keep it engaging.
- Captions: new style above (big centered opening question; answer captions are now the BIG interviewee style, see 19 Dec — superseded the small low ones). Similar to Dose of Society, not a copy.
- Pacing: slow down and let it breathe ONLY around strong emotion (tears, voice crack, heavy pause, the payoff). Where there's no emotion, keep the tight "straight to the point" cut from 5 Dec.

## Reference breakdown 2026-12-17: Dose of Society top reels, everyday people (Alex asked to study these)
Studied: Beyhan, Istanbul (921K likes, 60 s), Edith, San Diego (186K, 82 s), Vasily, Brooklyn (70K, 62 s). All non-famous.
- **Opening = the guest's face reacting while the question is asked.** Mic out of frame, big centered question text over their face. Their silent reaction (looking down, a small smile, a breath) during the question IS the hook. Pick the take/frame range where the face reacts; don't cover the face with the text.
- **Follow-up questions:** a short follow-up ("someone else?") uses the small answer-caption size, in Alex yellow. A NEW main question mid-video (a second topic) gets the big centered treatment again.
- **One angle, tight chest-up, handheld.** No b-roll, no cutaways, no graphics beyond captions + our wordmark.
- **Length 60–85 s is fine** when it's a real story; the strongest ones are confessions.
- **Ending:** end on the guest's last strong line. No name/"where are you from" ending (Alex, 17 Dec).
- Content note (for shooting, not editing): all three top reels are relationship confessions/regret ("Your last breakup… your fault or theirs?").

## Repeat feedback from the review page (Dec 5–16, added 17 Dec)
- **#1 repeat failure: sentences cut off before the guest finishes** (flagged on 0302, 0311, 0102, 0207). Now enforced by the cut gate (see the 20 Dec section at the top): the render stops on any FAIL. Paste the gate report into edit_notes.
- **Get straight to the point** (flagged 6+ times): interviewer stutters/repeats, guest restating the question, "I guess", "yeah and", trailing "that's the one I'm talking about" — cut. See the 5 Dec section.
- **No dead air before the question** (0102 had 1 s): the question starts on frame 1.
- **Captions inside the safe zone** (flagged twice): check every caption against x 60–900, y 220–1450.
- **Colour:** if the grade looks off, show Alex 3 looks to pick.
- **Plug the podcast in the post description** when the topic matches a podcast episode (e.g. masculine energy).

## Music on street interviews (Alex, 17 Dec)
- Every street interview gets a music bed that fits the mood, clearly audible under the voice, ducked under speech, added LAST after the cut is locked.
- REUSE tracks already made on ElevenLabs first (talking-head/music/ library + Drive music folder). Generate a new track only when nothing in the library fits, to save credits. Keep the 14-day same-bed spacing rule by rotating through the library.

## Self-review — mandatory before the review page (Alex, 17 Dec)
The editor reviews its own work like a second editor would. A cut only goes to the review page after all of this passes; write the results in edit_notes.
1. **Fresh-eyes pass:** after rendering, start a separate reviewer (a sub-agent with no editing context, on the top model — never a cheaper one) and give it only this playbook, the final video, its contact sheets and the transcript. It lists every rule broken. Fix everything it finds. Re-run it only if it found something, and then only on the fixes (changed spans + neighbouring cuts), not the whole video.
2. **Look at it:** make contact sheets of stills (first frame, every cut, every caption change, headline/question text, last frame), ~12 stills tiled per image with timestamps, and actually view them; open a full-size still only where something looks off: faces not covered, text readable and inside the safe zone, no black/frozen frames, warm first frame.
3. **Measure the sound:** the cut gate PASSED (render printed `CUTGATE: PASS`), loudness −14 LUFS / ≤ −1.5 dBTP, music audible under voice, no clicks or static in the first 3 s.
4. If a cut fails the same check twice, stop and flag it for Alex instead of looping.

_Past review notes are NOT re-read per cut (usage). A weekly check suggests new rules from repeat notes; Alex approves before they are added here. Just follow the file._

_Usage rules (17 Dec): see HANDOFF.md "Usage rules" — fresh session per batch, contact sheets, reviewer second pass only on fixes, revisions re-check only changed parts + their joins + music continuity, quiet tool output. Same checks, less usage._


## Alex correction 2026-12-17 (DJI 12-5 #0004): "she said uh at 4 second. remove. at 50 seconds it gets cutoff, she doesnt said it, are you checking audio too? remove the card game promotion (as per new playbook rules did you check?)" + "but find out why its happening"
Causes and the process fixes now required:
- **Filler missed:** Whisper large-v3 silently drops "uh/um", so a filler check that only reads the Whisper words passes. Fix: run filler detection on audio, not words: transcribe each cut's first 3 s and every join with `initial_prompt="Um, uh, like, you know, I, I mean..."` (verbatim-prompted) AND flag any voiced span ≥120 ms with no Whisper word; cut or re-time anything found.
- **Sentence cut off at a join:** out-points were picked from Whisper word ends (often early) and snapped to the quietest 30 ms nearby, which can be a dip *inside* a word; the QA re-transcription "read through" the clipped word. Fix (superseded 20 Dec by the built-in cut gate, 250 ms tail): `interview/tools/chk2.py <spec>` must print OK for every cut before upload — a FAIL blocks the upload; when there is no pause to cut in, move the join to the next real pause instead. Also re-transcribe a 3 s window around every join and compare word-for-word with the caption.
- **Card-game bubble kept:** the 17 Dec playbook changes were pushed after the batch started and the branch wasn't re-pulled before rendering/uploading (queued notifications weren't read either). Fix: `git pull` + re-read HANDOFF + this playbook, and read queued notifications, right before every render batch AND again right before upload.
- **Naming (17 Dec):** every cut's file name contains its source DJI file name (e.g. `DJI_20261207132226_0004_D cut v2.mp4`) so the review page links the cut to its raw.

### Edge checks — lesson 2026-12-17 (v2 prep for 12-5)
- The filler-prompted Whisper pass (ftx.py) invents a leading "I"/"Uh"/"Yeah" at the start of a window. Use it to *find* fillers, then confirm every cut start with the plain pass (ptx.py) plus the 20 ms energy profile (edge.py). Example: in 0005 the "uh" after "twin" was actually the word "twin".
- When a word runs straight into a filler with no silence between them (e.g. 0004 "pieces"+"uh"), ~~end the cut at the word's end with a 40–60 ms fade-out~~ → superseded 20 Dec: never fade over a word. End the cut at the previous real pause (drop the word with the filler), or keep the run through to the next real pause.

## Raw downloads — rule 2026-12-17 (Alex)
Raws come only through `tools/fetch_raw.sh` (signed in as Alex, downloaded once, kept in ~/raw-cache). No anonymous share links, no Drive copies. Check the tracker and `~/raw-cache/manifest.tsv` first; never pull a raw another editor owns. Details: HANDOFF.md.

### Lessons 2026-12-18 (12-5 v2 and the 0009 podcast)
- **Question placement:** the big question must never cover a face. For group or low-framed shots (e.g. 0007, a parent holding a baby) set `q_y` in the spec (0007 uses 1560) and check stills at each question.
- **Follow-up questions:** show long follow-ups one line at a time (kel_cut.py does this for A cuts with `\N`, timed by line length) so they never overflow the frame.
- **Long-form A/V sync:** slice audio and video on the same frame grid. Selecting video by time (`between(t, a, b-0.5/fps)`) drops about half a frame per join; over 128 joins that is ~2 s of lip-sync drift, and `-shortest` then cuts off the ending. `podcast/p0009/build.sh` now selects by frame number (`between(n, i0, i0+nf-1)`) and cuts the audio on the same frames. After every long-form build, check that the video frame count equals the audio length × fps and that the closing line is present.
- **Reviewer false positives:** a 0.04 s word, or a low-confidence (<0.5) echo such as "ourselves. self", is a Whisper artefact. Confirm against the raw word list and the audio before cutting.

### Alex notes 2026-12-19 (12-5 v3: 0006, 0007)
- "do more close up zooms of speaker, more engagement": kel_cut.py spec `zooms` = per-cut `[zoom, face_cx, face_cy]` (source fractions, face kept at 36 % height; find the face with the OpenCV Haar cascade in ~/.shorts-skill python). Use 1.4–1.9x, alternate between cuts, tightest on the punchline; keep the opening question wide.
- With close-ups the answer captions can land on another face (a child on a lap): spec `cap_y` lowers them (0007 uses 1500); ease that cut's zoom if a face still crosses.
- When you remove an interviewer question, re-check the next answer's start: an echo of the question's last word ("…afraid of change") can sit right before it.
- "is there music? make it louder": the bed at −22 dB is ducked so hard it reads as no music. For an audible bed use about −6 dB in the spec (pauses ≈ −36 dBFS) and measure pauses before and after.
- Long single-speaker cuts (0008, 19 Dec "do more zoom ins, closer"): `zooms[i]` can be a list of `[t_abs, zoom, cx, cy]` keyframes, giving several framings inside one cut (video only, audio untouched). Change framing only in a word gap at a sentence break; alternate zooms so neighbouring shots never share a zoom (same zoom = jump cut), including across cut boundaries. Pieces are cut by frame number, so there is no repeated frame at the change; check with a tblend near-duplicate scan.

### 19 Dec — big interviewee captions (Alex): DEFAULT for all street interviews
- Alex: "new caption style for interviewee, where its much bigger, 1-3 words max per line." In kel_cut.py this is on by default for `style: dec17` (Alex, 19 Dec: "make that new style of bigger caption… do it for all future street interviews"); `"g_big": false` turns it off. The interviewee captions are then white at about 100 px (`g_fs`, normally 58), one line, 1–3 words.
- Each caption phrase is split into the fewest 1–3-word lines that read naturally. Avoid one-word leftovers, and don't end a line on a weak word (a, the, of, in, I, how, what…): "We have | a lot | of conditioning", not "We have a | lot of conditioning".
- Each line appears on its first spoken word. Times come from matching the caption text to the Whisper words, not from even spacing.
- Whisper sometimes starts a word too early, stretching it back over the pause before it (0008: "and" at 85.72, really 86.42). Fix by hand: put "!" before that caption text in the spec ("!And what that means is") and set its time; the "!" pins that time. Don't detect silences inside words automatically: on 0008 that moved "really" a full second late.
- White interviewee captions get a 5 px black outline (`\bord5`), so they stay readable over light clothes.
- A long chunk shrinks to fit the safe zone (width ≤ 740 around x 540, so x 170–910). Keep the minimum around 80 px; if it would go smaller, use more chunks.
- Interviewer captions stay as they were: the big yellow opening question, and small yellow follow-ups.
- Approved by Alex 19 Dec as the default for all future street interviews (first applied to the 12-17 cuts v2). Small answer captions are no longer used.
- 0006 v4 note (Alex): "I actually liked the part where she said blue and red." When you shorten a cut, keep vivid, concrete lines (an image or an example) ahead of abstract ones. Cut the abstract line first.
- This applies to every dec17 cut: the big opening question is now timed the same way. Before, whenever the word counts didn't match, the words were spaced evenly, which put the 0006 and 0008 questions about 0.3 s late.

### Podcast audio (Alex 19 Dec, 0009 podcast v2): "the audio in the original sounds better"
- He was right. We compared the v1 master with the same cut taken straight from the raw at the same loudness:
  - RNNoise 85 %, EQ (−3 dB at 250 Hz, +2 dB at 3.5 kHz, +1.5 dB shelf at 10 kHz) and the de-esser left the voice 3–4 dB brighter above 3 kHz and 2.6 dB thinner below 150 Hz.
  - 3:1 compression flattened the dynamics: the spread between normal and loud speech dropped from 7.7 to 4.9 dB.
  - RNNoise didn't lower the noise in the pauses at all (−47.8 vs −47.5 dB), so it only added artifacts.
- Rule for long-form podcasts with a good lav:
  - Keep the raw sound. No RNNoise, EQ or de-esser.
  - Use only `highpass=f=60` and gentle compression (`acompressor` threshold −18 dB, ratio 1.5, attack 20, release 250).
  - Set the gain to −14 LUFS and finish with `alimiter limit=0.7`. Its overshoot lands true peak around −2 dBTP.
- Only add noise reduction or EQ when a measurement shows the problem: hiss or hum in the pauses, boom, harsh S's. Always A/B against the raw at the same loudness before you keep it.
- Audio-only fix: swap the new track onto the old master (`-map 0:v -map 1:a -c:v copy`). That's safe because audio and video come from the same frame grid; check that the durations match.
- Long-form preview under 9 MB: 640×360 at about 22 kbps video, plus 56 kbps mono AAC, so the audio can still be judged.

### Lessons 19 Dec (12-17 cuts: 0007, 0001, 0011)
- An answer to a later follow-up (advice, "what would you tell someone…") needs Kel's follow-up kept as a small yellow A cut in front of it. Without it a stranger can't tell why the guest switches topic (the reviewer flagged both 0007 and 0011).
- Music at `music_db` −6 measured about −39 dBFS in pauses on a quiet speaker. Measure the pauses on every cut and aim for about −36 (0007 needed −3).
- Whisper invents a filler at hard joins ("like", "and", "to", "think") even when the energy shows silence. Settle each one with edge.py before moving a cut. Real leaks found this way: the /st/ of "just" and the /s/ of "else" run 0.2–0.3 s past Whisper's word end, so put the out-point after the hiss, not at the word end.
- Big DJI raws: extract the cut WAV at 48 kHz (kel_cut asserts it). A 16 kHz WAV is only for Whisper.

### Alex note 19 Dec (12-17 #0001 v2) — now folded into the story script pass below: "last 20 seconds is just going on and not real value… a lot of times we could cut out unnecessary parts of the script that aren't adding value"
- **Value pass (every interview cut):** after the first assembly, read the caption transcript line by line and ask of each line: does it add a NEW idea, a concrete image, or real emotion? Cut it if it repeats an earlier point in other words, is a generic platitude, is a half-sentence fragment, or is a wind-down after the point has landed. Default is cut.
- The ending is where this bites most: once the guest's point has landed, stop. Don't keep a "summary" or "life lesson" stretch that restates it (0001: "everything is temporary… when you can adjust to the change, life gets easy" was cut; it ends on "He's no longer here, he is somewhere else").
- Typical results on 12-17: 0007 42→26 s (dropped the fragment "all of the challenge…", the repeat "I can deal with someone else", and the generic advice ending), 0001 56→39 s, 0011 54→47 s (dropped "forget about romantic movies… be realistic", kept the real advice).
- Note in edit_notes which lines the value pass cut and why. This overrides "end on the payoff" when the only later payoff is a restatement: ending on a strong emotional line is fine.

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

## Review notes: the editor checks them itself (Alex, 21 Dec: "Yes, set it up")
After every job, and at the start of each turn, read the review page's open notes yourself; don't wait for another session to pass them on.
- Read with db_query on artifact bb6af53f-2ad6-4770-84ac-e2f717b29c0a, collection `requests`, where status == "open". Notes with `flagged: true` were already handed on earlier: check the tracker/page for a newer version before redoing them. New notes have no `flagged`.
- Work the unhandled ones oldest first, through the full self-review and cut-off-word gate.
- When done, update `requests/<id>` (ifVersion) to status "done" with a short `done_note` saying what changed.
- If the note says "good to post" (or "then its good to post"), once the recut passes self-review, write `reviews/drv_<new drive id>` with status "approved" so the upkeep routine books it. This session never posts, books or schedules itself.
- Notes for work another session owns (e.g. the podcast full episode) are left for that session.

## Cut-off-word gate: cutting on real pauses (21 Dec)
- The gate counts anything 10 dB over the noise floor as sound (breaths too). In a quiet studio (podcast, floor about -60 dB) most short gaps inside speech are NOT pauses, so build cuts from spans with `tools/gsplit.py base.json out.json audio.wav` (base has "spans": [[a, b, "G"|"A", optional captions]], every edge must sit in a gate-quiet stretch; it trims only quiet pauses >= "minq" s). `tools/snap.py spec.json audio.wav` moves existing cut edges to the nearest gate-quiet point.
- Appended end cards: register with `cutgate.py endcard <passed.mp4> <with_card.mp4>` (only if the card is <= 3.5 s and silent).
- Clips rendered before 20 Dec were never gated (all Kel 12-17 v1 cuts fail it). Before anything old is posted, run `cutgate.py edges` on its spec.

### Lessons 22 Dec (KEL 12-18 street raws)
- ~~End hold = frozen frame~~ REPLACED 26 Dec, see "Ending check" below: no end hold at all.
- **The word check misses uncaptioned words at an edge.** It only checks that caption words are heard. A heard word with no caption at a cut edge (12-18 Chim 1 "wants", Kel's "gotcha" after the last line) passes. The fresh-eyes reviewer must transcribe 1.5 s around every join and compare both ways.
- **Noisy street audio leaves few gate pauses.** Plan beats around real pauses first (`tools/around.py`); if the moment line runs on with no pause, end at the next real sentence stop, and hold the clip if that pushes it past ~45 s or adds an interviewer reaction after the moment.
- `G|` captions in an A cut (kel_cut.py): guest words that share the question cut (no pause between) show as big white guest captions.
- Guests in this batch end with a spoken podcast plug ("listen to our new podcast episode, link in bio"): never in the video.

### Ending check and caption safe-zone check (Alex, 26 Dec: "the ending has a weird pause glitch" / "one of the captions is stretching across all screen")
- **No end hold.** Both kel_cut holds looked like a glitch: the frozen 1 s hold (`hold_freeze`) freezes the picture while music plays and the caption drops mid-freeze, which reads as a stall; the live 1 s hold shows the guest still mouthing words with no sound. Every spec now uses `"hold": 0, "hold_freeze": false`: the clip ends on live frames inside the real quiet after the last word (the gate's >= 250 ms tail), music fading with it. Never pad the end with frozen or muted-talking frames.
- **Ending check (every cut, before the review page and before booking):** look at the last 2 s at 8 fps (`ffmpeg -sseof -2 -i X -vf fps=8,scale=135:240,tile=16x1`) and run `ffmpeg -sseof -3 -i X -vf freezedetect=n=0.003:d=0.3 -an -f null -`. FAIL if any frozen run >= 0.3 s (except a designed end card), if lips move with no audio, or if a caption disappears while the picture is held.
- **Caption safe-zone check (every cut):** run `python3 tools/capzone.py <video.mp4> <w_dir/captions.ass>` (bright background next to dark areas can still give a false BAD: open that frame and look before changing anything). It measures each caption's ink on a frame from the finished video; any line wider than 840 px or outside x 60-1020 is BAD. Fix by splitting the caption into separate timed entries (one short line each). In kel_cut, a `\\N` inside a multi-caption A cut is NOT honoured (it is flattened to one long line); only a single-caption A cut is split on `\\N`. Contact sheets alone missed this (12-20 raw 11, "What's, what advice would you tell someone" ran edge to edge).


### QA lesson 26 Dec (KEL 12-22)
- The gate's word check only proves captioned words are heard; it does NOT flag a heard word with no caption. Before calling a cut done,
  transcribe each cut in isolation and caption every heard word, fillers included ("Oh", "Uh", "And", "like"), or move the edge to drop it.
- Hold the last caption to the clip end so the final word never outlives its caption; never leave a payoff word on screen < 0.5 s.
- Same guest across raws (e.g. 12-22 r4/r5, r6/r7, r9/r10, r11/r12, r13-r15): space their posts ≥ 3 days apart.

### Opening check and full-answer pass (Alex approved 27 Dec, from his 20-26 Dec review notes)
- **Opening check (every cut, before the review page) — stricter, it kept slipping (flagged 4x: "the hook should go straight to the question without pause", "remove the stutter/laugh in begining of my question", "theres a pause before she answers... cut it", "can skip to her saying shes shy").** Zero dead air before the question: it starts on frame 1. No stutter, laugh or false start on Alex's question. The guest's answer starts on their first real content word: no blank thinking pause, no warm-up lead-in (a real emotional reaction is still allowed, see Hook). Check: transcribe the first 3 s and look at the waveform; any silence over ~0.3 s or any filler/stutter there is a FAIL.
- **Full-answer pass (every cut, before choosing the beats) — flagged 5x: "there were more things she said, like providing", "she has a much better 2cnd angle... use that one", "did he get emotional or say anything exta?", "im curious what she said after surrender, did she explain more?", "is there a longer version of it too".** Read the guest's WHOLE answer in the raw, including what comes after the line you plan to end on and answers to later follow-ups. Pick the strongest angle, not the first one. Keep the key details they list (don't drop items from a list that carries the point). Check what they said right after an emotional line before ending there. If there is more strong material than fits, cut the short version and note on the review card "longer version possible: <what it adds>" (or make it as a 2nd variation).

## 2 Jan 2027: lessons from the KEL 12-27 independent check
- pausescan misses voiced fillers ("uh", "um" held over a pause): they are sound, not silence. On every cut, also run a filler-prompted large-v3 pass (initial_prompt with "uh, um,") and cut each held filler at a gate-clean point; a filler the gate blocks stays and is captioned.
- A filler the word check can't hear in isolation (e.g. "uh" as the second-to-last caption word of a cut) can't be captioned: leave it uncaptioned rather than ask for a gate exception. Never caption a word the speaker didn't say to cover it (ego: "who, who" over an "uh").
- A "stray sound" at the end of a cut is often the start of the next word. If it's too close to cut (< 250 ms of quiet), replace the tail with matched room tone from a pause in the same raw, under live picture; that removes a word fragment, it doesn't fade over a word.
- A clean question from another raw of the same interviewer can replace a broken take, only if the wording is exactly what this guest was asked; check level and noise floor match.
- Caption starts: the first caption of a cut used to show from the cut's first frame, even when a filler or breath comes before the word (ego: up to 1.3 s early). In the self-review, compare every caption start with the word onset (large-v3 word timestamps on each cut); fix anything more than 0.2 s early. For a cut's first caption, use a "!"-pinned spec caption with "pin_first": true (kel_cut.py, 2 Jan).
