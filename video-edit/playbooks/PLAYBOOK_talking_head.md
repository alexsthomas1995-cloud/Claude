# Talking-head playbook (Alex teaching to camera) — separate from street interviews

> **Living file.** Read this before every edit of this format. After Alex gives a correction, add it here as a dated line in his words before re-rendering, so the next edit already knows.


## Look & audio
- Two cameras (camA Sony a7 IV S-Log3, camB Fuji X-S20 F-Log2) → LUT to Rec.709; A/B switch every ~2.5–4 s, punch-in zooms 1.15–1.18.
- AUDIO: only the camera carrying the RØDE mic is ever heard. The other camera's audio is muted (used for sync only). Verify which channel/camera is the RØDE before every take.
- Music under every talking head (−18 to −22 LU under voice, ducked when speaking). Source order: (1) tracks already downloaded from the ElevenLabs library / Drive music folder, (2) ElevenLabs generation only when credits allow. Reuse a small library across videos.
- B-roll: 3–6 inserts per minute on concrete nouns/ideas (poison ivy, brain, crowd, nature, meditation). Pexels API (key in network secrets, no "Bearer" prefix). Alex stays the anchor; b-roll 1.5–3 s each, never over the hook line.

## Hook / opening
- First frame = first word. No dead air (even 0.5 s is too long), no head-scratching, no setup.
- Kelvin's question: do NOT show a "KELVIN:" label (nobody knows Kelvin). Put the question as a centered caption in the middle, in a different color from Alex's captions (yellow vs white), with his voice audible.
- Cut cues to the operator ("continue", "again", "Grokbot…") and restarts.

## Captions
- Centered, 1–3 words, Arimo Bold; keywords highlighted. Check every caption against the audio — obvious transcription errors are unacceptable.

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
